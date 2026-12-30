# Evaluating a RAG system

Retrieval working is not the same as retrieval being good, so we measure it. We keep a golden set of
questions with the file that should answer each one. recall@k is the share of questions where an
expected file appears in the top k results. MRR rewards ranking the right file higher.
Groundedness is judged separately: is the generated answer supported only by the retrieved chunks?
Change one thing at a time (chunk size, k, model) and compare the numbers.
