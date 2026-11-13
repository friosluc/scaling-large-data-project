# Author Javier Rios
from src.preprocessing import tokenize_code, make_shingles_set


def test_tokenize_code():
    code = 'int main() { /* comment */ int x = 10; return x; }'

    expected = [
        'int', 'main', '(', ')', '{',
        'int', 'x', '=', '10', ';',
        'return', 'x', ';', '}'
    ]

    assert tokenize_code(code) == expected

def test_make_shingles():
    tokens = ["int", "x", "=", "1", ";", "return", "x"]

    shingles = make_shingles_set(tokens)

    assert len(shingles) == 3
    assert ("int", "x", "=", "1", ";") in shingles

def test_shingle_edge_cases():
    tokens = ["a", "b", "c", "d", "e", "a", "b", "c", "d", "e"]

    shingles = make_shingles_set(tokens)

    assert len(shingles) == 5
    assert make_shingles_set(["a", "b", "c"]) == set()