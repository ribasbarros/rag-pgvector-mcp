# RAG over markdown notes (pgvector + MCP)

A small, complete RAG system: it indexes a folder of markdown notes, answers questions with cited
sources, exposes itself as an MCP server, logs every call, and measures its own retrieval quality.
Built to be read end to end in one sitting.

![Components](docs/c4-components.png)

## What is in it

| Piece | File | What it does |
|---|---|---|
| Ingestion | `ingest.py` | notes -> overlapping chunks -> embeddings -> pgvector (full rebuild) |
| Retrieval | `search.py` | embeds the question, returns the k nearest chunks by cosine distance. No LLM |
| Generation | `generate.py` | grounds the answer in the chunks and cites files. Ollama (local) or Claude Haiku |
| API | `api.py` | `POST /ask` -> `{answer, sources}` (FastAPI) |
| MCP server | `mcp_server.py` | `search_vault` (retrieval only) and `ask_vault` (full RAG) over stdio |
| Observability | `metrics.py` | one JSON line per call in `logs/traces.jsonl`; p50/p95 latency, tokens, cost |
| Evaluation | `eval.py` | recall@k and MRR against `golden.jsonl`; optional LLM-as-judge for groundedness |

## Stack

Python 3.12 · PostgreSQL + pgvector (Docker) · fastembed with `paraphrase-multilingual-MiniLM-L12-v2`
(384 dims, runs in-process, no API cost) · FastAPI · MCP · Ollama or Claude Haiku for generation.

## Run it

```bash
docker compose up -d
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env          # VAULT_PATH points to ./sample_vault by default

python ingest.py              # index the notes
python search.py "how do we avoid charging a customer twice?"
python eval.py                # recall@k and MRR on the sample golden set
uvicorn api:app --reload      # POST /ask
```

To use it from Claude Desktop or Claude Code, register `mcp_server.py` as a stdio MCP server with the
Python from your virtualenv.

## Design decisions worth knowing

- **Two moments, not one.** Ingestion runs once. At query time only the question is embedded, and the
  search reads k rows. That is why querying is cheap.
- **Retrieval is separate from generation.** `search_vault` makes no LLM call. When the client is already
  an LLM (Claude Code, for example), it can synthesize the answer itself, so generation is optional.
- **Cosine distance on purpose.** The embeddings are not normalized (norms around 2.7 to 3.3), so `<=>`
  is the right operator. L2 would penalize chunks by magnitude.
- **The HNSW index does not help at this size.** Measured on 169 rows: sequential scan 0.22 ms, forced
  index scan 1.95 ms (about 9x slower). The planner never picks it, and the exact and approximate top-3
  matched on 30 of 30 queries. The index is kept for when the corpus grows to tens of thousands of
  vectors. It affects latency, not quality.
- **Measure retrieval, do not eyeball it.** On the original 69-note corpus the golden set scored
  recall@3 = 92% (11 of 12) and 100% at k=6. The one miss was a mislabeled golden question, not a
  retrieval failure. Numbers for the sample vault in this repo will differ.
- **Observability outside the answer path.** Tracing writes to a file after the answer is built.

## Limitations

- Fixed-size character chunking. No hybrid search (BM25 + vector), reranking or metadata filters.
- Full reindex on every run; there is no incremental update.
- The groundedness judge uses one LLM call per question and costs money.
- Not production hardened: no auth on the API, no rate limiting.
