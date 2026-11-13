# Author Javier Rios
from src.data import load_poj104
from src.preprocessing import tokenize_code, make_shingles_set
from src.similarity import jaccard
from src.minhash import (make_shingle_ids, make_hash_params,
                         minhash_signature, estimate_jaccard)
# Testing integration of the minhash-based Jaccard estimation with exact Jaccard calculation
# Results not to be included in the report as this is only for testing purposes

def main():
    df = load_poj104()

    # Select two programs from the same class
    program_a = df.iloc[0]
    program_b = df[df["label"] == program_a["label"]].iloc[1]

    # Select one program from a different class
    program_c = df[df["label"] != program_a["label"]].iloc[0]

    a, b = make_hash_params(256, seed=42)

    programs = [program_a, program_b, program_c]
    shingle_ids = []
    signatures = []

    for program in programs:
        tokens = tokenize_code(program["code"])
        shingles = make_shingles_set(tokens)
        ids = make_shingle_ids(shingles)

        shingle_ids.append(ids)
        signatures.append(minhash_signature(ids, a, b))

    for name, i in [("Same class", 1), ("Different class", 2)]:
        exact = jaccard(shingle_ids[0], shingle_ids[i])
        estimated = estimate_jaccard(signatures[0], signatures[i])

        print(f"\n{name}")
        print(f"Exact Jaccard:     {exact:.4f}")
        print(f"Estimated Jaccard: {estimated:.4f}")
        print(f"Absolute error:    {abs(exact - estimated):.4f}")


if __name__ == "__main__":
    main()
