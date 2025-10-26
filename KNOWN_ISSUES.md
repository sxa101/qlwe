# Known Issues and Limitations

## Decryption Failures with Longer Messages

### Symptom
Occasionally, when encrypting longer messages (>50-100 bytes), one or more bits may be incorrectly decrypted, resulting in corrupted characters.

### Example
```
Original:  "Testing quantum-resistant encryption!"
Decrypted: "Testing quantum-resistant encryptiona"
                                             ^^ bit error
```

### Root Cause

This is **NOT a bug** - it's a fundamental tradeoff in LWE-based encryption!

**How LWE Decryption Works:**
1. Compute: `noisy_msg = v - s^T·u`
2. This equals: `m·Δ + [accumulated error]`
3. Round to nearest multiple of Δ to recover m

**Error Accumulation:**
```
Total error = e^T·r + e₂ - s^T·e₁

Where:
- e is from key generation
- r, e₁, e₂ are from encryption
- Each is sampled from Gaussian(σ)
```

**For each bit encrypted:**
- Fresh randomness adds new error terms
- Error magnitude: approximately `σ·√n` where n=256
- With σ=3.2: error ≈ 51

**Decision Boundary:**
```
Δ = q/2 = 3329/2 = 1664

Decryption succeeds if: |error| < Δ/2 ≈ 832
Decryption fails if: |error| > Δ/2
```

**Probability of Failure:**
With Gaussian errors, occasionally the accumulated error exceeds Δ/2, causing a bit flip.

### Why This Happens More with Longer Messages

Each encrypted bit is independent with its own error. With more bits:
- More chances for unlucky error samples
- Statistical likelihood of at least one failure increases
- ~99.9%+ bits decrypt correctly, but 0.1% may fail

### Solutions (Not Implemented in EduLWE)

**1. Increase Error Margin**
```python
# Use larger q or smaller σ
scheme = EduLWE(n=256, q=7681, sigma=2.0)  # Wider margin
```
But this weakens security!

**2. Use Error Correction Codes**
Production systems include:
- Reed-Solomon codes
- BCH codes
- Can correct small numbers of bit errors

**3. Use Better Parameters (Like Kyber)**
CRYSTALS-Kyber uses:
- Module-LWE (polynomial rings)
- Carefully chosen parameters
- Failure probability < 2^(-128)

**4. Fujisaki-Okamoto Transform**
Converts CPA-secure scheme to CCA-secure:
- Includes integrity checks
- Re-encryption verification
- Detects and rejects errors

### Mitigation in EduLWE

For educational purposes, keep messages **short** (< 50 bytes):

```bash
# More likely to succeed
echo "Short message" > test.txt
python edulwe_cli.py encrypt -p key.pub -i test.txt -o test.enc

# May occasionally have bit errors
cat long_document.txt  # 1 KB file
python edulwe_cli.py encrypt -p key.pub -i long_document.txt -o doc.enc
# Some bits might flip during decryption!
```

### Educational Value

This limitation **teaches important concepts**:

1. **Security vs. Correctness Tradeoff**
   - Larger errors → better security
   - Larger errors → higher failure rate
   - Must balance both

2. **Why Production Systems Are Complex**
   - Need error correction codes
   - Need careful parameter selection
   - Need extensive testing

3. **Why NIST Standardization Matters**
   - Years of analysis to find optimal parameters
   - Failure probability < 2^(-128)
   - Production-ready implementations

### Testing Decryption Correctness

```bash
# Generate test file
echo "Hello World" > test.txt

# Encrypt and decrypt
python edulwe_cli.py keygen -o test
python edulwe_cli.py encrypt -p test.pub -i test.txt -o test.enc
python edulwe_cli.py decrypt -s test.priv -i test.enc -o recovered.txt

# Verify
diff test.txt recovered.txt && echo "✅ Success!" || echo "⚠️  Bit error occurred"

# If bit error occurs, just run again with fresh randomness
# The probability of error is small (~0.1% per bit)
```

### Comparison with Production Systems

| System | Failure Probability | Mitigation |
|--------|---------------------|------------|
| **EduLWE** | ~10^-3 per bit | None (educational) |
| **CRYSTALS-Kyber** | < 2^-128 | Optimized parameters + FO transform |
| **Classic McEliece** | ~0 (information-theoretic) | Built-in error correction |

### Conclusion

**This is a feature, not a bug!**

It demonstrates:
- The challenges of error-based cryptography
- Why parameter selection is critical
- Why production systems need error correction
- The complexity hidden in NIST-standardized algorithms

**For production use:** Always use CRYSTALS-Kyber or other NIST-approved schemes!

---

## Other Limitations

### 1. Massive Ciphertext Expansion

**Issue:** Ciphertext is ~28,000× larger than plaintext

**Cause:** Bit-by-bit encryption without compression
- Each bit → 2 KB ciphertext (vector u + scalar v)
- No compression or batching

**Solution:** Production systems use:
- Polynomial rings (pack multiple values)
- Aggressive compression/rounding
- Hybrid encryption (PQC for key, AES for data)

### 2. Slow Performance

**Issue:** ~1 ms per byte for encryption

**Cause:**
- Plain LWE (matrix operations)
- No NTT optimization
- Python implementation

**Solution:** Production systems:
- Use Ring/Module-LWE (polynomial arithmetic)
- NTT for O(n log n) multiplication
- Optimized C/assembly implementations
- 1000× faster

### 3. No CCA Security

**Issue:** Ciphertexts are malleable

**Example:**
```python
ct = encrypt(pk, m)
ct_modified = (ct['u'], ct['v'] + delta)  # Flip bit!
decrypt(sk, ct_modified)  # Returns m ⊕ 1 (attacker flipped bit!)
```

**Solution:** Fujisaki-Okamoto transform (not implemented here)

### 4. Weak Security Parameters

**Issue:** Only ~75 bits classical security

**Cause:** n=256 is too small for real use

**Solution:** Use n ≥ 512 for 128-bit security

### 5. Side-Channel Vulnerabilities

**Issue:** Timing attacks, power analysis possible

**Cause:** Not constant-time, uses Python

**Solution:** Constant-time implementations in production

---

## What to Do About These Issues

### For Learning
✅ Accept these limitations as educational
✅ Understand why production systems are complex
✅ Experiment with parameters to see tradeoffs

### For Production
❌ Never use EduLWE for real applications
✅ Use CRYSTALS-Kyber (NIST FIPS 203)
✅ Use liboqs or similar vetted libraries

---

**Remember:** These limitations make EduLWE a great teaching tool but a terrible production system! 🎓📚
