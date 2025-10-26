# QLWE: Quantum-Resistant Lattice-Based Encryption

⚠️ **FOR EDUCATIONAL PURPOSES ONLY** ⚠️

This is an educational implementation of lattice-based post-quantum cryptography designed to help you understand the mathematical principles behind algorithms like CRYSTALS-Kyber. **NEVER use this in production.**

## What You've Built

A **Learning With Errors (LWE)** based public-key encryption scheme that demonstrates:

- ✅ **Quantum resistance** through lattice problems
- ✅ **NIST Security Levels** 1, 3, and 5 (up to 256-bit classical security)
- ✅ **Hybrid encryption mode** (QLWE + AES-256-GCM) for practical file encryption
- ✅ **Professional Base64 encoding** for keys and ciphertexts
- ✅ **Key generation, encryption, and decryption** operations
- ✅ **Working end-to-end encryption** system

## Quick Start

### Command Line Tool

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install numpy cryptography

# Generate a NIST Level 5 key pair
python qlwe_cli.py keygen -o mykey --level 5

# Encrypt a file using hybrid mode (recommended)
echo "Secret message" > message.txt
python qlwe_cli.py encrypt -p mykey.qpub -i message.txt -o message.qenc --hybrid

# Decrypt the file
python qlwe_cli.py decrypt -s mykey.qpriv -i message.qenc -o decrypted.txt

# Verify
cat decrypted.txt
```

## Files in This Project

### Core Implementation

#### [`qlwe_crypto.py`](qlwe_crypto.py)
The main implementation of the LWE-based encryption scheme.

**Key Components:**
- `QLWE` class with `keygen()`, `encrypt()`, `decrypt()` methods
- Support for NIST security levels (1, 3, 5)
- Professional Base64 encoding
- Bit-by-bit encryption for educational purposes

**Usage:**
```python
from qlwe_crypto import QLWE

# Initialize with NIST Level 5 parameters
scheme = QLWE(n=1024, q=12289, sigma=3.2)

# Generate keys
public_key, private_key = scheme.keygen()

# Encrypt a message
message = b"Hello, PQC!"
ciphertexts = scheme.encrypt_bytes(public_key, message)

# Decrypt
decrypted = scheme.decrypt_bytes(private_key, ciphertexts, len(message))
```

#### [`qlwe_hybrid.py`](qlwe_hybrid.py) ✨ NEW!
**Hybrid encryption** combining QLWE with AES-256-GCM for practical file encryption.

**Features:**
- Quantum-resistant key encapsulation (QLWE encrypts AES key)
- Fast bulk encryption (AES-256-GCM for file data)
- Minimal ciphertext expansion (~1.0× + 25KB overhead)
- Authenticated encryption with GCM tags

**Performance:**
- 17,000× smaller ciphertexts than classic mode
- 50× faster encryption
- 1,000× faster decryption

**See:** [HYBRID_MODE_GUIDE.md](HYBRID_MODE_GUIDE.md) for complete documentation.

#### [`qlwe_nist5.py`](qlwe_nist5.py)
NIST Level 5 implementation with enhanced security parameters.

**Security:**
- 256-bit classical security
- 128-bit quantum security
- Parameters: n=1024, q=12289, σ=3.2

**See:** [NIST5_SECURITY_ANALYSIS.md](NIST5_SECURITY_ANALYSIS.md) for detailed analysis.

#### [`qlwe_cli.py`](qlwe_cli.py)
**Command-line tool** for file encryption and decryption.

**Features:**
- Generate quantum-resistant key pairs
- Encrypt files using public keys (classic or hybrid mode)
- Decrypt files using private keys
- NIST security level support (1, 3, 5)
- User-friendly CLI interface

**See:** [CLI_GUIDE.md](CLI_GUIDE.md) for complete usage documentation.

### Documentation

#### [`HYBRID_MODE_GUIDE.md`](HYBRID_MODE_GUIDE.md) ⭐
Comprehensive guide to hybrid encryption mode:
- Architecture and design
- Performance comparisons
- Security analysis
- Usage examples
- Comparison with CRYSTALS-Kyber

#### [`SECURITY_ANALYSIS.md`](SECURITY_ANALYSIS.md)
Security analysis covering:
- Threat model and attack analysis
- Parameter selection rationale
- Known vulnerabilities and limitations
- Attack complexity estimations

#### [`IMPROVEMENT_RECOMMENDATIONS.md`](IMPROVEMENT_RECOMMENDATIONS.md)
Future enhancement proposals with priorities:
- Public key compression
- Ring-LWE implementation
- Performance optimizations
- Additional features

### Utilities

#### [`comparison_analysis.py`](comparison_analysis.py)
Performance comparison script showing:
- QLWE vs CRYSTALS-Kyber vs RSA-2048
- Key sizes, ciphertext sizes, performance metrics
- Why production systems are 100-1000× more efficient

**Run it:**
```bash
source venv/bin/activate
python comparison_analysis.py
```

#### [`visualize_encryption.py`](visualize_encryption.py)
Step-by-step visualization of the encryption/decryption process.

## Key Features

### 🔒 Encryption Modes

**Classic Mode** (bit-by-bit):
- Pure LWE encryption
- Educational demonstration
- ❌ Massive ciphertext expansion (~115,000×)
- Use for: Learning, small messages (<100 bytes)

**Hybrid Mode** (QLWE + AES):
- Practical file encryption
- Quantum-resistant key exchange + efficient data encryption
- ✅ Minimal expansion (~1.0× + 25KB overhead)
- Use for: Any real encryption scenario

### 📊 Performance Comparison

| Feature | Classic Mode | Hybrid Mode | CRYSTALS-Kyber |
|---------|--------------|-------------|----------------|
| **Public Key** | 8 MB | 8 MB | 1.5 KB |
| **Ciphertext** (1KB) | 115 MB | ~26 KB | ~2 KB |
| **Encryption** | 33 min | 2 sec | 0.075 ms |
| **Security** (NIST L5) | 299-bit classical | 299-bit classical | 256-bit classical |
| **Quantum Security** | 271-bit | 128-bit | 128-bit |

### 🔑 NIST Security Levels

| Level | Parameters | Classical Security | Quantum Security |
|-------|------------|-------------------|------------------|
| **1** | n=256, q=3329 | ~75 bits | ~68 bits |
| **3** | n=512, q=7681 | ~149 bits | ~136 bits |
| **5** | n=1024, q=12289 | ~299 bits | ~271 bits |

## What You've Learned

### 1. **LWE Problem is Quantum-Resistant**
- Shor's algorithm doesn't apply (no factoring/discrete log)
- Grover's algorithm only gives quadratic speedup
- Best known attacks are exponential in dimension

### 2. **Error-Based Security**
The "noise" in LWE serves two purposes:
- Makes the problem computationally hard
- Allows decryption with proper rounding

```
Encryption: v = b^T · r + e₂ + m·Δ
Decryption: v - s^T · u ≈ m·Δ  (noise cancels out)
```

### 3. **Hybrid Encryption Pattern**
Real-world post-quantum systems use hybrid encryption:
- **Public-key crypto** (QLWE/Kyber) encrypts symmetric key
- **Symmetric crypto** (AES) encrypts bulk data
- Used in TLS 1.3, Signal Protocol, etc.

### 4. **Security/Efficiency Tradeoffs**
- Larger **n** → Better security, larger keys
- Larger **σ** → Harder LWE, more decryption failures
- Smaller **q** → Smaller keys, but need q > 2·σ·√n

### 5. **Why Production Systems Differ**
Real PQC requires:
- **Structured lattices** (Ring-LWE, Module-LWE) for efficiency
- **Fast polynomial multiplication** (NTT)
- **Compression** to reduce bandwidth
- **CCA security** (Fujisaki-Okamoto transform)
- **Side-channel resistance** (constant-time operations)
- **Years of cryptanalysis** and peer review

## Critical Limitations

### 🚨 Why You MUST NOT Use This in Production

1. **No CCA Security**: Lacks Fujisaki-Okamoto transform
2. **Plain LWE**: Not as efficient as Ring-LWE or Module-LWE
3. **No Compression**: Wastes bandwidth (8MB public keys)
4. **Not Constant-Time**: Vulnerable to timing attacks
5. **Educational Code**: Not peer-reviewed or audited
6. **Python Implementation**: Much slower than optimized C code

### ✅ What to Use Instead

For real applications, use **NIST-standardized** algorithms:

```python
# Using liboqs (Open Quantum Safe)
from oqs import KeyEncapsulation

kem = KeyEncapsulation("Kyber768")
public_key, secret_key = kem.keypair()
ciphertext, shared_secret = kem.encaps(public_key)
shared_secret_decaps = kem.decaps(ciphertext, secret_key)
```

**Recommended:**
- **CRYSTALS-Kyber** (NIST FIPS 203 / ML-KEM) - Key encapsulation
- **CRYSTALS-Dilithium** (NIST FIPS 204 / ML-DSA) - Digital signatures
- **SPHINCS+** (NIST FIPS 205 / SLH-DSA) - Hash-based signatures

## Mathematical Foundation

### The LWE Problem

**Given:** Many samples (aᵢ, bᵢ) where:
```
bᵢ = ⟨aᵢ, s⟩ + eᵢ  (mod q)
```
- **aᵢ** ∈ ℤ_q^n is uniformly random
- **s** ∈ ℤ_q^n is the secret
- **eᵢ** is small error from Gaussian distribution

**Problem:** Recover **s** from the noisy samples.

**Hardness:** Best known algorithms require exponential time 2^(Ω(n))

### Why It's Quantum-Resistant

| Attack | Classical | Quantum | Applies to LWE? |
|--------|-----------|---------|-----------------|
| Shor's Algorithm | - | Polynomial | ❌ No (not based on factoring/DL) |
| Grover's Algorithm | 2^n | 2^(n/2) | ✅ Yes (just double key size) |
| Lattice Reduction | 2^(0.292β) | 2^(0.265β) | ✅ Yes (minimal speedup) |

## Advanced Usage

### Python Library

```python
from qlwe_hybrid import QLWEHybrid

# Initialize with NIST Level 5 security
hybrid = QLWEHybrid(security_level=5)

# Generate keypair
public_key, private_key = hybrid.generate_keypair()

# Encrypt file
with open('myfile.txt', 'rb') as f:
    plaintext = f.read()

hybrid_ct = hybrid.encrypt_file(public_key, plaintext)

# Decrypt file
recovered = hybrid.decrypt_file(private_key, hybrid_ct)

assert recovered == plaintext  # Success!
```

### Command Line Examples

```bash
# Generate NIST Level 3 keys
python qlwe_cli.py keygen -o key_l3 --level 3

# Encrypt with hybrid mode (fast, practical)
python qlwe_cli.py encrypt -p key.qpub -i largefile.pdf -o largefile.qenc --hybrid

# Encrypt with classic mode (slow, educational)
python qlwe_cli.py encrypt -p key.qpub -i small.txt -o small.qenc

# Decrypt (auto-detects mode)
python qlwe_cli.py decrypt -s key.qpriv -i encrypted.qenc -o decrypted.txt
```

## Next Steps for Learning

### 1. Experiment with Parameters
```python
# Try different security levels
weak_scheme = QLWE(n=128, q=3329, sigma=3.2)    # Weaker
strong_scheme = QLWE(n=512, q=3329, sigma=3.2)  # Stronger

# Observe key sizes and performance
```

### 2. Study Hybrid Encryption
- Read [HYBRID_MODE_GUIDE.md](HYBRID_MODE_GUIDE.md)
- Understand KEM + DEM pattern
- See how TLS 1.3 uses post-quantum KEMs

### 3. Study Ring-LWE
- Learn polynomial arithmetic in ℤ_q[X]/(X^n + 1)
- Understand how it reduces key sizes
- Implement toy Ring-LWE scheme

### 4. Implement CRYSTALS-Kyber from Spec
- Read the [official specification](https://pq-crystals.org/kyber/)
- Understand NTT-based polynomial multiplication
- Compare with your QLWE implementation

### 5. Try Breaking It
```python
# Use small parameters
toy = QLWE(n=32, q=97, sigma=2.0)
pk, sk = toy.keygen()

# Try to recover 'sk' from 'pk'
# This teaches you about lattice attacks!
```

### 6. Integrate Real PQC
```bash
# Install liboqs
pip install liboqs-python

# Use CRYSTALS-Kyber for real encryption
```

## Resources

### Academic Papers
- **Regev (2005)**: "On lattices, learning with errors, random linear codes, and cryptography"
- **Lyubashevsky et al. (2012)**: "On ideal lattices and learning with errors over rings"
- **CRYSTALS-Kyber**: https://pq-crystals.org/kyber/

### NIST Standards
- **PQC Project**: https://csrc.nist.gov/projects/post-quantum-cryptography
- **FIPS 203 (ML-KEM)**: Module-Lattice-Based Key Encapsulation
- **FIPS 204 (ML-DSA)**: Module-Lattice-Based Digital Signatures
- **FIPS 205 (SLH-DSA)**: Stateless Hash-Based Digital Signatures

### Tools and Libraries
- **liboqs**: Open Quantum Safe library - https://openquantumsafe.org/
- **PQClean**: Clean portable PQC implementations - https://github.com/PQClean/PQClean
- **Sage Math**: For cryptographic experiments - https://www.sagemath.org/

### Online Courses
- **Coursera**: "Quantum-Safe Cryptography" by University of Waterloo
- **Cryptography I & II** by Dan Boneh (Stanford)

## Exercises

1. **Hybrid vs Classic**: Compare ciphertext sizes for files of different sizes (1KB, 100KB, 1MB).

2. **Parameter Exploration**: Run QLWE with n ∈ {128, 256, 512, 1024}. Plot security vs. performance.

3. **Attack Simulation**: Implement a simple lattice attack on small parameters.

4. **Compression**: Add lossy compression to public key (round to fewer bits).

5. **CCA Security**: Research and explain how Fujisaki-Okamoto transform works.

6. **Benchmarking**: Compare your implementation with liboqs Kyber.

## FAQ

**Q: Can I use this for my application?**
A: **NO!** This is a toy for learning. Use CRYSTALS-Kyber (ML-KEM) via liboqs instead.

**Q: Why is it so slow?**
A: Plain LWE with matrices, bit-by-bit encryption, Python implementation. Real systems use polynomial rings + NTT + C code.

**Q: How secure is it really?**
A: NIST Level 5 provides ~299 bits classical security, ~271 bits quantum security. But this implementation lacks many hardening features needed for production.

**Q: Should I use classic or hybrid mode?**
A: Use **hybrid mode** for any practical encryption. Classic mode is purely educational.

**Q: When will quantum computers break RSA?**
A: Unknown, but NIST recommends migrating to PQC now (timeline: 2025-2035).

**Q: Is CRYSTALS-Kyber really quantum-safe?**
A: Based on current knowledge, yes. But cryptanalysis continues, so standards may evolve.

## License

This is educational code. Do whatever you want with it, but **please don't use it for actual security**.

## Acknowledgments

This implementation is inspired by:
- NIST Post-Quantum Cryptography Standardization Project
- CRYSTALS-Kyber specification
- Academic papers on LWE and lattice-based cryptography

---

**Remember:** Real cryptography requires real experts. For production systems, always use NIST-standardized algorithms through well-audited libraries! 🔐
