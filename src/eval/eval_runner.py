"""
Evaluation runner (stub to extend in Exercise 3).
- Build Top-100 products by |similar_item|.
- For each product, get Top-10 predictions (PST & PSD) and compute precision@10, MAP@10.
Fill in `build_eval_set` and `evaluate` as your next step.
"""
from __future__ import annotations
from typing import List, Dict, Any, Set, Tuple

def build_eval_set(records: List[Dict[str, Any]], top_n: int = 100) -> List[int]:
    # return indices of records with largest similar_item lists
    items = sorted(
        [(i, len(r.get("similar_item", []))) for i, r in enumerate(records)],
        key=lambda x: x[1],
        reverse=True
    )
    return [i for i, _ in items[:top_n]]

def evaluate():
    # TODO: wire with your index & metrics here.
    pass

if __name__ == "__main__":
    print("Stub. Implement evaluate() for Exercise 3.")
