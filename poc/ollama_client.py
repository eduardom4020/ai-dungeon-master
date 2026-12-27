"""Thin shared wrapper around the local Ollama chat API."""
import json
import os
import sys
import time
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
# Phase 0 (milestone 1): ADM_LLM_BACKEND=llamacpp sends every call to a
# llama-server (llama.cpp) at ADM_LLM_URL instead (OpenAI-style API). The
# model is whatever that server loaded; `model` is then ignored.
BACKEND = os.environ.get("ADM_LLM_BACKEND", "llamacpp")  # the default since the milestone 1 foundation
LLAMACPP_URL = os.environ.get("ADM_LLM_URL", "http://127.0.0.1:8080").rstrip("/")
# ADM_SLOTS=1: give each agent role its own llama-server slot (start the
# server with -np <n>), so each role's fixed prompt prefix stays cached.
SLOT_OF_ROLE = {}
USE_SLOTS = os.environ.get("ADM_SLOTS") == "1"
N_SLOTS = int(os.environ.get("ADM_N_SLOTS", "4"))
# Phase 0 (milestone 1): one record per call, read by the playtest harness
# and evals/perf_report.py. role = the agents.py function that made the call.
CALLS = []


def _caller() -> str:
    f = sys._getframe(2)
    while f and f.f_code.co_name in ("chat", "_ollama_chat"):
        f = f.f_back
    return f.f_code.co_name if f else "?"


def _record(role, t0, first_chunk, body, stopped=False, chunks=0):
    ns = 1e-9
    CALLS.append({
        "role": role, "wall_s": round(time.monotonic() - t0, 3),
        "first_chunk_s": round(first_chunk - t0, 3) if first_chunk else None,
        "load_s": round((body.get("load_duration") or 0) * ns, 3),
        "prompt_tokens": body.get("prompt_eval_count") or 0,
        "prompt_s": round((body.get("prompt_eval_duration") or 0) * ns, 3),
        "gen_tokens": body.get("eval_count") or 0,
        "gen_s": round((body.get("eval_duration") or 0) * ns, 3),
        "stopped_early": stopped, "chunks": chunks,  # ~tokens, also when stopped early
        "cached_tokens": body.get("cache_n", 0),
    })


_LLAMACPP_OPTS = {"temperature": "temperature", "top_p": "top_p", "top_k": "top_k", "num_predict": "max_tokens",
                  "stop": "stop", "seed": "seed", "repeat_penalty": "repeat_penalty", "min_p": "min_p"}


def _llamacpp_body(timings: dict) -> dict:
    """llama-server's timings, in the shape of Ollama's reply metadata."""
    t = timings or {}
    return {"prompt_eval_count": (t.get("prompt_n") or 0) + (t.get("cache_n") or 0),
            "prompt_eval_duration": (t.get("prompt_ms") or 0) * 1e6,
            "eval_count": t.get("predicted_n") or 0, "eval_duration": (t.get("predicted_ms") or 0) * 1e6,
            "cache_n": t.get("cache_n") or 0}


def _chat_llamacpp(messages, stream, options, json_format, on_token, role):
    # Ollama's defaults for this model, so both backends sample alike: the
    # model's params file sets temperature 0.15; the rest are Ollama's own.
    payload = {"messages": messages, "stream": stream, "cache_prompt": True, "temperature": 0.15,
               "top_k": 40, "top_p": 0.9, "min_p": 0.0, "repeat_penalty": 1.1, "repeat_last_n": 64,
               # a model that can think first (Qwen3.5) answers at once; others ignore it
               "chat_template_kwargs": {"enable_thinking": False}}
    for k, v in (options or {}).items():
        if k in _LLAMACPP_OPTS:
            payload[_LLAMACPP_OPTS[k]] = v
    if json_format:
        payload["response_format"] = {"type": "json_object"} if json_format is True else \
            {"type": "json_schema", "json_schema": {"name": "reply", "schema": json_format, "strict": True}}
    if USE_SLOTS:
        payload["id_slot"] = SLOT_OF_ROLE.setdefault(role, len(SLOT_OF_ROLE) % N_SLOTS)
    req = urllib.request.Request(LLAMACPP_URL + "/v1/chat/completions", data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    t0 = time.monotonic()
    if not stream:
        with urllib.request.urlopen(req, timeout=600) as resp:
            reply = json.loads(resp.read().decode("utf-8"))
        body = _llamacpp_body(reply.get("timings"))
        PROMPT_TOKENS.append(body["prompt_eval_count"])
        _record(role, t0, None, body)
        return reply["choices"][0]["message"]["content"] or "", body
    parts, body, first_chunk, chunks, stopped = [], {}, None, 0, False
    with urllib.request.urlopen(req, timeout=600) as resp:
        for raw in resp:
            line = raw.decode("utf-8").strip()
            if not line.startswith("data:") or line == "data: [DONE]":
                continue
            chunk = json.loads(line[5:])
            if chunk.get("timings"):
                body = _llamacpp_body(chunk["timings"])
            for ch in chunk.get("choices") or []:
                piece = (ch.get("delta") or {}).get("content") or ""
                if piece:
                    first_chunk = first_chunk or time.monotonic()
                    chunks += 1
                    parts.append(piece)
                    if on_token and on_token(piece) is True:
                        stopped = True
                        break
            if stopped:
                break
    if body.get("prompt_eval_count"):
        PROMPT_TOKENS.append(body["prompt_eval_count"])
    _record(role, t0, first_chunk, body, stopped=stopped, chunks=chunks)
    return "".join(parts), {**body, "stopped_early": stopped}


def chat(messages, model=DEFAULT_MODEL, stream=False, options=None,
         json_format=False, on_token=None, keep_alive=-1):
    """Call the Ollama chat endpoint.

    options: dict of generation params (temperature, top_k, top_p, ...) --
        left to the caller so each agent role can carry its own tuning.
    json_format: request strict JSON output (Ollama's `format: "json"`), or a
        JSON schema (a dict) the reply is forced to follow.
    on_token: callback(piece:str) invoked per chunk when stream=True. If it
        returns True, generation stops early (the connection is closed, which
        makes Ollama stop generating) and the content so far is returned.

    keep_alive: how long Ollama keeps the model loaded in VRAM after this
        call. -1 means indefinitely -- fine here since every agent role
        shares the same DEFAULT_MODEL, so there's no other model competing
        for that VRAM.

    Returns (content:str, metadata:dict).
    """
    if BACKEND == "llamacpp":
        return _chat_llamacpp(messages, stream, options, json_format, on_token, _caller())
    payload = {
        "model": model,
        "messages": messages,
        "stream": stream,
        "keep_alive": keep_alive,
    }
    payload["options"] = {"num_ctx": NUM_CTX, **LOAD_OPTIONS, **(options or {})}
    if json_format:
        payload["format"] = "json" if json_format is True else json_format

    req = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )

    role, t0 = _caller(), time.monotonic()
    if not stream:
        with urllib.request.urlopen(req, timeout=600) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        PROMPT_TOKENS.append(body.get("prompt_eval_count") or 0)
        _record(role, t0, None, body)
        return body["message"]["content"], body

    content_parts = []
    meta = {}
    first_chunk, chunks = None, 0
    with urllib.request.urlopen(req, timeout=600) as resp:
        for raw_line in resp:
            if not raw_line.strip():
                continue
            chunk = json.loads(raw_line.decode("utf-8"))
            piece = chunk.get("message", {}).get("content", "")
            if piece:
                first_chunk = first_chunk or time.monotonic()
                chunks += 1
                content_parts.append(piece)
                if on_token and on_token(piece) is True:
                    meta = {"stopped_early": True}
                    break
            if chunk.get("done"):
                meta = chunk
    if meta.get("prompt_eval_count"):
        PROMPT_TOKENS.append(meta["prompt_eval_count"])
    _record(role, t0, first_chunk, meta, stopped=bool(meta.get("stopped_early")), chunks=chunks)
    return "".join(content_parts), meta


def warmup(model=DEFAULT_MODEL):
    """Fire a trivial request so Ollama loads the model into VRAM now,
    instead of on the player's first real turn (a ~10s+ cold-load delay
    measured in model-experiment/stream_test.py)."""
    chat([{"role": "user", "content": "hi"}], model=model)
