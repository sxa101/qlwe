#!/usr/bin/env python3
"""Test single byte encryption/decryption"""

import sys
from io import StringIO
import numpy as np
from qlwe_crypto import QLWE

# Create scheme with t=256
old_stdout = sys.stdout
sys.stdout = StringIO()

qlwe = QLWE(n=1024, q=65537, sigma=3.2, t=256)
pk, sk = qlwe.keygen()

sys.stdout = old_stdout

# Test specific byte values
test_values = [0, 1, 127, 128, 255, 42, 200]

print("Testing byte encryption/decryption:")
print(f"q = {qlwe.q}, t = {qlwe.t}, delta = {qlwe.delta}")
print()

for val in test_values:
    ct = qlwe.encrypt(pk, val)

    # Manual decrypt to see noisy value
    s = sk['s']
    u = ct['u']
    v = ct['v']
    noisy = (v - s.T @ u) % qlwe.q

    recovered = qlwe.decrypt(sk, ct)

    expected_noisy = (val * qlwe.delta) % qlwe.q
    rounded = round(noisy / qlwe.delta) % qlwe.t

    status = "OK" if recovered == val else "FAIL"
    print(f"  Val: {val:3d}, Expected noisy: {expected_noisy:6d}, Got noisy: {noisy:6d}, Round: {rounded:3d}, Recovered: {recovered:3d}  [{status}]")

# Test multiple encryptions of same value
print("\nTesting consistency (same value, multiple encryptions):")
val = 123
for i in range(10):
    ct = qlwe.encrypt(pk, val)
    recovered = qlwe.decrypt(sk, ct)
    status = "OK" if recovered == val else "FAIL"
    print(f"  Trial {i+1}: {val} -> {recovered}  [{status}]")
