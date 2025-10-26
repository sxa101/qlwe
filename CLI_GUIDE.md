# EduLWE CLI Tool - User Guide

⚠️ **FOR EDUCATIONAL PURPOSES ONLY** - Never use in production!

## Overview

The EduLWE CLI tool provides a simple command-line interface for:
- **Generating** quantum-resistant key pairs
- **Encrypting** files using post-quantum cryptography
- **Decrypting** files back to their original form

## Installation

```bash
# Activate your virtual environment
source venv/bin/activate

# The CLI is ready to use
python edulwe_cli.py --help
```

## Quick Start

### 1. Generate a Key Pair

```bash
python edulwe_cli.py keygen -o mykey
```

This creates two files:
- `mykey.pub` - Public key (can be shared)
- `mykey.priv` - Private key (keep secret!)

### 2. Encrypt a File

```bash
python edulwe_cli.py encrypt -p mykey.pub -i secret.txt -o secret.enc
```

### 3. Decrypt a File

```bash
python edulwe_cli.py decrypt -s mykey.priv -i secret.enc -o decrypted.txt
```

## Commands

### `keygen` - Generate Key Pair

Generates a new public/private key pair for encryption.

**Syntax:**
```bash
python edulwe_cli.py keygen -o <output_prefix> [options]
```

**Required Arguments:**
- `-o, --output` - Output filename prefix (creates `.pub` and `.priv` files)

**Optional Arguments:**
- `-n, --dimension` - Lattice dimension (default: 256)
  - Larger = more secure but slower
  - Values: 128, 256, 512, 1024
- `-q, --modulus` - Modulus (default: 3329)
- `-s, --sigma` - Error distribution parameter (default: 3.2)
- `-f, --force` - Overwrite existing key files

**Examples:**

```bash
# Basic key generation
python edulwe_cli.py keygen -o alice_key

# Generate stronger keys (512-bit dimension)
python edulwe_cli.py keygen -o strong_key -n 512

# Overwrite existing keys
python edulwe_cli.py keygen -o mykey --force
```

**Output:**
```
======================================================================
EduLWE Key Generation
======================================================================

⚠️  WARNING: This is educational crypto - DO NOT use in production!

Initializing EduLWE with parameters:
  Dimension (n): 256
  Modulus (q): 3329
  Error σ: 3.2

🔑 Generating key pair...
✓ Keys generated in 20.71 ms

💾 Saving keys...
✓ Public key saved to:  mykey.pub (752.02 KB)
✓ Private key saved to: mykey.priv (2.14 KB)

🔒 Key Information:
  Public key size:  514.00 KB
  Private key size: 2.00 KB
  Security level:   ~74 bits (classical)

⚠️  IMPORTANT: Keep your private key (.priv) secure!
```

---

### `encrypt` - Encrypt a File

Encrypts a file using a public key.

**Syntax:**
```bash
python edulwe_cli.py encrypt -p <public_key> -i <input> -o <output> [options]
```

**Required Arguments:**
- `-p, --public-key` - Public key file (`.pub`)
- `-i, --input` - Input plaintext file
- `-o, --output` - Output ciphertext file

**Optional Arguments:**
- `-q, --modulus` - Modulus (must match keygen, default: 3329)
- `-s, --sigma` - Error parameter (must match keygen, default: 3.2)
- `-f, --force` - Overwrite existing output file

**Examples:**

```bash
# Encrypt a text file
python edulwe_cli.py encrypt -p alice_key.pub -i message.txt -o message.enc

# Encrypt with custom parameters
python edulwe_cli.py encrypt -p key.pub -i data.bin -o data.enc -q 3329 -s 3.2

# Overwrite existing encrypted file
python edulwe_cli.py encrypt -p key.pub -i new.txt -o existing.enc --force
```

**Output:**
```
======================================================================
EduLWE File Encryption
======================================================================

🔑 Loading public key from alice_key.pub...
✓ Public key loaded

📄 Reading input file: message.txt (67.00 B)
✓ Read 67 bytes

🔒 Encrypting 67 bytes (536 bits)...
✓ Encrypted in 0.07 seconds

💾 Saving ciphertext to message.enc...
✓ Ciphertext saved (1.81 MB)

📊 Encryption Statistics:
  Input size:     67.00 B
  Output size:    1.81 MB
  Expansion:      28392.9× (2839287%)
  Time:           0.07 seconds
  Speed:          992 bytes/sec
```

---

### `decrypt` - Decrypt a File

Decrypts a file using a private key.

**Syntax:**
```bash
python edulwe_cli.py decrypt -s <private_key> -i <input> -o <output> [options]
```

**Required Arguments:**
- `-s, --private-key` - Private key file (`.priv`)
- `-i, --input` - Input ciphertext file
- `-o, --output` - Output plaintext file

**Optional Arguments:**
- `-q, --modulus` - Modulus (must match encryption, default: 3329)
- `--sigma` - Error parameter (must match encryption, default: 3.2)
- `-f, --force` - Overwrite existing output file

**Examples:**

```bash
# Decrypt a file
python edulwe_cli.py decrypt -s alice_key.priv -i message.enc -o message.txt

# Decrypt with custom parameters
python edulwe_cli.py decrypt -s key.priv -i data.enc -o data.bin -q 3329

# Overwrite existing decrypted file
python edulwe_cli.py decrypt -s key.priv -i new.enc -o existing.txt --force
```

**Output:**
```
======================================================================
EduLWE File Decryption
======================================================================

🔑 Loading private key from alice_key.priv...
✓ Private key loaded

📄 Loading ciphertext from message.enc (1.81 MB)...
✓ Loaded 536 encrypted bits
  Original size: 67.00 B

🔓 Decrypting 67 bytes...
✓ Decrypted in 0.00 seconds

💾 Saving plaintext to message.txt...
✓ Plaintext saved (67.00 B)

📊 Decryption Statistics:
  Ciphertext size: 1.81 MB
  Plaintext size:  67.00 B
  Time:            0.00 seconds
  Speed:           27583 bytes/sec
```

---

## Complete Workflow Example

```bash
# 1. Create a secret message
echo "Hello, quantum-resistant world!" > secret.txt

# 2. Generate key pair
python edulwe_cli.py keygen -o mykey

# 3. Encrypt the message
python edulwe_cli.py encrypt -p mykey.pub -i secret.txt -o secret.enc

# 4. Delete original (optional)
rm secret.txt

# 5. Later... decrypt the message
python edulwe_cli.py decrypt -s mykey.priv -i secret.enc -o recovered.txt

# 6. Verify it worked
cat recovered.txt
# Output: Hello, quantum-resistant world!

# 7. Verify files are identical
diff secret.txt recovered.txt && echo "Success!"
```

---

## Use Cases

### Scenario 1: Sharing Encrypted Files

**Alice wants to send Bob an encrypted file:**

```bash
# Bob generates his key pair
python edulwe_cli.py keygen -o bob_key

# Bob sends bob_key.pub to Alice (public, can be shared openly)

# Alice encrypts her file using Bob's public key
python edulwe_cli.py encrypt -p bob_key.pub -i document.pdf -o document.enc

# Alice sends document.enc to Bob (safe to send over insecure channel)

# Bob decrypts using his private key
python edulwe_cli.py decrypt -s bob_key.priv -i document.enc -o document.pdf
```

### Scenario 2: Long-Term Storage

**Encrypting sensitive files for archival:**

```bash
# Generate archive key pair
python edulwe_cli.py keygen -o archive_2025 -n 512  # Higher security

# Encrypt important documents
python edulwe_cli.py encrypt -p archive_2025.pub -i taxes_2025.pdf -o taxes.enc
python edulwe_cli.py encrypt -p archive_2025.pub -i passport.jpg -o passport.enc

# Store archive_2025.priv in a VERY safe place (hardware key, safe, etc.)
# Delete originals if desired

# Years later, decrypt when needed
python edulwe_cli.py decrypt -s archive_2025.priv -i taxes.enc -o taxes_2025.pdf
```

### Scenario 3: Batch Processing

**Encrypt multiple files:**

```bash
# Generate key once
python edulwe_cli.py keygen -o batch_key

# Encrypt all .txt files in current directory
for file in *.txt; do
    python edulwe_cli.py encrypt -p batch_key.pub -i "$file" -o "${file}.enc"
done

# Later, decrypt them all
for file in *.txt.enc; do
    original="${file%.enc}"
    python edulwe_cli.py decrypt -s batch_key.priv -i "$file" -o "decrypted_$original"
done
```

---

## Key File Formats

### Public Key (`.pub`)

JSON format containing:
```json
{
  "A": [[...], [...], ...],  // n×n matrix
  "b": [...],                 // n-dimensional vector
  "type": "EduLWE_PublicKey",
  "version": "1.0"
}
```

**Size:** ~750 KB for n=256

### Private Key (`.priv`)

JSON format containing:
```json
{
  "s": [...],                  // Secret n-dimensional vector
  "type": "EduLWE_PrivateKey",
  "version": "1.0"
}
```

**Size:** ~2 KB for n=256
**Permissions:** Automatically set to 600 (owner read/write only)

### Ciphertext (`.enc`)

JSON format containing:
```json
{
  "ciphertexts": [
    {"u": [...], "v": 1234},   // One per encrypted bit
    {"u": [...], "v": 5678},
    ...
  ],
  "original_size": 67,          // Original plaintext size in bytes
  "type": "EduLWE_Ciphertext",
  "version": "1.0"
}
```

**Size:** ~3.5 KB per byte of plaintext (huge expansion!)

---

## Performance Considerations

### ⚠️ Large File Warning

EduLWE encrypts **bit-by-bit**, making it extremely slow for large files:

| File Size | Encrypted Size | Time (approx) |
|-----------|----------------|---------------|
| 100 bytes | ~3.5 MB | 0.1 seconds |
| 1 KB | ~35 MB | 1 second |
| 10 KB | ~350 MB | 10 seconds |
| 100 KB | ~3.5 GB | 100 seconds |
| 1 MB | ~35 GB | 1000 seconds |

**Recommendation:** Only use for small files (< 1 KB) for educational purposes.

### Performance Tips

1. **Use smaller dimension for testing:**
   ```bash
   python edulwe_cli.py keygen -o test_key -n 128  # Faster but less secure
   ```

2. **Split large files into chunks** (if you must):
   ```bash
   split -b 100 largefile.txt chunk_
   # Encrypt each chunk separately
   ```

3. **For real applications:** Use hybrid encryption:
   - Generate random AES key
   - Encrypt file with AES (fast)
   - Encrypt AES key with EduLWE (small data)

---

## Security Considerations

### 🔐 Key Management

1. **Private Key Security:**
   - Never share your `.priv` file
   - Store in encrypted storage
   - Set restrictive permissions: `chmod 600 *.priv`
   - Consider hardware security modules for production

2. **Public Key Distribution:**
   - Public keys can be freely shared
   - Verify authenticity (use signatures in real systems)
   - Can be posted on websites, emailed, etc.

3. **Key Rotation:**
   - Generate new keys periodically
   - Don't reuse keys indefinitely
   - Keep old keys if you need to decrypt old files

### 🛡️ Limitations

This is **educational crypto**. Real-world issues:

1. **No Authentication:** Can't verify sender identity
2. **No Integrity:** No protection against tampering
3. **No CCA Security:** Vulnerable to chosen-ciphertext attacks
4. **Weak Parameters:** Only ~75 bits classical security
5. **Side-Channel Vulnerable:** Timing attacks possible
6. **Not Audited:** No peer review or certification

### ✅ For Production Use

Use **CRYSTALS-Kyber** (NIST FIPS 203):

```python
from oqs import KeyEncapsulation

kem = KeyEncapsulation("Kyber768")
pk, sk = kem.keypair()
ct, shared_secret = kem.encaps(pk)
# Use shared_secret with AES for file encryption
```

---

## Troubleshooting

### Error: "Public key not found"

```bash
❌ Error: Public key not found: mykey.pub
```

**Solution:** Make sure you ran `keygen` first and the `.pub` file exists.

### Error: "Files already exist"

```bash
❌ Error: mykey.pub already exists. Use --force to overwrite.
```

**Solution:** Either use different filename or add `--force` flag:
```bash
python edulwe_cli.py keygen -o mykey --force
```

### Error: "Invalid key file"

```bash
❌ Error loading public key: Invalid key file: corrupt.pub
```

**Solution:** Key file is corrupted or wrong format. Regenerate keys.

### Decryption Produces Garbage

**Possible causes:**
1. Wrong private key used
2. Wrong parameters (modulus/sigma mismatch)
3. Ciphertext corrupted

**Solution:** Ensure same parameters used for keygen, encrypt, and decrypt.

---

## Advanced Usage

### Custom Security Parameters

```bash
# Ultra-weak (for testing/learning only)
python edulwe_cli.py keygen -o weak -n 128 -q 97 -s 2.0

# Standard (default)
python edulwe_cli.py keygen -o standard -n 256 -q 3329 -s 3.2

# Stronger (slower but more secure)
python edulwe_cli.py keygen -o strong -n 512 -q 3329 -s 3.2

# Maximum (very slow)
python edulwe_cli.py keygen -o maximum -n 1024 -q 3329 -s 3.2
```

### Piping and Redirection

```bash
# Encrypt from stdin (not directly supported, use file)
echo "secret" > /tmp/msg.txt
python edulwe_cli.py encrypt -p key.pub -i /tmp/msg.txt -o secret.enc

# Chain commands
python edulwe_cli.py keygen -o test && \
python edulwe_cli.py encrypt -p test.pub -i data.txt -o data.enc && \
python edulwe_cli.py decrypt -s test.priv -i data.enc -o recovered.txt
```

### Scripting

```bash
#!/bin/bash
# auto_encrypt.sh - Automatically encrypt all files in a directory

KEY_PREFIX="backup_key"
INPUT_DIR="sensitive_files"
OUTPUT_DIR="encrypted_files"

# Generate key if doesn't exist
if [ ! -f "${KEY_PREFIX}.pub" ]; then
    python edulwe_cli.py keygen -o "$KEY_PREFIX"
fi

# Create output directory
mkdir -p "$OUTPUT_DIR"

# Encrypt each file
for file in "$INPUT_DIR"/*; do
    filename=$(basename "$file")
    python edulwe_cli.py encrypt \
        -p "${KEY_PREFIX}.pub" \
        -i "$file" \
        -o "$OUTPUT_DIR/${filename}.enc" \
        --force
    echo "Encrypted: $filename"
done

echo "Done! Private key: ${KEY_PREFIX}.priv"
```

---

## FAQ

**Q: Can I use this for real encryption?**
A: **NO!** This is educational only. Use CRYSTALS-Kyber for production.

**Q: Why are encrypted files so huge?**
A: EduLWE encrypts bit-by-bit without compression. Real systems use hybrid encryption.

**Q: How secure is this?**
A: ~75 bits classical security (with default n=256). Not sufficient for real use.

**Q: What if I lose my private key?**
A: Your encrypted files are unrecoverable. There's no "forgot password" option!

**Q: Can quantum computers break this?**
A: Not with Shor's algorithm. But parameters are too weak for quantum resistance in practice.

**Q: Is the encryption deterministic?**
A: No, it's probabilistic. Same plaintext produces different ciphertexts each time.

**Q: Can I encrypt a directory?**
A: Not directly. Create a tar archive first:
```bash
tar czf archive.tar.gz my_directory/
python edulwe_cli.py encrypt -p key.pub -i archive.tar.gz -o archive.enc
```

---

## Resources

- **Project README:** [README.md](README.md)
- **Security Analysis:** [SECURITY_ANALYSIS.md](SECURITY_ANALYSIS.md)
- **Source Code:** [edulwe_cli.py](edulwe_cli.py)
- **NIST PQC:** https://csrc.nist.gov/projects/post-quantum-cryptography
- **CRYSTALS-Kyber:** https://pq-crystals.org/kyber/

---

**Remember:** This tool is for learning post-quantum cryptography concepts. For real security, use NIST-standardized algorithms! 🔐
