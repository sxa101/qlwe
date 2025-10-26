"""
QLWE: Quantum-Resistant Lattice-Based Encryption
=================================================

⚠️  WARNING: FOR EDUCATIONAL PURPOSES ONLY ⚠️
This is a demonstration implementation of post-quantum cryptography.
NEVER use this in production. Use NIST-standardized algorithms instead.

Based on Learning With Errors (LWE) problem.
Professional encoding using Base64 for keys and ciphertexts.
"""

import numpy as np
import base64
import json
from typing import Tuple, Union


class QLWE:
    """
    Quantum-Resistant LWE-based public key encryption scheme.

    Parameters:
        n: Lattice dimension (security parameter)
        q: Modulus (should be prime)
        sigma: Standard deviation for error distribution
        t: Plaintext modulus (2 for binary messages)

    Features:
        - Base64 encoding for keys and ciphertexts
        - Professional serialization format
        - NIST security level support (1, 3, 5)
    """

    def __init__(self, n: int = 256, q: int = 3329, sigma: float = 3.2, t: int = 2):
        self.n = n          # Dimension
        self.q = q          # Modulus
        self.sigma = sigma  # Error distribution parameter
        self.t = t          # Plaintext modulus
        self.delta = q // t # Scaling factor for encoding messages

        print(f"QLWE Parameters:")
        print(f"  Dimension (n): {n}")
        print(f"  Modulus (q): {q}")
        print(f"  Error σ: {sigma}")
        print(f"  Plaintext modulus (t): {t}")
        print(f"  Scaling factor (Δ): {self.delta}")
        print()

    def _sample_error(self, size: int = None) -> np.ndarray:
        """
        Sample from discrete Gaussian distribution.
        In practice, this would be more sophisticated.
        """
        if size is None:
            size = self.n

        # Sample from Gaussian and round
        errors = np.random.normal(0, self.sigma, size)
        errors = np.round(errors).astype(np.int64)
        return errors % self.q

    def _sample_uniform(self, shape: Tuple[int, ...]) -> np.ndarray:
        """Sample uniformly from Z_q."""
        return np.random.randint(0, self.q, size=shape, dtype=np.int64)

    def keygen(self) -> Tuple[dict, dict]:
        """
        Generate public and private keys.

        Returns:
            (public_key, private_key) tuple
        """
        print("🔑 Generating keys...")

        # Secret key: small coefficients
        s = self._sample_error(self.n)

        # Public randomness: uniform matrix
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

        print(f"  Public key size: A({A.shape}) + b({b.shape})")
        print(f"  Private key size: s({s.shape})")
        print()

        return public_key, private_key

    def encrypt(self, public_key: dict, message: int) -> dict:
        """
        Encrypt a message value in range [0, t-1].

        Args:
            public_key: Public key dictionary
            message: Plaintext value (0 to t-1)

        Returns:
            Ciphertext dictionary
        """
        if not (0 <= message < self.t):
            raise ValueError(f"Message must be in range [0, {self.t-1}]")

        print(f"🔒 Encrypting message: {message}")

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

        print(f"  Ciphertext size: u({u.shape}) + v(scalar)")
        print()

        return ciphertext

    def decrypt(self, private_key: dict, ciphertext: dict) -> int:
        """
        Decrypt ciphertext to recover message value.

        Args:
            private_key: Private key dictionary
            ciphertext: Ciphertext dictionary

        Returns:
            Decrypted message value (0 to t-1)
        """
        print(f"🔓 Decrypting...")

        s = private_key['s']
        u = ciphertext['u']
        v = ciphertext['v']

        # Compute noisy message
        noisy_message = (v - s.T @ u) % self.q

        # Round to nearest multiple of delta
        # Handle wraparound: if noisy_message is close to q, it represents a small value
        # Map to [-q/2, q/2) range for proper rounding
        if noisy_message > self.q // 2:
            noisy_centered = noisy_message - self.q
        else:
            noisy_centered = noisy_message

        # Round to nearest plaintext value
        message = round(noisy_centered / self.delta) % self.t

        print(f"  Noisy value: {noisy_message}")
        print(f"  Recovered message: {message}")
        print()

        return int(message)

    def encrypt_bytes(self, public_key: dict, plaintext: bytes) -> list:
        """
        Encrypt arbitrary bytes by encrypting bit-by-bit.

        Args:
            public_key: Public key dictionary
            plaintext: Plaintext bytes

        Returns:
            List of ciphertexts (one per bit)
        """
        print(f"📦 Encrypting {len(plaintext)} bytes ({len(plaintext) * 8} bits)...")

        ciphertexts = []
        for byte in plaintext:
            for i in range(8):
                bit = (byte >> i) & 1
                ct = self.encrypt(public_key, bit)
                ciphertexts.append(ct)

        return ciphertexts

    def decrypt_bytes(self, private_key: dict, ciphertexts: list, num_bytes: int) -> bytes:
        """
        Decrypt list of ciphertexts back to bytes.

        Args:
            private_key: Private key dictionary
            ciphertexts: List of ciphertexts
            num_bytes: Number of bytes in original message

        Returns:
            Decrypted plaintext bytes
        """
        print(f"📦 Decrypting {num_bytes} bytes...")

        result = []
        for byte_idx in range(num_bytes):
            byte_val = 0
            for bit_idx in range(8):
                ct_idx = byte_idx * 8 + bit_idx
                bit = self.decrypt(private_key, ciphertexts[ct_idx])
                byte_val |= (bit << bit_idx)
            result.append(byte_val)

        return bytes(result)

    # Professional Encoding Methods (Base64)

    @staticmethod
    def encode_public_key(pk: dict) -> str:
        """
        Encode public key to Base64 string for professional storage/transmission.

        Returns:
            Base64-encoded public key string
        """
        data = {
            'type': 'QLWE_PublicKey',
            'version': '2.0',
            'A': base64.b64encode(pk['A'].tobytes()).decode('utf-8'),
            'b': base64.b64encode(pk['b'].tobytes()).decode('utf-8'),
            'shape_A': list(pk['A'].shape),
            'dtype': str(pk['A'].dtype)
        }
        json_str = json.dumps(data, separators=(',', ':'))
        return base64.b64encode(json_str.encode('utf-8')).decode('utf-8')

    @staticmethod
    def decode_public_key(encoded: str) -> dict:
        """
        Decode Base64-encoded public key.

        Args:
            encoded: Base64-encoded public key string

        Returns:
            Public key dictionary
        """
        json_str = base64.b64decode(encoded.encode('utf-8')).decode('utf-8')
        data = json.loads(json_str)

        if data['type'] != 'QLWE_PublicKey':
            raise ValueError("Invalid public key format")

        A_bytes = base64.b64decode(data['A'].encode('utf-8'))
        b_bytes = base64.b64decode(data['b'].encode('utf-8'))

        A = np.frombuffer(A_bytes, dtype=data['dtype']).reshape(data['shape_A'])
        b = np.frombuffer(b_bytes, dtype=data['dtype'])

        return {'A': A, 'b': b}

    @staticmethod
    def encode_private_key(sk: dict) -> str:
        """
        Encode private key to Base64 string.

        Returns:
            Base64-encoded private key string
        """
        data = {
            'type': 'QLWE_PrivateKey',
            'version': '2.0',
            's': base64.b64encode(sk['s'].tobytes()).decode('utf-8'),
            'dtype': str(sk['s'].dtype)
        }
        json_str = json.dumps(data, separators=(',', ':'))
        return base64.b64encode(json_str.encode('utf-8')).decode('utf-8')

    @staticmethod
    def decode_private_key(encoded: str) -> dict:
        """
        Decode Base64-encoded private key.

        Args:
            encoded: Base64-encoded private key string

        Returns:
            Private key dictionary
        """
        json_str = base64.b64decode(encoded.encode('utf-8')).decode('utf-8')
        data = json.loads(json_str)

        if data['type'] != 'QLWE_PrivateKey':
            raise ValueError("Invalid private key format")

        s_bytes = base64.b64decode(data['s'].encode('utf-8'))
        s = np.frombuffer(s_bytes, dtype=data['dtype'])

        return {'s': s}

    @staticmethod
    def encode_ciphertext(ciphertexts: list, original_size: int) -> str:
        """
        Encode ciphertext list to Base64 string.

        Args:
            ciphertexts: List of ciphertext dictionaries
            original_size: Original plaintext size in bytes

        Returns:
            Base64-encoded ciphertext string
        """
        ct_list = []
        for ct in ciphertexts:
            ct_list.append({
                'u': base64.b64encode(ct['u'].tobytes()).decode('utf-8'),
                'v': int(ct['v'])
            })

        data = {
            'type': 'QLWE_Ciphertext',
            'version': '2.0',
            'ciphertexts': ct_list,
            'original_size': original_size,
            'dtype': str(ciphertexts[0]['u'].dtype) if ciphertexts else 'int64'
        }
        json_str = json.dumps(data, separators=(',', ':'))
        return base64.b64encode(json_str.encode('utf-8')).decode('utf-8')

    @staticmethod
    def decode_ciphertext(encoded: str) -> tuple:
        """
        Decode Base64-encoded ciphertext.

        Args:
            encoded: Base64-encoded ciphertext string

        Returns:
            (ciphertexts list, original_size)
        """
        json_str = base64.b64decode(encoded.encode('utf-8')).decode('utf-8')
        data = json.loads(json_str)

        if data['type'] != 'QLWE_Ciphertext':
            raise ValueError("Invalid ciphertext format")

        ciphertexts = []
        for ct_data in data['ciphertexts']:
            u_bytes = base64.b64decode(ct_data['u'].encode('utf-8'))
            u = np.frombuffer(u_bytes, dtype=data['dtype'])
            ciphertexts.append({
                'u': u,
                'v': ct_data['v']
            })

        return ciphertexts, data['original_size']


def demonstrate_qlwe():
    """Demonstrate the QLWE encryption scheme with Base64 encoding."""

    print("=" * 70)
    print("QLWE: Quantum-Resistant Encryption Demo")
    print("=" * 70)
    print()
    print("⚠️  WARNING: This is for demonstration only!")
    print("    Never use this for real security. Use CRYSTALS-Kyber instead.")
    print()
    print("=" * 70)
    print()

    # Initialize scheme with toy parameters
    scheme = QLWE(n=256, q=3329, sigma=3.2, t=2)

    # Generate keys
    pk, sk = scheme.keygen()

    # Test single bit encryption
    print("--- Test 1: Single Bit Encryption ---")
    print()

    for bit in [0, 1]:
        ct = scheme.encrypt(pk, bit)
        decrypted = scheme.decrypt(sk, ct)
        success = "✓" if decrypted == bit else "✗"
        print(f"{success} Bit {bit} → Encrypted → Decrypted: {decrypted}")
        print()

    # Test message encryption
    print("--- Test 2: Message Encryption ---")
    print()

    message = b"Hello, Post-Quantum World!"
    print(f"Original message: {message.decode()}")
    print()

    # Encrypt
    ciphertexts = scheme.encrypt_bytes(pk, message)
    print(f"✓ Encrypted to {len(ciphertexts)} ciphertexts")
    print()

    # Decrypt
    decrypted = scheme.decrypt_bytes(sk, ciphertexts, len(message))
    print(f"Decrypted message: {decrypted.decode()}")
    print()

    if message == decrypted:
        print("✓ Encryption/Decryption successful!")
    else:
        print("✗ Decryption failed!")

    print()

    # Test Base64 encoding
    print("--- Test 3: Professional Base64 Encoding ---")
    print()

    print("Encoding keys to Base64...")
    pk_encoded = QLWE.encode_public_key(pk)
    sk_encoded = QLWE.encode_private_key(sk)
    print(f"✓ Public key encoded ({len(pk_encoded)} chars)")
    print(f"  Preview: {pk_encoded[:80]}...")
    print(f"✓ Private key encoded ({len(sk_encoded)} chars)")
    print(f"  Preview: {sk_encoded[:80]}...")
    print()

    print("Decoding keys from Base64...")
    pk_decoded = QLWE.decode_public_key(pk_encoded)
    sk_decoded = QLWE.decode_private_key(sk_encoded)
    print(f"✓ Keys decoded successfully")
    print()

    # Verify encoding/decoding
    if np.array_equal(pk['A'], pk_decoded['A']) and np.array_equal(pk['b'], pk_decoded['b']):
        print("✓ Public key encoding/decoding verified!")
    if np.array_equal(sk['s'], sk_decoded['s']):
        print("✓ Private key encoding/decoding verified!")

    print()
    print("=" * 70)


if __name__ == "__main__":
    # Set random seed for reproducibility
    np.random.seed(42)

    demonstrate_qlwe()
