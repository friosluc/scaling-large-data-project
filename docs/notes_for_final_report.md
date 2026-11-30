## Design Decisions: 5-Token Shingling and Stable Hashing

### 1. Shingle Size (k = 5)

Each C/C++ program is tokenized using Pygments, ignoring comments, whitespace, and line breaks while preserving identifiers, keywords, operators, and literals.

We selected **5-token shingles (k = 5)**, following the methodology of our reference project. Each shingle consists of five consecutive tokens, and all shingles are stored in a Python `set` to eliminate duplicates.

Using sets allows us to calculate Jaccard similarity based on the unique token sequences shared between programs.

A shingle size of 5 provides a balance between capturing meaningful local code patterns and avoiding excessively short sequences that may occur frequently in unrelated programs. However, the choice is a fixed design parameter rather than a demonstrated optimum.

### 2. Stable Shingle Representation

Before applying MinHash, each shingle is converted into a numerical identifier.

We first concatenate the tokens into a single string, prefixing each token with its length:

**Example:**

```python
("int", "x", "=", "1", ";")
```

Becomes:

```text
3:int1:x1:=1:11:;
```

Including token lengths prevents ambiguity during concatenation. For example, `("ab", "c")` and `("a", "bc")` would both produce `"abc"` using simple concatenation, but their length-prefixed representations are different.

### 3. Why BLAKE2b?

We use Python's `hashlib.blake2b` to generate a stable 32-bit identifier for each shingle:

```python
digest = hashlib.blake2b(
    text.encode("utf-8"),
    digest_size=4
)
```

BLAKE2b was selected for three reasons:

- **Determinism:** identical shingles produce the same numerical identifier across executions and processes.
- **Hash distribution:** BLAKE2b provides well-distributed hash values, reducing systematic patterns in the identifiers used by MinHash.
- **Compact representation:** a 4-byte digest produces a 32-bit identifier, reducing the size of the shingle representation.

Python's built-in `hash()` was not selected because its output for strings can change between processes and executions due to hash randomization.

Using BLAKE2b also avoids maintaining a global dictionary mapping every distinct shingle to a unique integer, which simplifies reproducible parallel processing.

### 4. Connection to MinHash

The numerical shingle identifiers are used as inputs to the MinHash hash functions:

\[
h_i(x) = (a_i x + b_i) \bmod p
\]

where \(x\) is a 32-bit shingle identifier and \(p\) is a prime number.

Each MinHash function produces a minimum hash value over the program's set of shingle IDs. These minimum values form the MinHash signature, which is used to estimate Jaccard similarity.

It is important to distinguish between **shingle hashing** and **MinHash**:

- Shingle hashing converts token sequences into stable numerical identifiers.
- MinHash applies multiple hash functions to those identifiers to create compact similarity signatures.

**Limitation:** 32-bit shingle identifiers are not guaranteed to be unique. Hash collisions are possible and may slightly affect the representation and similarity estimates. This trade-off was accepted to keep the implementation compact and reproducible.

## MinHash: Prime Number and Hash Parameters

**Prime number selection**

- We use `MINHASH_PRIME = 4294967311`, the smallest prime greater than \(2^{32}\).
- Since our shingle IDs are 32-bit integers, all IDs are smaller than this prime.
- The modulo operation keeps hash values within `[0, p-1]`.
- With `a ≠ 0` and `p` prime, each linear hash function avoids collisions between distinct 32-bit shingle IDs.

**Hash function parameters (NumPy)**

- We use `numpy.random.default_rng(seed)` to generate the coefficients `a` and `b` for the MinHash functions.
- Each function follows \(h_i(x) = (a_i x + b_i) \bmod p\).
- `a` is randomly selected from `[1, 2³²-1]` and `b` from `[0, 2³²-1]`.
- We use `np.uint64` to prevent arithmetic overflow during hash calculations.
- A fixed random seed ensures reproducibility. The same hash parameters must be used for all programs being compared.
- Our reference configuration uses **256 hash functions**, producing MinHash signatures of 256 values.

## Why NumPy Arrays for MinHash?

- We use **NumPy arrays (`np.uint64`)** to store the hash coefficients `a` and `b`, the shingle IDs during computation, and the resulting MinHash signatures.
- NumPy supports **vectorized operations**, allowing us to calculate multiple hash functions over multiple shingle IDs simultaneously instead of using nested Python loops.
- We use `uint64` because multiplying two 32-bit values and adding a 32-bit coefficient can require up to 64 bits, preventing arithmetic overflow.
- NumPy arrays provide efficient numerical storage and computation, which is important when processing thousands of programs.
- Each MinHash signature is stored as an array of **256 values**, making similarity comparisons straightforward and efficient.
- **NumPy vectorization was selected to reduce Python loop overhead when computing multiple MinHash functions over shingle IDs. Broadcasting enables efficient matrix operations, while np.min(axis=1) generates the final signature. This improves computational efficiency at the cost of temporary matrix memory.**

## MinHash Accuracy Evaluation (E3)

The evaluation used 1,000 program pairs (500 same-class and 500 different-class) to balance the two comparison groups and keep computational costs manageable. This sample was intended to evaluate how MinHash estimation error changes with signature length, rather than to statistically represent all approximately 1.35 billion possible pairs in POJ-104.

The experiment used a fixed random seed (42) for reproducibility. However, only one sample was evaluated, without confidence intervals or repeated sampling. Therefore, the results support the observed accuracy trend but should not be interpreted as population-wide error estimates.

All programs were represented using sets of 5-token shingles. Exact Jaccard similarity was used as the reference, and MinHash estimates were compared using signature lengths of 64, 128, and 256 hash functions. The same pairs and hash functions were reused across configurations, with a fixed random seed of 42 for reproducibility.

**Results (MAE / RMSE):**

| Signature length | Same class | Different class |
|---|---|---|
| 64 | 0.0244 / 0.0325 | 0.0140 / 0.0192 |
| 128 | 0.0169 / 0.0223 | 0.0102 / 0.0139 |
| 256 | 0.0113 / 0.0152 | 0.0071 / 0.0095 |

**Key findings:** Increasing the signature length from 64 to 256 reduced MAE by approximately 53.6% for same-class pairs and 49.0% for different-class pairs. Errors were consistently higher for same-class pairs. These results support the expected improvement in MinHash estimation accuracy as the number of hash functions increases, at the cost of longer signatures.

**Limitation:** Results are based on one random sample and one seed; variability across multiple runs was not evaluated.

## LSH Evaluation — Candidate Reduction and Recall@10

**Objective:** Evaluate the trade-off between candidate reduction and retrieval quality using different LSH banding configurations.

**Methodology:**

- Dataset: POJ-104, using 5,200 programs sampled from the cleaned dataset (50 programs from each of the 104 classes).
- Queries: 104 programs, one from each class, evaluated against the remaining 5,199 indexed programs.
- Preprocessing: Tokenization and sets of 5-token shingles.
- MinHash: 256 hash functions, using random seed 42.
- LSH implementation: Traditional banding with BLAKE2b hashing of each band into buckets.
- Ground truth: The 10 most similar programs for each query, determined using Exact Jaccard similarity.
- Metrics: Average candidate count, comparison reduction, and Recall@10.
- Configurations: 64 bands × 2 rows, 128 bands × 2 rows, and 64 bands × 4 rows.

The same dataset sample, queries, MinHash signatures, and Exact Jaccard ground truth were reused across all configurations.

**Experimental Results:**

| LSH Configuration | Average Candidates | Comparison Reduction | Average Recall@10 |
|---|---:|---:|---:|
| 64 × 2 | 340.84 | 93.44% | 0.6913 |
| 128 × 2 | 569.98 | 89.04% | 0.8587 |
| 64 × 4 | 3.50 | 99.93% | 0.0962 |

**Key Findings:**

Increasing the number of bands from 64 to 128 while keeping two rows per band improved Recall@10 from 0.6913 to 0.8587, at the cost of increasing the average number of candidates.

Increasing the number of rows per band from two to four made LSH considerably more selective. Although the 64 × 4 configuration achieved a 99.93% comparison reduction, Recall@10 dropped to 0.0962.

These results demonstrate the trade-off between candidate reduction and retrieval quality. Among the tested configurations, **128 × 2 provided the highest Recall@10 while still avoiding approximately 89% of exhaustive similarity comparisons**.

**Limitations:**

The experiment used a stratified sample of 5,200 programs and only 104 queries, rather than evaluating the complete POJ-104 dataset. Results were obtained with a single random seed and without repeated sampling or confidence intervals.

The comparison reduction metric estimates the number of pairwise similarity comparisons that could be avoided by evaluating only LSH candidates. Exhaustive Exact Jaccard comparisons were still performed to establish the ground truth. Index construction time, hashing overhead, and memory consumption were not evaluated. Index construction time, hashing overhead, and memory consumption were not evaluated in this experiment.

## Full-Dataset Performance and Memory Evaluation

**Objective:** Evaluate runtime, memory consumption, scalability, and retrieval quality of MinHash and LSH on the complete POJ-104 dataset, comparing LSH-based search against exhaustive Exact Jaccard search.

**Methodology:**

- Dataset: 52,000 programs across 104 classes.
- Queries: 104 programs, one randomly selected from each class using seed 42.
- Preprocessing: Tokenization and sets of 5-token shingles, converted into stable numerical identifiers.
- MinHash: 256 hash functions with random seed 42.
- LSH configuration: 128 bands × 2 rows, using all 52,000 signatures.
- Exact Jaccard baseline: Each query was compared against the other 51,999 programs to identify the 10 most similar programs.
- LSH search: Candidate retrieval followed by Exact Jaccard similarity calculations and ranking of retrieved candidates.
- Metrics: Runtime, process memory consumption, average candidate count, comparison reduction, Recall@10, and search speedup.

The experiment used the same preprocessing representation for Exact Jaccard and LSH. All 104 queries were evaluated against the complete dataset.

**Runtime Results:**

| Operation | Total Time |
|---|---:|
| Preprocessing | 274.84 s |
| Exact Jaccard search (104 queries) | 84.8540 s |
| MinHash signature generation | 16.01 s |
| LSH index construction | 40.88 s |
| LSH search (104 queries) | 9.2187 s |

**Memory Results:**

| Stage | Process Memory (MiB) | Memory Increase (MiB) |
|---|---:|---:|
| Preprocessing | 1,106.52 | 899.16 |
| MinHash generation | 1,223.41 | 103.14 |
| LSH index construction | 2,415.09 | 1,191.68 |

The MinHash signature matrix contained 52,000 × 256 values stored as `np.uint64`, occupying 101.56 MiB.

The constructed LSH index contained 4,128,093 buckets and 6,656,000 total bucket entries.

Memory measurements were obtained using `psutil` and represent the resident memory (RSS) of the Python process after each stage. Memory increases represent observed changes in process memory rather than the exact independent sizes of individual data structures.

**Search Performance Results:**

| Metric | Result |
|---|---:|
| Total queries | 104 |
| Exhaustive Exact Jaccard comparisons | 5,407,896 |
| Average LSH candidates per query | 5,181.55 |
| Comparison reduction | 90.04% |
| Average Exact Jaccard search time | 0.8159 s |
| Average LSH search time | 0.0886 s |
| Average Recall@10 | 0.9404 |
| Search speedup | 9.20× |

**Key Findings:**

LSH reduced the number of Exact Jaccard comparisons by approximately 90.04%, while recovering 94.04% of the true Top-10 neighbors on average.

For the 104 queries, exhaustive Exact Jaccard search required 84.8540 seconds, compared with 9.2187 seconds for LSH-based search. This corresponds to a search speedup of approximately 9.20×.

The performance improvement comes at the cost of additional preprocessing, MinHash signature generation, LSH index construction, and memory consumption. The index construction alone increased observed process memory by approximately 1,191.68 MiB.

The results demonstrate that LSH can substantially reduce similarity search time on the complete POJ-104 dataset while maintaining high candidate Recall@10. The benefit is particularly relevant when the constructed index can be reused for multiple searches.

**Limitations:**

The experiment used one query per class, a single random seed, and one measured execution. Results may vary with different query selections, system conditions, or LSH configurations.

The reported speedup compares search execution times only. It excludes preprocessing, MinHash generation, and LSH index construction costs.

The memory measurements represent process RSS at specific points during execution, not peak memory consumption or exact per-object memory usage.

Recall@10 measures how many true Top-10 neighbors were included among the retrieved LSH candidates. It does not assess program classification or clone-detection accuracy.

## Exact Jaccard Similarity Distribution

Using the same 1,000 program pairs from the MinHash error experiment (500 same-class and 500 different-class pairs), we evaluated the distribution of Exact Jaccard similarity.

Same-class programs showed a mean similarity of 0.0780 and a median of 0.0664, compared to 0.0292 and 0.0264 for different-class programs, respectively.

Although same-class programs tend to be more similar, their absolute lexical similarity is relatively low. The distributions also overlap, indicating that programs solving the same problem may use different implementations and that programs from different classes may share common code structures.

These results help explain why restrictive LSH banding configurations may miss relevant programs.

Results are available in:
- `experiments/results/jaccard_distribution.csv`
- `experiments/results/jaccard_distribution.png`

### Full Dataset Retrieval Evaluation

Results are available in `experiments/results/performance_evaluation.csv`.

Key observations:
- The (64, 2) configuration provides a strong balance between retrieval quality, search speed, and memory usage.
- The (128, 2) configuration achieves the highest candidate recall while maintaining precision comparable to Exact Jaccard.
- The (64, 4) configuration is too restrictive for this dataset despite its substantial search speedup.
- Search speedup excludes MinHash signature generation and LSH index construction.
- RSS measurements represent process memory snapshots, not peak memory or isolated index size.
- Slight improvements in LSH precision over Exact Jaccard are possible because relevance is determined by class labels rather than syntactic similarity.
- Index construction time decreased after optimizing empty signature checks, although execution conditions were not controlled between runs.

### Dataset Scalability Evaluation

**Experimental setup:**

- The original POJ-104 dataset was progressively expanded from 52,000 to 1,040,000 programs using scaling factors of 1x, 2x, 5x, 10x, and 20x.
- Synthetic programs were generated by appending a unique string literal to each original program. A preliminary test confirmed that the synthetic marker was preserved during tokenization and modified the resulting shingle set.
- Parallel preprocessing and MinHash signature generation were evaluated using 8 and 20 workers, 256 hash functions, and Python's automatic chunk sizing through `Pool.starmap()`.
- LSH index construction remained sequential and used 64 bands with 2 rows per band.
- Results are available in `experiments/results/scalability_evaluation.csv` and `experiments/results/lsh_scalability_evaluation.csv`.

**Parallel processing results:**

- The preprocessing and MinHash signature generation pipeline successfully processed 1,040,000 programs, representing a 20x increase over the original dataset.
- In T4, eight workers consistently achieved better performance than twenty workers across three independent runs using 52,000 programs.
- In T5, both configurations achieved nearly identical processing times at 52,000 programs. However, twenty workers demonstrated a noticeable performance advantage across all expanded dataset sizes.
- At 1,040,000 programs, twenty workers completed processing in approximately 484 seconds, compared with 623 seconds using eight workers, representing a processing time reduction of approximately 22%.
- For the expanded datasets, processing time exhibited approximately linear growth, with some variation in throughput.

**Possible explanation for worker performance:**

- For smaller workloads, process creation, task serialization, inter-process communication, and result aggregation may offset the benefits of additional workers.
- As the workload increases, fixed multiprocessing overhead may represent a smaller proportion of the total processing time, allowing additional workers to become more beneficial.
- Python's automatic chunk sizing may influence workload distribution and communication overhead as both dataset size and worker count change.
- The processor's hybrid architecture, CPU scheduling, resource contention, thermal conditions, and memory bandwidth may also influence the observed performance.
- These explanations are hypotheses rather than experimentally verified causes.

**Memory scalability:**

- The MinHash signature matrix grew linearly with the number of programs, consistent with the theoretical space complexity of O(NH), where N is the number of programs and H is the number of hash functions.
- At 1,040,000 programs, the signature matrix occupied approximately 1.98 GiB.
- Twenty workers consistently consumed more aggregate sampled RSS than eight workers, although the relative memory difference decreased as the dataset size increased.
- At the largest dataset size, aggregate sampled RSS reached approximately 5.19 GiB and 5.80 GiB for eight and twenty workers, respectively.

**LSH index scalability:**

- The LSH index was successfully constructed for up to 520,000 programs, representing a 10x increase over the original dataset.
- Index construction time increased from approximately 5.97 seconds to 43.04 seconds between the 1x and 10x datasets.
- Total bucket entries grew linearly with dataset size, reaching 33,280,000 entries at 520,000 programs.
- However, the number of distinct buckets increased by only approximately 32% despite a tenfold increase in the number of programs.
- This behavior is consistent with the high similarity between original and synthetic programs, which are likely to share LSH buckets.
- LSH index construction at 1,040,000 programs was preventively skipped because the estimated memory requirement exceeded the available system memory.
- This does not represent an observed memory allocation failure or the physical memory limit of the system. The estimation was conservative compared with the observed memory increases at smaller synthetic dataset sizes.

**Experimental limitations:**

- Synthetic programs retain most of their original source code. Consequently, their similarity distribution and LSH bucket occupancy are not necessarily representative of larger real-world repositories.
- Synthetic data was used exclusively for computational scalability evaluation, not for assessing retrieval quality.
- T5 included only one execution per dataset size and worker configuration, unlike the three repetitions performed in T4.
- Only eight and twenty workers were compared in T5; therefore, the optimal worker count for larger workloads remains unknown.
- Aggregate sampled RSS may count shared memory multiple times and may not capture the absolute memory peak.
- LSH memory measurements represent changes in process RSS rather than isolated index memory consumption.
- Dataset expansion time was excluded from processing time measurements.
- Query performance was not evaluated on the expanded datasets.

**Main conclusions:**

- The preprocessing and MinHash signature generation pipeline demonstrated computational scalability up to 1,040,000 programs, while LSH index construction was demonstrated up to 520,000 programs.
- The most effective worker count may depend on workload size rather than solely on the number of available logical CPUs.
- Worker configurations should be selected by considering processing time, throughput, and memory consumption together.
- Synthetic dataset expansion provides useful evidence of computational scalability, but the results should not be directly generalized to larger real-world code repositories.