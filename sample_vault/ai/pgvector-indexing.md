# pgvector: when does the HNSW index pay off?

With a few hundred vectors, PostgreSQL prefers a sequential scan. In a measured test with 169 rows
of 384 dimensions, the sequential scan took 0.22 ms and the forced index scan 1.95 ms, about 9 times
slower, because the whole table fits in cache. Approximate indexes start to pay off at tens of
thousands of vectors. The index is a latency knob, not a quality knob.
