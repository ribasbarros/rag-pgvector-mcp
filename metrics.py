"""
Local observability dashboard: reads logs/traces.jsonl and summarizes
calls per tool, latency (p50/p95), tokens and estimated cost.

    python metrics.py

The cost here is a local ESTIMATE (Haiku price x captured tokens).
The official number is in your provider's billing console.
"""
import json
from collections import Counter, defaultdict
from pathlib import Path

LOG = Path(__file__).parent / "logs" / "traces.jsonl"


def pctl(values, p):
    if not values:
        return 0
    s = sorted(values)
    i = min(len(s) - 1, int(round((p / 100) * (len(s) - 1))))
    return s[i]


def main():
    if not LOG.exists() or LOG.stat().st_size == 0:
        print("No traces yet. Use the RAG (search_vault / ask_vault) and run again.")
        return

    rows = [json.loads(l) for l in LOG.read_text(encoding="utf-8").splitlines() if l.strip()]

    by_tool = Counter(r["tool"] for r in rows)
    lat = defaultdict(list)
    tin = tout = 0
    cost = 0.0
    for r in rows:
        lat[r["tool"]].append(r.get("latency_ms", 0))
        tin += r.get("in", 0)
        tout += r.get("out", 0)
        cost += r.get("cost_usd", 0.0)

    print(f"\n  RAG METRICS  ·  {len(rows)} calls logged")
    print("  " + "─" * 52)
    for tool, n in by_tool.most_common():
        ls = lat[tool]
        print(f"  {tool:<14} {n:>3} calls · "
              f"p50 {pctl(ls,50):>4}ms · p95 {pctl(ls,95):>4}ms")

    print("  " + "─" * 52)
    print(f"  Tokens         {tin} in + {tout} out = {tin + tout}")
    print(f"  Est. cost      US$ {cost:.6f}")
    print("  " + "─" * 52)
    print("  note: cost is a local estimate (Haiku x tokens).\n")


if __name__ == "__main__":
    main()
