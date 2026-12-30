"""
Ingestion: markdown folder -> chunks -> embeddings -> pgvector.

Run once, and again whenever the notes change.
Rebuilds everything from scratch: simple and predictable for v1.

    python ingest.py
"""
import os
from pathlib import Path
from dotenv import load_dotenv

from db import connect, ensure_schema
from embed import embed_passage

load_dotenv()

VAULT = Path(os.environ["VAULT_PATH"])
CHUNK_CHARS = int(os.environ["CHUNK_CHARS"])
CHUNK_OVERLAP = int(os.environ["CHUNK_OVERLAP"])


def find_notes() -> list[Path]:
    """All non-empty .md files, skipping the .obsidian config folder."""
    notes = []
    for p in VAULT.rglob("*.md"):
        if ".obsidian" in p.parts:
            continue
        if p.stat().st_size == 0:
            continue
        notes.append(p)
    return sorted(notes)


def chunk(text: str) -> list[str]:
    """Sliding window of CHUNK_CHARS with CHUNK_OVERLAP characters of overlap."""
    if len(text) <= CHUNK_CHARS:
        return [text]
    step = CHUNK_CHARS - CHUNK_OVERLAP
    return [text[i:i + CHUNK_CHARS] for i in range(0, len(text), step)]


def main():
    conn = connect()
    ensure_schema(conn)

    # full rebuild (v1): truncate and reindex
    conn.execute("TRUNCATE chunks RESTART IDENTITY")

    notes = find_notes()
    print(f"{len(notes)} notes found. Generating embeddings...\n")

    total_chunks = 0
    for note in notes:
        rel = note.relative_to(VAULT)
        folder = rel.parts[0] if len(rel.parts) > 1 else "(root)"
        text = note.read_text(encoding="utf-8", errors="ignore").strip()
        if not text:
            continue

        for idx, piece in enumerate(chunk(text)):
            vec = embed_passage(piece)
            conn.execute(
                "INSERT INTO chunks (content, embedding, file, folder, chunk_idx)"
                " VALUES (%s, %s, %s, %s, %s)",
                (piece, vec, rel.as_posix(), folder, idx),
            )
            total_chunks += 1
        print(f"  ok  {rel}")

    print(f"\nDone: {total_chunks} chunks from {len(notes)} notes in pgvector.")


if __name__ == "__main__":
    main()
