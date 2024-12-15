import cirq
import numpy as np
import sympy
from fractions import Fraction
import math
from typing import Optional, Tuple
import random

class QuantumFactorer:
    def __init__(self, max_qubits: int = 50):
        self.max_qubits = max_qubits
        self._init_lookup_tables()

    def _init_lookup_tables(self):
        """Initialize lookup tables for optimization"""
        self.small_primes = [p for p in range(2, 1000) if sympy.isprime(p)]
        self.prime_products = set()
        for i in range(len(self.small_primes)):
            for j in range(i, len(self.small_primes)):
                self.prime_products.add(self.small_primes[i] * self.small_primes[j])

    def _optimize_circuit(self, circuit: cirq.Circuit) -> cirq.Circuit:
        """Optimize the quantum circuit"""
        return cirq.optimize_for_target_gates(circuit)

    def _improved_qft(self, qubits: list, inverse: bool = False) -> cirq.Circuit:
        """Improved Quantum Fourier Transform implementation"""
        n = len(qubits)
        circuit = cirq.Circuit()
        if inverse:
            qubits = qubits[::-1]
            
        for i in range(n):
            circuit.append(cirq.H(qubits[i]))
            for j in range(i+1, n):
                phase = 2 * np.pi / (2 ** (j-i+1))
                circuit.append(cirq.CZPowGate(exponent=phase/(2*np.pi))(qubits[i], qubits[j]))

        return circuit

    def _modular_exponentiation(self, a: int, N: int, n_qubits: int) -> cirq.Circuit:
        """Optimized modular exponentiation"""
        circuit = cirq.Circuit()
        control_qubits = cirq.LineQubit.range(n_qubits)
        target_qubits = cirq.LineQubit.range(n_qubits, 2*n_qubits)

        # Use square-and-multiply algorithm
        for i in range(n_qubits):
            power = 2**i
            mod_power = pow(a, power, N)
            if mod_power > 1:
                circuit.append(
                    cirq.ControlledOperation(
                        [control_qubits[i]], 
                        cirq.MultiplyGate(mod_power, N).on(*target_qubits)
                    )
                )

        return circuit

    def _quantum_period_finding(self, a: int, N: int) -> Optional[int]:
        """Improved quantum period finding algorithm"""
        n_qubits = 2 * N.bit_length()
        if n_qubits > self.max_qubits:
            return None

        qubits = cirq.LineQubit.range(n_qubits)
        circuit = cirq.Circuit()

        # Initialize control register
        circuit.append([cirq.H(q) for q in qubits[:n_qubits//2]])

        # Modular exponentiation
        circuit += self._modular_exponentiation(a, N, n_qubits//2)

        # Inverse QFT
        circuit += self._improved_qft(qubits[:n_qubits//2], inverse=True)

        # Optimize circuit
        circuit = self._optimize_circuit(circuit)

        # Simulation
        simulator = cirq.Simulator()
        result = simulator.simulate(circuit)
        
        # Phase estimation and continued fraction expansion
        measured_phase = float(result.final_state_vector[0].real)
        r = self._phase_to_fraction(measured_phase, N)
        
        return r

    def _phase_to_fraction(self, phase: float, N: int) -> Optional[int]:
        """Convert phase to fraction using improved continued fraction algorithm"""
        fraction = Fraction(phase).limit_denominator(N)
        return fraction.denominator

    def factor(self, N: int) -> Optional[Tuple[int, int]]:
        """Main factoring method with improvements"""
        if N < 2:
            return None
        if N in self.prime_products:
            for p in self.small_primes:
                if N % p == 0 and N//p in self.small_primes:
                    return (p, N//p)

        if sympy.isprime(N):
            return None

        # Try small factors first
        for p in self.small_primes:
            if N % p == 0:
                return (p, N//p)

        # Quantum period finding
        attempts = 0
        max_attempts = 20
        while attempts < max_attempts:
            a = random.randint(2, N-1)
            if math.gcd(a, N) != 1:
                return (math.gcd(a, N), N//math.gcd(a, N))

            r = self._quantum_period_finding(a, N)
            if r is not None and r % 2 == 0:
                candidate = pow(a, r//2, N)
                factor1 = math.gcd(candidate + 1, N)
                factor2 = math.gcd(candidate - 1, N)
                
                if 1 < factor1 < N:
                    return (factor1, N//factor1)
                if 1 < factor2 < N:
                    return (factor2, N//factor2)

            attempts += 1

        return None

def main():
    factorer = QuantumFactorer()
    while True:
        try:
            N = int(input("Enter RSA number to factor (or 0 to exit): "))
            if N == 0:
                break
                
            factors = factorer.factor(N)
            if factors:
                print(f"Factors found: {factors[0]} * {factors[1]} = {N}")
            else:
                print("Failed to factor the number")
                
        except ValueError:
            print("Please enter a valid integer")
        except KeyboardInterrupt:
            break

if __name__ == "__main__":
    main()
