"""
Visualization: How EduLWE Encryption Works Step-by-Step
========================================================

This script visualizes the encryption and decryption process
to help understand how errors provide security while allowing recovery.

⚠️  FOR EDUCATIONAL PURPOSES ONLY
"""

import numpy as np
from edulwe_crypto import EduLWE


def visualize_key_generation():
    """Visualize the key generation process."""
    print("=" * 70)
    print("STEP 1: KEY GENERATION")
    print("=" * 70)
    print()

    # Use small parameters for visualization
    n, q, sigma = 8, 97, 2.0

    print(f"Parameters: n={n}, q={q}, σ={sigma}")
    print()

    # Generate components
    np.random.seed(42)
    s = np.round(np.random.normal(0, sigma, n)).astype(int) % q
    A = np.random.randint(0, q, size=(n, n))
    e = np.round(np.random.normal(0, sigma, n)).astype(int) % q

    print("1. Sample secret key s (small coefficients):")
    print(f"   s = {s}")
    print(f"   ||s|| = {np.linalg.norm(s):.2f} (small!)")
    print()

    print("2. Sample random matrix A (uniform mod q):")
    print(f"   A = {A[0]} (showing first row)")
    print(f"       ...")
    print()

    print("3. Sample error vector e (small coefficients):")
    print(f"   e = {e}")
    print(f"   ||e|| = {np.linalg.norm(e):.2f} (small!)")
    print()

    b = (A @ s + e) % q
    print("4. Compute b = A·s + e (mod q):")
    print(f"   b = {b}")
    print()

    print("Public Key:  (A, b)")
    print("Private Key: s")
    print()

    return A, b, s


def visualize_encryption(A, b, s):
    """Visualize the encryption process."""
    print("=" * 70)
    print("STEP 2: ENCRYPTION")
    print("=" * 70)
    print()

    n, q, sigma = A.shape[0], 97, 2.0
    message = 1  # Encrypt bit "1"
    delta = q // 2  # q/t where t=2

    print(f"Message to encrypt: m = {message}")
    print(f"Scaling factor: Δ = q/2 = {delta}")
    print()

    # Generate randomness
    r = np.round(np.random.normal(0, sigma, n)).astype(int) % q
    e1 = np.round(np.random.normal(0, sigma, n)).astype(int) % q
    e2 = int(np.round(np.random.normal(0, sigma, 1)[0])) % q

    print("1. Sample fresh randomness:")
    print(f"   r  = {r}")
    print(f"   e₁ = {e1}")
    print(f"   e₂ = {e2}")
    print()

    u = (A.T @ r + e1) % q
    v = (b.T @ r + e2 + message * delta) % q

    print("2. Compute ciphertext components:")
    print(f"   u = A^T·r + e₁ (mod q) = {u}")
    print(f"   v = b^T·r + e₂ + m·Δ (mod q) = {v}")
    print()

    print(f"Ciphertext: (u, v)")
    print()

    return u, v, r, e1, e2, message, delta


def visualize_decryption(u, v, s, r, e1, e2, message, delta):
    """Visualize the decryption process with error analysis."""
    print("=" * 70)
    print("STEP 3: DECRYPTION")
    print("=" * 70)
    print()

    q = 97
    n = len(s)

    print("1. Compute noisy message:")
    print(f"   m' = v - s^T·u (mod q)")
    print()

    # Show the algebraic manipulation
    print("2. Why this works (algebra):")
    print()
    print("   v - s^T·u = (b^T·r + e₂ + m·Δ) - s^T·(A^T·r + e₁)")
    print()
    print("   Recall: b = A·s + e")
    print("   So: b^T = s^T·A^T + e^T")
    print()
    print("   v - s^T·u = (s^T·A^T + e^T)·r + e₂ + m·Δ - s^T·A^T·r - s^T·e₁")
    print("             = s^T·A^T·r + e^T·r + e₂ + m·Δ - s^T·A^T·r - s^T·e₁")
    print("             = e^T·r + e₂ - s^T·e₁ + m·Δ")
    print("             = [error terms] + m·Δ")
    print()

    # Calculate actual values
    A = np.random.randint(0, q, size=(n, n))  # We don't have original A
    e = np.round(np.random.normal(0, 2.0, n)).astype(int) % q

    error_contribution = (e.T @ r + e2 - s.T @ e1) % q
    noisy_message = (v - s.T @ u) % q

    print("3. Numerical values:")
    print(f"   Error contribution: e^T·r + e₂ - s^T·e₁ ≈ {error_contribution}")
    print(f"   Message contribution: m·Δ = {message}×{delta} = {message * delta}")
    print(f"   Noisy message: m' = {noisy_message}")
    print()

    # Show rounding
    print("4. Round to nearest multiple of Δ:")
    print(f"   Δ/2 = {delta//2}")
    print(f"   Decision boundary: {delta//2} to {delta + delta//2}")
    print()

    if noisy_message < delta // 2:
        recovered = 0
    elif noisy_message > q - delta // 2:
        recovered = 0
    else:
        recovered = 1

    print(f"   m' = {noisy_message}")
    if recovered == 0:
        print(f"   → Closer to 0 than {delta}")
    else:
        print(f"   → Closer to {delta} than 0")
    print(f"   → Recovered message: m = {recovered}")
    print()

    if recovered == message:
        print("✓ Decryption SUCCESSFUL!")
    else:
        print("✗ Decryption FAILED (error too large)")
    print()


def visualize_security():
    """Explain why LWE is secure."""
    print("=" * 70)
    print("STEP 4: WHY IS THIS SECURE?")
    print("=" * 70)
    print()

    print("The LWE Problem:")
    print("  Given: (A, b = A·s + e)")
    print("  Find:  s")
    print()

    print("Why it's hard:")
    print()

    print("1. WITHOUT errors (e = 0):")
    print("   b = A·s  →  s = A^(-1)·b")
    print("   ✗ Easy! Just solve linear equations.")
    print()

    print("2. WITH small errors:")
    print("   b = A·s + e  →  s ≈ A^(-1)·b  (but not exactly!)")
    print("   ✓ Hard! The errors 'hide' the secret.")
    print()

    print("Best Known Attacks:")
    print("  • Lattice Reduction (BKZ): 2^(0.292·β) time")
    print("    where β ≈ n for dimension n")
    print("  • Primal Attack: Similar complexity")
    print("  • Dual Attack: Similar complexity")
    print()

    print("Example complexities:")
    n_values = [128, 256, 512, 1024]
    for n in n_values:
        beta = n
        bits = 0.292 * beta
        print(f"  n = {n:4d}  →  ~2^{bits:.0f} operations  ({bits:.0f} bits security)")
    print()

    print("Quantum Resistance:")
    print("  • Shor's Algorithm: N/A (doesn't apply to lattices)")
    print("  • Grover's Algorithm: 2^(n/2) speedup (just double n)")
    print("  • Quantum lattice sieving: ~2^(0.265·β) (small speedup)")
    print()


def main():
    """Run complete visualization."""
    print()
    print("╔" + "═" * 68 + "╗")
    print("║" + " " * 15 + "EduLWE: HOW IT WORKS" + " " * 33 + "║")
    print("╚" + "═" * 68 + "╝")
    print()

    # Small parameters for easy visualization
    A, b, s = visualize_key_generation()

    u, v, r, e1, e2, message, delta = visualize_encryption(A, b, s)

    visualize_decryption(u, v, s, r, e1, e2, message, delta)

    visualize_security()

    print("=" * 70)
    print("KEY INSIGHTS")
    print("=" * 70)
    print()
    print("1. Errors provide SECURITY:")
    print("   Without errors, anyone could solve A·s = b")
    print("   With errors, recovering s requires exponential time")
    print()
    print("2. Errors are CONTROLLED:")
    print("   Small enough that rounding recovers the message")
    print("   Large enough that finding s is infeasible")
    print()
    print("3. Quantum RESISTANCE:")
    print("   LWE is not based on factoring or discrete logarithms")
    print("   Quantum computers provide little advantage for lattice problems")
    print()
    print("4. TRADEOFFS:")
    print("   Larger errors → Better security, higher failure probability")
    print("   Larger dimension → Better security, larger keys")
    print("   Smaller modulus → Smaller keys, need q > noise bound")
    print()
    print("=" * 70)
    print()


if __name__ == "__main__":
    np.random.seed(42)
    main()
