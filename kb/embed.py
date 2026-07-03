from __future__ import annotations

import struct
from functools import lru_cache

MODEL_NAME = "BAAI/bge-small-en-v1.5"
EMBEDDING_DIM = 384
EMBEDDING_VERSION = MODEL_NAME


@lru_cache(maxsize=1)
def _model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODEL_NAME)


def embed(text: str) -> bytes:
    """Return the bge-small embedding as little-endian float32 bytes for sqlite-vec."""
    vec = _model().encode(text, normalize_embeddings=True)
    if len(vec) != EMBEDDING_DIM:
        raise RuntimeError(f"unexpected embedding dim {len(vec)}, expected {EMBEDDING_DIM}")
    return struct.pack(f"<{EMBEDDING_DIM}f", *vec)
