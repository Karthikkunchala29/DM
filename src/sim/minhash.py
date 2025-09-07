"""
Lightweight MinHash implementation (no external libraries).
- Universal hashing over 64-bit shingle hashes.
- Large prime modulo to minimize collisions.
"""
from __future__ import annotations
import hashlib, random
from typing import Iterable, List, Tuple

# 64-bit large-ish prime (actually near 2^61-1 would be nicer; we keep a 32-bit safe prime)
# Use a big prime > 2**32; this one is commonly used.
P = 4294967311

def _shingle_int(s: str) -> int:
    # Stable hash -> int (64-bit) via blake2b
    h = hashlib.blake2b(s.encode("utf-8"), digest_size=8).digest()
    return int.from_bytes(h, "big")

class MinHasher:
    def __init__(self, num_perm: int = 100, seed: int = 42):
        self.num_perm = num_perm
        rnd = random.Random(seed)
        # generate (a, b) pairs for universal hash: (a*x + b) % P
        self.funcs: List[Tuple[int, int]] = [(rnd.randrange(1, P-1), rnd.randrange(0, P-1)) for _ in range(num_perm)]

    def signature(self, shingles: Iterable[str]) -> List[int]:
        # init signature with +inf-ish
        sig = [P] * self.num_perm
        # pre-hash shingles to ints
        ints = [(_shingle_int(s) % P) for s in shingles]
        for i, (a, b) in enumerate(self.funcs):
            m = P
            for x in ints:
                val = (a * x + b) % P
                if val < m:
                    m = val
            sig[i] = m if m != P else 0
        return sig
