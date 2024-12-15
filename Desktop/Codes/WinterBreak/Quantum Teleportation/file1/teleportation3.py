import cirq
import numpy as np
import os
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

class QuantumTeleportationSimulation:
    """
    Simulates quantum teleportation and plots the results.
    """

    def __init__(self, simulator):
        """
        Initializes the simulation with a given simulator.

        Args:
            simulator (cirq.Simulator): The simulator to use for the simulation.
        """
        self.simulator = simulator
        self.bell_states = {
            0: cirq.KET_ZERO,
            1: cirq.KET_ONE,
            2: cirq.KET_PLUS,
            3: cirq.KET_MINUS
        }

    def create_teleportation_circuit(self, theta, phi):
        """
        Creates a quantum teleportation circuit with the given parameters.

        Args:
            theta (float): The angle for the Ry gate.
            phi (float): The angle for the Rz gate.

        Returns:
            cirq.Circuit: The created circuit.
        """
        circuit = cirq.Circuit()
        q0, q1, q2 = cirq.LineQubit.range(3)
        circuit.append([cirq.ry(theta)(q0), cirq.rz(phi)(q0)])
        circuit.append([cirq.H(q1), cirq.CNOT(q1, q2)])
        circuit.append([cirq.CNOT(q0, q1), cirq.H(q0), cirq.measure(q0, key='m_0')])
        circuit.append(cirq.measure(q1, key='m_1'))
        circuit.append(cirq.X(q2).controlled_by(q1))
        circuit.append(cirq.Z(q2).controlled_by(q0))
        return circuit

    def plot_measurements(self, results, save_path):
        """
        Plots the measurement results.

        Args:
            results (cirq.Result): The results to plot.
            save_path (str): The path to save the plot.
        """
        fig, ax = plt.subplots()
        measurements_0 = [int(result) for result in results.measurements['m_0']]
        measurements_1 = [int(result) for result in results.measurements['m_1']]
        ax.hist([measurements_0, measurements_1], bins=[-0.5, 0.5, 1.5], label=['m_0', 'm_1'], alpha=0.5)
        ax.set_xticks([0, 1])
        ax.set_xticklabels(['0', '1'])
        ax.set_xlabel('Measurement Outcome')
        ax.set_ylabel('Frequency')
        ax.legend()
        plt.title('Measurement Results')
        plt.savefig(save_path)
        plt.close(fig)

    def plot_bloch_sphere(self, states, filename):
        """
        Plots the Bloch sphere representation of the given states.

        Args:
            states (list): The states to plot.
            filename (str): The path to save the plot.
        """
        if isinstance(states, np.ndarray):
            states = [state for state in states]
        elif not isinstance(states[0], (list, np.ndarray)):
            states = [states]

        fig, axes = plt.subplots(1, len(states), subplot_kw={'projection': '3d'}, figsize=(5 * len(states), 5))
        if len(states) == 1:
            axes = [axes]
        for ax, state in zip(axes, states):
            x, y, z = state
            u, v = np.mgrid[0:2*np.pi:30j, 0:np.pi:20j]
            x_sphere = np.cos(u)*np.sin(v)
            y_sphere = np.sin(u)*np.sin(v)
            z_sphere = np.cos(v)
            ax.plot_surface(x_sphere, y_sphere, z_sphere, color='gray', alpha=0.2)
            ax.quiver(0, 0, 0, x, y, z, color='r', linewidth=2, arrow_length_ratio=0.3)
            ax.set_xlabel('X')
            ax.set_ylabel('Y')
            ax.set_zlabel('Z')
            ax.set_xlim(-1, 1)
            ax.set_ylim(-1, 1)
            ax.set_zlim(-1, 1)
        plt.savefig(filename)
        plt.close(fig)

    def plot_bunching_plots(self, circuit, initial_state_path, final_state_path):
        """
        Plots the initial and final states of the circuit.

        Args:
            circuit (cirq.Circuit): The circuit to plot.
            initial_state_path (str): The path to save the initial state plot.
            final_state_path (str): The path to save the final state plot.
        """
        initial_state = np.zeros(3)
        self.plot_bloch_sphere([initial_state], filename=initial_state_path)
        final_results = self.simulator.simulate(circuit)
        final_state_vector = final_results.final_state_vector
        bloch_vectors = [cirq.bloch_vector_from_state_vector(final_state_vector, idx) for idx in range(3)]
        self.plot_bloch_sphere(bloch_vectors, filename=final_state_path)

    def simulate_and_plot_circuit(self, repetitions=1000, save_path='teleportation_results.png', **kwargs):
        """
        Simulates the quantum teleportation circuit and plots the results.

        Args:
            repetitions (int): The number of repetitions for the simulation. Defaults to 1000.
            save_path (str): The path to save the results plot. Defaults to 'teleportation_results.png'.
        """
        theta = np.random.random() * np.pi
        phi = np.random.random() * 2 * np.pi
        circuit = self.create_teleportation_circuit(theta, phi)
        results = self.simulator.run(circuit, repetitions=repetitions)
        with open("circuit_diagram.txt", 'w') as f:
            f.write(circuit.to_text_diagram(qubit_order=[cirq.LineQubit(0), cirq.LineQubit(1), cirq.LineQubit(2)], transpose=False))
        self.plot_measurements(results, save_path)
        self.plot_bunching_plots(circuit,
                                 f"{os.path.splitext(save_path)[0]}_initial_state.png",
                                 f"{os.path.splitext(save_path)[0]}_final_state.png")

if __name__ == "__main__":
    simulator = cirq.Simulator()
    teleportation = QuantumTeleportationSimulation(simulator)
    teleportation.simulate_and_plot_circuit()
