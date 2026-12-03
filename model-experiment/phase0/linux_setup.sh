#!/usr/bin/env bash
# Phase 0 on Linux: set up llama.cpp (CUDA build) and the game's Python
# environment in ~/adm-linux. Meant for Ubuntu 24.04 with an NVIDIA GPU.
# NOT YET TESTED END TO END: only the llama.cpp download step has run (3 Dec
# 2026, WSL2). The Linux test is deferred to a real Ubuntu boot (see the
# milestone 1 plan, "Linux and Mac").
#   bash linux_setup.sh <repo dir>
set -euo pipefail
REPO="${1:?usage: linux_setup.sh <repo dir>}"
REL=b12923
DIR="$HOME/adm-linux"
mkdir -p "$DIR/llama" "$DIR/models"

# llama.cpp release build + CUDA runtime
if [ ! -x "$DIR/llama/llama-$REL/llama-server" ] && [ -z "$(find "$DIR/llama" -name llama-server -type f 2>/dev/null)" ]; then
  cd "$DIR/llama"
  for f in "llama-$REL-bin-ubuntu-cuda-12.8-x64.tar.gz" "cudart-llama-$REL-bin-ubuntu-cuda-12.8-x64.tar.gz"; do
    curl -sSL -o "$f" "https://github.com/ggml-org/llama.cpp/releases/download/$REL/$f"
    tar xzf "$f" && rm "$f"
  done
fi
echo "llama-server: $(find "$DIR/llama" -name llama-server -type f | head -1)"

# uv (release archive, unpacked locally): makes the venv without needing the
# python3-venv system package, so nothing needs sudo.
UV="$DIR/uv/uv"
if [ ! -x "$UV" ]; then
  mkdir -p "$DIR/uv"
  curl -sSL https://github.com/astral-sh/uv/releases/download/0.9.5/uv-x86_64-unknown-linux-gnu.tar.gz \
    | tar xz -C "$DIR/uv" --strip-components=1
fi
"$UV" --version

# Python venv with the game's requirements (CPU torch: the embeddings run on the CPU)
rm -rf "$DIR/venv.broken"; [ -d "$DIR/venv" ] && [ ! -x "$DIR/venv/bin/pip" ] && [ ! -f "$DIR/venv/.uv" ] && mv "$DIR/venv" "$DIR/venv.broken" && rm -rf "$DIR/venv.broken"
if [ ! -x "$DIR/venv/bin/python" ]; then
  "$UV" venv -q --python 3.12 "$DIR/venv" && touch "$DIR/venv/.uv"
fi
"$UV" pip install -q --python "$DIR/venv/bin/python" --index-strategy unsafe-best-match \
  --extra-index-url https://download.pytorch.org/whl/cpu torch -r "$REPO/poc/requirements.txt"
"$DIR/venv/bin/python" -c 'import torch, sentence_transformers, chromadb, networkx; print("deps ok, torch", torch.__version__)'
