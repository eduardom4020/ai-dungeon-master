"""Thin shared wrapper around the local Ollama chat API."""
import json
import os
import urllib.request

# OLLAMA_HOST as Ollama itself reads it ("host:port" or a URL).
_HOST = os.environ.get("OLLAMA_HOST", "") or "localhost:11434"
_HOST = _HOST if _HOST.startswith("http") else "http://" + _HOST.replace("0.0.0.0", "localhost")
OLLAMA_URL = _HOST.rstrip("/") + "/api/chat"
DEFAULT_MODEL = "ministral-3:8b-instruct-2512-q4_K_M"
# Prompt sizes (tokens) of recent calls, read by the eval harness: Ollama runs
# this model with a 4096-token context and silently drops the START of a
# longer prompt, i.e. the system prompt with the rules.
PROMPT_TOKENS = []
# Context window for EVERY call (Day 5). The default 4096 overflowed by turn
# 7 of a campaign playthrough (the Referee prompt reached 3690 tokens: rules
# ~1540 + 6 verbatim exchanges ~1300 + campaign background ~430...). Measured
# on the 8GB card: 6144 is as fast as 4096 once loaded, but changing num_ctx
# between calls reloads the model (12-24 s), so all calls must use the same.
NUM_CTX = 6144
# Load options sent with EVERY call (a different value would reload the model).
# ADM_USE_MMAP=0 (set in the Docker image): read the model file in one pass
# instead of memory-mapping it. With the models folder shared from a Windows
# host (a bind mount over Docker Desktop's file share), a cold load took
# 139-183 s with mmap and 41 s without (Nov 30, RTX 4060, cache dropped).
LOAD_OPTIONS = {"use_mmap": False} if os.environ.get("ADM_USE_MMAP") == "0" else {}


def chat(messages, model=DEFAULT_MODEL, stream=False, options=None,
         json_format=False, on_token=None, keep_alive=-1):
    """Call the Ollama chat endpoint.

    options: dict of generation params (temperature, top_k, top_p, ...) --
        left to the caller so each agent role can carry its own tuning.
    json_format: request strict JSON output (Ollama's `format: "json"`).
    on_token: callback(piece:str) invoked per chunk when stream=True. If it
        returns True, generation stops early (the connection is closed, which
        makes Ollama stop generating) and the content so far is returned.

    keep_alive: how long Ollama keeps the model loaded in VRAM after this
        call. -1 means indefinitely -- fine here since every agent role
        shares the same DEFAULT_MODEL, so there's no other model competing
        for that VRAM.

    Returns (content:str, metadata:dict).
    """
    payload = {
        "model": model,
        "messages": messages,
        "stream": stream,
        "keep_alive": keep_alive,
    }
    payload["options"] = {"num_ctx": NUM_CTX, **LOAD_OPTIONS, **(options or {})}
    if json_format:
        payload["format"] = "json"

    req = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )

    if not stream:
        with urllib.request.urlopen(req, timeout=600) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        PROMPT_TOKENS.append(body.get("prompt_eval_count") or 0)
        return body["message"]["content"], body

    content_parts = []
    meta = {}
    with urllib.request.urlopen(req, timeout=600) as resp:
        for raw_line in resp:
            if not raw_line.strip():
                continue
            chunk = json.loads(raw_line.decode("utf-8"))
            piece = chunk.get("message", {}).get("content", "")
            if piece:
                content_parts.append(piece)
                if on_token and on_token(piece) is True:
                    meta = {"stopped_early": True}
                    break
            if chunk.get("done"):
                meta = chunk
    if meta.get("prompt_eval_count"):
        PROMPT_TOKENS.append(meta["prompt_eval_count"])
    return "".join(content_parts), meta


def warmup(model=DEFAULT_MODEL):
    """Fire a trivial request so Ollama loads the model into VRAM now,
    instead of on the player's first real turn (a ~10s+ cold-load delay
    measured in model-experiment/stream_test.py)."""
    chat([{"role": "user", "content": "hi"}], model=model)
