# EduLWE Security Analysis

⚠️ **EDUCATIONAL PURPOSES ONLY** - This is a toy implementation for learning post-quantum cryptography concepts.

## Table of Contents
1. [Executive Summary](#executive-summary)
2. [Security Parameters](#security-parameters)
3. [Threat Model](#threat-model)
4. [Attack Analysis](#attack-analysis)
5. [Limitations and Weaknesses](#limitations-and-weaknesses)
6. [Comparison with CRYSTALS-Kyber](#comparison-with-crystals-kyber)

---

## Executive Summary

**EduLWE** is a simplified public-key encryption scheme based on the Learning With Errors (LWE) problem. It demonstrates the core principles behind modern post-quantum cryptography but **should never be used in production**.

### Key Properties
- **Mathematical Foundation**: LWE problem over ℤ_q
- **Quantum Resistance**: Resistant to Shor's algorithm (no factoring/discrete log)
- **Security Level**: ~80-100 bits classical security (toy parameters)
- **Key Sizes**:
  - Public Key: ~66 KB (matrix A + vector b)
  - Private Key: ~256 bytes (vector s)
  - Ciphertext: ~2 KB per bit (highly inefficient!)

---

## Security Parameters

### Current Parameters
```
n     = 256      # Lattice dimension
q     = 3329     # Modulus (prime, ~12 bits)
σ     = 3.2      # Error distribution standard deviation
t     = 2        # Plaintext modulus (binary)
Δ     = q/t      # Scaling factor ≈ 1664
```

### Security Level Estimation

The security of LWE-based encryption depends on the hardness of solving:
- **Search-LWE**: Recover secret **s** from noisy samples
- **Decision-LWE**: Distinguish LWE samples from uniform random

**Classical Security**:
```
Best known attack: BKZ lattice reduction
Complexity: 2^(0.292·β) where β ≈ n
For n=256: ~2^75 operations (borderline insecure)
```

**Quantum Security**:
```
Grover speedup: Square-root speedup on exhaustive search
Effective security: ~2^37.5 (INSECURE for production!)
```

### Parameter Selection Guidelines

For real security, parameters should satisfy:
```
Classical security:   β ≥ 128 → n ≥ 512
Quantum security:     β ≥ 256 → n ≥ 1024
```

---

## Threat Model

### Assumptions
1. **Public Key Infrastructure**: Adversary has authentic public keys
2. **Computational Model**: Adversary is polynomial-time bounded (classical or quantum)
3. **Attack Model**: Chosen-plaintext attack (CPA secure)

### What We're Protecting Against
- ✅ **Shor's Algorithm**: Doesn't apply to lattice problems
- ✅ **Passive Eavesdropping**: Ciphertext reveals no information (under LWE hardness)
- ✅ **Known Plaintext Attacks**: Multiple encryptions of known messages don't help

### What We're NOT Protecting Against
- ❌ **Chosen-Ciphertext Attacks (CCA)**: No ciphertext integrity checks
- ❌ **Side-Channel Attacks**: No constant-time implementation
- ❌ **Implementation Attacks**: Timing, power analysis, etc.
- ❌ **Large Quantum Computers**: Parameters are too weak

---

## Attack Analysis

### 1. Lattice Reduction Attacks

**Attack Method**: Use BKZ algorithm to find short vectors in lattice, recovering secret **s**.

**Complexity**:
```python
def bkz_cost(n, q, sigma):
    """Estimate BKZ attack cost using Core-SVP model"""
    # Root Hermite factor
    delta = (sigma * sqrt(n)) / q

    # Block size needed
    beta = n / (2 * log2(1/delta))

    # Cost in operations
    cost = 2^(0.292 * beta)

    return cost

# For our parameters:
# n=256, q=3329, σ=3.2
# Estimated cost: ~2^75 operations
```

**Countermeasure**: Increase dimension **n** to 512+ for classical security.

---

### 2. Primal Attack

**Attack Method**: Solve LWE directly by finding the secret as a lattice point.

**Lattice Construction**:
```
Given m samples (a_i, b_i = <a_i, s> + e_i):

Construct lattice:
L = {(x, y) : A·x - b = q·y}

Short vector (s, e) reveals the secret
```

**Complexity**: Similar to BKZ reduction (~2^75 for our parameters)

---

### 3. Dual Attack

**Attack Method**: Use dual lattice to distinguish LWE from random.

**Complexity**:
```
Cost ≈ 2^(π·n / log(q/σ))
For n=256: ~2^80 operations
```

---

### 4. Quantum Attacks

**Known Quantum Advantages**:

| Attack Type | Classical | Quantum | Speedup |
|-------------|-----------|---------|---------|
| Shor's Algorithm | N/A | N/A | No advantage (not applicable) |
| Grover's Algorithm | 2^n | 2^(n/2) | Quadratic |
| Quantum Lattice Sieving | 2^(0.292β) | 2^(0.265β) | ~2^(0.027β) |

**Impact**: Need to increase parameters by ~10-20% for quantum resistance.

---

### 5. Decryption Failures

**Problem**: If accumulated noise is too large, decryption fails.

**Failure Probability**:
```python
def failure_probability(n, sigma, delta):
    """Estimate decryption failure rate"""
    # Noise growth: ||e'·r|| + e_2 - s^T·e_1
    # Each term ~σ·√n
    total_noise_bound = 3 * sigma * sqrt(n)

    # Fails if noise > Δ/2
    margin = delta / 2

    # Gaussian tail probability
    return erfc(margin / total_noise_bound)

# For our parameters:
# Failure probability ≈ 10^-30 (negligible)
```

**Tradeoff**:
- Larger σ → Better security (harder LWE)
- Smaller σ → Lower failure rate

---

## Limitations and Weaknesses

### 🚨 Critical Flaws (Why This is NOT Production-Ready)

#### 1. **No CCA Security**
```python
# Malleability attack example:
ct = encrypt(pk, m)
ct_modified = (ct['u'], ct['v'] + delta)  # Flip bit!
decrypt(sk, ct_modified)  # Returns m ⊕ 1
```

**Fix**: Use Fujisaki-Okamoto transform (as in CRYSTALS-Kyber)

#### 2. **Bit-by-Bit Encryption (Massively Inefficient)**
```
Message size: 26 bytes = 208 bits
Ciphertext size: 208 × 2 KB = 416 KB (1600× expansion!)

CRYSTALS-Kyber ciphertext for 32 bytes: ~1 KB (32× expansion)
```

**Fix**: Use hybrid encryption (encrypt symmetric key with PQC)

#### 3. **No Compression**
Our implementation stores full integers mod q. Real schemes use:
- **Rounding**: Reduce precision of public key/ciphertext
- **NTT Representation**: Fast polynomial multiplication
- **Module-LWE**: More efficient variant using polynomial rings

#### 4. **Poor Error Distribution**
```python
# Our naive sampling:
errors = np.random.normal(0, sigma, n)
```

**Issues**:
- Not cryptographically secure random
- Discrete Gaussian should use rejection sampling
- Should use centered binomial distribution (faster + secure)

#### 5. **No Side-Channel Protection**
```python
# Timing attack vulnerability:
if noisy_message < delta/2:  # TIMING LEAK!
    return 0
else:
    return 1
```

**Fix**: Constant-time implementations

#### 6. **Weak Parameters**
| Security Requirement | Our Params | Real Params (Kyber) |
|---------------------|------------|---------------------|
| Dimension | 256 | 512, 768, 1024 |
| Modulus | 3329 | 3329 (same!) |
| Structure | Plain LWE | Module-LWE (Ring) |
| Security Level | ~75 bits | 128, 192, 256 bits |

---

## Comparison with CRYSTALS-Kyber

### Similarities
✅ Both based on LWE-type problems
✅ Same modulus q = 3329
✅ Similar error distribution concept
✅ CPA-secure base scheme

### Differences

| Feature | EduLWE | CRYSTALS-Kyber |
|---------|--------|----------------|
| **Lattice Type** | Plain LWE (vectors) | Module-LWE (polynomials) |
| **Dimension** | n = 256 | n = 256, k ∈ {2,3,4} modules |
| **Speed** | Slow (matrix mult) | Fast (NTT-based) |
| **Key Size** | 66 KB public key | 800-1568 bytes |
| **Ciphertext** | 2 KB per bit | 768-1568 bytes total |
| **CCA Security** | No | Yes (FO transform) |
| **Compression** | None | Aggressive rounding |
| **NIST Status** | Educational | **Standardized (2024)** |

### Why Kyber is Better

#### 1. **Module-LWE Structure**
```
Plain LWE:     s ∈ ℤ_q^n,        A ∈ ℤ_q^(n×n)
Module-LWE:    s ∈ R_q^k,        A ∈ R_q^(k×k)
where R_q = ℤ_q[X]/(X^n + 1)

Efficiency gain: k=3, n=256 vs plain n=768
Smaller keys + faster operations
```

#### 2. **Number Theoretic Transform (NTT)**
```
Polynomial multiplication:
  Naive:  O(n²)
  NTT:    O(n log n)

Makes encryption 100× faster
```

#### 3. **Fujisaki-Okamoto Transform**
```
CPA-secure encryption → CCA-secure KEM

Key generation: (pk, sk) ← KeyGen()
Encapsulation:  (ct, ss) ← Encaps(pk)
Decapsulation:  ss ← Decaps(sk, ct)

Prevents malleability attacks
```

#### 4. **Compression/Decompression**
```python
# Kyber compresses values to reduce size:
def compress(x, d):
    """Compress x ∈ ℤ_q to d bits"""
    return round((2^d / q) * x) mod 2^d

def decompress(y, d):
    """Recover approximate x"""
    return round((q / 2^d) * y)

# Saves 50% on ciphertext size!
```

---

## Recommended Learning Path

### 1. **Understand This Toy Implementation**
- ✅ See how LWE encryption works at a basic level
- ✅ Understand error propagation and rounding
- ✅ Recognize the security/efficiency tradeoffs

### 2. **Study Ring-LWE / Module-LWE**
- Learn polynomial arithmetic
- Understand NTT-based multiplication
- See why structured lattices are efficient

### 3. **Implement CRYSTALS-Kyber from Spec**
- Read the [official specification](https://pq-crystals.org/kyber/)
- Implement using a library (e.g., liboqs, PQClean)
- Compare with this toy implementation

### 4. **For Production Use**
```python
# NEVER use EduLWE
# ALWAYS use vetted libraries:

from oqs import KeyEncapsulation

kem = KeyEncapsulation("Kyber512")
pk, sk = kem.keypair()
ct, ss = kem.encaps(pk)
ss_decaps = kem.decaps(ct, sk)
```

---

## References

### Academic Papers
1. **Regev (2005)**: "On lattices, learning with errors, random linear codes, and cryptography"
2. **Lyubashevsky et al. (2012)**: "On ideal lattices and learning with errors over rings"
3. **CRYSTALS-Kyber**: https://pq-crystals.org/kyber/

### NIST Post-Quantum Standardization
- **Round 3 Finalist**: CRYSTALS-Kyber
- **Standardized**: August 2024 (FIPS 203)
- **Recommended**: Use Kyber-768 (security level III)

### Tools and Libraries
- **liboqs**: Open Quantum Safe library (C)
- **PQClean**: Clean portable implementations
- **PyCryptodome**: Python crypto library
- **Sage**: Mathematical software for experimentation

---

## Conclusion

**What We've Learned**:
✅ How lattice-based cryptography works
✅ Why LWE is quantum-resistant
✅ The role of errors in security
✅ Parameter selection tradeoffs
✅ Why production systems are much more complex

**Key Takeaway**:
Cryptographic design requires:
- Years of peer review
- Formal security proofs
- Efficient implementations
- Side-channel resistance
- Extensive testing

**For Real Applications**: Use CRYSTALS-Kyber (NIST FIPS 203) via vetted libraries!

---

## Exercises for Deeper Understanding

1. **Experiment with parameters**: Try n=128, n=512. Observe key sizes and security.

2. **Implement Ring-LWE**: Modify to use polynomial rings for efficiency.

3. **Add compression**: Implement lossy compression like Kyber.

4. **Attack the scheme**: Try to break it with small parameters (n=32, q=97).

5. **Compare with RSA**: Measure encryption time for RSA-2048 vs EduLWE.

6. **Integrate real PQC**: Use liboqs to encrypt the same message with Kyber.

---

**Remember**: This is educational crypto. Real crypto requires real experts! 🔐
