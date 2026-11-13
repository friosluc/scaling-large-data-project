# Author Javier Rios
def jaccard(a, b):
    intersection = len(a & b)
    union = len(a | b)
    if union == 0:
        return 0.0

    return intersection / union