#!/usr/bin/env python3
"""layout.py <doppio> <small export> <runs> [GiB]: traces both mappings and compares each outcome with the free space left.
Prediction: the second mapping is refused exactly when the piece below the first and the piece above it are both too small."""
import re, subprocess, sys
exe, f, runs, gib = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else "63000"
TOP, T = 1 << 47, 2 ** 40
n = {"refused": 0, "granted": 0}; wrong = 0; gaps = []
for _ in range(runs):
    p = subprocess.run(["strace", "-e", "trace=mmap", exe, f, "--work-gib", gib], capture_output=True, text=True)
    m = [(int(a), int(b, 16) if b.startswith("0x") else None) for a, b in
         re.findall(r"mmap\(NULL, (\d+), [^)]*\) = (0x[0-9a-f]+|-1)", p.stderr) if int(a) > T]
    (s1, a1), (s2, a2) = m
    below, above = a1, TOP - (a1 + s1)
    gaps.append(above / T)
    fits = below >= s2 or above >= s2
    out = "granted" if a2 is not None else "refused"
    n[out] += 1; wrong += fits != (a2 is not None)
    assert p.returncode == (0 if a2 is not None else 125), p.returncode
print(f"work-gib={gib} runs={runs} {n} disagreeing with the prediction: {wrong}; space above the first mapping: {min(gaps):.2f} to {max(gaps):.2f} TiB")
