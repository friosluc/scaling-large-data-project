# ENSF 612 course project guidelines (condensed)

Source: `ENSF_612_Course_Project_Guidelines.pdf`. Lists are copied from the
guidelines; only the parts that apply after the proposal are kept.

## Key dates
- Proposal: October 21 (done; 8.5/10).
- Presentations: last two weeks of classes (from Nov 23), 15-20 minutes per group;
  slides due 12 hours before (course outline).
- Final report, code and data: December 4 (last day of classes).

## What a strong project must show (section 10)
- A clearly defined and meaningful problem.
- An appropriate and sufficiently challenging dataset.
- Correct application of course concepts.
- Significant technical work.
- Well-designed experiments.
- Meaningful comparison or evaluation.
- Analysis rather than simply reporting results.
- Consideration of scalability and computational efficiency.
- Well-organized and reproducible code.
- Clear technical writing.

"The purpose of this project is not simply to obtain the highest predictive accuracy.
You should demonstrate that you can formulate a data analytics problem, work with a
substantial dataset, design an appropriate computational solution, implement it,
evaluate it systematically, and understand the scalability and limitations of your
approach."

## Technical requirements (section 5)
- Algorithmic design: which algorithms, why selected, computational and memory
  requirements, alternative approaches.
- Scalability: dataset size, computational complexity, memory requirements, processing
  time, scalability with increasing data size, possible distributed or parallel
  implementations. Investigate how the solution behaves if the dataset became
  substantially larger.
- Implementation: source code, instructions for running the code, required
  software/packages, data-processing pipeline, experimental configuration. Another
  person must be able to understand and reproduce the main experiments.

## Evaluation metrics named in the guidelines (section 6)
- Search / information retrieval: Precision, Recall, MAP, NDCG.
- Large-scale processing: runtime, memory usage, throughput, scalability, speedup,
  resource utilization.
- Compare alternative methods, configurations, or algorithms whenever appropriate.

## Final report structure (section 9), 10-15 pages excluding references and appendices
No code inside the report.
1. Abstract: problem, dataset, method, main results, main conclusions.
2. Introduction: application, problem, motivation, research/analytics questions, main
   contributions.
3. Related Work: algorithms, previous studies, existing systems, similar applications;
   how the project differs or builds on them.
4. Dataset and Data Preparation: source, size, features, format, quality, missing data,
   cleaning, transformation, feature engineering.
5. Methodology: algorithms, mathematical/technical foundations, system architecture,
   data-processing pipeline, parameter selection, design decisions, why each method.
6. Implementation: languages, libraries/frameworks, software architecture, data
   structures, processing pipeline, computational environment, important decisions.
7. Experimental Design: setup, baselines, evaluation metrics, parameter settings,
   hardware/software environment.
8. Results: tables, figures, graphs, performance measurements.
9. Analysis and Discussion: what results mean, why methods differ, factors affecting
   performance, scalability, computational cost, limitations, unexpected results.
10. Conclusions and Future Work.
11. Individual Contributions.

## Final report grading (70% of the project)
| Criterion | Weight |
|---|---|
| Problem definition, motivation, and objectives | 5% |
| Dataset quality, understanding, and preprocessing | 8% |
| Technical methodology and algorithmic design | 15% |
| Implementation and code quality | 12% |
| Experimental design and evaluation | 10% |
| Results and technical analysis | 10% |
| Scalability, computational complexity, or system considerations | 5% |
| Report organization, clarity, and technical writing | 3% |
| Individual contribution | 2% |

## Presentation (20% of the project)
Must include: problem and motivation; dataset; data preprocessing; methodology;
algorithms; system/implementation architecture; experimental design; results; analysis
of results; challenges and limitations; conclusions and future work; contributions of
individual group members.

| Criterion | Weight |
|---|---|
| Problem and motivation | 2% |
| Dataset and preprocessing | 2% |
| Technical methodology | 4% |
| Implementation/system design | 3% |
| Experimental results and analysis | 4% |
| Understanding and responses to questions | 2% |
| Organization and presentation quality | 2% |
| Individual contribution/participation | 1% |

## Important considerations (section 15)
- Scope: "Choose a project that can realistically be completed during the semester. A
  project that is too broad may result in superficial analysis."
- Technical depth: not solely running an existing package and reporting its output.
- Reproducibility: experiments reproducible from the provided code and documentation.
- Use of existing code: clearly identify what was developed by the group and what came
  from existing sources.
- Generative AI: students remain responsible for correctness and understanding; use
  must comply with university and course policies.
- Academic integrity: acknowledge all datasets, code, algorithms, papers and resources.

## Final submission checklist (section 16)
Problem defined; motivation and application; dataset described; preprocessing explained;
algorithms explained; technical/system design details; approach implemented; meaningful
experiments; appropriate metrics; methods or baselines compared; computational cost and
scalability analyzed; limitations discussed; individual contributions; references;
source code and run instructions; presentation prepared; report in the required format.
