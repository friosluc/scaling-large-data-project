# Scalable Code Similarity Search Using MinHash and Locality-Sensitive Hashing

**ENSF 612 — Engineering Large Scale Data Analytics Systems · University of Calgary · Fall 2026**

This project implements and evaluates a source code similarity search system based on
token shingling, exact Jaccard similarity, MinHash, and Locality-Sensitive Hashing (LSH),
with CPU-based parallel processing (Python `multiprocessing`). Given a program as a query,
the system retrieves lexically similar programs and evaluates the trade-offs between
retrieval quality, processing time, and memory consumption.

The final report is [`docs/ENSF612_Final_Report.docx`](docs/ENSF612_Final_Report.docx), and
the research questions, hypotheses, and main findings are summarized in
[`docs/research_questions.md`](docs/research_questions.md).

## Dataset

The project uses **POJ-104** (CodeXGLUE clone detection benchmark), loaded from Hugging Face
as [`google/code_x_glue_cc_clone_detection_poj104`](https://huggingface.co/datasets/google/code_x_glue_cc_clone_detection_poj104).
It contains C/C++ submissions for 104 programming problems; each problem is a class label.

- The downloaded dataset has **53,000** records. Classes 65 and 81 are repeated across the
  boundaries of the train/validation and validation/test splits, so `src/data.py` removes
  class 65 from the training split and class 81 from the validation split, producing
  **52,000 programs (104 classes × 500 programs)**.
- Five exact code duplicates shared by classes 26 and 62 are kept to preserve the balanced
  class distribution (documented as a limitation in the report).
- The dataset exploration that led to these decisions is in `notebooks/explore_data.ipynb`.

The dataset is downloaded automatically on first use and cached in `~/hf_cache`
(see `src/data.py`). The `data/` folder is excluded from version control.

## Method

1. **Tokenization** (Pygments `CppLexer`): comments and whitespace removed; identifiers,
   keywords, operators, literals, and preprocessor directives kept (no identifier normalization).
2. **Shingling**: each program becomes the set of its 5-token shingles.
3. **Shingle IDs**: each shingle is hashed into a 32-bit identifier with BLAKE2b.
4. **MinHash**: signatures of up to H = 256 values using h(x) = (a·x + b) mod p,
   with p = 4,294,967,311 and seed 42. The number of hash functions H is called `k_hashes` in
   `src/minhash.py` and `n_hashes` in the result files.
5. **LSH banding**: configurations (bands × rows) of 64 × 2, 128 × 2, and 64 × 4;
   bands are hashed into 64-bit bucket IDs with BLAKE2b.
6. **Search**: LSH candidates (or all programs, for the exhaustive baseline) are ranked with
   exact Jaccard similarity.
7. **Parallel processing**: tokenization, shingling, and MinHash run per program in a
   `multiprocessing` pool; LSH index construction and search are sequential.

All core algorithms (shingling, Jaccard, MinHash, LSH banding, index construction, and
candidate retrieval) were implemented by the group. No external MinHash or LSH library
(e.g., datasketch) is used.

Supporting libraries: NumPy (vectorized computation), Pandas (dataset and result management),
Hugging Face Datasets (dataset loading), Pygments (lexical analysis), hashlib (BLAKE2b hashing),
`re` (token processing), `multiprocessing` (parallel processing), psutil (memory monitoring),
Matplotlib (visualization), and pytest (unit testing).

## Repository Structure

```text
scaling-large-data-project/
├── src/                     Core implementation
│   ├── data.py              Dataset loading and cleaning (53,000 → 52,000 programs)
│   ├── preprocessing.py     Tokenization and 5-token shingles
│   ├── similarity.py        Exact Jaccard similarity
│   ├── minhash.py           Shingle hashing (BLAKE2b) and MinHash signatures
│   ├── lsh.py               LSH banding, index construction, and candidate retrieval
│   └── parallel.py          Sequential and multiprocessing signature generation
├── experiments/             Experiment scripts (T1–T5) and figure generation
│   └── results/             CSV results and PNG figures used in the report
├── tests/                   Unit tests (pytest)
├── notebooks/               Exploratory data analysis
├── docs/                    Final report, research questions, proposal, and guidelines
├── AI_DISCLOSURE.md         Disclosure of generative AI use
├── configs/                 (empty)
└── requirements.txt
```

## Installation

The project was developed and tested using Python 3.13.

From the repository root, create a virtual environment and install
the pinned dependencies.

### Windows (PowerShell)

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Linux/macOS

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

An internet connection is required the first time to download POJ-104
from Hugging Face.

## Running the Tests

Run from the repository root (the tests import the `src` package):

```bash
python -m pytest tests/
```

## Reproducing the Experiments

All scripts must be run **from the repository root as modules** (`python -m ...`), because
they import `src.*` and, in one case, `experiments.*`. Results are written to
`experiments/results/`.

**Important:** The original experimental results are included in
`experiments/results/`. Re-running experiments or generating figures
may overwrite existing CSV and PNG files. Preserve a copy of the
original results if needed. Execution times and memory measurements
may vary across machines and runs.

| Experiment | Command | Output files | Report |
|---|---|---|---|
| T1 + T2: Jaccard distribution and MinHash error (1,000 pairs, H = 64/128/256) | `python -m experiments.minhash_error` | `jaccard_distribution.csv`, `jaccard_distribution.png`, `minhash_error.csv` | Tables 7–8, Figure 3 |
| T3: LSH retrieval vs. exhaustive search (52,000 programs, 104 queries) | `python -m experiments.performance_evaluation` | `performance_evaluation.csv` | Tables 9–10 |
| T4: Parallel processing (sequential vs. 1–20 workers) | `python -m experiments.parallel_evaluation` (run 3 times, see note) | `parallel_evaluation_run1.csv` … `run3.csv` | Table 11, Figure 4 |
| T5: Dataset scalability (scale factors 1–20, 8 and 20 workers) | `python -m experiments.scalability_evaluation` | `scalability_evaluation.csv`, `lsh_scalability_evaluation.csv` | Tables 12–13, Figure 5 |
| Figures | `python -m experiments.graphs_for_report` | `*.png` in `experiments/results/` | Figures 1, 4, 5 |

**Notes**

- **T4:** `parallel_evaluation.py` writes `parallel_evaluation.csv`. The report uses three
  repetitions: after each run, rename the file to `parallel_evaluation_run1.csv`,
  `parallel_evaluation_run2.csv`, and `parallel_evaluation_run3.csv`, which are the files
  read by `graphs_for_report.py`.
- **T5:** synthetic programs are created by appending a unique string literal to each original
  program (scale factors 2, 5, 10, and 20, up to 1,040,000 programs). They are used only to
  measure computational scalability, not retrieval quality. The largest scale requires several
  GB of RAM; LSH index construction is skipped automatically when the estimated memory exceeds
  the available memory (this happened at 1,040,000 programs on our machine).
- `graphs_for_report.py` also produces `minhash_error.png`, `lsh_precision.png`, and
  `parallel_processing_time.png`, which are supplementary and not included in the report.
- Figure 2 of the report (pipeline diagram) is drawn directly in Word.
- `experiments/compare_jaccard.py` (exact vs. estimated Jaccard for three programs) and
  `experiments/lsh_evaluation.py` (preliminary LSH test on a 5,200-program sample) were
  development checks; their results are not used in the report.
- Timings depend on hardware. Based on the processing times recorded in the CSV files
  (excluding dataset download and loading), the experiments took approximately T3 ≈ 5 min,
  each T4 run ≈ 7 min, and T5 ≈ 40 min on our machine.

## Computational Environment

All reported measurements were obtained on a single laptop: Intel Core i9-12900H
(14 cores: 6 performance + 8 efficiency; 20 logical processors), 32 GB RAM, Windows 11 Pro,
Python 3.13. No GPU or distributed infrastructure was used.

## Main Results

| Result | Value |
|---|---|
| Mean Jaccard, same-class vs. different-class pairs | 0.0781 vs. 0.0292 |
| MAE reduction from 64 to 256 hash functions (same class / different class) | 53.6% / 49.0% |
| LSH 64 × 2: comparison reduction and search speedup | 94.69%, 22.13× |
| Precision@10: LSH 64 × 2 vs. exhaustive search | 0.7760 vs. 0.7913 |
| Best parallel configuration on 52,000 programs (8 workers) | 4.27× speedup |
| Largest dataset processed (MinHash signatures) | 1,040,000 programs |
| Largest LSH index built (64 × 2) | 520,000 programs |

## Computational Complexity and Limitations

- Exhaustive search performs N − 1 Jaccard comparisons per query
  and sorts all scores, resulting in O(N log N) worst-case time
  complexity when program lengths are bounded.
- LSH reduces the number of comparisons and sorting operations by
  restricting the search to retrieved candidates. However, if the
  candidate count grows proportionally with dataset size, LSH retains
  the same asymptotic complexity as exhaustive search.
- Reported search speedups exclude preprocessing, MinHash signature
  generation, and LSH index construction.
- Token-based similarity captures lexical rather than semantic
  equivalence.
- Synthetic dataset expansion was used exclusively to evaluate
  computational scalability. Sublinear query performance was not
  established experimentally.
- Memory measurements are based on RSS and do not represent exact
  isolated data structure sizes.

## AI Use Disclosure

Generative AI tools were used in parts of this project. Their use is documented in
[`AI_DISCLOSURE.md`](AI_DISCLOSURE.md).

## Team

| Member | Contributions |
|---|---|
| Fernando Javier Rios | Dataset inspection, loading and cleaning; preprocessing enhancements; Jaccard similarity and MinHash implementation; LSH implementation and optimization; parallel processing; experimental design and execution; scalability analysis; result visualization and technical report preparation. |
| Gautam Patel | I performed analysis and cleaning of the POJ-104 dataset including tokenization, 5-shingles creation and pre-processing validation. I detected and removed a defect that caused an incorrect MinHash signature of the programs which were empty and also created a regression test. |
| Tirth Parmar | I implemented the initial source-code tokenizer and reran the POJ-104 retrieval experiments to verify the results. I also reviewed the runtime measurements and helped explain how LSH index construction affects overall performance. |
| Yug Patel | I ran experiments, analyzed runtime and memory usage, created visualizations, and documented how to reproduce the results. I also set up and managed the repository, organized the project directory, created milestones, and planned sprints. I worked with the team on integration, testing, analysis, and the final report. |

## References

1. H. Sajnani, V. Saini, J. Svajlenko, C. K. Roy, and C. V. Lopes, "SourcererCC: Scaling code
   clone detection to big-code," *ICSE*, 2016, pp. 1157–1168.
2. J. Leskovec, A. Rajaraman, and J. D. Ullman, *Mining of Massive Datasets*, 3rd ed.,
   Cambridge University Press, 2020, ch. 3.
3. S. Lu et al., "CodeXGLUE: A machine learning benchmark dataset for code understanding and
   generation," *CoRR*, abs/2102.04664, 2021.
4. Hugging Face, "CodeXGLUE Clone-detection-POJ-104 dataset,"
   https://huggingface.co/datasets/google/code_x_glue_cc_clone_detection_poj104
5. The complete bibliography is available in the [technical report](docs/ENSF612_Final_Report.docx).
