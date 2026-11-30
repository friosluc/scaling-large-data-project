
import time # Measure execution times
import pandas as pd # Store and export experimental results
import multiprocessing as mp # Detect available logical CPUs
import psutil # Measure process and system memory usage
import threading # Monitor memory usage during processing

from pathlib import Path # Manage output file paths
from src.data import load_poj104 # Load the original POJ-104 dataset
from src.minhash import make_hash_params # Generate MinHash parameters
from src.parallel import process_parallel # Execute parallel program processing
from src.lsh import build_lsh_index # Build the LSH index
from experiments.parallel_evaluation import monitor_memory # Reuse the memory monitoring function

def expand_dataset(codes, scale_factor):
    # Preserve the original programs
    expanded_codes = list(codes) # Create a copy of the original list of programs

    # Generate synthetic variants of the original programs
    for variant in range(1, scale_factor): # Iterate over the required synthetic variants
        for program_id, code in enumerate(codes): # Iterate over the original programs
            synthetic_code = f'{code}\n"synthetic_{program_id}_{variant}"' # Append a unique synthetic marker
            expanded_codes.append(synthetic_code) # Add the synthetic program to the expanded dataset

    return expanded_codes # Return the original and synthetic programs

def main():
    # Load the original POJ-104 dataset
    df = load_poj104() # Load the complete original dataset
    codes = df["code"].tolist() # Extract the source code of each program

    # Generate reproducible MinHash parameters
    a, b = make_hash_params(256, seed=42) # Generate parameters for 256 hash functions

    # Define dataset scaling factors and worker configurations
    scale_factors = [1, 2, 5, 10, 20] # Define the dataset expansion factors
    worker_counts = [8, mp.cpu_count()] # Compare eight workers against all available logical CPUs

    print("Original programs:", len(codes)) # Print the original dataset size
    print("MinHash functions:", len(a)) # Print the number of hash functions
    print("Scale factors:", scale_factors) # Print the dataset scaling configurations
    print("Worker configurations:", worker_counts) # Print the worker configurations

    # Store scalability evaluation results
    results = [] # Store parallel processing results
    results_dir = Path("experiments/results") # Define the results directory
    results_dir.mkdir(parents=True, exist_ok=True) # Create the results directory if needed
    lsh_results = [] # Store LSH scalability results

    # Evaluate progressively larger datasets
    for scale_factor in scale_factors: # Iterate over the dataset scaling factors

        expanded_codes = expand_dataset(codes, scale_factor) # Generate the expanded dataset
        n_programs = len(expanded_codes) # Calculate the total number of programs

        print(f"\nDataset Scale: {scale_factor}x") # Print the current scaling factor
        print("Total programs:", n_programs) # Print the expanded dataset size

        # Evaluate parallel processing for the current dataset size
        for n_workers in worker_counts: # Iterate over the worker configurations

            print(f"\nParallel Processing - {n_workers} workers") # Print the current worker configuration

            # Initialize memory monitoring
            process = psutil.Process() # Identify the current Python process
            memory_samples = [] # Store sampled memory measurements
            stop_event = threading.Event() # Create an event to stop memory monitoring

            monitor = threading.Thread(target=monitor_memory, # Create the memory monitoring thread
                                       args=(process, stop_event, memory_samples)) # Pass the monitoring arguments
            monitor.start() # Start monitoring memory usage

            start_time = time.perf_counter() # Record the starting time

            try: # Execute parallel processing while monitoring memory
                signatures = process_parallel(expanded_codes, a, b, n_workers) # Generate MinHash signatures in parallel
                processing_time = time.perf_counter() - start_time # Calculate total parallel processing time
            finally: # Ensure memory monitoring stops even if an error occurs
                stop_event.set() # Signal the monitoring thread to stop
                monitor.join() # Wait for the monitoring thread to finish

            peak_memory = max(memory_samples) # Retrieve the maximum sampled aggregate RSS
            throughput = n_programs / processing_time # Calculate the number of programs processed per second

            print("Signatures shape:", signatures.shape) # Print the signature matrix dimensions
            print("Processing time (s):", round(processing_time, 4)) # Print the total processing time
            print("Throughput (programs/s):", round(throughput, 2)) # Print the processing throughput
            print("Peak sampled RSS (MiB):", round(peak_memory, 2)) # Print the maximum sampled memory usage
            print("Signature matrix size (MiB):", round(signatures.nbytes / (1024 ** 2), 2)) # Print the signature matrix size

            # Store parallel scalability results
            results.append({"scale_factor": scale_factor, # Store the dataset scaling factor
                            "n_programs": n_programs, # Store the total number of programs
                            "n_workers": n_workers, # Store the number of workers
                            "n_hashes": len(a), # Store the number of MinHash functions
                            "processing_time_s": processing_time, # Store the total processing time
                            "throughput_programs_s": throughput, # Store the processing throughput
                            "peak_sampled_rss_mib": peak_memory, # Store the maximum sampled aggregate RSS
                            "signature_size_mib": signatures.nbytes / (1024 ** 2)}) # Store the signature matrix size

            # Save results after each completed configuration
            pd.DataFrame(results).to_csv(results_dir / "scalability_evaluation.csv", index=False) # Export parallel processing results

            # Release signatures unless needed for LSH construction
            if n_workers != worker_counts[-1]: # Check whether this is not the final worker configuration
                del signatures # Release the current signature matrix

        # Estimate memory requirements from the original dataset
        if lsh_results: # Check whether previous LSH measurements are available

            estimated_memory = lsh_results[0]["lsh_memory_increase_mib"] * scale_factor # Estimate the LSH memory increase using the original dataset measurement
            available_memory = psutil.virtual_memory().available / (1024 ** 2) # Retrieve available system memory in MiB

            print("Estimated LSH memory (MiB):", round(estimated_memory, 2)) # Print the estimated LSH memory requirements
            print("Available memory (MiB):", round(available_memory, 2)) # Print the available system memory

            if estimated_memory >= available_memory: # Check whether estimated memory requirements exceed available memory
                print("Skipping LSH construction: insufficient estimated memory") # Report that LSH construction will be skipped

                del signatures # Release the signature matrix
                del expanded_codes # Release the expanded dataset
                continue # Proceed to the next dataset scaling factor

        # Measure LSH index construction performance
        print("\nLSH Index Construction") # Indicate the beginning of LSH index construction

        memory_before_lsh = process.memory_info().rss / (1024 ** 2) # Measure process RSS before building the LSH index

        start_time = time.perf_counter() # Record the starting time

        lsh_index = build_lsh_index(signatures, n_bands=64, rows_per_band=2) # Build the LSH index using the selected banding configuration

        lsh_build_time = time.perf_counter() - start_time # Calculate the LSH index construction time

        memory_after_lsh = process.memory_info().rss / (1024 ** 2) # Measure process RSS after building the LSH index
        lsh_memory_increase = memory_after_lsh - memory_before_lsh # Calculate the observed increase in process RSS

        print("LSH build time (s):", round(lsh_build_time, 4)) # Print the LSH index construction time
        print("LSH memory increase (MiB):", round(lsh_memory_increase, 2)) # Print the observed RSS increase
        print("Total buckets:", len(lsh_index["buckets"])) # Print the total number of LSH buckets

        # Store LSH index construction results
        lsh_results.append({"scale_factor": scale_factor, # Store the dataset scaling factor
                            "n_programs": n_programs, # Store the total number of programs
                            "n_bands": 64, # Store the number of LSH bands
                            "rows_per_band": 2, # Store the number of rows per band
                            "lsh_build_time_s": lsh_build_time, # Store the LSH index construction time
                            "total_buckets": len(lsh_index["buckets"]), # Store the total number of LSH buckets
                            "total_bucket_entries": sum(len(entries) for entries in lsh_index["buckets"].values()), # Store the total number of bucket entries
                            "memory_before_lsh_mib": memory_before_lsh, # Store process RSS before LSH construction
                            "memory_after_lsh_mib": memory_after_lsh, # Store process RSS after LSH construction
                            "lsh_memory_increase_mib": lsh_memory_increase}) # Store the observed RSS increase

        # Save LSH results after each completed dataset size
        pd.DataFrame(lsh_results).to_csv(results_dir / "lsh_scalability_evaluation.csv", index=False) # Export LSH scalability results

        # Release resources before processing the next dataset size
        del lsh_index # Release the LSH index
        del signatures # Release the signature matrix
        del expanded_codes # Release the expanded dataset

if __name__ == "__main__": # Prevent unintended execution when creating worker processes
    main() # Execute the scalability experiment
