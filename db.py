"""Postgres connection and pgvector type registration."""
import os
import psycopg
from pgvector.psycopg import register_vector
from dotenv import load_dotenv

load_dotenv()

DB_DSN = os.environ["DB_DSN"]
EMBED_DIM = int(os.environ["EMBED_DIM"])


def connect():
    """Open a connection and make sure the `vector` type is registered."""
    conn = psycopg.connect(DB_DSN, autocommit=True)
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    register_vector(conn)
    return conn


def ensure_schema(conn):
    """Create the chunks table (idempotent)."""
    conn.execute(f"""
        CREATE TABLE IF NOT EXISTS chunks (
            id         BIGSERIAL PRIMARY KEY,
            content    TEXT        NOT NULL,
            embedding  vector({EMBED_DIM}) NOT NULL,
            file       TEXT        NOT NULL,
            folder     TEXT        NOT NULL,
            chunk_idx  INT         NOT NULL
        )
    """)
    # Cosine-similarity index. At a few hundred rows the planner prefers a
    # sequential scan; the index only pays off at tens of thousands of vectors.
    conn.execute("""
        CREATE INDEX IF NOT EXISTS chunks_embedding_idx
        ON chunks USING hnsw (embedding vector_cosine_ops)
    """)
