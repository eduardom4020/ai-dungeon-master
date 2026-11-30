# AI Dungeon Master: the whole system in one image.
#   - Ollama (the local LLM server): its binary and CPU core only
#   - Python + the game, Chroma (embedded vector DB), networkx, sentence-transformers
#   - the embedding model (all-MiniLM-L6-v2), downloaded at build time
# NOT in the image (shared folders with the host, see docker-compose.yml):
#   - /data    worlds and play sessions: <data>/session-<id>/ (wiki, vector DB, graphs, logs)
#   - /models  Ollama's models (shared by every session)
#   - /gpu     Ollama's GPU libraries, installed at the first start for the
#              host's GPU (cuda_v12 / cuda_v13 / rocm): see docker/preflight.py
# Builds for linux/amd64 and linux/arm64.
ARG OLLAMA_VERSION=0.40.17

# Ollama's official image ships every GPU backend (~4.4 GB: cuda_v12,
# cuda_v13, mlx_cuda_v13, vulkan). Keep only the binary and the CPU core.
FROM ollama/ollama:${OLLAMA_VERSION} AS ollama
RUN cd /usr/lib/ollama && rm -rf cuda_* mlx_* rocm* vulkan include *LICENSE* *NOTICE*

FROM ubuntu:24.04
ARG OLLAMA_VERSION
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv tini curl ca-certificates zstd \
 && rm -rf /var/lib/apt/lists/*
COPY --from=ollama /usr/bin/ollama /usr/bin/ollama
COPY --from=ollama /usr/lib/ollama /usr/lib/ollama

ENV VIRTUAL_ENV=/opt/venv \
    PATH=/opt/venv/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONIOENCODING=utf-8 \
    HF_HOME=/opt/hf \
    ANONYMIZED_TELEMETRY=False
RUN python3 -m venv $VIRTUAL_ENV

# CPU-only torch: the embeddings are small and fast on the CPU, and the GPU
# memory stays free for the LLM (and no CUDA in the image).
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu
COPY poc/requirements.txt /app/poc/requirements.txt
RUN pip install --no-cache-dir -r /app/poc/requirements.txt

# The embedding model is part of the image; at runtime nothing is downloaded
# except the LLM and the GPU libraries (into their shared folders, once).
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
ENV HF_HUB_OFFLINE=1 \
    TRANSFORMERS_OFFLINE=1

COPY poc /app/poc
COPY campaigns /app/campaigns
COPY docker/preflight.py /app/docker/preflight.py
COPY docker/entrypoint.sh /usr/local/bin/dm
RUN sed -i 's/\r$//' /usr/local/bin/dm && chmod +x /usr/local/bin/dm

ENV OLLAMA_VERSION=${OLLAMA_VERSION} \
    ADM_DATA_DIR=/data \
    ADM_GPU_DIR=/gpu \
    OLLAMA_MODELS=/models \
    OLLAMA_HOST=127.0.0.1:11434 \
    ADM_MODEL=ministral-3:8b-instruct-2512-q4_K_M \
    ADM_USE_MMAP=0 \
    NVIDIA_DRIVER_CAPABILITIES=compute,utility
VOLUME ["/data", "/models", "/gpu"]
WORKDIR /app/poc

ENTRYPOINT ["/usr/bin/tini", "--", "/usr/local/bin/dm"]
CMD ["help"]
