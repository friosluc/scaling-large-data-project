# # Author Javier Rios, modified Tirth code with AI assistance 
import re

from pygments import lex
from pygments.lexers import CppLexer
from pygments.token import Comment


def tokenize_code(code):
    tokens = []

    for token_type, value in lex(code, CppLexer()):
        if token_type in Comment.PreprocFile:
            tokens.append(value.strip())
        elif token_type in Comment.Preproc:
            tokens.extend(re.findall(r"\w+|[^\w\s]", value))
        elif token_type in Comment:
            continue
        elif value.isspace():
            continue
        else:
            tokens.append(value)

    return tokens


def make_shingles_set(tokens, k=5):
    if k < 1:
        raise ValueError("k must be at least 1")

    return {tuple(tokens[i:i + k])
            for i in range(len(tokens) - k + 1)}
