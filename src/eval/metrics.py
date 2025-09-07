from typing import List, Set, Iterable
def precision_at_k(pred: Iterable[str], truth: Set[str], k: int) -> float:
    preds = list(pred)[:k]
    if not preds:
        return 0.0
    hits = sum(1 for p in preds if p in truth)
    return hits / len(preds)

def average_precision_at_k(pred: Iterable[str], truth: Set[str], k: int) -> float:
    preds = list(pred)[:k]
    score = 0.0
    hits = 0
    for i, p in enumerate(preds, 1):
        if p in truth:
            hits += 1
            score += hits / i
    return score / min(len(truth), k) if truth else 0.0

def map_at_k(all_preds: List[List[str]], all_truth: List[Set[str]], k: int) -> float:
    assert len(all_preds) == len(all_truth)
    scores = [average_precision_at_k(pred, truth, k) for pred, truth in zip(all_preds, all_truth)]
    return sum(scores) / len(scores) if scores else 0.0
