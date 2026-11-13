# Author Javier Rios
import pandas as pd
from datasets import load_dataset
from pathlib import Path

DATASET_NAME = "google/code_x_glue_cc_clone_detection_poj104"


def load_poj104():
    dataset = load_dataset(DATASET_NAME,cache_dir=str(Path.home() / "hf_cache"))

    frames = []

    for split in ["train", "validation", "test"]:
        df = dataset[split].to_pandas()
        df["label"] = df["label"].astype(int)
        
        # Remove repeated boundary classes
        if split == "train":
            df = df[df["label"] != 65]
        elif split == "validation":
            df = df[df["label"] != 81]

        df = df.copy()
        df["split"] = split
        frames.append(df[["id", "code", "label", "split"]])

    return pd.concat(frames, ignore_index=True)