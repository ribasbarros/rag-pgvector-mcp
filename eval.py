"""
RAG evaluation: measures RETRIEVAL quality against a golden set.
Turns "it seems fine" into a number.

  python eval.py            # recall@k and MRR (free, no LLM), k from .env
  python eval.py -k 6       # vary top-k to see the number move
  python eval.py --judge    # + LLM-as-judge groundedness (uses Claude Haiku, costs money)

golden.jsonl: one line per question:
  {"q": "...", "expected_sources": ["folder/note.md"], "note": "..."}
A hit = any expected source appears among the retrieved files in the top-k.
"""
import argparse
import json
import os
from pathlib import Path

from dotenv import load_dotenv

from search import search

load_dotenv()
GOLD = Path(__file__).parent / "golden.jsonl"


def load_gold():
    return [json.loads(l) for l in GOLD.read_text(encoding="utf-8").splitlines() if l.strip()]


def eval_retrieval(k: int):
    gold = load_gold()
    hits = 0
    rr_sum = 0.0
    misses = []

    for item in gold:
        expected = set(item["expected_sources"])
        rows = search(item["q"], k)
        files = [file for file, folder, content, sim in rows]
        rank = next((i + 1 for i, f in enumerate(files) if f in expected), None)
        if rank:
            hits += 1
            rr_sum += 1.0 / rank
            print(f"  ✓ @{rank:<2} {item['q'][:58]}")
        else:
            misses.append((item["q"], sorted(expected), files))
            print(f"  ✗ MISS {item['q'][:58]}")

    n = len(gold)
    print("\n  " + "─" * 58)
    print(f"  recall@{k}: {hits}/{n} = {hits/n:.0%}     MRR: {rr_sum/n:.3f}")
    print("  " + "─" * 58)

    if misses:
        print(f"\n  {len(misses)} miss(es): the expected chunk did not come back in the top-{k}:")
        for q, exp, got in misses:
            print(f"    • {q}")
            print(f"        expected: {exp}")
            print(f"        got:      {got}")


def eval_judge(k: int):
    """LLM-as-judge groundedness: is the answer supported only by the chunks?"""
    from generate import ask, build_context, _gen_claude

    gold = load_gold()
    grounded = 0
    cost = 0.0
    print("\n  JUDGE (groundedness): is the answer supported only by the chunks?")
    print("  " + "─" * 58)
    for item in gold:
        q = item["q"]
        answer, _sources, u_ans = ask(q)
        context = build_context(search(q, k))
        prompt = (f"CHUNKS:\n{context}\n\nANSWER:\n{answer}\n\n"
                  "Is the ANSWER supported ONLY by the chunks, without inventing any "
                  "fact that is not there? Reply with YES or NO only.")
        verdict, u_judge = _gen_claude("You are a strict grader. Reply with YES or NO only.", prompt)
        ok = verdict.strip().upper().startswith("YES")
        grounded += ok
        cost += u_ans["cost_usd"] + u_judge["cost_usd"]
        print(f"  {'✓ YES' if ok else '✗ NO '}  {q[:56]}")
    n = len(gold)
    print("\n  " + "─" * 58)
    print(f"  groundedness: {grounded}/{n} = {grounded/n:.0%}   ·   eval cost: US$ {cost:.4f}")
    print("  " + "─" * 58)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-k", type=int, default=int(os.environ.get("TOP_K", 3)))
    ap.add_argument("--judge", action="store_true", help="+ LLM-as-judge (uses Claude Haiku, costs money)")
    args = ap.parse_args()

    print(f"\n  RAG EVAL · retrieval · k={args.k} · {GOLD.name}")
    print("  " + "─" * 58)
    eval_retrieval(args.k)
    if args.judge:
        eval_judge(args.k)


if __name__ == "__main__":
    main()
