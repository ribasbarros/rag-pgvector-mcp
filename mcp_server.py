"""
MCP server: exposes the notes RAG as tools for any MCP client
(Claude Desktop, Claude Code). stdio transport (local).

Tools:
  - search_vault(query, k): pure retrieval, no LLM cost. The client synthesizes and cites.
  - ask_vault(question): full self-contained RAG (uses the configured generation provider).

Observability: every call appends one JSON line to logs/traces.jsonl
(query, latency, k, scores/sources, tokens, cost).

    python mcp_server.py        # runs over stdio (the MCP client starts it)
"""
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from mcp.server.mcpserver import MCPServer

from search import search
from generate import ask

LOG = Path(__file__).parent / "logs" / "traces.jsonl"
LOG.parent.mkdir(exist_ok=True)

mcp = MCPServer("rag-notes")


def _trace(tool: str, query: str, t0: float, extra: dict) -> None:
    rec = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "tool": tool,
        "query": query,
        "latency_ms": round((time.perf_counter() - t0) * 1000),
        **extra,
    }
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


@mcp.tool()
def search_vault(query: str, k: int = 5) -> str:
    """Semantic search over the indexed markdown notes. Returns the k most
    relevant chunks with their source file. Use it to answer any question about
    the notes, then synthesize the answer and cite sources as [file]."""
    t0 = time.perf_counter()
    rows = search(query, k)
    _trace("search_vault", query, t0, {"k": k, "scores": [round(r[3], 3) for r in rows]})
    if not rows:
        return "No relevant chunk found in the notes."
    blocks = [
        f"### {file}  (relevance {sim:.2f})\n{content.strip()}"
        for file, folder, content, sim in rows
    ]
    return "\n\n---\n\n".join(blocks)


@mcp.tool()
def ask_vault(question: str) -> str:
    """Full RAG: retrieval plus a generated answer with cited sources. Use it
    when you want a ready answer instead of raw chunks. It calls the generation
    provider (a fraction of a cent with Claude Haiku). If the client is already
    an LLM, prefer search_vault and synthesize yourself."""
    t0 = time.perf_counter()
    answer, sources, usage = ask(question)
    _trace("ask_vault", question, t0, {"sources": sources, **usage})
    return f"{answer}\n\nSources: {', '.join(sources)}"


if __name__ == "__main__":
    mcp.run()  # stdio by default
