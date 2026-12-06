# Research Questions

This project addresses five research questions through experiments T1–T5.
Each question is associated with its experimental configuration, evaluation
metrics, and main findings. Detailed experimental results are available in
`experiments/results/`.

The hypotheses summarize theoretically motivated expectations used to
interpret the experimental results.

## RQ1 — Lexical Similarity of Source Code

To what extent does token-based Jaccard similarity distinguish programs
belonging to the same problem class from those belonging to different classes?

**H1:** Programs belonging to the same problem class are expected to exhibit
higher mean and median Jaccard similarity than programs belonging to
different classes.

- **Experiment:** T1 — 500 same-class and 500 different-class program pairs
  using five-token shingles.
- **Metrics:** Jaccard similarity distribution, mean, median, standard
  deviation, and percentiles.
- **Findings:** Mean Jaccard similarity was 0.07805 for same-class pairs and
  0.02923 for different-class pairs. Same-class pairs exhibited approximately
  2.67 times higher mean similarity, although the distributions overlap.

## RQ2 — MinHash Approximation Accuracy

How does MinHash signature length affect Jaccard similarity approximation
accuracy?

**H2:** Increasing the number of MinHash hash functions is expected to reduce
MAE and RMSE while increasing signature storage requirements.

- **Experiment:** T2 — The same 1,000 program pairs evaluated using signature
  lengths of 64, 128, and 256.
- **Metrics:** Mean Absolute Error (MAE) and Root Mean Squared Error (RMSE).
- **Findings:** Increasing the signature length from 64 to 256 reduced MAE
  by 53.6% for same-class pairs and 49.0% for different-class pairs. The
  256-hash configuration achieved the lowest approximation error.

## RQ3 — LSH Retrieval Quality and Computational Efficiency

How do LSH banding parameters affect candidate recall, retrieval precision,
and computational efficiency?

**H3:** Increasing the number of bands while maintaining a fixed number of
rows per band is expected to increase candidate recall and candidate count.
Increasing the number of rows while maintaining a fixed number of bands is
expected to reduce both.

- **Experiment:** T3 — 104 queries against 52,000 programs, comparing
  exhaustive Jaccard search with LSH configurations (64, 2), (128, 2),
  and (64, 4).
- **Metrics:** Candidate count, comparison reduction, Candidate Recall@K,
  Precision@K, index construction time, search time, search speedup,
  and RSS increase.
- **Findings:** The (128, 2) configuration achieved the highest candidate
  recall. The (64, 2) configuration provided a practical balance between
  retrieval quality and computational efficiency, reducing comparisons by
  94.69% and achieving a search speedup of 22.13× with Precision@10 of
  0.7760, compared with 0.7913 for exhaustive search. Search speedup excludes
  preprocessing, MinHash signature generation, and LSH index construction.

## RQ4 — Parallel Processing Performance

How does the number of worker processes affect processing time, parallel
efficiency, and memory consumption?

**H4:** Parallel processing is expected to reduce processing time relative
to sequential execution. However, multiprocessing overhead and computational
resource constraints are expected to limit linear speedup and increase
memory consumption.

- **Experiment:** T4 — Sequential processing and multiprocessing with
  1, 2, 4, 8, 12, and 20 workers on 52,000 programs, using 256 hash
  functions and three repetitions.
- **Metrics:** Processing time, throughput, speedup, parallel efficiency,
  and peak sampled aggregate RSS.
- **Findings:** Eight workers achieved the highest mean speedup of 4.27×,
  with a mean processing time of 27.65 seconds. Increasing the number of
  workers beyond eight increased memory consumption without improving
  processing time for this dataset. All configurations produced identical
  MinHash signatures.

## RQ5 — Computational Scalability

How do the computational requirements of MinHash signature generation and
LSH index construction change as dataset size increases?

**H5:** With fixed algorithm parameters and comparable program lengths,
MinHash signature generation time and LSH index construction time are
expected to grow approximately linearly with dataset size. Signature matrix
size and total bucket entries are expected to grow proportionally with the
number of programs, assuming non-empty signatures.

- **Experiment:** T5 — Dataset scale factors of 1, 2, 5, 10, and 20, using
  8 and 20 workers, 256 hash functions, and an LSH configuration of (64, 2).
- **Metrics:** Processing time, throughput, signature matrix size, peak
  sampled aggregate RSS, LSH index construction time, bucket count,
  bucket entries, and RSS increase.
- **Findings:** MinHash signatures were successfully generated for
  1,040,000 program entries. Twenty workers achieved a 22.27% processing
  time reduction compared with eight workers at the largest dataset size.
  LSH index construction was completed for up to 520,000 programs and
  was skipped at 1,040,000 programs due to a preventive memory check.

Synthetic dataset expansion was used exclusively for computational
scalability evaluation, not retrieval quality assessment.