#!/usr/bin/env python3
"""Simple test to debug hybrid encryption"""

import sys
from io import StringIO
from qlwe_hybrid import QLWEHybrid

# Suppress verbose output
old_stdout = sys.stdout
sys.stdout = StringIO()

print("Testing simple hybrid encryption...")
hybrid = QLWEHybrid(security_level=5)
pk, sk = hybrid.generate_keypair()

sys.stdout = old_stdout

# Test message
test_message = b"Hello, World!"
print(f"Original: {test_message}")
print(f"Size: {len(test_message)} bytes")
print()

# Encrypt
print("Encrypting...")
hybrid_ct = hybrid.encrypt_file(pk, test_message)
print("Done!")
print()

# Decrypt
print("Decrypting...")
try:
    recovered = hybrid.decrypt_file(sk, hybrid_ct)
    print("Done!")
    print()

    print(f"Recovered: {recovered}")
    if recovered == test_message:
        print("SUCCESS!")
    else:
        print("FAIL - mismatch")
        print(f"Expected: {test_message.hex()}")
        print(f"Got:      {recovered.hex()}")
except Exception as e:
    print(f"ERROR: {e}")

    # Debug - check if we can decrypt the AES key correctly
    print("\nDebugging AES key decryption...")
    import os
    test_key = os.urandom(32)
    print(f"Test key: {test_key.hex()}")

    # Encrypt each byte
    kem_ct = []
    for byte_val in list(test_key):
        ct = hybrid.qlwe.encrypt(pk, byte_val)
        kem_ct.append(ct)

    # Decrypt each byte
    recovered_bytes = []
    for ct in kem_ct:
        byte_val = hybrid.qlwe.decrypt(sk, ct)
        recovered_bytes.append(byte_val)

    recovered_key = bytes(recovered_bytes)
    print(f"Recovered: {recovered_key.hex()}")

    if recovered_key == test_key:
        print("AES key encryption/decryption works!")
    else:
        print("AES key encryption/decryption FAILS!")
        # Find mismatches
        for i, (orig, rec) in enumerate(zip(test_key, recovered_key)):
            if orig != rec:
                print(f"  Byte {i}: {orig} -> {rec} (error)")
