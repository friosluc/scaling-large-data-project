
import numpy as np
import time
import pandas as pd

from pathlib import Path
from src.data import load_poj104
from src.preprocessing import tokenize_code, make_shingles_set
from src.minhash import make_shingle_ids
from src.similarity import jaccard
from src.minhash import make_hash_params, minhash_signature
from src.lsh import build_lsh_index
from src.lsh import query_candidates
import psutil # For measuring memory usage

def main():
    process = psutil.Process() # Get the current Python process to measure its memory usage
    df: pd.DataFrame = load_poj104() # Load the complete POJ-104 dataset
    labels = df["label"].to_numpy() # Convert labels into a NumPy array

    rng = np.random.default_rng(42) # Initialize reproducible random generator
    query_ids = [] # Store one query ID per class

    for label in np.unique(labels):
        positions = np.where(labels == label)[0] # Find programs belonging to the current class
        query_id = rng.choice(positions) # Randomly select one program
        query_ids.append(int(query_id)) # Store its index in the full dataset

    print("Total programs:", len(df))
    print("Total classes:", len(np.unique(labels)))
    print("Total queries:", len(query_ids))
    print("First 5 query IDs:", query_ids[:5])

    # Measure the preprocessing time for the complete dataset
    memory_before_preprocessing = process.memory_info().rss / (1024 ** 2) # Measure memory before preprocessing in MiB
    start_time = time.perf_counter() # Record the starting time

    shingle_sets = [] # Initialize a list to store the shingle ID sets for all programs

    for code in df["code"]:
        tokens = tokenize_code(code) # Tokenize the current program
        shingles = make_shingles_set(tokens) # Generate 5-token shingles
        shingle_ids = make_shingle_ids(shingles) # Convert shingles into their corresponding hash IDs

        shingle_sets.append(shingle_ids) # Store the shingle ID set for the current program

    preprocessing_time = time.perf_counter() - start_time # Calculate the total preprocessing time

    print("Programs preprocessed:", len(shingle_sets))
    print("Preprocessing time (s):", round(preprocessing_time, 2))
    memory_after_preprocessing = process.memory_info().rss / (1024 ** 2) # Measure memory after generating all shingle sets

    print("Memory after preprocessing (MiB):", round(memory_after_preprocessing, 2))
    print("Preprocessing memory increase (MiB):", round(memory_after_preprocessing - memory_before_preprocessing, 2))

    # Measure Exact Jaccard search time for all queries
    exact_times = [] # Store the search time for each query
    exact_top100_by_query = {} # Store the Exact Jaccard Top-100 for each query
    precision_ks = (5, 10, 20) # define values for Precision@k
    exact_precisions = {k : [] for k in precision_ks} # Store Exact Jaccard precision for each K

    for query_id in query_ids:
        exact_scores = [] # Store the similarity scores for the current query

        start_time = time.perf_counter() # Record the starting time for this query

        for program_id in range(len(shingle_sets)):
            if program_id == query_id: # Skip comparing the query with itself
                continue

            similarity = jaccard(shingle_sets[query_id], shingle_sets[program_id]) # Compute Exact Jaccard similarity between the query and the current program

            exact_scores.append((program_id, similarity)) # Store the program ID and its Exact Jaccard score

        exact_scores.sort(key=lambda x: (-x[1], x[0])) # Rank programs by similarity, highest first

        exact_time = time.perf_counter() - start_time # Calculate the search time for this query
        exact_times.append(exact_time) # Store the measured search time

        exact_top100_by_query[query_id] = [program_id for program_id, 
                                           score in exact_scores[:100]] # Store the 100 most similar program IDs for this query

        #removed after debugging and getting the desired output
        #print("Query:", query_id, "Exact search time (s):", round(exact_time, 4))

        # Calculate Precision@K using the original program labels
        for k in precision_ks:
            top_k = exact_top100_by_query[query_id][:k]
            relevant = sum(labels[program_id] == labels[query_id] for program_id in top_k)
            exact_precisions[k].append(relevant / k)

    # Print overall Exact Jaccard performance statistics
    print("\nExact Jaccard Baseline — All Queries")
    print("Total queries:", len(query_ids))
    print("Total comparisons:", len(query_ids) * (len(shingle_sets) - 1))
    print("Total exact search time (s):", round(sum(exact_times), 2))
    print("Average exact search time (s):", round(np.mean(exact_times), 4))
    print("Minimum exact search time (s):", round(min(exact_times), 4))
    print("Maximum exact search time (s):", round(max(exact_times), 4))
    # Print average Exact Jaccard Precision@K
    for k in precision_ks:
        print(f"Exact Precision@{k}:", round(np.mean(exact_precisions[k]), 4))

    # Measure MinHash signature generation time for the complete dataset
    a, b = make_hash_params(256, seed=42) # Generate parameters for 256 MinHash functions

    memory_before_minhash = process.memory_info().rss / (1024 ** 2) # Measure memory before allocating MinHash signatures
    signatures = np.empty((len(shingle_sets), 256), dtype=np.uint64) # Allocate the signature matrix

    start_time = time.perf_counter() # Record the starting time

    for program_id, shingle_ids in enumerate(shingle_sets):
        signatures[program_id] = minhash_signature(
            shingle_ids, a, b
        ) # Generate and store the MinHash signature for the current program

        if (program_id + 1) % 5000 == 0:
            print("MinHash signatures generated:", program_id + 1) # Print progress every 5000 programs

    minhash_time = time.perf_counter() - start_time # Calculate MinHash generation time
    memory_after_minhash = process.memory_info().rss / (1024 ** 2) # Measure memory after generating all MinHash signatures

    print("Memory after MinHash (MiB):", round(memory_after_minhash, 2))
    print("MinHash memory increase (MiB):", round(memory_after_minhash - memory_before_minhash, 2))
    print("\nMinHash Generation")
    print("Signatures shape:", signatures.shape)
    print("Total MinHash time (s):", round(minhash_time, 2))
    print("Average time per program (ms):", round(1000 * minhash_time / len(shingle_sets), 4)) # Print average MinHash generation time per program in milliseconds
    print("Signature array memory (MiB):", round(signatures.nbytes / (1024 ** 2), 2)) # Print memory usage of the signature array

    # Define the LSH configurations to evaluate
    configurations = [(64, 2), (128, 2), (64, 4)]
    # Store evaluation results for all LSH configurations
    results = []

    for n_bands, rows_per_band in configurations:

        print(f"\nLSH Configuration: {n_bands} bands x {rows_per_band} rows")
        memory_before_lsh = process.memory_info().rss / (1024 ** 2) # Measure memory before building the LSH index

        start_time = time.perf_counter() # Record the starting time
        lsh_index = build_lsh_index(signatures, n_bands=n_bands, rows_per_band=rows_per_band) # Build the LSH index for the current configuration

        lsh_build_time = time.perf_counter() - start_time # Calculate the LSH index construction time
        memory_after_lsh = process.memory_info().rss / (1024 ** 2) # Measure memory after building the complete LSH index
        lsh_memory_increase = memory_after_lsh - memory_before_lsh

        print("Memory after LSH (MiB):", round(memory_after_lsh, 2))
        print("LSH index memory increase (MiB):", round(memory_after_lsh - memory_before_lsh, 2))
        buckets = lsh_index["buckets"] # Retrieve the LSH buckets

        print("\nLSH Index Construction")
        print("Configuration:", n_bands, "bands x", rows_per_band, "rows")
        print("Total buckets:", len(buckets))
        print("Total bucket entries:", sum(len(entries) for entries in buckets.values()))
        print("LSH build time (s):", round(lsh_build_time, 2))


        # Measure LSH search performance for all queries
        lsh_times = [] # Store the LSH search time for each query
        candidate_counts = [] # Store the number of candidates retrieved for each query
        recall_ks = (10, 100) # Define the K values for Candidate Recall@K
        recalls = {k: [] for k in recall_ks} # Store candidate recall for each K
        lsh_precisions = {k: [] for k in precision_ks} # Store LSH precision for each K

        for query_id in query_ids:
            start_time = time.perf_counter() # Record the starting time for this query

            candidates = query_candidates(lsh_index, signatures[query_id],
                                        exclude_id=query_id) # Retrieve candidate programs from the LSH index

            candidate_counts.append(len(candidates)) # Store the number of candidates retrieved

            candidate_scores = [] # Store Exact Jaccard scores for LSH candidates

            for program_id in candidates:
                similarity = jaccard(shingle_sets[query_id], shingle_sets[program_id]) # Compute Exact Jaccard only for the retrieved candidates

                candidate_scores.append((program_id, similarity)) # Store the candidate ID and similarity score

            candidate_scores.sort(key=lambda x: (-x[1], x[0])) # Rank candidates by Exact Jaccard similarity

            lsh_time = time.perf_counter() - start_time # Calculate the total LSH search time
            lsh_times.append(lsh_time) # Store the search time for the current query

            # Calculate Precision@K using the ranked LSH results
            for k in precision_ks:
                top_k = [program_id for program_id, score in candidate_scores[:k]]
                relevant = sum(labels[program_id] == labels[query_id] for program_id in top_k)
                lsh_precisions[k].append(relevant / k)

            # Calculate Candidate Recall@K for the current query
            for k in recall_ks:
                true_top_k = set(exact_top100_by_query[query_id][:k])
                recall = len(true_top_k.intersection(candidates)) / k
                recalls[k].append(recall)

            #print("Query:", query_id, "Candidates:", len(candidates),
            #    "LSH search time (s):", round(lsh_time, 4))

        # Calculate overall LSH performance metrics
        average_candidates = np.mean(candidate_counts) # Calculate the average number of candidates per query
        total_possible = len(shingle_sets) - 1 # Maximum possible comparisons per query

        reduction = 100 * (1 - average_candidates / total_possible) # Calculate the percentage of comparisons avoided

        exact_total_time = sum(exact_times) # Retrieve the previously measured Exact Jaccard search time
        lsh_total_time = sum(lsh_times) # Calculate the total LSH search time

        speedup = exact_total_time / lsh_total_time # Compare search execution times excluding preprocessing and index construction

        print("\nLSH Search Performance — All Queries")
        print("Total queries:", len(query_ids))
        print("Average candidates:", round(average_candidates, 2))
        print("Comparison reduction (%):", round(reduction, 2))

        print("Total LSH search time (s):", round(lsh_total_time, 4))
        print("Average LSH search time (s):", round(np.mean(lsh_times), 4))

        # Print average Candidate Recall@K
        for k in recall_ks:
            print(f"Average Recall@{k}:", round(np.mean(recalls[k]), 4))
        # Print average LSH Precision@K
        for k in precision_ks:
            print(f"LSH Precision@{k}:", round(np.mean(lsh_precisions[k]), 4))

        print("Exact Jaccard time used (s):", round(exact_total_time, 4)) # Show the exact baseline time from this run
        print("LSH search time used (s):", round(lsh_total_time, 4)) # Show the LSH search time from this run
        print("Search speedup:", round(speedup, 2), "x")

        # Store retrieval quality metrics for the current configuration
        results.append({"n_bands": n_bands,
                        "rows_per_band": rows_per_band,
                        "n_programs": len(shingle_sets),
                        "n_queries": len(query_ids),
                        "average_candidates": average_candidates,
                        "comparison_reduction_pct": reduction,
                        "preprocessing_time_s": preprocessing_time,
                        "minhash_time_s": minhash_time,
                        "lsh_build_time_s": lsh_build_time,
                        "exact_total_time_s": exact_total_time,
                        "lsh_total_time_s": lsh_total_time,
                        "exact_average_time_s": np.mean(exact_times),
                        "lsh_average_time_s": np.mean(lsh_times),
                        "search_speedup": speedup,
                        "total_buckets": len(buckets),
                        "total_bucket_entries": sum(len(entries) for entries in buckets.values()),
                        "memory_before_lsh_mib": memory_before_lsh,
                        "memory_after_lsh_mib": memory_after_lsh,
                        "recall_at_10": np.mean(recalls[10]),
                        "recall_at_100": np.mean(recalls[100]),
                        "precision_at_5": np.mean(lsh_precisions[5]),
                        "precision_at_10": np.mean(lsh_precisions[10]),
                        "precision_at_20": np.mean(lsh_precisions[20]),
                        "exact_precision_at_5": np.mean(exact_precisions[5]),
                        "exact_precision_at_10": np.mean(exact_precisions[10]),
                        "exact_precision_at_20": np.mean(exact_precisions[20]),
                        "lsh_memory_increase_mib": lsh_memory_increase})

        # The following code is for memory management
        del lsh_index # Release the current LSH index before building the next one
        del buckets # Release the hash buckets used by the current LSH index
        del lsh_times # Release the list of LSH search times for the current run

    # Save the evaluation results
    results_df = pd.DataFrame(results)
    output = Path("experiments/results/performance_evaluation.csv")
    output.parent.mkdir(parents=True, exist_ok=True)
    results_df.to_csv(output, index=False)

if __name__ == "__main__":
    main()
