import os
import subprocess
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from generate_matrix import generate_and_save_matrices
from verify import verify_results

SIZES = [200, 400, 800, 1200, 1600, 2000]
CORES = [1, 2, 4, 8]
CPP_SOURCE = "src/main.cpp"
CPP_BINARY = "main_mpi_app"

def parse_info_txt(info_path="output/info.txt"):
    time_sec = 0.0
    if os.path.exists(info_path):
        with open(info_path, "r", encoding="utf-8") as f:
            for line in f:
                if "Execution time:" in line:
                    time_sec = float(line.split(": ")[1].split()[0])
    return time_sec

def main():
    os.makedirs("input", exist_ok=True)
    os.makedirs("output", exist_ok=True)

    print("Compiling MPI C++ code...")
    compile_cmd = f"mpicxx -O3 {CPP_SOURCE} -o {CPP_BINARY}"
    result = subprocess.run(compile_cmd, shell=True, capture_output=True, text=True)
    
    if result.returncode != 0:
        print("Compilation error:")
        print(result.stderr)
        return
        
    print("Compilation completed!")

    results = []
    print(f"\n{'Size':<6} | {'Cores':<5} | {'Time (sec)':<12} | {'Speedup':<10} | {'Status':<6}")
    print("-" * 50)

    t1_times = {}

    for size in SIZES:
        generate_and_save_matrices(size, base_path="input")
        
        for cores in CORES:
            run_cmd = f"mpirun -np {cores} ./{CPP_BINARY}"
            subprocess.run(run_cmd, shell=True, check=True, capture_output=True)
            
            is_valid, max_error = verify_results(input_dir="input", output_dir="output")
            time_sec = parse_info_txt()
            status = "PASS" if is_valid else "FAIL"
            
            if cores == 1:
                t1_times[size] = time_sec
                speedup = 1.0
            else:
                speedup = t1_times[size] / time_sec if time_sec > 0 else 0.0
                
            print(f"{size:<6} | {cores:<5} | {time_sec:<12.4f} | {speedup:<10.2f} | {status:<6}")

            results.append({
                "Size": size, "Cores": cores, "Time": time_sec, "Speedup": speedup, "Verified": status
            })
        
    with open("output/experiments.txt", "w", encoding="utf-8") as f:
        f.write("Size | Cores | Time (sec) | Speedup | Verified\n")
        f.write("-" * 60 + "\n")
        for r in results:
            f.write(f"{r['Size']} | {r['Cores']} | {r['Time']:.4f} | {r['Speedup']:.2f} | {r['Verified']}\n")
        
    print("\nExperiments completed!")

if __name__ == "__main__":
    main()
