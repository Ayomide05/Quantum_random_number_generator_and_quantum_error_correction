import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import Aer
from qiskit_aer.primitives import Sampler
from qiskit.visualization import plot_histogram
from qiskit_aer import AerSimulator
from qiskit_ibm_runtime import QiskitRuntimeService, Sampler as RuntimeSampler, Session
import matplotlib.pyplot as plt


def generate_bitstream_from_sampler(sampler, num_bits):
    """
    Generates a random bitstream using a provided Qiskit Sampler.
    Args: 
        sampler (qiskit.primitives.Sampler or qiskit_ibm_runtime.Sampler): The Sampler to run the job on (can be local simulator or real hardware).
        num_bits (int) : The number of rando bits to generate.
    Returns:
        str: A string of 0's and 1's.
        dict: A dictionary of the measurement counts.
    """
    
    circuit = QuantumCircuit(1, 1)

    # Apply the Hadamard (H) gate to each qubit. A qubit starts in the state |0>. The H-gate transform it into a superposition state
    # giving it a 50% chance of collapsing into a 0 and a 50% chance of collapsing into a 1
    circuit.h(0) 

    circuit.measure(0, 0) #This help measure each qubit and store it's collapsed state (0 or 1) in the corresponding classical bit. The measure function links the quantum bits to the classical bits.
    print(f"Submitting simulator job for {num_bits} shots...")
    # This help run the job on the sampler for num_bits shor and each shot is independent run of the circuit
    job = sampler.run(circuit, shots=num_bits)
    result = job.result()

    counts = result.quasi_dists[0].binary_probabilities()
    
    print(f"[DEBUG] Raw counts objects: {counts}")

    # Use the counts to generate the final bitstream which ensures the final bitstream accurately reflects the experimental outcome.
    prob_zero = counts.get(0, counts.get('0', 0.0))
    prob_one = counts.get(1, counts.get('1', 0.0))

    assert abs(prob_zero + prob_one - 1.0) < 1e-9, "Probabilities do not sum to 1!"

    zeros = int(prob_zero * num_bits)
    ones = int(prob_one * num_bits)
    
    if zeros + ones < num_bits:
        ones = num_bits - zeros

    bit_array = np.array([0] * zeros + [1] * ones)
    np.random.shuffle(bit_array) #Shuffle to mix them up
    bitstring = "".join(map(str, bit_array))

    # Convert counts from probabilities back to shot counts for plotting
    counts_dict = {'0': zeros, '1': ones} 

    return bitstring

def generate_bitstream_direct(sampler, num_bits):
    circuit = QuantumCircuit(1, 1)
    circuit.h(0)
    circuit.measure(0, 0)

    print(f"Submitting job for {num_bits} shots...")
    job = Sampler.run(circuit, shots=num_bits)
    print(f"Job submitted with ID: {job.job_id()}. Waiting for results...")
    result = job.result()
    print("Results received.")
            
    counts = result.quasi_dists[0].binary_probabilities()
    zeros = int(counts.get(0, 0) * num_bits)
    ones = num_bits - zeros

    bit_array = np.array([0] * zeros + [1] * ones)
    np.random.shuffle(bit_array)
    bitstring = "".join(map(str, bit_array))

    return bitstring

  # ---- PLotting Functiom ---
# def plot_comparison(sim_counts, hw_counts=None):
#     """
#     Plots the distribution of 0s and 1s for simulator and hardware results.
#     """ 
#     labels = ['0', '1']
#     sim_values = [sim_counts.get('0', 0), sim_counts.get('1', 0)]

#     x = np.arange(len(labels))
#     width = 0.35

#     fig, ax = plt.subplots(figsize=(10, 7))
#     rects1 = ax.bar(x - width/2, sim_values, width, label='Simulator', color='#6A0DAD')

#     if hw_counts:
#         hw_values = [hw_counts.get('0', 0), hw_counts.get('1', 0)]
#         rects2 = ax.bar(x + width/2, hw_values, width, label='Real Hardware', color='#D4A017')
#         ax.legend()
#         plt.title('Distribution of 0s and 1s: simulator vs. Real Hardware')
#     else:
#         plt.title('Distribution of 0s and 1s: Simulator')

#     ax.set_ylabel('Frequency')
#     ax.set_xlabel('Bit value')
#     ax.set_xticks(x)
#     ax.set_xticklabels(labels)
#     ax.bar_label(rects1, padding=3)
#     if hw_counts:
#         ax.bar_label(rects2, padding=3)

#     fig.tight_layout()
#     plt.show()

if __name__ == "__main__":
    #Set which part of the scripts to run.
    GENERATE_SIMULATOR_DATA = True  #Set to True to generate the simulator file
    GENERATE_HARDWARE_DATA = False #Set to True to generate hardware file
    
    #Set the number of bits for each run.
    NUM_SIM_BITS = 1_000_000         
    NUM_HW_BITS = 20_000

    # --- Run the Simulator Job ---
    if GENERATE_SIMULATOR_DATA:
        print("--- Phase 1A: Generating and Saving Simulator Data ---")
        local_sampler = Sampler()
        sim_bitstring = generate_bitstream_from_sampler(local_sampler, NUM_SIM_BITS)

        # Save the results to a file
        filename = 'simulated_bits.txt'
        with open(filename, 'w') as f:
            f.write(sim_bitstring)
        print(f"\nSUCCESS: Saved {len(sim_bitstring)} simulated bits to {filename}")

    # --- Run the Hardware Job ---
    if GENERATE_HARDWARE_DATA:
        print("\n" + "-"*50 + "\n")
        print("--- Phase 1B: Generating and Saving Hardware Data ---") 
        try:
            service = QiskitRuntimeService()
            backend = service.least_busy(min_num_qubits=5, simulator=False)
            print(f"Selected backend: {backend.name}")

            with Session(backend=backend) as session:
                print("Session opened. Creating RuntimeSampler...")
                hardware_sampler = RuntimeSampler(session=session)

                hw_bitstring = generate_bitstream_direct(hardware_sampler, 8192)
            # Save the results to a file
            filename = 'hardware_bits_raw.txt'
            with open(filename, 'w') as f:
                f.write(hw_bitstring)
            print(f"\nSUCCESS: Saved {len(hw_bitstring)} hardware bits to {filename}")

        except Exception as e:
            print(f"\nAn error occurred while running on hardware: {e}")

    print("\nData generation phase complete.")               



    # print("--- Stage 1: Running on ideal local simulator ---")
    # local_sampler = Sampler()
    # sim_bitstring, sim_counts = generate_bitstream_from_sampler(local_sampler, NUM_BITS_TO_GENERATE)

    # print(f"Generated {len(sim_bitstring)} bits.")
    # print(f"First 100 bits: {sim_bitstring[:100]}")
    # sim_fraction_0 = sim_counts.get('0', 0) / NUM_BITS_TO_GENERATE
    # print(f"Simulator Results -> 0s: {sim_fraction_0:.4f} | 1s: {1-sim_fraction_0: .4f}")

    # plot_comparison(sim_counts)

    # print("\n" + "-"*50 + "\n")

    # run_on_hardware = True

    # if run_on_hardware:
    #     print("--- Stage 2: Running on real quantum hardware ---")
    #     try:
    #         service = QiskitRuntimeService()
    #         backend = service.least_busy(min_num_qubits=5, simulator=False)
    #         print(f"Connecting to backend: {backend.name}")

    #         #Create a sampler that is linked to the real hardware
    #         with Session(service=service, backend=backend) as session:
    #             hardware_sampler = RuntimeSampler(session=session)
    #             hw_bitstring, hw_counts = generate_bitstream_from_sampler(hardware_sampler, NUM_BITS_TO_GENERATE)

    #         print(f"Generated {len(hw_bitstring)} bits from {backend.name}.")
    #         print(f"First 100 bits: {hw_bitstring[:100]}")
    #         hw_fraction_0 = hw_counts.get('0', 0) / NUM_BITS_TO_GENERATE
    #         print(f"Hardware Results -> 0s: {hw_fraction_0:.4f} | 1s: {1-hw_fraction_0:.4f}")

    #         #Plot both results together for comparison
    #         plot_comparison(sim_counts, hw_counts)

    #     except Exception as e:
    #         print(f"An error occurred while running on hardware: {e}")
    #         print("Please ensure you have saved your IBM Quantum API token correctly.")
