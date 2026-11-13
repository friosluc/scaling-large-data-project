# Project proposal (as submitted) and instructor feedback

Source: `Project_proposal.docx` (final submitted version). Text copied verbatim;
Table 1 and Figure 1 are summarized.

---

## Proposal

### Title
Scalable Code Similarity Search Using MinHash and Locality-Sensitive Hashing

### Problem statement
This project investigates scalable code similarity search using the POJ-104 dataset [1], [2]. Given a program as a query, the goal is to efficiently retrieve other programs that solve the same programming problem. A naive approach requires comparing the query against every program in the collection, which becomes increasingly expensive as the dataset grows. We propose investigating MinHash and Locality-Sensitive Hashing (LSH) as approximate similarity search techniques. The project will evaluate the trade-off between computation capacity and retrieving data, including the reduction in candidate comparisons, memory requirements, and the ability to retrieve programs belonging to the same problem class.

### Motivation and application
Large software repositories may contain many programs that implement similar functionality using different coding styles and structures. Identifying these similarities can be useful for code clone detection, code reuse, software maintenance, and code search. However, performing exact comparisons against every program becomes increasingly expensive as the size of the repository grows. Approximate similarity search techniques such as MinHash and LSH can potentially reduce the number of required comparisons while still retrieving relevant programs, making them useful for large scale code analysis systems.

### Find and Understand the Dataset
The project will use the "POJ-104 code clone detection dataset", distributed through CodeXGLUE [1]. The dataset contains C/C++ source-code submissions grouped into 104 programming problem classes. Each class has 500 programs recorded [2]. Each record contains an "id", "code" and "label". Programs with the same label are related as they aim to solve the same problem.

The dataset was explored and analyzed, and a few data quality issues were identified. The downloaded version contains 53,000 rows because label 65 appears in both the training and validation splits, while label 81 appears in both the validation and test splits. Therefore, one duplicated occurrence of each boundary class must be removed to reconstruct the documented 52,000 program dataset [2].

Table 1 (summary): Train 32,500 rows, labels 1-65, 32,000 after cleaning; Validation 8,500, labels 65-81, 8,000 after cleaning; Test 12,000, labels 81-104, 12,000 after cleaning; Total 53,000 downloaded, 104 labels, 52,000 after cleaning.

We also identified five exact code duplicates assigned to both labels 26 and 62. After inspecting several programs from both classes, we found strong evidence that labels 26 and 62 correspond to the same programming task. This issue will be documented as a limitation of the dataset and considered during evaluation.

### Proposed methodology
Each code program of the dataset will be treated as a document. We will use a lexical split for tokens and the empty spaces, comments and line breaks will be ignored as they are not essential part of the code. Identifiers will initially remain unchanged, so programs that implement the same logic with different variable or function names may share fewer tokens and shingles. In a low scale sample Exact Jaccard similarity will be used as a baseline for comparing the programs. It was decided to start with a 5 token shingles to start the MinHash process. After the sets of shingles MinHash signatures will be generated to approximate Jaccard similarity. Then we will use Locality-Sensitive Hashing (LSH) to narrow the comparison between documents by identifying candidate documents without comparing every single document against all the others. The retrieved candidates will be evaluated using the problem labels provided by POJ-104 and compared against the exact similarity baseline. As an optional extension, if time allows, identifier normalization will be compared against this baseline to measure its effect on retrieval.

### Worker-Based Parallel Processing
As shown in Figure 1, we will investigate parallel preprocessing by partitioning programs among workers that independently perform tokenization, 5-token shingle generation, and MinHash signature generation. The signatures will be combined into a shared LSH index for candidate retrieval. Experiments with different worker counts will measure preprocessing and signature-generation time, memory usage, throughput, and the overhead of combining results and coordinating workers.

Figure 1 (summary): POJ-104 dataset partitioned among 4 workers (tokenization, shingles, MinHash), signatures combined into an LSH index, then query, candidate retrieval and similarity evaluation. The figure was AI-generated.

### Algorithms and techniques to be investigated
The project will investigate the use of Jaccard similarity, MinHash, and Locality-Sensitive Hashing (LSH) for code similarity search. Jaccard similarity will provide an exact baseline over sets of code shingles. MinHash will be used to generate signatures that approximate Jaccard similarity, and LSH will be used to reduce the search space by identifying candidate programs that are likely to be similar. Different parameter settings, such as the number of MinHash functions and the LSH banding configuration, will be explored to evaluate their impact on processing efficiency.

### Experimental Design and Evaluation
We will compare the methods of exact Jaccard in similarity search against MinHash and LSH while observing appropriate preprocessing methods and query programs.

To evaluate the approach, we will focus on two metrics. The first one is the MinHash error, which is the absolute difference between the similarity estimated from the signatures and the exact Jaccard similarity of the same pair of programs. We will measure the average error for different signature sizes to find how many hash functions are needed for a good approximation. The second one is the candidate recall of LSH. For each query, we will find the K most similar programs using exact Jaccard (K = 10 and K = 100) and check how many of them appear in the candidates returned by LSH. A high candidate recall means that LSH reduces the number of comparisons without losing the most similar programs. Both metrics will be reported for different banding configurations, together with the number of candidates per query and the query time. Since exact Jaccard is expensive, these comparisons will be done on a sample of queries. In addition, we will report Precision@K (K = 5, 10, 20) using the POJ-104 labels to check whether the retrieved programs solve the same problem as the query.

Experiments will analyze various sizes of MinHash signatures and investigate issues of LSH banding. The experiments will start from smaller dataset subsets and progress through larger datasets checking how candidate recall, MinHash error, and processing speed change according to the dataset size. All findings will be presented through graphs and tables showing the pros and cons of different methods.

### Expected challenges
One expected challenge is selecting appropriate parameters for MinHash and LSH, since different numbers of hash functions, bands, and rows can affect process cost and memory cost. Another challenge is representing source code using tokens and shingles in a way that captures meaningful similarity while remaining computationally efficient. The POJ-104 dataset also contains known data quality issues, including duplicated classes and equivalent problem labels, which may affect evaluation. Finally, processing and comparing a large number of programs will require careful consideration of runtime and memory usage.

### Expected results
We expect MinHash to provide an approximation of exact Jaccard similarity while requiring less memory and computation than storing and comparing complete shingle sets and calculating exact Jaccard. We also expect LSH to significantly reduce the number of candidate programs (documents) that need to be compared for each query. Different MinHash and LSH parameter configurations are expected to produce different trade-offs between memory and processing time.

### Initial Project Schedule
- Sprint 0 (until Oct 25): Finalize problem definition, dataset exploration, preprocessing decisions and finish project proposal.
- Sprint 1 (Oct 26 - Nov 1): Implement tokens and shingles. Calculate the exact Jaccard similarity on a sample of queries.
- Sprint 2 (Nov 2 - Nov 8): Implement MinHash signatures and approximate Jaccard
- Sprint 3 (Nov 9 - Nov 15): Implement LSH to get the candidates
- Sprint 4 (Nov 16 - Nov 22): Run experiments with different configurations to optimize trade-offs
- Sprint 5 (Nov 23 - Dec 4): Prepare final presentation and report

### Group Members and Work Distribution
- Gautam Patel: Dataset analysis and cleaning; tokenization, 5-token shingles, and preprocessing validation.
- Fernando Rios: Exact Jaccard baseline, MinHash signatures, and approximation evaluation.
- Tirth Patel: LSH implementation, parameter tuning, candidate retrieval, and retrieval-quality evaluation.
- Yug Patel: Experiments, runtime and memory analysis, visualizations, and reproducibility instructions.

All members will contribute to integration, testing, analysis, and the final report.

### References
[1] S. Lu et al., "CodeXGLUE: A machine learning benchmark dataset for code understanding and generation," CoRR, vol. abs/2102.04664, 2021.
[2] Microsoft, "CodeXGLUE -- Clone Detection (POJ-104)," GitHub. Accessed: Oct. 18, 2026.

---

## Instructor feedback (verbatim)

Overall Feedback
It is a good proposal in overall but because of the following issues, it does not receive the full marks:

* Large-scale element (feasibility):
   * At 52,000 programs, the dataset is small for a large-scale course. The group should explain how it will demonstrate scaling, for example synthetic enlargement or a larger code corpus.
   * The tools aren't named. It says only "workers", so it needs to say whether it will use Spark, Python multiprocessing, or something else.
   * It gives no hardware details.
* Technical details:
   * Research questions aren't listed explicitly, though the evaluation implies them.
   * The proposal gives no target LSH or signature parameters (e.g., signature lengths and banding configurations to sweep).
   * It doesn't say which parts are the group's own code and which come from libraries, for example datasketch.
* Expected results: They are generic, with no hypotheses about, for example, how low the Jaccard similarity of same-class programs is likely to be.
* References: There are only two (the dataset and benchmark). The proposal should cite the MMDS textbook and the MinHash/LSH papers, and it should replace the AI-generated figure with a proper pipeline diagram.

Rubric breakdown: problem 2/2, dataset 2/2, technical approach 2.5/3, feasibility 1.5/2, organization and references 0.5/1.

## Clarification from the instructor (after feedback)
Synthetic enlargement is acceptable for scaling even if the synthetic programs do not compile; the goal is finding program similarities.
