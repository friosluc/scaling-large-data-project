import pandas as pd # Load experimental results
import matplotlib.pyplot as plt # Generate experimental plots
from pathlib import Path # Manage file paths
import numpy as np # Generate numerical arrays for similarity values

def plot_minhash_error():
    # Define input and output paths
    input_path = Path("experiments/results/minhash_error.csv")
    output_path = Path("experiments/results/minhash_error.png")

    # Load experimental results
    df = pd.read_csv(input_path)

    # Separate results by group and sort by signature length
    same_class = df[df["group"] == "Same class"].sort_values("k_hashes")
    different_class = df[df["group"] == "Different class"].sort_values("k_hashes")

    # Generate MinHash approximation error plot
    plt.figure(figsize=(8, 5)) # Set figure dimensions
    plt.plot(same_class["k_hashes"], same_class["mae"], marker="o", label="Same class") # Plot same-class MAE
    plt.plot(different_class["k_hashes"], different_class["mae"], marker="o", label="Different class") # Plot different-class MAE
    plt.xlabel("Number of hash functions") # Set x-axis label
    plt.ylabel("Mean Absolute Error (MAE)") # Set y-axis label
    plt.title("MinHash Approximation Error") # Set figure title
    plt.xticks([64, 128, 256]) # Set evaluated signature lengths
    plt.ylim(bottom=0) # Start the y-axis at zero
    plt.legend() # Display group labels
    plt.grid(True, alpha=0.3) # Display reference grid
    plt.tight_layout() # Adjust figure layout
    plt.savefig(output_path, dpi=300, bbox_inches="tight") # Save high-resolution figure
    plt.close() # Release figure resources

def plot_lsh_precision():
    # Define input and output paths
    input_path = Path("experiments/results/performance_evaluation.csv")
    output_path = Path("experiments/results/lsh_precision.png")

    # Load experimental results
    df = pd.read_csv(input_path)

    # Define evaluated retrieval sizes
    k_values = [5, 10, 20]

    # Extract exact baseline precision
    exact_precision = [df.iloc[0][f"exact_precision_at_{k}"] for k in k_values]

    # Generate precision comparison plot
    plt.figure(figsize=(8, 5)) # Set figure dimensions

    plt.plot(k_values, exact_precision, marker="o", linestyle="--", color="black", label="Exact baseline") # Plot exact baseline

    # Plot precision for each LSH configuration
    for _, row in df.iterrows():
        configuration = f'{int(row["n_bands"])} x {int(row["rows_per_band"])}' # Define configuration label
        precision = [row[f"precision_at_{k}"] for k in k_values] # Extract precision values
        plt.plot(k_values, precision, marker="o", label=configuration) # Plot LSH precision

    plt.xlabel("Number of retrieved programs (K)") # Set x-axis label
    plt.ylabel("Precision@K") # Set y-axis label
    plt.title("Retrieval Precision Across LSH Configurations") # Set figure title
    plt.xticks(k_values) # Display evaluated retrieval sizes
    plt.ylim(0, 1) # Set precision axis limits
    plt.legend() # Display configuration labels
    plt.grid(True, alpha=0.3) # Display reference grid
    plt.tight_layout() # Adjust figure layout
    plt.savefig(output_path, dpi=300, bbox_inches="tight") # Save high-resolution figure
    plt.close() # Release figure resources

def plot_lsh_s_curves():
    # Define input and output paths
    input_path = Path("experiments/results/performance_evaluation.csv")
    output_path = Path("experiments/results/lsh_s_curves.png")

    # Load evaluated LSH configurations
    df = pd.read_csv(input_path)

    # Generate Jaccard similarity values
    similarities = np.linspace(0, 1, 1000) # Generate 1000 equally spaced similarity values

    # Generate theoretical LSH probability curves
    plt.figure(figsize=(8, 5)) # Set figure dimensions

    for _, row in df.iterrows():
        b = int(row["n_bands"]) # Get the number of bands
        r = int(row["rows_per_band"]) # Get the number of rows per band

        probability = 1 - (1 - similarities ** r) ** b # Calculate theoretical candidate probability

        configuration = f"{b} x {r}" # Define configuration label

        plt.plot(similarities, probability, label=configuration) # Plot theoretical S-curve

    plt.xlabel("Jaccard similarity (s)") # Set x-axis label
    plt.ylabel("Candidate probability") # Set y-axis label
    plt.title("Theoretical LSH S-Curves") # Set figure title
    plt.xlim(0, 1) # Set similarity axis limits
    plt.ylim(0, 1.05) # Set probability axis limits
    plt.legend() # Display configuration labels
    plt.grid(True, alpha=0.3) # Display reference grid
    plt.tight_layout() # Adjust figure layout
    plt.savefig(output_path, dpi=300, bbox_inches="tight") # Save high-resolution figure
    plt.close() # Release figure resources

def plot_parallel_processing_time():
    # Define input and output paths
    results_dir = Path("experiments/results")
    output_path = results_dir / "parallel_processing_time.png"

    # Load and combine the three experimental runs
    df = pd.concat([pd.read_csv(results_dir / f"parallel_evaluation_run{i}.csv")
                    for i in range(1, 4)], ignore_index=True)

    # Calculate mean processing time and sample standard deviation
    summary = df.groupby(["execution", "n_workers"], sort=False)["processing_time_s"].agg(["mean", "std"]).reset_index()

    # Generate labels for sequential and parallel configurations
    labels = ["Sequential" if row["execution"] == "sequential" else str(row["n_workers"])
              for _, row in summary.iterrows()]

    # Generate processing time plot
    plt.figure(figsize=(8, 5)) # Set figure dimensions
    plt.bar(labels, summary["mean"], yerr=summary["std"], capsize=5) # Plot mean time with error bars
    plt.xlabel("Worker configuration") # Set x-axis label
    plt.ylabel("Processing time (s)") # Set y-axis label
    plt.title("Parallel Processing Performance") # Set figure title
    plt.ylim(bottom=0) # Start the y-axis at zero
    plt.grid(True, axis="y", alpha=0.3) # Display horizontal reference grid
    plt.tight_layout() # Adjust figure layout
    plt.savefig(output_path, dpi=300, bbox_inches="tight") # Save high-resolution figure
    plt.close() # Release figure resources

def plot_parallel_speedup():
    # Define input and output paths
    results_dir = Path("experiments/results")
    output_path = results_dir / "parallel_speedup.png"

    # Load and combine the three experimental runs
    df = pd.concat([pd.read_csv(results_dir / f"parallel_evaluation_run{i}.csv")
                    for i in range(1, 4)], ignore_index=True)

    # Select only multiprocessing configurations
    parallel = df[df["execution"] == "parallel"]

    # Calculate mean speedup and sample standard deviation
    summary = parallel.groupby("n_workers")["speedup"].agg(["mean", "std"]).reset_index()

    # Extract worker configurations
    workers = summary["n_workers"]

    # Generate speedup comparison plot
    plt.figure(figsize=(8, 5)) # Set figure dimensions
    plt.plot(workers, workers, linestyle="--", color="black", label="Ideal linear speedup") # Plot ideal speedup
    plt.errorbar(workers, summary["mean"], yerr=summary["std"], marker="o", capsize=5, label="Observed mean speedup") # Plot observed speedup with error bars

    plt.xlabel("Number of workers") # Set x-axis label
    plt.ylabel("Speedup") # Set y-axis label
    plt.title("Parallel Speedup") # Set figure title
    plt.xticks(workers) # Display evaluated worker counts
    plt.ylim(bottom=0) # Start the y-axis at zero
    plt.legend() # Display speedup labels
    plt.grid(True, alpha=0.3) # Display reference grid
    plt.tight_layout() # Adjust figure layout
    plt.savefig(output_path, dpi=300, bbox_inches="tight") # Save high-resolution figure
    plt.close() # Release figure resources

def plot_parallel_memory():
    # Define input and output paths
    results_dir = Path("experiments/results")
    output_path = results_dir / "parallel_memory.png"

    # Load and combine the three experimental runs
    df = pd.concat([pd.read_csv(results_dir / f"parallel_evaluation_run{i}.csv")
                    for i in range(1, 4)], ignore_index=True)

    # Calculate mean peak sampled RSS and sample standard deviation
    summary = df.groupby(["execution", "n_workers"], sort=False)["peak_sampled_rss_mib"].agg(["mean", "std"]).reset_index()

    # Generate labels for sequential and parallel configurations
    labels = ["Sequential" if row["execution"] == "sequential" else str(row["n_workers"])
              for _, row in summary.iterrows()]

    # Generate memory usage plot
    plt.figure(figsize=(8, 5)) # Set figure dimensions
    plt.bar(labels, summary["mean"], yerr=summary["std"], capsize=5) # Plot mean memory usage with error bars
    plt.xlabel("Worker configuration") # Set x-axis label
    plt.ylabel("Peak sampled RSS (MiB)") # Set y-axis label
    plt.title("Memory Usage by Worker Configuration") # Set figure title
    plt.ylim(bottom=0) # Start the y-axis at zero
    plt.grid(True, axis="y", alpha=0.3) # Display horizontal reference grid
    plt.tight_layout() # Adjust figure layout
    plt.savefig(output_path, dpi=300, bbox_inches="tight") # Save high-resolution figure
    plt.close() # Release figure resources

def plot_scalability_processing_time():
    # Define input and output paths
    results_dir = Path("experiments/results")
    input_path = results_dir / "scalability_evaluation.csv"
    output_path = results_dir / "scalability_processing_time.png"

    # Load scalability experimental results
    df = pd.read_csv(input_path)

    # Generate processing time scalability plot
    plt.figure(figsize=(8, 5))

    # Plot processing time for each worker configuration
    for n_workers, group in df.groupby("n_workers"):
        group = group.sort_values("n_programs") # Sort by dataset size
        plt.plot(group["n_programs"], group["processing_time_s"],
                 marker="o", label=f"{n_workers} workers")

    plt.xlabel("Number of programs") # Set x-axis label
    plt.ylabel("Processing time (s)") # Set y-axis label
    plt.title("Processing Time Scalability") # Set figure title
    plt.ticklabel_format(style="plain", axis="x") # Disable scientific notation
    plt.xlim(left=0) # Start the x-axis at zero
    plt.ylim(bottom=0) # Start the y-axis at zero
    plt.legend() # Display worker configurations
    plt.grid(True, alpha=0.3) # Display reference grid
    plt.tight_layout() # Adjust figure layout
    plt.savefig(output_path, dpi=300, bbox_inches="tight") # Save figure
    plt.close() # Release figure resources

def plot_scalability_memory():
    # Define input and output paths
    results_dir = Path("experiments/results")
    input_path = results_dir / "scalability_evaluation.csv"
    output_path = results_dir / "scalability_memory.png"

    # Load scalability experimental results
    df = pd.read_csv(input_path)

    # Generate memory scalability plot
    plt.figure(figsize=(8, 5))

    # Plot memory usage for each worker configuration
    for n_workers, group in df.groupby("n_workers"):
        group = group.sort_values("n_programs") # Sort by dataset size
        plt.plot(group["n_programs"], group["peak_sampled_rss_mib"],
                 marker="o", label=f"{n_workers} workers")

    plt.xlabel("Number of programs") # Set x-axis label
    plt.ylabel("Peak sampled RSS (MiB)") # Set y-axis label
    plt.title("Memory Usage Scalability") # Set figure title
    plt.ticklabel_format(style="plain", axis="x") # Disable scientific notation
    plt.xlim(left=0) # Start the x-axis at zero
    plt.ylim(bottom=0) # Start the y-axis at zero
    plt.legend() # Display worker configurations
    plt.grid(True, alpha=0.3) # Display reference grid
    plt.tight_layout() # Adjust figure layout
    plt.savefig(output_path, dpi=300, bbox_inches="tight") # Save high-resolution figure
    plt.close() # Release figure resources

def plot_lsh_scalability():
    # Define input and output paths
    results_dir = Path("experiments/results")
    input_path = results_dir / "lsh_scalability_evaluation.csv"
    output_path = results_dir / "lsh_scalability.png"

    # Load and sort LSH scalability results
    df = pd.read_csv(input_path).sort_values("n_programs")

    # Generate LSH index construction scalability plot
    plt.figure(figsize=(8, 5))
    plt.plot(df["n_programs"], df["lsh_build_time_s"],
             marker="o", label="64 x 2")

    plt.xlabel("Number of programs") # Set x-axis label
    plt.ylabel("Index construction time (s)") # Set y-axis label
    plt.title("LSH Index Construction Scalability") # Set figure title
    plt.ticklabel_format(style="plain", axis="x") # Disable scientific notation
    plt.xlim(left=0) # Start the x-axis at zero
    plt.ylim(bottom=0) # Start the y-axis at zero
    plt.legend() # Display LSH configuration
    plt.grid(True, alpha=0.3) # Display reference grid
    plt.tight_layout() # Adjust figure layout
    plt.savefig(output_path, dpi=300, bbox_inches="tight") # Save high-resolution figure
    plt.close() # Release figure resources

def main():
    plot_minhash_error() # Generate MinHash approximation error plot
    plot_lsh_precision() # Generate LSH retrieval precision plot
    plot_lsh_s_curves() # Generate theoretical LSH probability curves
    plot_parallel_processing_time() # Generate parallel processing time plot
    plot_parallel_speedup() # Generate parallel speedup comparison plot
    plot_parallel_memory() # Generate parallel memory usage plot
    plot_scalability_processing_time() # Generate processing time scalability plot
    plot_scalability_memory() # Generate memory usage scalability plot
    plot_lsh_scalability() # Generate LSH index construction scalability plot

if __name__ == "__main__":
    main() # Generate report figures