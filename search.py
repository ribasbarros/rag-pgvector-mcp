"""
Retrieval: question -> top-k most relevant chunks. No LLM involved.

    python search.py "how do we avoid double charges?"
"""
import os
import sys
from dotenv import load_dotenv

from db import connect
from embed import embed_query

load_dotenv()

TOP_K = int(os.environ["TOP_K"])


def search(query: str, k: int = TOP_K):
    conn = connect()
    qvec = embed_query(query)
    # `<=>` is cosine distance in pgvector. Smaller = more similar.
    rows = conn.execute(
        "SELECT file, folder, content, 1 - (embedding <=> %s) AS sim"
        " FROM chunks ORDER BY embedding <=> %s LIMIT %s",
        (qvec, qvec, k),
    ).fetchall()
    return rows


def main():
    if len(sys.argv) < 2:
        print('usage: python search.py "your question"')
        sys.exit(1)

    query = " ".join(sys.argv[1:])
    print(f"\nQuestion: {query}\n" + "=" * 60)

    for i, (file, folder, content, sim) in enumerate(search(query), 1):
        snippet = content.strip().replace("\n", " ")[:280]
        print(f"\n[{i}] {file}  (similarity {sim:.3f})")
        print(f"    {snippet}...")


if __name__ == "__main__":
    main()
