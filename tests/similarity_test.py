# Author Javier Rios
from src.similarity import jaccard


def test_jaccard():
    a = {1, 2, 3, 4}
    b = {3, 4, 5, 6}

    assert jaccard(a, b) == 2 / 6


def test_identical_sets():
    a = {1, 2, 3}

    assert jaccard(a, a) == 1.0


def test_empty_sets():
    assert jaccard(set(), set()) == 0.0

def test_disjoint_sets():
    a = {1, 2, 3}
    b = {4, 5, 6}

    assert jaccard(a, b) == 0.0
