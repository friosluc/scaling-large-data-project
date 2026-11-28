
import numpy as np
import pytest

from src.minhash import MINHASH_PRIME
from src.lsh import (
    split_into_bands,
    hash_band,
    build_lsh_index,
    query_candidates,
)


def test_split_into_bands():
    signatures = np.array([
        [10, 20, 30, 40],
        [10, 20, 35, 45],
    ], dtype=np.uint64)

    bands = split_into_bands(signatures, 2, 2)

    assert bands.shape == (2, 2, 2)
    np.testing.assert_array_equal(bands[0, 0], [10, 20])
    np.testing.assert_array_equal(bands[0, 1], [10, 20])
    np.testing.assert_array_equal(bands[1, 0], [30, 40])
    np.testing.assert_array_equal(bands[1, 1], [35, 45])


def test_invalid_dimensions():
    signatures = np.array([10, 20, 30, 40])

    with pytest.raises(ValueError):
        split_into_bands(signatures)


def test_invalid_band_configuration():
    signatures = np.array([[10, 20, 30, 40]])

    with pytest.raises(ValueError):
        split_into_bands(signatures, n_bands=0)

    with pytest.raises(ValueError):
        split_into_bands(signatures, n_bands=3, rows_per_band=2)


def test_hash_band():
    band_a = np.array([10, 20], dtype=np.uint64)
    band_b = np.array([10, 20], dtype=np.uint64)
    band_c = np.array([30, 40], dtype=np.uint64)

    assert hash_band(band_a) == hash_band(band_b)
    assert hash_band(band_a) != hash_band(band_c)


def test_build_lsh_index():
    signatures = np.array([
        [10, 20, 30, 40],
        [10, 20, 35, 45],
        [99, 88, 30, 40],
    ], dtype=np.uint64)

    index = build_lsh_index(signatures, 2, 2)
    buckets = index["buckets"]

    # Programs 0 and 1 share band 0
    key_0 = (0, hash_band([10, 20]))
    assert buckets[key_0] == [0, 1]

    # Programs 0 and 2 share band 1
    key_1 = (1, hash_band([30, 40]))
    assert buckets[key_1] == [0, 2]


def test_query_candidates():
    signatures = np.array([
        [10, 20, 30, 40],
        [10, 20, 35, 45],
        [99, 88, 30, 40],
        [50, 60, 70, 80],
    ], dtype=np.uint64)

    index = build_lsh_index(signatures, 2, 2)

    candidates = query_candidates(
        index,
        signatures[0],
        exclude_id=0,
    )

    assert candidates == {1, 2}


def test_no_candidates():
    signatures = np.array([
        [10, 20, 30, 40],
        [50, 60, 70, 80],
    ], dtype=np.uint64)

    index = build_lsh_index(signatures, 2, 2)

    candidates = query_candidates(
        index,
        signatures[0],
        exclude_id=0,
    )

    assert candidates == set()


def test_empty_signatures():
    signatures = np.array([
        [10, 20, 30, 40],
        [MINHASH_PRIME] * 4,
    ], dtype=np.uint64)

    index = build_lsh_index(signatures, 2, 2)

    # Empty programs must not enter any bucket
    all_ids = [
        program_id
        for bucket in index["buckets"].values()
        for program_id in bucket
    ]

    assert 1 not in all_ids

    # An empty query must not return candidates
    candidates = query_candidates(index, signatures[1])
    assert candidates == set()
