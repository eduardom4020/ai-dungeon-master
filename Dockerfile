# AI Dungeon Master: the whole system in one image.
#   - Ollama (the local LLM server, with its CUDA runtime): from the official image
#   - Python + the game, Chroma (embedded vector DB), networkx, sentence-transformers
#   - the embedding model (all-MiniLM-L6-v2), downloaded at build time
# Not in the image (shared volumes, see docker-compose.yml):
#   - /data    worlds and play sessions: <data>/session-<id>/ (wiki, vector DB, graphs, logs)
#   - /models  Ollama's models (shared by every session)
FROM ollama/ollama:0.40.17

RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv tini \
 && rm -rf /var/lib/apt/lists/*

ENV VIRTUAL_ENV=/opt/venv \
    PATH=/opt/venv/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONIOENCODING=utf-8 \
    HF_HOME=/opt/hf \
    ANONYMIZED_TELEMETRY=False
RUN python3 -m venv $VIRTUAL_ENV

# CPU-only torch: the embeddings are small and fast on the CPU, and the GPU's
# 8 GB stay free for the LLM. (Also keeps the image ~2 GB smaller.)
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu
COPY poc/requirements.txt /app/poc/requirements.txt
RUN pip install --no-cache-dir -r /app/poc/requirements.txt

# The embedding model is part of the image; at runtime nothing is downloaded
# except the LLM (into the models volume, once).
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
ENV HF_HUB_OFFLINE=1 \
    TRANSFORMERS_OFFLINE=1

COPY poc /app/poc
COPY campaigns /app/campaigns
COPY docker/entrypoint.sh /usr/local/bin/dm
RUN sed -i 's/\r$//' /usr/local/bin/dm && chmod +x /usr/local/bin/dm

ENV ADM_DATA_DIR=/data \
    OLLAMA_MODELS=/models \
    OLLAMA_HOST=127.0.0.1:11434 \
    ADM_MODEL=ministral-3:8b-instruct-2512-q4_K_M
VOLUME ["/data", "/models"]
WORKDIR /app/poc

ENTRYPOINT ["/usr/bin/tini", "--", "/usr/local/bin/dm"]
CMD ["help"]
