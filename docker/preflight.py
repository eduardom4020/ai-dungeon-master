"""Preflight: does this host meet the minimum to run the AI Dungeon Master?

Runs first, every time the container starts (docker/entrypoint.sh), before
anything is downloaded or started. It checks the host as the container sees
it and picks the GPU backend Ollama needs for THIS host's GPU:

  NVIDIA  compute capability >= 7.5 and driver >= 580  -> cuda_v13
          compute capability >= 5.0 and driver >= 525  -> cuda_v12
  AMD     /dev/kfd present (ROCm)                      -> rocm
  else    no usable GPU                                -> FAIL

Then: enough VRAM for the model, enough RAM, enough disk in the shared
folders for whatever still has to be downloaded.

Prints a report on stderr. Exit 0 = OK, and the chosen backend is the only
thing printed on stdout; exit 3 = the host does not meet the minimum.
Thresholds can be changed with environment variables (ADM_MIN_*);
ADM_SKIP_CHECKS=1 reports the failures but carries on (not recommended).
"""
import glob
import os
import platform
import re
import shutil
import subprocess
import sys

MIN_VRAM_MB = int(os.environ.get("ADM_MIN_VRAM_MB", "5900"))   # the model at num_ctx 6144 needs ~5.5 GB
MIN_RAM_MB = int(os.environ.get("ADM_MIN_RAM_MB", "6000"))     # Python + embeddings + Ollama's own buffers
MODEL_DISK_MB = int(os.environ.get("ADM_MODEL_DISK_MB", "7000"))  # the model download (~6.3 GB)
GPU_LIBS_DISK_MB = 2500   # one GPU backend (~1.2 GB) + Ollama's core libraries
DATA_DISK_MB = 500

results = []  # (ok, name, detail)


def check(ok: bool, name: str, detail: str):
    results.append((ok, name, detail))
    return ok


def free_mb(path: str) -> int:
    os.makedirs(path, exist_ok=True)
    return shutil.disk_usage(path).free // (1024 * 1024)


def ram_mb() -> int:
    total = 0
    with open("/proc/meminfo") as f:
        for line in f:
            if line.startswith("MemTotal:"):
                total = int(line.split()[1]) // 1024
    for limit_file in ("/sys/fs/cgroup/memory.max", "/sys/fs/cgroup/memory/memory.limit_in_bytes"):
        try:
            raw = open(limit_file).read().strip()
            if raw.isdigit():
                total = min(total, int(raw) // (1024 * 1024))
        except OSError:
            pass
    return total


def nvidia_gpus() -> list:
    """[(name, driver, compute_cap, vram_mb)] or [] (no NVIDIA GPU visible)."""
    if not shutil.which("nvidia-smi"):
        return []
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=name,driver_version,compute_cap,memory.total",
                              "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return []
    gpus = []
    for line in out.stdout.strip().splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) == 4:
            try:
                gpus.append((parts[0], parts[1], float(parts[2]), int(float(parts[3]))))
            except ValueError:
                pass
    return gpus


def amd_vram_mb() -> int:
    best = 0
    for f in glob.glob("/sys/class/drm/card*/device/mem_info_vram_total"):
        try:
            best = max(best, int(open(f).read().strip()) // (1024 * 1024))
        except (OSError, ValueError):
            pass
    return best


def model_present(models_dir: str, model: str) -> bool:
    name, _, tag = model.partition(":")
    if "/" not in name:
        name = "library/" + name
    return os.path.exists(os.path.join(models_dir, "manifests", "registry.ollama.ai", name, tag or "latest"))


def main() -> int:
    backend = ""
    arch = platform.machine()
    check(arch in ("x86_64", "aarch64"), "CPU architecture", f"{arch} (supported: x86_64, aarch64)")
    if os.path.exists("/etc/nv_tegra_release"):
        check(False, "GPU", "NVIDIA Jetson is not supported yet")

    gpus = nvidia_gpus()
    if gpus:
        name, driver, cc, vram = max(gpus, key=lambda g: g[3])
        major = int(re.match(r"\d+", driver).group()) if re.match(r"\d+", driver) else 0
        if cc >= 7.5 and major >= 580:
            backend = "cuda_v13"
        elif cc >= 5.0 and major >= 525:
            backend = "cuda_v12"
        check(bool(backend), "GPU",
              f"{name}, compute capability {cc}, driver {driver}"
              + (f" -> Ollama backend {backend}" if backend else
                 " -- needs compute capability >= 5.0 and NVIDIA driver >= 525"))
        check(vram >= MIN_VRAM_MB, "GPU memory", f"{vram} MiB (minimum {MIN_VRAM_MB})")
    elif os.path.exists("/dev/kfd"):
        backend = "rocm"
        vram = amd_vram_mb()
        check(True, "GPU", "AMD GPU (ROCm) -> Ollama backend rocm")
        check(vram >= MIN_VRAM_MB, "GPU memory", f"{vram} MiB (minimum {MIN_VRAM_MB})" if vram else "unknown")
    else:
        check(False, "GPU", "no GPU visible to the container. Needs an NVIDIA GPU (Docker with the NVIDIA "
                            "Container Toolkit, or Docker Desktop on WSL 2, run with GPU access: docker compose "
                            "uses it; with docker run add --gpus all) or an AMD GPU with ROCm "
                            "(docker-compose.amd.yml)")

    ram = ram_mb()
    check(ram >= MIN_RAM_MB, "Memory (RAM)", f"{ram} MiB available to the container (minimum {MIN_RAM_MB})")

    models_dir = os.environ.get("OLLAMA_MODELS", "/models")
    model = os.environ.get("ADM_MODEL", "")
    if model_present(models_dir, model):
        check(True, "Model", f"{model} already in {models_dir}")
    else:
        mb = free_mb(models_dir)
        check(mb >= MODEL_DISK_MB, "Disk for the model",
              f"{mb} MiB free in {models_dir} (the download needs {MODEL_DISK_MB})")
    gpu_dir = os.environ.get("ADM_GPU_DIR", "/gpu")
    version = os.environ.get("OLLAMA_VERSION", "")
    if backend and not os.path.exists(os.path.join(gpu_dir, f"ollama-{version}-{backend}", ".complete")):
        mb = free_mb(gpu_dir)
        check(mb >= GPU_LIBS_DISK_MB, "Disk for GPU libraries",
              f"{mb} MiB free in {gpu_dir} (needs {GPU_LIBS_DISK_MB})")
    data_dir = os.environ.get("ADM_DATA_DIR", "/data")
    mb = free_mb(data_dir)
    check(mb >= DATA_DISK_MB, "Disk for game data", f"{mb} MiB free in {data_dir} (minimum {DATA_DISK_MB})")

    failed = [r for r in results if not r[0]]
    print("Host check (minimum requirements):", file=sys.stderr)
    for ok, name, detail in results:
        print(f"  [{'ok' if ok else 'FAIL'}] {name}: {detail}", file=sys.stderr)
    if failed:
        if os.environ.get("ADM_SKIP_CHECKS") == "1":
            print("  ADM_SKIP_CHECKS=1: carrying on anyway (expect it to be slow or to fail).", file=sys.stderr)
        else:
            print("This host does not meet the minimum requirements; stopping.", file=sys.stderr)
            return 3
    print(backend)
    return 0


if __name__ == "__main__":
    sys.exit(main())
