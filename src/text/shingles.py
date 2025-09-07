"""
Character shingles of length K.
"""
from typing import Set

def char_shingles(s: str, k: int) -> Set[str]:
    s = s or ""
    if k <= 0 or len(s) < k:
        return set()
    return {s[i:i+k] for i in range(len(s) - k + 1)}
