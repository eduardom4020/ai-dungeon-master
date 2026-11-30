#!/bin/sh
# Entry point of the AI Dungeon Master image: checks the host, installs the
# GPU libraries this host's GPU needs (once, into the shared GPU folder),
# starts Ollama inside the container, makes sure the model is in the shared
# models folder, then runs the command.
#
#   dm create --wiki /data/wikis/my-wiki --name my-world   Creator mode (prints a WORLD ID)
#   dm create --new --name my-game                         no wiki: a quick generated world
#   dm play --world <world id>                             a new session in that world
#   dm play --resume last                                  continue the latest session
#   dm sessions                                            list worlds and sessions
#   dm check                                               only check this host's requirements
#   dm eval ...  /  dm probe <name>                        the eval harness / a probe
#   dm shell                                               a shell in the container
set -e

cmd="${1:-help}"
[ $# -gt 0 ] && shift

if [ "$cmd" = "help" ] || [ "$cmd" = "--help" ] || [ "$cmd" = "-h" ]; then
    sed -n '2,14p' "$0" | sed 's/^# \{0,1\}//'
    exit 0
fi
if [ "$cmd" = "shell" ]; then
    exec /bin/bash "$@"
fi

DATA="${ADM_DATA_DIR:-/data}"
GPU="${ADM_GPU_DIR:-/gpu}"
mkdir -p "$DATA" "${OLLAMA_MODELS:-/models}" "$GPU"

# 1. The host check, before anything is downloaded or started.
if ! backend=$(python /app/docker/preflight.py); then
    exit 3
fi
[ "$cmd" = "check" ] && exit 0

# 2. The GPU libraries for THIS host's GPU (cuda_v12 / cuda_v13 / rocm),
#    from the official Ollama release of the same version, into the shared
#    GPU folder. The image only carries Ollama's CPU core.
OLLAMA_BIN=/usr/bin/ollama
if [ -n "$backend" ]; then
    dir="$GPU/ollama-$OLLAMA_VERSION-$backend"
    if [ ! -f "$dir/.complete" ]; then
        arch=$(uname -m | sed 's/x86_64/amd64/; s/aarch64/arm64/')
        asset="ollama-linux-$arch.tar.zst"
        [ "$backend" = "rocm" ] && asset="ollama-linux-$arch-rocm.tar.zst"
        url="https://github.com/ollama/ollama/releases/download/v$OLLAMA_VERSION/$asset"
        echo "[first run on this GPU: installing Ollama's $backend libraries into the shared GPU folder" \
             "(downloads $asset once)]" >&2
        rm -rf "$dir.part"
        mkdir -p "$dir.part/bin" "$dir.part/lib/ollama"
        # Ollama finds its libraries next to its binary (bin/../lib/ollama):
        # the core from the image, plus the one backend from the release.
        cp /usr/bin/ollama "$dir.part/bin/"
        cp -a /usr/lib/ollama/. "$dir.part/lib/ollama/"
        if ! curl -fsSL --retry 3 "$url" | tar --zstd -x -C "$dir.part" --wildcards "*lib/ollama/$backend/*"; then
            echo "Could not download the GPU libraries from $url" >&2
            exit 4
        fi
        if [ ! -d "$dir.part/lib/ollama/$backend" ]; then
            # the archive's paths may start with ./
            found=$(find "$dir.part" -type d -path "*lib/ollama/$backend" | head -1)
            [ -n "$found" ] && mv "$found" "$dir.part/lib/ollama/$backend"
        fi
        if [ ! -d "$dir.part/lib/ollama/$backend" ]; then
            echo "The release did not contain lib/ollama/$backend" >&2
            exit 4
        fi
        touch "$dir.part/.complete"
        rm -rf "$dir"
        mv "$dir.part" "$dir"
    fi
    OLLAMA_BIN="$dir/bin/ollama"
fi

# 3. Ollama, in the background (its log goes to the data folder).
"$OLLAMA_BIN" serve > "$DATA/ollama.log" 2>&1 &
tries=0
until "$OLLAMA_BIN" list > /dev/null 2>&1; do
    tries=$((tries + 1))
    if [ "$tries" -gt 60 ]; then
        echo "Ollama did not start; see $DATA/ollama.log" >&2
        exit 1
    fi
    sleep 0.5
done

# 4. The model, into the shared models folder (never into the image).
if ! "$OLLAMA_BIN" show "$ADM_MODEL" > /dev/null 2>&1; then
    echo "[first run: downloading $ADM_MODEL into the shared models folder (~6 GB, only once)]" >&2
    "$OLLAMA_BIN" pull "$ADM_MODEL"
fi

case "$cmd" in
    create)   exec python create_session.py "$@" ;;
    play)     exec python play.py "$@" ;;
    sessions) exec python play.py --sessions "$@" ;;
    eval)     exec python evals/run_eval.py "$@" ;;
    probe)    name="$1"; shift; exec python "evals/probe_${name}.py" "$@" ;;
    smoke)    exec python smoke_test.py "$@" ;;
    playtest) exec python evals/playtest.py "$@" ;;
    *)        echo "unknown command: $cmd (try: dm help)" >&2; exit 2 ;;
esac
