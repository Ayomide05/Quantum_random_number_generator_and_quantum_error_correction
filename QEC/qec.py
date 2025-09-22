from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit.visualization import plot_histogram
import matplotlib.pyplot as plt

# Set the location of the error: Options (0, 1, 2 or None)
error_location = 2

# --- Build the full error correction circuit ---
# We are going to be using 5 qubits and 3 classical bits (2 for the syndrome, 1 for the final result)
circuit = QuantumCircuit(5, 3)

# Prepare the initial state |1> on the first qubit (q0)
circuit.x(0)
circuit.barrier()

# Encode the state (q0 -> q0, q1, q2)
circuit.cx(0, 1)
circuit.cx(0, 2)
circuit.barrier()

# Introduce an error at the chosen location
if error_location is not None:
    circuit.x(error_location)
    print(f"--- simulating an error on qubit {error_location} ---")
else:
    circuit.barrier()

# Detect the error (syndrome measurement onto q3, q4)
circuit.cx(0, 3)
circuit.cx(1, 3)
circuit.cx(1, 4)
circuit.cx(2, 4)
circuit.measure([3, 4], [0, 1]) # Measure syndrome into classical bits 0 and 1
circuit.barrier()

print("Full Detection Circuit:")
print(circuit)

# Correct the error
with circuit.if_test((circuit.cregs[0], 1)):
    circuit.x(0) # if syndrome is '01'(decimal 1), flip q0
with circuit.if_test((circuit.cregs[0], 2)):
    circuit.x(2)  # if syndrome is '10' (decimal 2), flip q2
with circuit.if_test((circuit.cregs[0], 3)):
    circuit.x(1)  # if syndrome is '11' (decimal 3), flip q1
circuit.barrier()

# Decode the state to get the information back onto q0
circuit.cx(0, 2)
circuit.cx(0, 1)
circuit.barrier()

# Measure the data qubit to see if we recovered the state
circuit.measure(0, 2)  # Measure q0 into classical bit 2

# --- Simulate the circuit ---
simulator = AerSimulator()
transpiled_circuit = transpile(circuit, simulator)
job = simulator.run(transpiled_circuit, shots=1024)
result = job.result()
counts = result.get_counts()

print("\nFinal Measurement Results:")
print(counts)

# --- Visulaize the Results ---
plot_histogram(counts, title=f"Final State After Correction (Error on q{error_location})")
plt.show()