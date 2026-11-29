# Author Javier Rios with AI assistance
import hashlib
import numpy as np

MINHASH_PRIME = 4294967311  # First large prime number greater than 2^32

def hash_shingle(shingle):
    text = "".join(f"{len(token)}:{token}" for token in shingle)
    digest = hashlib.blake2b(text.encode("utf-8"), digest_size=4)
    return int.from_bytes(digest.digest(), "big")

def make_shingle_ids(shingles):
    return {hash_shingle(shingle) for shingle in shingles}

def make_hash_params(k_hashes=256, seed=42):
    rng = np.random.default_rng(seed)
    a = rng.integers(1, 2**32, size=k_hashes, dtype=np.uint32)
    b = rng.integers(0, 2**32, size=k_hashes, dtype=np.uint32)
    return a, b

def minhash_signature(shingle_ids, a, b):
    ids = np.array(list(shingle_ids), dtype=np.uint64) # Convert shingle IDs to a NumPy array of 64-bit unsigned integers

    if len(ids) == 0:
        # Modified by Gautam Patel: this used to return uint32 max (4294967295), but
        # estimate_jaccard and build_lsh_index check for MINHASH_PRIME to detect empty
        # programs, so the check never matched and two empty programs got Jaccard 1.0.
        # MINHASH_PRIME is a safe sentinel because real hash values are taken
        # mod MINHASH_PRIME and are always smaller than it. uint64 matches the dtype
        # of non-empty signatures. See test_empty_program_signature in minhash_test.py.
        return np.full(a.shape, MINHASH_PRIME, dtype=np.uint64)

    hashes = (a[:, None] * ids[None, :] + b[:, None]) % MINHASH_PRIME # Compute the hash values for each combination of hash function and shingle ID

    return hashes.min(axis=1)

def estimate_jaccard(sig_a, sig_b):
    if sig_a.shape != sig_b.shape:
        raise ValueError("Signatures must have the same length")

    if np.all(sig_a == MINHASH_PRIME) or np.all(sig_b == MINHASH_PRIME): # If either signature is entirely composed of the maximum hash value, return 0.0 as the Jaccard estimate
        return 0.0

    return float(np.mean(sig_a == sig_b))
