import cirq
import numpy as np
import random
import sympy

def quantum_fourier_transform(circuit, qreg, n):
    qubits = qreg[:n]
    for i in range(n):
        circuit.append(cirq.H(qubits[i]))
        for j in range(i + 1, n):
            circuit.append(cirq.ControlledGate(cirq.Z**((1 / (2 ** (j - i)))))(qubits[i], qubits[j]))
    if n % 2 == 1:
        n += 1
    for i in range(n // 2):
        circuit.append(cirq.SWAP(qubits[i], qubits[n - i - 1]))

def order_finding_circuit(circuit, qreg, a, N):
    n = len(qreg) // 2
    for i in range(n):
        circuit.append(cirq.H(qreg[i]))
    for i in range(n):
        if a**i % N != 0:
            p = np.exp(2j * np.pi * a**i % N / N)
            c_phase = cirq.ControlledGate(cirq.Rz(-2 * np.angle(p)), num_controls=1)
            circuit.append(c_phase(qreg[n + i], qreg[i]))
    quantum_fourier_transform(circuit, qreg, n)
    for i in range(n):
        circuit.append(cirq.measure(qreg[i], key=f'm{i}'))

def find_period(a, N, max_tries=1000):
    for r in range(1, max_tries):
        if pow(a, r, N) == 1:
            return r
    return None

def continued_fraction(x, precision=10):
    eps = 10 ** -precision
    cf = []
    while abs(x - int(x)) > eps and x > 1e-10:
        cf.append(int(x))
        x -= int(x)
        if x < eps:
            break
        x = 1 / x
    return cf

def fraction_cf(cf):
    H = cf[0]
    try:
        for i in range(1, len(cf)):
            H = cf[i] + 1 / H
        return H
    except ZeroDivisionError:
        return 1

def primes():
    small_primes = []
    for num in range(2, 101):
        if all(num % p != 0 for p in range(2, int(num**0.5) + 1)):
            small_primes.append(num)
    return small_primes

def factor_small_primes(N):
    small_primes = primes()
    for p in small_primes:
        if N % p == 0:
            factor = N // p
            if p * factor == N:
                return (min(p, factor), max(p, factor))
    return None

def attempt_factorization(N):
    pre_check = factor_small_primes(N)
    if pre_check:
        return pre_check
    n = max(N.bit_length(), 2)
    extra_qubits = 8
    qubits = cirq.LineQubit.range(2 * n + extra_qubits)
    for _ in range(50):
        a = random.randint(2, N - 1)
        circuit = cirq.Circuit()
        order_finding_circuit(circuit, qubits, a, N)
        sim = cirq.Simulator()
        result = sim.run(circuit, repetitions=10000)
        for _ in range(10000):
            measurements = [result.measurements[f'm{bit}'][0][0] for bit in range(n)]
            measured_value = sum(measurement << i for i, measurement in enumerate(measurements[::-1]))
            cf = continued_fraction(measured_value / 2**(n + extra_qubits))
            cf = [measured_value // 2**(n + extra_qubits)] + cf if len(cf) < 2 else cf
            guess_ratio = fraction_cf(cf)
            guess = abs(int(guess_ratio * (N * 2)))
            r = find_period(a, N, max_tries=10000)
            if r is not None and r % 2 == 0:
                factors = [sympy.gcd(a**(r//2) + 1, N), sympy.gcd(a**(r//2) - 1, N)]
                factors = list(filter(lambda x: 1 < x < N, factors))
                if factors:
                    if len(factors) == 1:
                        extra_r = find_period(a, N // factors[0])
                        if extra_r:
                            factors.append(N // factors[0])
                    return tuple(factors)
    return None

N = int(input("Enter the number you want to factorize: "))
if N < 2:
    print("Please enter a number greater than 1")
elif sympy.isprime(N):
    print(f"{N} is prime and cannot be further factorized.")
else:
    factors = attempt_factorization(N)
    if factors:
        print(f"The factors of {N} are: {factors[0]} * {factors[1]}")
    else:
        print(f"{N}: Failed to factorize")
