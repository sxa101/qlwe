#!/usr/bin/env python3
"""
QLWE Command Line Tool
======================

A CLI tool for quantum-resistant file encryption using the QLWE algorithm.

⚠️  WARNING: FOR EDUCATIONAL PURPOSES ONLY ⚠️
Never use this in production. Use CRYSTALS-Kyber instead.

Features:
    - NIST security levels (1, 3, 5)
    - Professional Base64 encoding
    - Compact key/ciphertext format

Usage:
    qlwe_cli.py keygen -o <output_prefix> --level <1|3|5>
    qlwe_cli.py encrypt -p <public_key> -i <input_file> -o <output_file>
    qlwe_cli.py decrypt -s <private_key> -i <input_file> -o <output_file>

Examples:
    # Generate NIST Level 5 key pair
    python qlwe_cli.py keygen -o mykey --level 5

    # Encrypt a file
    python qlwe_cli.py encrypt -p mykey.qpub -i secret.txt -o secret.qenc

    # Decrypt a file
    python qlwe_cli.py decrypt -s mykey.qpriv -i secret.qenc -o decrypted.txt
"""

import argparse
import sys
import os
import time
from pathlib import Path
from contextlib import contextmanager
from io import StringIO
import numpy as np
from qlwe_crypto import QLWE
from qlwe_hybrid import QLWEHybrid


@contextmanager
def suppress_stdout():
    """Context manager to temporarily suppress stdout."""
    old_stdout = sys.stdout
    sys.stdout = StringIO()
    try:
        yield
    finally:
        sys.stdout = old_stdout


def format_bytes(num_bytes):
    """Format bytes in human-readable form."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if num_bytes < 1024.0:
            return f"{num_bytes:.2f} {unit}"
        num_bytes /= 1024.0
    return f"{num_bytes:.2f} TB"


def save_public_key(pk, filename):
    """Save public key to file using professional Base64 encoding."""
    encoded = QLWE.encode_public_key(pk)
    with open(filename, 'w') as f:
        f.write(encoded)


def load_public_key(filename):
    """Load Base64-encoded public key from file."""
    with open(filename, 'r') as f:
        encoded = f.read()
    return QLWE.decode_public_key(encoded)


def save_private_key(sk, filename):
    """Save private key to file using professional Base64 encoding."""
    encoded = QLWE.encode_private_key(sk)
    with open(filename, 'w') as f:
        f.write(encoded)

    # Set restrictive permissions on private key file
    try:
        os.chmod(filename, 0o600)  # Owner read/write only
    except Exception:
        pass  # May fail on some systems


def load_private_key(filename):
    """Load Base64-encoded private key from file."""
    with open(filename, 'r') as f:
        encoded = f.read()
    return QLWE.decode_private_key(encoded)


def save_ciphertext(ciphertexts, original_size, filename):
    """Save ciphertext to file using professional Base64 encoding."""
    encoded = QLWE.encode_ciphertext(ciphertexts, original_size)
    with open(filename, 'w') as f:
        f.write(encoded)


def load_ciphertext(filename):
    """Load Base64-encoded ciphertext from file."""
    with open(filename, 'r') as f:
        encoded = f.read()
    return QLWE.decode_ciphertext(encoded)


def command_keygen(args):
    """Generate and save key pair."""
    print("=" * 70)
    print("QLWE Key Generation")
    print("=" * 70)
    print()
    print("⚠️  WARNING: This is demonstration crypto - DO NOT use in production!")
    print()

    # Generate output filenames with professional extensions
    pub_filename = f"{args.output}.qpub"
    priv_filename = f"{args.output}.qpriv"

    # Check if files already exist
    if os.path.exists(pub_filename) and not args.force:
        print(f"❌ Error: {pub_filename} already exists. Use --force to overwrite.")
        return 1
    if os.path.exists(priv_filename) and not args.force:
        print(f"❌ Error: {priv_filename} already exists. Use --force to overwrite.")
        return 1

    # Determine parameters based on security level
    NIST_LEVELS = {
        1: {'n': 256, 'q': 3329, 'desc': 'Level 1 (128-bit classical, 64-bit quantum)'},
        3: {'n': 512, 'q': 7681, 'desc': 'Level 3 (192-bit classical, 96-bit quantum)'},
        5: {'n': 1024, 'q': 12289, 'desc': 'Level 5 (256-bit classical, 128-bit quantum)'},
    }

    # Use custom parameters if provided, otherwise use NIST level
    if args.dimension is None:
        dimension = NIST_LEVELS[args.level]['n']
        level_desc = NIST_LEVELS[args.level]['desc']
    else:
        dimension = args.dimension
        level_desc = f'Custom (n={dimension})'

    if args.modulus is None:
        modulus = NIST_LEVELS.get(args.level, {}).get('q', 3329)
    else:
        modulus = args.modulus

    sigma = args.sigma

    # Calculate security levels
    classical_bits = int(0.292 * dimension)
    quantum_bits = int(0.265 * dimension)

    # Initialize scheme
    print(f"Security Level: NIST {level_desc}")
    print()
    print(f"Parameters:")
    print(f"  Dimension (n): {dimension}")
    print(f"  Modulus (q): {modulus}")
    print(f"  Error σ: {sigma}")
    print()
    print(f"Security Strength:")
    print(f"  Classical: ~{classical_bits} bits")
    print(f"  Quantum:   ~{quantum_bits} bits")

    # Check compliance
    if args.level == 5:
        meets_classical = classical_bits >= 256
        meets_quantum = quantum_bits >= 128
        print(f"  NIST Level 5 Compliance: {'✓' if (meets_classical and meets_quantum) else '✗'}")
    print()

    with suppress_stdout():
        scheme = QLWE(n=dimension, q=modulus, sigma=sigma)

    # Generate keys
    print("🔑 Generating key pair...")
    if dimension >= 1024:
        print("   (This may take a moment with n=1024...)")
    start = time.time()
    with suppress_stdout():
        pk, sk = scheme.keygen()
    elapsed = time.time() - start
    print(f"✓ Keys generated in {elapsed*1000:.2f} ms")
    print()

    # Calculate sizes
    pk_size = pk['A'].nbytes + pk['b'].nbytes
    sk_size = sk['s'].nbytes

    # Save keys
    print("💾 Saving keys...")
    save_public_key(pk, pub_filename)
    save_private_key(sk, priv_filename)

    print(f"✓ Public key saved to:  {pub_filename} ({format_bytes(os.path.getsize(pub_filename))})")
    print(f"✓ Private key saved to: {priv_filename} ({format_bytes(os.path.getsize(priv_filename))})")
    print()

    print("�� Key Information:")
    print(f"  Public key size:  {format_bytes(pk_size)}")
    print(f"  Private key size: {format_bytes(sk_size)}")
    print(f"  Classical security: ~{classical_bits} bits")
    print(f"  Quantum security:   ~{quantum_bits} bits")
    print()

    print("⚠️  IMPORTANT: Keep your private key (.priv) secure!")
    print("   Anyone with access to it can decrypt your files.")
    print()

    return 0


def command_encrypt(args):
    """Encrypt a file."""
    print("=" * 70)
    print("QLWE File Encryption")
    print("=" * 70)
    print()

    # Check input file exists
    if not os.path.exists(args.input):
        print(f"❌ Error: Input file not found: {args.input}")
        return 1

    # Check public key exists
    if not os.path.exists(args.public_key):
        print(f"❌ Error: Public key not found: {args.public_key}")
        return 1

    # Check output file
    if os.path.exists(args.output) and not args.force:
        print(f"❌ Error: Output file already exists: {args.output}")
        print("   Use --force to overwrite.")
        return 1

    # Load public key
    print(f"🔑 Loading public key from {args.public_key}...")
    try:
        pk = load_public_key(args.public_key)
        print(f"✓ Public key loaded")
    except Exception as e:
        print(f"❌ Error loading public key: {e}")
        return 1
    print()

    # Read input file
    input_size = os.path.getsize(args.input)
    print(f"📄 Reading input file: {args.input} ({format_bytes(input_size)})")

    # Determine encryption mode
    if args.hybrid:
        print(f"🔀 Mode: Hybrid (QLWE + AES-256-GCM)")
    else:
        print(f"🔀 Mode: Classic (bit-by-bit QLWE)")
        if input_size > 1024 * 1024:  # 1 MB
            print(f"⚠️  Warning: Large file detected. This may take a while...")
            print(f"   Classic mode encrypts bit-by-bit, so {format_bytes(input_size)} will take time.")
            print(f"   Consider using --hybrid mode for faster encryption.")
            response = input("   Continue? (y/n): ")
            if response.lower() != 'y':
                print("Aborted.")
                return 1

    with open(args.input, 'rb') as f:
        plaintext = f.read()
    print(f"✓ Read {len(plaintext)} bytes")
    print()

    # Encrypt based on mode
    if args.hybrid:
        # Hybrid mode: QLWE + AES
        print(f"🔒 Encrypting with hybrid mode...")
        print(f"   Step 1: Encapsulating AES key with QLWE...")
        start = time.time()

        hybrid = QLWEHybrid(security_level=args.level)
        hybrid_ct = hybrid.encrypt_file(pk, plaintext)

        elapsed = time.time() - start
        print(f"   Step 2: Encrypting data with AES-256-GCM...")
        print(f"✓ Encrypted in {elapsed:.2f} seconds")
        print()

        # Save hybrid ciphertext
        print(f"💾 Saving ciphertext to {args.output}...")
        encoded = hybrid.encode_hybrid_ciphertext(hybrid_ct)
        with open(args.output, 'w') as f:
            f.write(encoded)
    else:
        # Classic mode: bit-by-bit QLWE
        n = len(pk['b'])
        with suppress_stdout():
            scheme = QLWE(n=n, q=args.modulus, sigma=args.sigma)

        print(f"🔒 Encrypting {len(plaintext)} bytes ({len(plaintext) * 8} bits)...")
        start = time.time()

        with suppress_stdout():
            ciphertexts = scheme.encrypt_bytes(pk, plaintext)

        elapsed = time.time() - start
        print(f"✓ Encrypted in {elapsed:.2f} seconds")
        print()

        # Save ciphertext
        print(f"💾 Saving ciphertext to {args.output}...")
        save_ciphertext(ciphertexts, len(plaintext), args.output)

    output_size = os.path.getsize(args.output)
    expansion = output_size / input_size if input_size > 0 else 0

    print(f"✓ Ciphertext saved ({format_bytes(output_size)})")
    print()

    print("📊 Encryption Statistics:")
    print(f"  Input size:     {format_bytes(input_size)}")
    print(f"  Output size:    {format_bytes(output_size)}")
    print(f"  Expansion:      {expansion:.1f}× ({expansion * 100:.0f}%)")
    print(f"  Time:           {elapsed:.2f} seconds")
    print(f"  Speed:          {input_size / elapsed:.0f} bytes/sec")
    if args.hybrid:
        print(f"  Mode:           Hybrid (quantum-resistant key + AES data)")
    else:
        print(f"  Mode:           Classic (bit-by-bit)")
    print()

    return 0


def command_decrypt(args):
    """Decrypt a file."""
    print("=" * 70)
    print("QLWE File Decryption")
    print("=" * 70)
    print()

    # Check input file exists
    if not os.path.exists(args.input):
        print(f"❌ Error: Input file not found: {args.input}")
        return 1

    # Check private key exists
    if not os.path.exists(args.private_key):
        print(f"❌ Error: Private key not found: {args.private_key}")
        return 1

    # Check output file
    if os.path.exists(args.output) and not args.force:
        print(f"❌ Error: Output file already exists: {args.output}")
        print("   Use --force to overwrite.")
        return 1

    # Load private key
    print(f"🔑 Loading private key from {args.private_key}...")
    try:
        sk = load_private_key(args.private_key)
        print(f"✓ Private key loaded")
    except Exception as e:
        print(f"❌ Error loading private key: {e}")
        return 1
    print()

    # Load ciphertext and detect mode
    input_size = os.path.getsize(args.input)
    print(f"📄 Loading ciphertext from {args.input} ({format_bytes(input_size)})...")

    # Try to detect if it's hybrid mode
    is_hybrid = False
    try:
        with open(args.input, 'r') as f:
            encoded = f.read()

        # Try to detect format
        import json
        import base64
        try:
            json_str = base64.b64decode(encoded.encode('utf-8')).decode('utf-8')
            data = json.loads(json_str)
            if data.get('mode') == 'hybrid':
                is_hybrid = True
        except:
            pass
    except:
        pass

    if is_hybrid:
        print(f"🔀 Detected: Hybrid mode ciphertext")
        print()

        # Decrypt with hybrid mode
        hybrid = QLWEHybrid(security_level=args.level)

        with open(args.input, 'r') as f:
            encoded = f.read()

        hybrid_ct = hybrid.decode_hybrid_ciphertext(encoded)

        print(f"🔓 Decrypting with hybrid mode...")
        print(f"   Step 1: Decapsulating AES key with QLWE...")
        start = time.time()

        plaintext = hybrid.decrypt_file(sk, hybrid_ct)

        elapsed = time.time() - start
        print(f"   Step 2: Decrypting data with AES-256-GCM...")
        print(f"✓ Decrypted in {elapsed:.2f} seconds")
        print()

        original_size = len(plaintext)
    else:
        print(f"🔀 Detected: Classic mode ciphertext")

        try:
            ciphertexts, original_size = load_ciphertext(args.input)
            print(f"✓ Loaded {len(ciphertexts)} encrypted bits")
            print(f"  Original size: {format_bytes(original_size)}")
        except Exception as e:
            print(f"❌ Error loading ciphertext: {e}")
            return 1
        print()

        # Initialize scheme
        n = len(sk['s'])
        with suppress_stdout():
            scheme = QLWE(n=n, q=args.modulus, sigma=args.sigma)

        # Decrypt
        print(f"🔓 Decrypting {original_size} bytes...")
        start = time.time()

        with suppress_stdout():
            plaintext = scheme.decrypt_bytes(sk, ciphertexts, original_size)

        elapsed = time.time() - start
        print(f"✓ Decrypted in {elapsed:.2f} seconds")
        print()

    # Save plaintext
    print(f"💾 Saving plaintext to {args.output}...")
    with open(args.output, 'wb') as f:
        f.write(plaintext)

    output_size = os.path.getsize(args.output)
    print(f"✓ Plaintext saved ({format_bytes(output_size)})")
    print()

    print("📊 Decryption Statistics:")
    print(f"  Ciphertext size: {format_bytes(input_size)}")
    print(f"  Plaintext size:  {format_bytes(output_size)}")
    print(f"  Time:            {elapsed:.2f} seconds")
    print(f"  Speed:           {output_size / elapsed:.0f} bytes/sec")
    if is_hybrid:
        print(f"  Mode:            Hybrid (quantum-resistant key + AES data)")
    else:
        print(f"  Mode:            Classic (bit-by-bit)")
    print()

    return 0


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='QLWE: Quantum-Resistant Encryption CLI',
        epilog='⚠️  FOR DEMONSTRATION ONLY - Use CRYSTALS-Kyber for production!'
    )

    subparsers = parser.add_subparsers(dest='command', help='Command to execute')

    # Keygen command
    keygen_parser = subparsers.add_parser('keygen', help='Generate key pair')
    keygen_parser.add_argument('-o', '--output', required=True,
                              help='Output filename prefix (will create .qpub and .qpriv files)')
    keygen_parser.add_argument('-l', '--level', type=int, choices=[1, 3, 5], default=1,
                              help='NIST security level: 1 (128-bit), 3 (192-bit), 5 (256-bit) (default: 1)')
    keygen_parser.add_argument('-n', '--dimension', type=int, default=None,
                              help='Lattice dimension (overrides --level)')
    keygen_parser.add_argument('-q', '--modulus', type=int, default=None,
                              help='Modulus (overrides --level)')
    keygen_parser.add_argument('--sigma', type=float, default=3.2,
                              help='Error distribution parameter (default: 3.2)')
    keygen_parser.add_argument('-f', '--force', action='store_true',
                              help='Overwrite existing key files')

    # Encrypt command
    encrypt_parser = subparsers.add_parser('encrypt', help='Encrypt a file')
    encrypt_parser.add_argument('-p', '--public-key', required=True,
                               help='Public key file (.qpub)')
    encrypt_parser.add_argument('-i', '--input', required=True,
                               help='Input plaintext file')
    encrypt_parser.add_argument('-o', '--output', required=True,
                               help='Output ciphertext file')
    encrypt_parser.add_argument('--hybrid', action='store_true',
                               help='Use hybrid mode (QLWE + AES-256-GCM) for efficient encryption')
    encrypt_parser.add_argument('-l', '--level', type=int, choices=[1, 3, 5], default=5,
                               help='NIST security level for hybrid mode (default: 5)')
    encrypt_parser.add_argument('-q', '--modulus', type=int, default=3329,
                               help='Modulus for classic mode (default: 3329)')
    encrypt_parser.add_argument('-s', '--sigma', type=float, default=3.2,
                               help='Error distribution parameter (default: 3.2)')
    encrypt_parser.add_argument('-f', '--force', action='store_true',
                               help='Overwrite existing output file')

    # Decrypt command
    decrypt_parser = subparsers.add_parser('decrypt', help='Decrypt a file')
    decrypt_parser.add_argument('-s', '--private-key', required=True,
                               help='Private key file (.qpriv)')
    decrypt_parser.add_argument('-i', '--input', required=True,
                               help='Input ciphertext file')
    decrypt_parser.add_argument('-o', '--output', required=True,
                               help='Output plaintext file')
    decrypt_parser.add_argument('-l', '--level', type=int, choices=[1, 3, 5], default=5,
                               help='NIST security level for hybrid mode (default: 5)')
    decrypt_parser.add_argument('-q', '--modulus', type=int, default=3329,
                               help='Modulus for classic mode (default: 3329)')
    decrypt_parser.add_argument('--sigma', type=float, default=3.2,
                               help='Error distribution parameter (default: 3.2)')
    decrypt_parser.add_argument('-f', '--force', action='store_true',
                               help='Overwrite existing output file')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    # Suppress verbose output from EduLWE for CLI usage
    import warnings
    warnings.filterwarnings('ignore')

    # Execute command
    if args.command == 'keygen':
        return command_keygen(args)
    elif args.command == 'encrypt':
        return command_encrypt(args)
    elif args.command == 'decrypt':
        return command_decrypt(args)
    else:
        parser.print_help()
        return 1


if __name__ == '__main__':
    sys.exit(main())
