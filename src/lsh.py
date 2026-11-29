
import hashlib

import numpy as np

from src.minhash import MINHASH_PRIME


def split_into_bands(signatures, n_bands=64, rows_per_band=2):
    if signatures.ndim != 2:
        raise ValueError("Signatures must be a 2D array")

    if n_bands < 1 or rows_per_band < 1:
        raise ValueError("Bands and rows must be positive")

    used_columns = n_bands * rows_per_band

    if used_columns > signatures.shape[1]:
        raise ValueError("Not enough hash values in signatures")

    selected = signatures[:, :used_columns]

    bands = selected.reshape(
        signatures.shape[0], n_bands, rows_per_band
    )

    return bands.transpose(1, 0, 2)


def hash_band(band):
    # Convert the band values into a consistent byte representation
    band_bytes = np.asarray(band, dtype="<u8").tobytes()

    # Hash the entire band into a 64-bit bucket ID
    digest = hashlib.blake2b(band_bytes, digest_size=8).digest()

    return int.from_bytes(digest, "big") # Convert the hash digest to an integer


def build_lsh_index(signatures, n_bands=64, rows_per_band=2):
    bands = split_into_bands(signatures, n_bands, rows_per_band)
    buckets = {} # empty dictionary to hold LSH buckets

    empty_signatures = np.all(signatures == MINHASH_PRIME, axis=1) # Identify programs with empty MinHash signatures
    for band_id in range(n_bands): # iterate over each band
        for program_id in range(signatures.shape[0]): # iterate over each program

            # Do not index programs with empty MinHash signatures
            if empty_signatures[program_id]:
                continue

            bucket_id = hash_band(bands[band_id, program_id])

            # Keep buckets from different bands separate
            key = (band_id, bucket_id)

            if key not in buckets:
                buckets[key] = []

            buckets[key].append(program_id)

    return {"buckets": buckets,
            "n_bands": n_bands,
            "rows_per_band": rows_per_band}


def query_candidates(index, query_signature, exclude_id=None):
    query_signature = np.asarray(query_signature, dtype=np.uint64)

    if query_signature.ndim != 1:
        raise ValueError("Query signature must be a 1D array")

    query_bands = split_into_bands(query_signature.reshape(1, -1),
                                   index["n_bands"],
                                   index["rows_per_band"])

    if np.all(query_signature == MINHASH_PRIME):
        return set()

    candidates = set()

    for band_id in range(index["n_bands"]):
        bucket_id = hash_band(query_bands[band_id, 0])
        key = (band_id, bucket_id)

        matches = index["buckets"].get(key, [])
        candidates.update(matches)

    if exclude_id is not None:
        candidates.discard(exclude_id)

    return candidates
