import numpy as np
import multiprocessing as mp

from src.preprocessing import tokenize_code, make_shingles_set
from src.minhash import make_shingle_ids, minhash_signature

def process_program(code, a, b):
    tokens = tokenize_code(code) # Tokenize the input code
    shingles = make_shingles_set(tokens) # Create shingles from the tokens
    shingle_ids = make_shingle_ids(shingles) # Convert shingles to unique IDs
    signature = minhash_signature(shingle_ids, a, b) # Compute the MinHash signature
    return signature

def process_sequential(codes, a, b):
    # Allocate the signature matrix
    signatures = np.empty((len(codes), len(a)), dtype=np.uint64)

    # Process each program sequentially
    for program_id, code in enumerate(codes):
        signatures[program_id] = process_program(code, a, b) # Compute and store the MinHash signature for the current program
    return signatures

def process_parallel(codes, a, b, n_workers):
    # Process programs in parallel using automatic chunk sizing
    with mp.Pool(processes=n_workers) as pool:
        signatures = pool.starmap(process_program,
                                  ((code, a, b) for code in codes)) # Generate tasks for each program in the dataset

    # Convert the results into a NumPy signature matrix
    return np.asarray(signatures, dtype=np.uint64)