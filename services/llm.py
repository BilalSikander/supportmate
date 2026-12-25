"""LLM + embedding provider with an offline hash-based fallback."""
import hashlib
import math
import os

from flask import current_app

_client = None


def _get_key():
    return (current_app.config.get("OPENAI_API_KEY")
            or os.environ.get("OPENAI_API_KEY") or "")


def is_available():
    return bool(_get_key())


def _client_instance():
    global _client
    if _client is None:
        from openai import OpenAI
        _client = OpenAI(api_key=_get_key())
    return _client


def chat_completion(messages, temperature=0.3, max_tokens=800):
    """Return the assistant's reply as a string, or None on failure."""
    if not is_available():
        return None
    try:
        resp = _client_instance().chat.completions.create(
            model=current_app.config.get("OPENAI_MODEL", "gpt-4o-mini"),
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return resp.choices[0].message.content.strip()
    except Exception:
        current_app.logger.exception("LLM completion failed")
        return None


def _hash_embedding(text, dim=384):
    """Deterministic bag-of-words hash embedding — used when no API key."""
    vec = [0.0] * dim
    for tok in text.lower().split():
        h = int(hashlib.md5(tok.encode()).hexdigest(), 16)
        idx = h % dim
        sign = 1 if (h // dim) % 2 == 0 else -1
        vec[idx] += sign
    norm = math.sqrt(sum(v * v for v in vec))
    return [v / norm for v in vec] if norm else vec


def generate_embedding(text):
    """Prefer OpenAI embeddings; fall back to hash embedding."""
    if is_available():
        try:
            resp = _client_instance().embeddings.create(
                model=current_app.config.get("OPENAI_EMBEDDING_MODEL",
                                              "text-embedding-3-small"),
                input=text[:8000],
            )
            return resp.data[0].embedding
        except Exception:
            current_app.logger.exception("Embedding request failed; using hash fallback")
    return _hash_embedding(text)


def cosine_similarity(a, b):
    if not a or not b or len(a) != len(b):
        return 0.0
    return sum(x * y for x, y in zip(a, b))