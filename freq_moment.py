#!/usr/bin/env python3
"""Frequency moments — F0 (distinct), F1 (count), F2 (self-join)."""
import hashlib, math, random, sys

class F0Estimator:
    """Flajolet-Martin distinct count."""
    def __init__(self, num_hashes=64):
        self.num_hashes = num_hashes
        self.max_zeros = [0] * num_hashes
    def add(self, item):
        for i in range(self.num_hashes):
            h = int(hashlib.sha256(f"{i}:{item}".encode()).hexdigest(), 16)
            zeros = (h & -h).bit_length() - 1 if h else 64
            self.max_zeros[i] = max(self.max_zeros[i], zeros)
    def estimate(self):
        avg = sum(self.max_zeros) / len(self.max_zeros)
        return int(2 ** avg)

class F2Estimator:
    """AMS sketch for second frequency moment."""
    def __init__(self, width=1000, depth=5):
        self.width = width
        self.depth = depth
        self.sketches = [[0]*width for _ in range(depth)]
    def _hash(self, item, i):
        h = int(hashlib.sha256(f"{i}:{item}".encode()).hexdigest(), 16)
        return h % self.width, 1 if (h >> 20) & 1 else -1
    def add(self, item):
        for i in range(self.depth):
            idx, sign = self._hash(item, i)
            self.sketches[i][idx] += sign
    def estimate(self):
        estimates = [sum(x*x for x in row) for row in self.sketches]
        estimates.sort()
        return estimates[len(estimates)//2]

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    distinct = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
    data = [random.randint(0, distinct-1) for _ in range(n)]
    f0 = F0Estimator()
    f2 = F2Estimator()
    for x in data:
        f0.add(x)
        f2.add(x)
    actual_f0 = len(set(data))
    from collections import Counter
    actual_f2 = sum(c*c for c in Counter(data).values())
    print(f"F0 (distinct): est={f0.estimate()}, actual={actual_f0}")
    print(f"F1 (count): {n}")
    print(f"F2 (self-join): est={f2.estimate()}, actual={actual_f2}")
