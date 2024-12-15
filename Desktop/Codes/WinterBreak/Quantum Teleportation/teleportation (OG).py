

!pip install qiskit matplotlib
!pip install qiskit-aer

from qiskit_aer import Aer
print(Aer.backends())

"""#3"""

import sys
from qiskit import QuantumCircuit, transpile
from qiskit_aer import Aer

def quantum_teleportation(initial_state='plus'):
    circuit = QuantumCircuit(3, 3)

    if initial_state == 'plus':
        circuit.h(0)
    elif initial_state == 'zero':
        pass
    elif initial_state == 'one':
        circuit.x(0)
    else:
        raise ValueError("Invalid initial state. Choose 'plus', 'zero', or 'one'.")

    circuit.h(1)
    circuit.cx(1, 2)

    circuit.cx(0, 1)
    circuit.h(0)

    circuit.measure(0, 0)
    circuit.measure(1, 1)


    circuit.x(2).c_if(circuit.clbits[1], 1)
    circuit.z(2).c_if(circuit.clbits[0], 1)


    circuit.measure(2, 2)

    return circuit

def simulate_circuit(circuit, shots=1024):
    simulator = Aer.get_backend('qasm_simulator')

    transpiled_circuit = transpile(circuit, simulator)

    result = simulator.run(transpiled_circuit, shots=shots).result()
    counts = result.get_counts(circuit)

    print("Measurement Results:", counts)

def main():
    initial_states = ['zero', 'one', 'plus']

    for state in initial_states:
        print(f"\n--- Quantum Teleportation with Initial State: {state} ---")
        teleportation_circuit = quantum_teleportation(initial_state=state)
        print("Quantum Circuit:")
        print(teleportation_circuit.draw('text'))

        simulate_circuit(teleportation_circuit)

if __name__ == "__main__":
    main()

