# Scalable Code Similarity Search Using MinHash and Locality-Sensitive Hashing

**ENSF 612 — Engineering Large-Scale Data Analytics Systems**

This project investigates efficient source-code similarity search using token
shingles, MinHash, and Locality-Sensitive Hashing (LSH). The dataset has been
updated from POJ-104 in the original proposal to **IBM Project CodeNet**.

**Current status:** Project planning and repository organization. Implementation,
dataset preparation, dependencies, and experiment results will be added as the
team completes the corresponding tasks.

## Problem and Motivation

Given a program as a query, the goal is to retrieve similar programs, including
programs that solve the same programming problem. Comparing a query against every
program using exact similarity becomes expensive as the collection grows.

We will investigate whether MinHash and LSH can reduce the number of comparisons
while retaining useful results. Potential applications include code search,
clone detection, code reuse, and software maintenance.

The project focuses on measurable trade-offs among retrieval quality, processing
time, memory usage, and parallel-processing overhead.

## Dataset: IBM Project CodeNet

[IBM Project CodeNet](https://github.com/IBM/Project_CodeNet) contains
**13,916,868 code submissions**, organized around **4,053 programming problems**,
across **55 programming languages**. It includes accepted and unsuccessful
submissions. Programs are stored as source files, with submission information in
separate CSV metadata files.

Relevant metadata includes `submission_id`, `problem_id`, `language`, `status`,
and `filename_ext`. Source text must be associated with its metadata during
ingestion. `problem_id` will serve as the initial relevance label: programs
submitted for the same problem are considered related for evaluation.

### Initial Experimental Scope

The proposed starting point is a reproducible subset of **accepted C++
submissions**, keeping the initial lexical representation focused on one
language. The team will finalize the filters, subset sizes, and query selection
after auditing the available data.

Experiments will begin with smaller subsets and increase in size as resources
permit. The full dataset size describes the available collection; processing
all 13.9 million submissions is not a completed result or a fixed commitment.

Dataset preparation will document missing metadata or source files, invalid or
empty programs, duplicate submissions, and problem-size imbalance. The earlier
POJ-104 cleaning rules and split counts do not apply to CodeNet.

## Proposed Methodology

1. **Ingest and clean:** Associate source files with metadata, apply the agreed
   language and submission-status filters, and preserve stable identifiers.
2. **Tokenize:** Treat each program as a document. Ignore comments and formatting
   while preserving meaningful tokens, including string and character literals.
   Keep identifiers unchanged for the initial baseline.
3. **Generate shingles:** Represent each program as a set of consecutive
   **5-token shingles**.
4. **Build the exact baseline:** Compute exact Jaccard similarity for sampled
   queries against every eligible program in each experiment's searchable
   collection.
5. **Generate MinHash signatures:** Approximate Jaccard similarity using compact
   signatures. Compare different signature sizes.
6. **Apply LSH:** Use banding to retrieve candidate programs and reduce the
   number of similarity comparisons. Define candidate ranking before evaluation.
7. **Evaluate:** Compare approximation accuracy, retrieval quality, runtime,
   memory requirements, and scaling behavior.

Identifier normalization is an optional extension for investigating the effect
of variable and function names on retrieval.

## Parallel Processing with PySpark

PySpark is the planned framework for distributing preprocessing across workers.
The driver will coordinate tasks over partitions of program records. Workers
will independently tokenize programs, generate shingles, and compute compatible
MinHash signatures using the same configuration and hashing parameters.

The planned data flow is:

```text
CodeNet source files + metadata
              |
       Ingestion and cleaning
              |
       Partitioned program records
              |
    Parallel tokenization and shingling
              |
    Parallel MinHash signature generation
              |
       LSH candidate retrieval
              |
       Ranking and evaluation
```

Experiments will compare worker counts and measure computation, data transfer,
and coordination costs. Local execution with multiple task threads will be
reported separately from execution across multiple machines. Parallel
preprocessing alone does not establish that LSH indexing is distributed; index
placement, memory requirements, and data movement will also be evaluated.

The implementation will aim to keep large intermediate data distributed rather
than collecting the entire corpus or index into the driver process.

## Experimental Evaluation

| Metric | Purpose |
| --- | --- |
| MinHash absolute error | Compare estimated and exact Jaccard similarity for the same program pairs. |
| LSH candidate recall at K = 10 and 100 | Measure how many exact top-K Jaccard neighbors appear in the candidate set. |
| Precision@K for K = 5, 10, and 20 | Measure the proportion of retrieved programs with the query's problem ID. |
| Candidate count and comparison reduction | Quantify how much search work LSH avoids. |
| Query time and index construction time | Measure retrieval and indexing costs. |
| Preprocessing time, memory, and throughput | Measure resource requirements as data size increases. |
| Parallel speedup and coordination overhead | Compare equivalent workloads using different processing resources. |

Lexical-neighbor recovery and problem-label relevance will be analyzed
separately. High Jaccard similarity does not prove equivalent behavior, and
sharing a problem ID does not guarantee that two implementations are equivalent.

Evaluation will exclude the query itself, document duplicate handling, and
ensure that queries have relevant peers in the searchable collection. Parameter
selection and final evaluation will use separate query sets. The team will
define ranking, ties, and the treatment of fewer-than-K results before reporting
metrics. Configurations, random seeds, query IDs, and hardware details will be
recorded for reproducibility.

## Repository Structure

```text
scaling-large-data-project/
├── README.md
├── requirements.txt
├── .gitignore
├── docs/
├── src/
├── tests/
├── configs/
└── notebooks/
```

| Location | Intended purpose |
| --- | --- |
| `README.md` | Project overview, methodology, and progress information. |
| `requirements.txt` | Dependencies, to be added when the environment is agreed. |
| `.gitignore` | Exclusion rules, to be added before datasets and generated files are introduced. |
| `docs/` | Dataset documentation, architecture, and experiment notes. |
| `src/` | Ingestion, tokenization, MinHash, LSH, and evaluation code. |
| `tests/` | Correctness and integration checks. |
| `configs/` | Dataset selection, algorithm, and execution settings. |
| `notebooks/` | Exploration, analysis, and visualizations. |

The five directories are currently empty. Installation and execution commands
will be documented once the implementation and dependencies are available.

## Team and Responsibilities

| Member | Primary responsibilities |
| --- | --- |
| Gautam Patel | Dataset analysis and cleaning; tokenization, 5-token shingles, and preprocessing validation. |
| Fernando Rios | Exact Jaccard baseline, MinHash signatures, and approximation evaluation. |
| Tirth Patel | LSH implementation, parameter tuning, candidate retrieval, and retrieval-quality evaluation. |
| Yug Patel | PySpark execution and scaling experiments; runtime and memory analysis, visualizations, reproducibility, and initial task-tracking setup. |

All members will contribute to integration, testing, analysis, presentation,
and the final report.

## Development and Task Tracking

The planned workflow uses GitHub Issues for tasks and a GitHub Project board
with **Todo → In progress → In review → Done** statuses. Each task should have
an accountable owner, dependencies, and clear acceptance criteria. Implementation
changes should be reviewed through pull requests linked to the relevant issues.

Immediate priorities are to confirm the CodeNet subset, learn the Spark
execution model, demonstrate parallel task execution on a small workload, and
establish the team's issue-tracking workflow.

## Initial Schedule

The following implementation schedule comes from the proposal and may be
adjusted by the team to accommodate the dataset change.

| Period | Planned work |
| --- | --- |
| Oct 26–Nov 1 | Tokenization, shingling, and exact Jaccard baseline on a small subset. |
| Nov 2–8 | MinHash signatures and approximation evaluation. |
| Nov 9–15 | LSH candidate retrieval. |
| Nov 16–22 | Parameter experiments and runtime, memory, and scaling analysis. |
| Nov 23–Dec 4 | Final analysis, presentation, report, and reproducibility instructions. |

## Expected Outcomes and Limitations

We expect MinHash to approximate exact Jaccard similarity and LSH to reduce
candidate comparisons. Experiments will determine the resulting quality and
resource trade-offs; these are hypotheses rather than established findings.

Expected challenges include lexical representations missing functional
similarities, parameter selection, duplicate handling, uneven bucket sizes,
memory requirements, and parallel-processing overhead. Total memory analysis
will include any retained shingles, signatures, and LSH index structures.

## References

- [IBM Project CodeNet: dataset documentation and access](https://github.com/IBM/Project_CodeNet).
- [Project CodeNet research paper](https://arxiv.org/abs/2105.12655).
- [Apache Spark: cluster architecture](https://spark.apache.org/docs/4.1.2/cluster-overview.html).
