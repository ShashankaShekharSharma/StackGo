import cirq
import numpy as np
import matplotlib.pyplot as plt

class QuantumTeleportationVisualizer:
    def __init__(self):
        self.simulator = cirq.Simulator()
        self.message_qubit = cirq.LineQubit(0)
        self.alice_qubit = cirq.LineQubit(1)
        self.bob_qubit = cirq.LineQubit(2)
        
    def create_teleportation_circuit(self) -> cirq.Circuit:
        """Creates the quantum teleportation circuit."""
        circuit = cirq.Circuit()
        
        # Prepare random state
        theta, phi = np.random.random() * np.pi, np.random.random() * 2 * np.pi
        circuit.append([
            cirq.ry(rads=theta)(self.message_qubit),
            cirq.rz(rads=phi)(self.message_qubit)
        ])
        
        # Create Bell pair
        circuit.append([
            cirq.H(self.alice_qubit),
            cirq.CNOT(self.alice_qubit, self.bob_qubit)
        ])
        
        # Alice's operations
        circuit.append([
            cirq.CNOT(self.message_qubit, self.alice_qubit),
            cirq.H(self.message_qubit)
        ])
        
        # Measurements
        circuit.append([
            cirq.measure(self.message_qubit, key='m'),
            cirq.measure(self.alice_qubit, key='a')
        ])
        
        return circuit

    def run_simulation(self, repetitions: int = 1000):
        """Runs the quantum teleportation simulation multiple times."""
        circuit = self.create_teleportation_circuit()
        results = self.simulator.run(circuit, repetitions=repetitions)
        return results

    def plot_circuit(self, save_path: str = 'teleportation_circuit.txt'):
        """Saves the quantum circuit diagram as text."""
        circuit = self.create_teleportation_circuit()
        print("Circuit:")
        print(circuit)
        
        # Save circuit diagram as text
        with open(save_path, 'w') as f:
            f.write(str(circuit))

    def plot_measurement_distributions(self, results, save_path: str = 'measurement_dist.png'):
        """Plots the measurement result distributions."""
        measurements = results.measurements
        
        plt.figure(figsize=(12, 5))
        
        # Plot measurement results for both qubits
        plt.subplot(1, 2, 1)
        counts_m = np.bincount(measurements['m'].flatten(), minlength=2)
        probabilities_m = counts_m / len(measurements['m'])
        plt.bar(['|0⟩', '|1⟩'], probabilities_m)
        plt.title("Message Qubit Measurements")
        plt.ylabel("Probability")
        
        plt.subplot(1, 2, 2)
        counts_a = np.bincount(measurements['a'].flatten(), minlength=2)
        probabilities_a = counts_a / len(measurements['a'])
        plt.bar(['|0⟩', '|1⟩'], probabilities_a)
        plt.title("Alice's Qubit Measurements")
        plt.ylabel("Probability")
        
        plt.tight_layout()
        plt.savefig(save_path)
        plt.close()

    def analyze_results(self, results):
        """Analyzes and prints detailed measurement results."""
        measurements = results.measurements
        
        # Calculate statistics for message qubit
        m_counts = np.bincount(measurements['m'].flatten(), minlength=2)
        m_probs = m_counts / len(measurements['m'])
        
        # Calculate statistics for Alice's qubit
        a_counts = np.bincount(measurements['a'].flatten(), minlength=2)
        a_probs = a_counts / len(measurements['a'])
        
        # Print analysis
        print("\nMeasurement Analysis:")
        print("\nMessage Qubit:")
        print(f"P(|0⟩) = {m_probs[0]:.3f}")
        print(f"P(|1⟩) = {m_probs[1]:.3f}")
        
        print("\nAlice's Qubit:")
        print(f"P(|0⟩) = {a_probs[0]:.3f}")
        print(f"P(|1⟩) = {a_probs[1]:.3f}")
        
        # Calculate correlations
        correlations = np.zeros((2, 2))
        for m, a in zip(measurements['m'].flatten(), measurements['a'].flatten()):
            correlations[m, a] += 1
        correlations /= len(measurements['m'])
        
        print("\nCorrelations (Message, Alice):")
        print("P(0,0):", correlations[0,0])
        print("P(0,1):", correlations[0,1])
        print("P(1,0):", correlations[1,0])
        print("P(1,1):", correlations[1,1])

def main():
    # Set random seed for reproducibility
    np.random.seed(42)
    
    # Create visualizer
    visualizer = QuantumTeleportationVisualizer()
    
    # Run simulation
    results = visualizer.run_simulation(repetitions=1000)
    
    # Generate visualizations
    visualizer.plot_circuit()
    visualizer.plot_measurement_distributions(results)
    
    # Analyze and print results
    visualizer.analyze_results(results)

if __name__ == "__main__":
    main()
