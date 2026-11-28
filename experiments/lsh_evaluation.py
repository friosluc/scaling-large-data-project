
"""
Evaluate the performance of Locality-Sensitive Hashing (LSH) for approximate nearest neighbor search
on the POJ-104 dataset using MinHash signatures and Exact Jaccard similarity as the ground truth.
Ran with a sample of 50 programs per class. Grand total of 5200 programs.
Ran with 3 different configurations for LSH (number of bands and rows per band) to evaluate its performance.
"""
import numpy as np

from src.data import load_poj104
from src.preprocessing import tokenize_code, make_shingles_set
from src.minhash import make_shingle_ids, make_hash_params, minhash_signature
from src.lsh import build_lsh_index, query_candidates
from src.similarity import jaccard


def main():

    df = load_poj104() # Load the POJ-104 dataset
    labels = df["label"].to_numpy() # Convert the labels column to a NumPy array

    rng = np.random.default_rng(42) # Create a random number generator with a fixed seed

    selected_indices = [] # Store the selected program positions from the original dataset
    query_ids = [] # Store one query position for each class in the new sample

    for label in np.unique(labels):
        positions = np.where(labels == label)[0] # Get all positions for the current label

        selected = rng.choice(positions, size=50,
                              replace=False) # Select 50 random positions for the current label

        query_ids.append(len(selected_indices)) # Store the index of the first selected position for the current label
        selected_indices.extend(selected) # Add the selected positions to the list of all selected indices

    sample = df.iloc[selected_indices].reset_index(drop=True) # Select the rows corresponding to the selected indices

    # Print basic information about the selected sample and queries
    print("Indexed programs:", len(sample))
    print("Queries:", len(query_ids))
    print("Classes:", sample["label"].nunique())

    
    a, b = make_hash_params(256, seed=42) # Generate the numbers for a and b for hash functions

    signatures = np.empty((len(sample), 256), dtype=np.uint64) # Initialize an empty array to store the MinHash signatures for each program in the sample
    shingle_sets = [] # Initialize a list to store the shingle sets for each program

    for program_id, code in enumerate(sample["code"]):
        tokens = tokenize_code(code) # Tokenize the code
        shingles = make_shingles_set(tokens) # Create a set of shingles from the tokens
        shingle_ids = make_shingle_ids(shingles) # Convert the shingles to their corresponding IDs

        signatures[program_id] = minhash_signature(shingle_ids, a, b) # Compute the MinHash signature for the current program and store it in the signatures array
        shingle_sets.append(shingle_ids) # Store the shingle IDs for the current program

    print("Signatures shape:", signatures.shape) # Print the shape of the signatures array to verify its dimensions

    top_10_by_query = {} # Store the 10 most similar programs for each query based on Exact Jaccard

    for query_id in query_ids:
        exact_scores = [] # Store the Jaccard similarity scores for the current query

        # Compare query against all other programs
        for program_id in range(len(sample)):
            if program_id == query_id: # Skip comparing the query with itself
                continue

            similarity = jaccard(shingle_sets[query_id], shingle_sets[program_id]) # Compute the Jaccard similarity between the query and the current program
            exact_scores.append((program_id, similarity)) # Store the program ID and its similarity score with the query

        # Rank programs by exact Jaccard (highest first)
        exact_scores.sort(key=lambda x: (-x[1], x[0]))

        # Select the 10 most similar programs
        top_10 = set()

        for program_id, similarity in exact_scores[:10]:
            top_10.add(program_id) # Store the program ID among the 10 most similar programs

        top_10_by_query[query_id] = top_10 # Save the Top-10 for this query to reuse it with all LSH configurations

    print("Exact Jaccard Top-10 calculated for all queries")

    configurations = [(64, 2), (128, 2),(64, 4)] # List of LSH configurations: (number of bands, rows per band)

    for n_bands, rows_per_band in configurations:
        print("\n" + "-" * 40)
        print("Running experiment with", n_bands, "bands and", rows_per_band, "rows per band")
        print("-" * 40)

        # Build LSH index using the current configuration
        lsh_index = build_lsh_index(signatures, n_bands=n_bands,
                                    rows_per_band=rows_per_band) # Build the LSH index with the current number of bands and rows per band

        buckets = lsh_index["buckets"] # Retrieve the dictionary containing all the LSH buckets

        print("Buckets:", len(buckets)) # Print the number of buckets in the LSH index
        print("Total bucket entries:", sum(len(entries) for entries in buckets.values())) # Print the total number of entries across all buckets, does not mean there are no collisions

        candidate_counts = [] # Store the number of candidates found for each query
        recalls = [] # Store the Recall@10 score for each query

        for query_id in query_ids:
            candidates = query_candidates(lsh_index, signatures[query_id],
                                          exclude_id=query_id) # Query the LSH index for candidates similar to the current query

            candidate_counts.append(len(candidates)) # Store the number of candidates found for the current query

            # Retrieve the Exact Jaccard Top-10 previously calculated for this query
            top_10 = top_10_by_query[query_id]

            # Calculate Recall@10 using the intersection of Exact Top-10 and LSH candidates
            recall = len(top_10.intersection(candidates)) / 10
            recalls.append(recall) # Store the Recall@10 score for the current query

        # Print statistics about the number of candidates found for each query
        print("Average candidates:", np.mean(candidate_counts))
        print("Median candidates:", np.median(candidate_counts))
        print("Minimum candidates:", min(candidate_counts))
        print("Maximum candidates:", max(candidate_counts))

        total_possible = len(sample) - 1 # Number of possible comparisons per query, excluding itself
        reduction = 100 * (1 - np.mean(candidate_counts) / total_possible) # Calculate the percentage of comparisons avoided by LSH

        print("Comparison reduction (%):", round(reduction, 2))

        # Print Recall@10 statistics across all 104 queries
        print("Average Recall@10:", round(np.mean(recalls), 4))
        print("Minimum Recall@10:", round(min(recalls), 4))
        print("Maximum Recall@10:", round(max(recalls), 4))


if __name__ == "__main__":
    main()
