"""
Basic LSH for MinHash signatures.
- Split signature (length = b*r) into b bands of r rows.
- For each band, use the tuple as a bucket key.
"""
from __future__ import annotations
from typing import Dict, List, Tuple, Iterable, Set

class LSHIndex:
    def __init__(self, bands: int, rows: int):
        assert bands > 0 and rows > 0
        self.bands = bands
        self.rows = rows
        self.buckets: Dict[Tuple[int, Tuple[int, ...]], List[int]] = {}

    def add(self, item_id: int, signature: List[int]) -> None:
        assert len(signature) == self.bands * self.rows, "signature length must equal bands*rows"
        for b in range(self.bands):
            start = b * self.rows
            key = (b, tuple(signature[start:start+self.rows]))
            self.buckets.setdefault(key, []).append(item_id)

    def query(self, signature: List[int]) -> List[int]:
        cand: List[int] = []
        for b in range(self.bands):
            start = b * self.rows
            key = (b, tuple(signature[start:start+self.rows]))
            cand.extend(self.buckets.get(key, []))
        # de-duplicate while preserving order
        seen: Set[int] = set()
        result: List[int] = []
        for c in cand:
            if c not in seen:
                seen.add(c)
                result.append(c)
        return result
