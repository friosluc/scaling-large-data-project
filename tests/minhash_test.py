# Author Javier Rios
from src.minhash import (make_shingle_ids, hash_shingle, make_hash_params,
                         minhash_signature, estimate_jaccard, MINHASH_PRIME)
import numpy as np

def test_hash_shingle():
    shingle = ("int", "x", "=", "1", ";")

    value = hash_shingle(shingle)

    assert isinstance(value, int)
    assert 0 <= value < 2**32


def test_hash_deterministic():
    shingle = ("int", "x", "=", "1", ";")

    assert hash_shingle(shingle) == hash_shingle(shingle)


def test_make_shingle_ids():
    shingles = {
        ("int", "x", "=", "1", ";"),
        ("return", "x", ";", "}", "")
    }

    ids = make_shingle_ids(shingles)

    assert isinstance(ids, set)
    assert len(ids) == 2
    assert all(isinstance(value, int) for value in ids)

def test_hash_params():
    a1, b1 = make_hash_params(32, seed=42)
    a2, b2 = make_hash_params(32, seed=42)

    assert np.array_equal(a1, a2)
    assert np.array_equal(b1, b2)


def test_minhash_signature():
    ids = {125, 340, 812, 950}
    a, b = make_hash_params(32, seed=42)

    signature = minhash_signature(ids, a, b)

    assert len(signature) == 32
    assert np.array_equal(signature, minhash_signature(ids, a, b))

def test_estimate_jaccard():
    a = np.array([12, 45, 82, 19])
    b = np.array([12, 67, 82, 19])

    assert estimate_jaccard(a, b) == 0.75


def test_identical_signatures():
    a = np.array([12, 45, 82, 19])

    assert estimate_jaccard(a, a) == 1.0


def test_empty_signature():
    a = np.array([MINHASH_PRIME] * 4)
    b = np.array([12, 45, 82, 19])

    assert estimate_jaccard(a, b) == 0.0


# Added by Gautam Patel. test_empty_signature above (and test_empty_signatures in
# lsh_test.py) build the empty signature by hand with MINHASH_PRIME, so they never
# check what minhash_signature itself returns for a program with no shingles
# (e.g., fewer than 5 tokens). minhash_signature used to fill it with uint32 max
# (4294967295) instead of MINHASH_PRIME, so the empty check in estimate_jaccard
# and build_lsh_index never matched and two empty programs got an estimate of 1.0.
# This test goes through the real function so that mismatch is caught. The
# expected value 0.0 matches the exact baseline: jaccard(set(), set()) == 0.0.
def test_empty_program_signature():
    a, b = make_hash_params(32, seed=42)

    empty = minhash_signature(set(), a, b)

    assert np.all(empty == MINHASH_PRIME)
    assert estimate_jaccard(empty, empty) == 0.0


