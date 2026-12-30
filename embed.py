"""
Local embeddings with fastembed (runs in-process, no daemon, no API cost).

Model: paraphrase-multilingual-MiniLM-L12-v2, multilingual, 384 dims.
It is a sentence-similarity model: no query/passage prefixes are needed,
so indexing and searching use the same function.
"""
import os
from fastembed import TextEmbedding
from dotenv import load_dotenv

load_dotenv()

EMBED_MODEL = os.environ["EMBED_MODEL"]

# downloads the model on first use, then keeps it in memory
_model = TextEmbedding(model_name=EMBED_MODEL)


def _embed(text: str):
    # fastembed yields numpy arrays. We return the array itself: pgvector's
    # register_vector converts it to `vector` both on INSERT and in the
    # cosine operator `<=>`.
    return next(iter(_model.embed([text])))


def embed_passage(text: str):
    """Embed a chunk of a note (for indexing)."""
    return _embed(text)


def embed_query(text: str):
    """Embed a question (for searching)."""
    return _embed(text)
