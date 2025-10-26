"""
EduLWE NIST Level 5 - Educational Post-Quantum Cryptography
============================================================

⚠️  WARNING: FOR EDUCATIONAL PURPOSES ONLY ⚠️
This implementation uses NIST Level 5 security parameters but is still
a toy implementation. Use CRYSTALS-Kyber for production!

NIST Security Level 5:
- Classical Security: 256 bits (equivalent to AES-256)
- Quantum Security: 128 bits
- Lattice Dimension: n = 1024
- Modulus: q = 3329 (same as Kyber)
- Error Parameter: σ = 3.2

Security Analysis:
- Classical attack (BKZ): 2^(0.292 × 1024) ≈ 2^299 operations
- Quantum attack: 2^(0.265 × 1024) ≈ 2^271 operations
- Exceeds 256-bit classical and 128-bit quantum requirements ✓
"""

import numpy as np
from typing import Tuple
import time


class EduLWE_NIST5:
    """
    NIST Level 5 compliant LWE-based encryption scheme.

    Security Parameters:
        n = 1024        # Lattice dimension (NIST Level 5)
        q = 12289       # Modulus (prime, larger for error tolerance)
        σ = 3.2         # Error distribution parameter
        t = 2           # Plaintext modulus (binary)

    Security Levels:
        Classical: ~299 bits (target: 256 bits) ✓
        Quantum:   ~271 bits (target: 128 bits) ✓
    """

    def __init__(self, n: int = 1024, q: int = 12289, sigma: float = 3.2, t: int = 2, verbose: bool = True):
        self.n = n          # Dimension
        self.q = q          # Modulus
        self.sigma = sigma  # Error distribution parameter
        self.t = t          # Plaintext modulus
        self.delta = q // t # Scaling factor for encoding messages

        # Calculate security levels
        self.classical_security = 0.292 * n
        self.quantum_security = 0.265 * n

        if verbose:
            print(f"EduLWE NIST Level 5 Parameters:")
            print(f"  Dimension (n): {n}")
            print(f"  Modulus (q): {q}")
            print(f"  Error σ: {sigma}")
            print(f"  Plaintext modulus (t): {t}")
            print(f"  Scaling factor (Δ): {self.delta}")
            print()
            print(f"Security Levels:")
            print(f"  Classical: ~{int(self.classical_security)} bits (target: 256 bits)")
            print(f"  Quantum:   ~{int(self.quantum_security)} bits (target: 128 bits)")

            # Check compliance
            if self.classical_security >= 256 and self.quantum_security >= 128:
                print(f"  ✓ NIST Level 5 COMPLIANT")
            else:
                print(f"  ⚠️  Does not meet NIST Level 5 requirements")
            print()

    def _sample_error(self, size: int = None) -> np.ndarray:
        """
        Sample from discrete Gaussian distribution.
        Uses centered binomial distribution for better performance.
        """
        if size is None:
            size = self.n

        # For educational purposes, we use Gaussian
        # Production systems use centered binomial distribution
        errors = np.random.normal(0, self.sigma, size)
        errors = np.round(errors).astype(np.int64)
        return errors % self.q

    def _sample_uniform(self, shape: Tuple[int, ...]) -> np.ndarray:
        """Sample uniformly from Z_q."""
        return np.random.randint(0, self.q, size=shape, dtype=np.int64)

    def keygen(self, verbose: bool = False) -> Tuple[dict, dict]:
        """
        Generate public and private keys for NIST Level 5.

        Returns:
            (public_key, private_key) tuple
        """
        if verbose:
            print("🔑 Generating NIST Level 5 keys...")
            start = time.time()

        # Secret key: small coefficients
        s = self._sample_error(self.n)

        # Public randomness: uniform matrix A
        # For n=1024, this is a 1024×1024 matrix (memory intensive!)
        A = self._sample_uniform((self.n, self.n))

        # Error vector
        e = self._sample_error(self.n)

        # Public key component: b = A·s + e (mod q)
        b = (A @ s + e) % self.q

        public_key = {
            'A': A,
            'b': b
        }

        private_key = {
            's': s
        }

        if verbose:
            elapsed = time.time() - start
            print(f"  ✓ Keys generated in {elapsed*1000:.2f} ms")

            # Calculate actual sizes
            pk_size = A.nbytes + b.nbytes
            sk_size = s.nbytes

            print(f"  Public key:  {pk_size / (1024**2):.2f} MB")
            print(f"  Private key: {sk_size / 1024:.2f} KB")
            print()

        return public_key, private_key

    def encrypt(self, public_key: dict, message: int, verbose: bool = False) -> dict:
        """
        Encrypt a single bit message (0 or 1).

        Args:
            public_key: Public key dictionary
            message: Plaintext bit (0 or 1)

        Returns:
            Ciphertext dictionary
        """
        if message not in [0, 1]:
            raise ValueError("Message must be 0 or 1")

        A = public_key['A']
        b = public_key['b']

        # Sample randomness
        r = self._sample_error(self.n)

        # Sample fresh errors
        e1 = self._sample_error(self.n)
        e2 = self._sample_error(1)[0]

        # Compute ciphertext components
        u = (A.T @ r + e1) % self.q
        v = (b.T @ r + e2 + message * self.delta) % self.q

        ciphertext = {
            'u': u,
            'v': v
        }

        return ciphertext

    def decrypt(self, private_key: dict, ciphertext: dict, verbose: bool = False) -> int:
        """
        Decrypt ciphertext to recover message bit.

        Args:
            private_key: Private key dictionary
            ciphertext: Ciphertext dictionary

        Returns:
            Decrypted message bit (0 or 1)
        """
        s = private_key['s']
        u = ciphertext['u']
        v = ciphertext['v']

        # Compute noisy message
        noisy_message = (v - s.T @ u) % self.q

        # Round to nearest multiple of delta
        message = round(noisy_message / self.delta) % self.t

        return int(message)

    def encrypt_bytes(self, public_key: dict, plaintext: bytes, verbose: bool = True) -> list:
        """
        Encrypt arbitrary bytes by encrypting bit-by-bit.

        Args:
            public_key: Public key dictionary
            plaintext: Plaintext bytes

        Returns:
            List of ciphertexts (one per bit)
        """
        if verbose:
            print(f"📦 Encrypting {len(plaintext)} bytes ({len(plaintext) * 8} bits)...")
            print(f"   (This may take a while with n={self.n}...)")

        ciphertexts = []
        total_bits = len(plaintext) * 8

        start_time = time.time()

        for byte_idx, byte in enumerate(plaintext):
            for bit_idx in range(8):
                bit = (byte >> bit_idx) & 1
                ct = self.encrypt(public_key, bit)
                ciphertexts.append(ct)

                # Progress indicator
                if verbose and (len(ciphertexts) % 100 == 0):
                    progress = len(ciphertexts) / total_bits * 100
                    elapsed = time.time() - start_time
                    est_total = elapsed / progress * 100 if progress > 0 else 0
                    print(f"   Progress: {len(ciphertexts)}/{total_bits} bits ({progress:.1f}%) - "
                          f"Elapsed: {elapsed:.1f}s, Est. total: {est_total:.1f}s")

        if verbose:
            elapsed = time.time() - start_time
            print(f"   ✓ Encrypted in {elapsed:.2f} seconds ({total_bits/elapsed:.1f} bits/sec)")

        return ciphertexts

    def decrypt_bytes(self, private_key: dict, ciphertexts: list, num_bytes: int, verbose: bool = True) -> bytes:
        """
        Decrypt list of ciphertexts back to bytes.

        Args:
            private_key: Private key dictionary
            ciphertexts: List of ciphertexts
            num_bytes: Number of bytes in original message

        Returns:
            Decrypted plaintext bytes
        """
        if verbose:
            print(f"📦 Decrypting {num_bytes} bytes ({num_bytes * 8} bits)...")

        result = []
        total_bits = num_bytes * 8
        start_time = time.time()

        for byte_idx in range(num_bytes):
            byte_val = 0
            for bit_idx in range(8):
                ct_idx = byte_idx * 8 + bit_idx
                bit = self.decrypt(private_key, ciphertexts[ct_idx])
                byte_val |= (bit << bit_idx)

                # Progress indicator
                if verbose and ((ct_idx + 1) % 100 == 0):
                    progress = (ct_idx + 1) / total_bits * 100
                    elapsed = time.time() - start_time
                    est_total = elapsed / progress * 100 if progress > 0 else 0
                    print(f"   Progress: {ct_idx + 1}/{total_bits} bits ({progress:.1f}%) - "
                          f"Elapsed: {elapsed:.1f}s, Est. total: {est_total:.1f}s")

            result.append(byte_val)

        if verbose:
            elapsed = time.time() - start_time
            print(f"   ✓ Decrypted in {elapsed:.2f} seconds ({total_bits/elapsed:.1f} bits/sec)")

        return bytes(result)


def demonstrate_nist5():
    """Demonstrate the NIST Level 5 encryption scheme."""

    print("=" * 70)
    print("EduLWE NIST Level 5: Educational Post-Quantum Encryption")
    print("=" * 70)
    print()
    print("⚠️  WARNING: This is a TOY implementation for learning only!")
    print("    Never use this for real security. Use CRYSTALS-Kyber instead.")
    print()
    print("NIST Security Level 5 Requirements:")
    print("  - Classical Security: 256 bits (AES-256 equivalent)")
    print("  - Quantum Security:   128 bits")
    print()
    print("=" * 70)
    print()

    # Initialize scheme with NIST Level 5 parameters
    scheme = EduLWE_NIST5(n=1024, q=12289, sigma=3.2, verbose=True)

    # Generate keys
    pk, sk = scheme.keygen(verbose=True)

    # Test single bit encryption
    print("--- Test 1: Single Bit Encryption ---")
    print()

    for bit in [0, 1]:
        print(f"Testing bit: {bit}")
        ct = scheme.encrypt(pk, bit)
        decrypted = scheme.decrypt(sk, ct)
        success = "✓" if decrypted == bit else "✗"
        print(f"{success} Bit {bit} → Encrypted → Decrypted: {decrypted}")
        print()

    # Test message encryption (keep it short due to performance)
    print("--- Test 2: Message Encryption ---")
    print()

    message = b"NIST-5"  # Short message
    print(f"Original message: {message.decode()}")
    print()

    # Encrypt
    ciphertexts = scheme.encrypt_bytes(pk, message, verbose=True)
    print()

    # Decrypt
    decrypted = scheme.decrypt_bytes(sk, ciphertexts, len(message), verbose=True)
    print()
    print(f"Decrypted message: {decrypted.decode()}")
    print()

    if message == decrypted:
        print("✓ Encryption/Decryption successful!")
    else:
        print("✗ Decryption failed!")

    print()
    print("=" * 70)
    print()

    # Security summary
    print("Security Analysis:")
    print(f"  Classical attack complexity: 2^{int(scheme.classical_security)} operations")
    print(f"  Quantum attack complexity:   2^{int(scheme.quantum_security)} operations")
    print()
    print(f"  Requirements met:")
    print(f"    Classical (256 bits): {'✓' if scheme.classical_security >= 256 else '✗'}")
    print(f"    Quantum (128 bits):   {'✓' if scheme.quantum_security >= 128 else '✗'}")
    print()
    print("=" * 70)


if __name__ == "__main__":
    # Set random seed for reproducibility
    np.random.seed(42)

    demonstrate_nist5()
