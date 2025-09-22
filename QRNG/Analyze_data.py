import numpy as np
import matplotlib.pyplot as plt
import math
from scipy.special import erfc, gammaincc

def plot_distribution(bits, filename_prefix):
    """Creates and saves a bar chart of the 0s and 1s distribution."""
    print("Plotting bit distribution...")
    counts = {'0': bits.count('0'), '1': bits.count('1')}
    plt.figure(figsize=(8, 6))
    plt.bar(counts.keys(), counts.values(), color=['#6A0DAD', '#D4A017'])
    plt.title(f"Distribution of 0s and 1s for {len(bits)} bits")
    plt.xlabel('Bit Value')
    plt.ylabel('Frequency')
    savename = f"{filename_prefix}_distribution.png"
    plt.savefig(savename, dpi=300)
    print(f"Saved plot to {savename}")
    plt.close()

def plot_random_walk(bits, filename_prefix):
    """Creates and saves a 2D random walk plot."""
    print("Plotting 2D random walk...")
    bits_to_plot = [int(b) for b in bits[:50000]]
    x, y = 0, 0
    coords = [[x, y]]
    for bit in bits_to_plot:
        if bit == 0: x += 1
        else: y += 1
        coords.append([x, y])
    coords = np.array(coords)
    plt.figure(figsize=(10, 10))
    plt.plot(coords[:, 0], coords[:, 1], color='navy', alpha=0.8)
    plt.plot(0, 0, 'go', markersize=10, label='Start')
    plt.plot(0, 0, 'ro', markersize=10, label='End')
    plt.title('2D Random Walk from Bitstream')
    plt.xlabel('Steps Right (0s)')
    plt.ylabel('Steps Up (1s)')
    plt.legend()
    plt.grid(True)
    savename = f"{filename_prefix}_random_walk.png"
    plt.savefig(savename, dpi=300)
    print(f"Saved plot to {savename}")
    plt.close()

def plot_autocorrelation(bits, filename_prefix):
    """Creates and saves an autocorrelation plot."""
    print("Plotting autocorrelation...")
    signal = [1 if b == '1' else -1 for b in bits[:50000]]
    plt.figure(figsize=(12, 6))
    plt.acorr(signal, maxlags=100, usevlines=False, color='crimson')
    plt.title('Autocorrelation of Bitstream')
    plt.xlabel('lag')
    plt.ylabel('Autocorrelation')
    plt.grid(True)
    plt.ylim(-0.1, 1.1) # For lags > 0 autocorrelation should be very close to zero
    plt.axhline(0, color='black', linestyle='--', linewidth=0.5)
    savename = f"{filename_prefix}_autocorrelation.png"
    plt.savefig(savename, dpi=300)
    print(f"Saved plot to {savename}")
    plt.close()

def run_frequency_test(bitstring):
    print("\n--- Running Custom NIST Test Suite ---")
    n = len(bitstring)
    s = np.array([1 if b == '1' else -1 for b in bitstring])
    s_obs = abs(np.sum(s))
    p_value = erfc(s_obs / (math.sqrt(2 * n)))
    passed = p_value >= 0.01
    status = "PASSED" if passed else "FAILED"
    print(f"1. Frequency Test:      p_value = {p_value:.6}  ({status})")

def run_block_frequency_test(bitstring, block_size=10000):
    n = len(bitstring)
    num_blocks = n // block_size
    if num_blocks == 0:
        print(f"2. Block Frequency Test:    (SKIPPED - Not enough data for block size {block_size})")
        return
    proportions = np.array([bitstring[i*block_size:(i+1)*block_size].count('1')/block_size for i in range(num_blocks)])
    chi_squared = 4 * block_size * np.sum((proportions - 0.5)**2)
    p_value = gammaincc(num_blocks / 2, chi_squared / 2)
    passed =  p_value >= 0.01
    status = "PASSED" if passed else "FAILED"
    print(f"2. Block Frequency Test:   p_value = {p_value:.6f}  ({status})")

def run_runs_test(bitstring):
    n = len(bitstring)
    pi = bitstring.count('1') / n
    tau = 2 / math.sqrt(n)
    if abs(pi - 0.5) >= tau:
        print(f"3. Runs Test:   (SKIPPED - Prerequisite Frequency Test Failed)")
        return
    v_n_obs = 1 + sum(bitstring[i] != bitstring[i-1] for i in range(1, n))
    numerator = abs(v_n_obs - 2 * n * pi * (1 - pi))
    denominator = 2 * math.sqrt(2 * n) * pi * (1 - pi)
    p_value = erfc(numerator / denominator)
    passed = p_value >= 0.01
    status = "PASSED" if passed else "FAILED"
    print(f"3. Runs Test:         p-value = {p_value:.6f}  ({status})")

def run_longest_run_test(bitstring, block_size=10000):
    n = len(bitstring)
    num_blocks = n // block_size
    if num_blocks < 128:
        print(f"4. Longest Run Test:    (SKIPPED - Not enough data for block size {block_size})")
        return
    pi = [0.2148, 0.3672, 0.2305, 0.1875]
    K = 3
    run_counts = np.zeros(K + 1)
    for i in range(num_blocks):
        block = bitstring[i * block_size: (i + 1)*block_size]
        max_run = 0
        current_run = 0
        for bit in block:
            if bit == '1':
                current_run += 1
            else:
                max_run = max(max_run, current_run)
                current_run = 0
        max_run = max(max_run, current_run)
        if max_run <= 10:
            run_counts[0] += 1
        elif max_run == 11:
            run_counts[1] += 1
        elif max_run == 12:
            run_counts[2] += 1
        else:
            run_counts[3] += 1
    chi_squared = np.sum(((run_counts - num_blocks * np.array(pi))**2) / (num_blocks * np.array(pi))) 
    p_value = gammaincc(K / 2, chi_squared / 2)
    passed = p_value >= 0.01
    status = "PASSED" if passed else "FAILED"     
    print(f"4. Longest Run Test:   p-value = {p_value:.6f}  ({status})")

def run_cumulative_sums_test(bitstring):
    n = len(bitstring)
    s = [1 if b == '1' else -1 for b in bitstring] 
    cumsum = np.cumsum(s)
    z = np.max(np.abs(cumsum))
    p_value = 1.0
    term1 = sum([math.erf(( (4*k+1)*z )/(math.sqrt(2*n))) - math.erf(( (4*k-1)*z )/(math.sqrt(2*n))) for k in range(int(math.floor((-n/z+1)/4)), int(math.floor((n/z-1)/4)) + 1)])
    term2 = sum([math.erf(( (4*k+3)*z )/(math.sqrt(2*n))) - math.erf(( (4*k+1)*z )/(math.sqrt(2*n))) for k in range(int(math.floor((-n/z-3)/4)), int(math.floor((n/z-1)/4)) + 1)])  
    p_value -= term1 - term2
    passed = p_value >= 0.01
    status = "PASSED" if passed else "FAILED"
    print(f"5. Cumulative Sums Test:  p-value = {p_value:.6f}  {status})")

def run_approximate_entropy_test(bitstring, m=10):
    n = len(bitstring)

    def phi(m_val):
        # Create overlapping blocks
        blocks = [bitstring[i:i+m_val] for i in range(n - m_val + 1)]  
        # Count frequencies of each unique block
        counts = np.unique(blocks, return_counts=True)[1]
        # Calculate Proportions
        proportions = counts / len(blocks)
        #Calulate phi according to the formula
        return np.sum(proportions * np.log(proportions))
    
    phi_m = phi(m)
    phi_m_plus_1 = phi(m + 1)

    apen = phi_m - phi_m_plus_1
    chi_squared = 2 * n * (math.log(2) - apen)
    p_value = gammaincc(2**(m-1), chi_squared / 2)
    passed = p_value >= 0.01
    status = "PASSED" if passed else "FAILED"
    print(f"6. Approx. Entropy Test:  p-value = {p_value:.6f}  ({status})")
    
if __name__ == "__main__":
    
    filename = 'simulated_bits.txt'
    print(f"--- Starting Full Analysis for {filename} ---")
    try:
        with open(filename, 'r') as f:
            bitstring = f.read()
        print(f"Successfully loaded {len(bitstring)} bits.")
    except FileNotFoundError:
        print(f"ERROR: The file '{filename}' was not found.")
        exit()

    # --- Generate and Save Plots ---
    plot_distribution(bitstring, "simulated")
    plot_random_walk(bitstring, "simulated")
    plot_autocorrelation(bitstring, "simulated")
    
    run_frequency_test(bitstring)
    run_block_frequency_test(bitstring)
    run_runs_test(bitstring)
    run_longest_run_test(bitstring)
    run_cumulative_sums_test(bitstring)
    run_approximate_entropy_test(bitstring)
   
    print("\n--- Analysis Complete ---")   