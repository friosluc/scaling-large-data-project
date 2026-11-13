# Research questions

Explicit research questions requested by the instructor feedback ("Research questions
aren't listed explicitly, though the evaluation implies them"). Each question lists the
experiments that answer it (`docs/deliverables_map.md`), its metrics, the hypothesis
stated before the run (when there was one), and the evidence obtained. Detailed results
are in `experiments/results/`.

## RQ1 - Lexical similarity of programs that solve the same problem
How similar are programs that solve the same POJ-104 problem under 5-token shingles,
compared with programs that solve different problems?

- Experiment: E2 (10,000 same-class and 10,000 different-class pairs, run seeds 42-44).
- Metrics: exact Jaccard distribution per group; separation ROC AUC.
- Hypothesis H1: median Jaccard about 0.22 for same-class pairs and about 0.05 for
  different-class pairs (`docs/notes_for_final_report.md`).
- Evidence: partially supported. Same-class pairs are more similar (AUC 0.81-0.83), but
  absolute levels are about one third of the prediction: median 0.068 (same class) and
  0.024 (different class).

## RQ2 - Accuracy of MinHash
How accurately does MinHash estimate exact Jaccard on code shingles for signature
lengths k_hashes = 64, 128 and 256?

- Experiments: E3 (same pairs as E2, seeds 42-44); E4 (bias of the hash family on
  sequential IDs, which motivated hashed shingle IDs, D030).
- Metrics: MinHash error |J_est - J| (mean absolute error), RMSE, bias, compared with
  the theoretical standard deviation sqrt(J(1 - J) / k_hashes).
- Evidence: RMSE follows the theory and halves roughly every time k_hashes is
  quadrupled. Same-class pairs: 0.033 (64), 0.023 (128), 0.017 (256), against
  theoretical 0.032, 0.023, 0.016; bias close to 0.

## RQ3 - Candidate reduction vs retrieval quality with LSH
How much does LSH banding reduce the candidates compared per query while keeping the
exact top-K neighbors and same-problem programs, and how does the (b, r) configuration
change this trade-off?

- Experiments: E5 (empirical vs theoretical S-curve, 6 configurations, 30 MinHash
  draws); E6 (1,000 test queries against 52,000 programs; (b, r) = (85, 3), (64, 2),
  (128, 2); k_hashes = 256; 10 MinHash seeds).
- Metrics: candidates per query and reduction against brute force; candidate recall vs
  exact top-K (K = 10, 100); Precision@K with labels (K = 5, 10, 20); query time; memory.
- Hypothesis H2: the empirical candidate probability follows the theoretical S-curve
  1 - (1 - J^r)^b within sampling error.
- Evidence: H2 supported (all 12 configuration/group combinations within |z| < 2 over 30
  draws). Target (64, 2) (D049): about 4,200 candidates per query (91.9% reduction),
  recall@10 0.86, Precision@10 0.831 against 0.852 for exact Jaccard over all programs,
  18 ms per query against about 173 ms for brute force. (85, 3) needs only about 330
  candidates and 1.9 ms per query but loses recall (recall@10 0.54, Precision@10 0.709);
  (128, 2) gains recall (0.95, Precision@10 0.846) with about 8,000 candidates and 33 ms.

## RQ4 - Effect of identifier normalization
How does replacing user-defined identifiers with a placeholder change the similarity
of same-problem programs and the retrieval quality?

- Experiment: E7 (E2 repeated on the same pairs; E6 repeated for (64, 2) with the same
  queries and seeds, normalized ground truth) (D050, D051).
- Metrics: same as RQ1 and RQ3.
- Expectation (notes, before the run): same-class Jaccard increases, because different
  names no longer separate programs.
- Evidence: separation AUC 0.849-0.856 (from 0.814-0.825); same-class median Jaccard
  about 0.164 (from 0.068); Precision@10 0.924 (from 0.831). Cost: candidates per query
  rise to about 16,200 (68.9% reduction, from 91.9%) and query time to 65 ms, so
  (64, 2) is a lower threshold than needed under normalization (limitation).

## RQ5 - Scalability
How do preprocessing time, throughput and memory scale with the dataset size and with
the number of parallel workers?

- Experiment: E8 (Python multiprocessing, D052-D054): workers 1-20 on 52,000 real
  programs; data sizes 13k-520k (sizes above 52k are synthetic near-duplicates, D053,
  used only for computational metrics); 5 repetitions per point.
- Metrics: preprocessing time, speedup and efficiency, throughput, pool start-up and
  merge overhead, index build time, signature and index size, peak memory, query time.
- Hypothesis H3 (D018): speedup departs from linear beyond about 6 workers and again
  beyond 12 (6 performance cores with 2 threads each plus 8 efficiency cores).
- Evidence: speedup 7.0 with 20 workers (efficiency 0.35); efficiency falls
  continuously, with smaller marginal gains after 4 and after 12 workers but no sharp
  knee, so H3 is only partially supported. With 20 workers the throughput stays at
  about 3,600 programs/s from 26k to 520k programs (linear time); signatures and index
  grow linearly (1.65 GB at 520k); identical signatures for every worker count.
