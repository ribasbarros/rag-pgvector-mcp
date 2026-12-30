"""
Generation: question -> retrieval -> context -> LLM -> answer.
The answer is grounded in the retrieved chunks and cites its sources.

Provider is set in .env (GEN_PROVIDER):
  - "ollama": local model, free (default)
  - "claude": Claude via API (needs credit)

Returns (answer, sources, usage), where usage = {in, out, cost_usd} for observability.

    python generate.py "what is our retry policy?"
"""
import os
import sys
from dotenv import load_dotenv

from search import search

load_dotenv()

PROVIDER = os.environ.get("GEN_PROVIDER", "ollama")

# Claude Haiku 4.5 price (USD per token): $1.00/1M in, $5.00/1M out
HAIKU_IN = 1.00 / 1_000_000
HAIKU_OUT = 5.00 / 1_000_000

SYSTEM = """You answer questions about a set of markdown notes.

Rules:
- Answer ONLY from the chunks provided in the context.
- If the answer is not in the context, say clearly that you did not find it in the notes.
- Cite sources by file name in square brackets, e.g. [payments/idempotency.md].
- Be direct and concise."""


def build_context(rows) -> str:
    return "\n\n---\n\n".join(
        f"[{file}]\n{content.strip()}" for file, folder, content, sim in rows
    )


def _gen_ollama(system: str, user: str):
    import ollama
    client = ollama.Client(host=os.environ["OLLAMA_HOST"])
    resp = client.chat(
        model=os.environ["GEN_MODEL"],
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    )
    # local model: no per-token cost
    return resp["message"]["content"], {"in": 0, "out": 0, "cost_usd": 0.0}


def _gen_claude(system: str, user: str):
    import anthropic
    headers = {}
    ws = os.environ.get("ANTHROPIC_WORKSPACE_ID")
    if ws:
        headers["anthropic-workspace-id"] = ws
    client = anthropic.Anthropic(default_headers=headers)
    resp = client.messages.create(
        model=os.environ["CLAUDE_MODEL"],
        max_tokens=1024,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    text = next(b.text for b in resp.content if b.type == "text")
    u = resp.usage
    cost = u.input_tokens * HAIKU_IN + u.output_tokens * HAIKU_OUT
    return text, {"in": u.input_tokens, "out": u.output_tokens, "cost_usd": round(cost, 6)}


def ask(question: str):
    rows = search(question)
    context = build_context(rows)
    user = (f"Context (chunks from my notes):\n\n{context}\n\n"
            f"Question: {question}")

    gen = _gen_ollama if PROVIDER == "ollama" else _gen_claude
    answer, usage = gen(SYSTEM, user)
    sources = sorted({file for file, *_ in rows})
    return answer, sources, usage


def main():
    if len(sys.argv) < 2:
        print('usage: python generate.py "your question"')
        sys.exit(1)

    question = " ".join(sys.argv[1:])
    answer, sources, usage = ask(question)
    print(f"\nQuestion: {question}   (provider: {PROVIDER})\n" + "=" * 60)
    print(f"\n{answer}\n")
    print("Sources: " + ", ".join(sources))
    print(f"Tokens: {usage['in']} in + {usage['out']} out · "
          f"estimated cost US$ {usage['cost_usd']:.6f}")


if __name__ == "__main__":
    main()
