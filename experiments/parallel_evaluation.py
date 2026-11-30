import time
import numpy as np
import pandas as pd
import multiprocessing as mp
import psutil
import threading

from pathlib import Path
from src.data import load_poj104
from src.minhash import make_hash_params
from src.parallel import process_sequential, process_parallel

def monitor_memory(process, stop_event, memory_samples):
    # Monitor memory usage of the parent process and its workers
    while not stop_event.is_set():
        total_memory = process.memory_info().rss

        for child in process.children(recursive=True):
            try:
                total_memory += child.memory_info().rss
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        # Store total memory usage in MiB
        memory_samples.append(total_memory / (1024 ** 2))

        # Wait 100 ms before taking the next measurement
        stop_event.wait(0.1)

def main():
    # Load the dataset
    df = load_poj104()
    codes = df['code'].tolist() # Extract the code column as a list of programs

    # Generate hash parameters for MinHash
    a, b = make_hash_params(256, seed=42) # Generate hash parameters for MinHash

    # define workers
    worker_counts = [1, 2, 4, 8, 12, 20] # Define different numbers of workers to evaluate parallel performance

    print("Total programs:", len(codes))
    print("MinHash functions:", len(a))
    print("Available logical CPUs:", mp.cpu_count())
    print("Worker configurations:", worker_counts)

    # Measure sequential processing performance
    print("\nSequential Processing")

    process = psutil.Process()
    memory_samples = []
    stop_event = threading.Event()

    # Start memory monitoring
    monitor = threading.Thread(target=monitor_memory,
                               args=(process, stop_event, memory_samples))
    monitor.start()

    start_time = time.perf_counter()

    try:
        sequential_signatures = process_sequential(codes, a, b)
        sequential_time = time.perf_counter() - start_time
    finally:
        # Stop memory monitoring
        stop_event.set()
        monitor.join()

    sequential_peak_memory = max(memory_samples)
    sequential_throughput = len(codes) / sequential_time

    print("Signatures shape:", sequential_signatures.shape)
    print("Total processing time (s):", round(sequential_time, 4))
    print("Throughput (programs/s):", round(sequential_throughput, 2))
    print("Peak sampled RSS (MiB):", round(sequential_peak_memory, 2))

    # Evaluate parallel processing with different worker counts
        # Store sequential baseline results
    results = [{"execution": "sequential",
                "n_workers": 1,
                "n_programs": len(codes),
                "n_hashes": len(a),
                "processing_time_s": sequential_time,
                "throughput_programs_s": sequential_throughput,
                "speedup": 1.0,
                "efficiency_pct": 100.0,
                "peak_sampled_rss_mib": sequential_peak_memory,
                "signatures_match": True}]
    for n_workers in worker_counts:
        print(f"\nParallel Processing - {n_workers} workers")

        # Initialize memory monitoring for the current configuration
        memory_samples = []
        stop_event = threading.Event()

        monitor = threading.Thread(target=monitor_memory,
                                   args=(process, stop_event, memory_samples))
        monitor.start()

        start_time = time.perf_counter()

        try:
            parallel_signatures = process_parallel(codes, a, b, n_workers)
            parallel_time = time.perf_counter() - start_time
        finally:
            # Stop memory monitoring
            stop_event.set()
            monitor.join()

        parallel_peak_memory = max(memory_samples)
        # Calculate parallel performance metrics
        throughput = len(codes) / parallel_time
        speedup = sequential_time / parallel_time
        efficiency = speedup / n_workers

        # Verify that parallel and sequential signatures are identical
        signatures_match = np.array_equal(sequential_signatures, parallel_signatures)

        print("Signatures match:", signatures_match)

        if not signatures_match:
            raise ValueError("Parallel and sequential signatures do not match")

        print("Signatures shape:", parallel_signatures.shape)
        print("Total processing time (s):", round(parallel_time, 4))
        print("Throughput (programs/s):", round(throughput, 2))
        print("Speedup:", round(speedup, 4), "x")
        print("Parallel efficiency (%):", round(efficiency * 100, 2))
        print("Peak sampled RSS (MiB):", round(parallel_peak_memory, 2))
        # Store parallel processing results
        results.append({"execution": "parallel",
                        "n_workers": n_workers,
                        "n_programs": len(codes),
                        "n_hashes": len(a),
                        "processing_time_s": parallel_time,
                        "throughput_programs_s": throughput,
                        "speedup": speedup,
                        "efficiency_pct": efficiency * 100,
                        "peak_sampled_rss_mib": parallel_peak_memory,
                        "signatures_match": signatures_match})

        # Release parallel signatures before the next execution
        del parallel_signatures
    
    # Save parallel processing evaluation results
    results_df = pd.DataFrame(results)

    output = Path("experiments/results/parallel_evaluation.csv")
    output.parent.mkdir(parents=True, exist_ok=True)

    results_df.to_csv(output, index=False)

    print("\nResults saved to:", output)

if __name__ == "__main__":
    main()