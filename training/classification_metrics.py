"""Per-class binary metrics; unknown labels excluded, undefined metrics are None."""
import numpy as np
from sklearn.metrics import roc_auc_score

def evaluate(targets, probabilities, class_ids, threshold=0.5):
    y, p = np.asarray(targets, dtype=float), np.asarray(probabilities, dtype=float)
    if y.ndim != 2 or y.shape != p.shape or y.shape[1] != len(class_ids):
        raise ValueError("Expected matching N x C arrays")
    if len(set(class_ids)) != len(class_ids) or not 0 <= threshold <= 1:
        raise ValueError("Invalid class IDs or threshold")
    if not np.isfinite(p).all() or ((p < 0) | (p > 1)).any():
        raise ValueError("Invalid probabilities")
    def ratio(a, b):
        return float(a / b) if b else None
    results = {}
    for i, key in enumerate(class_ids):
        known = ~np.isnan(y[:, i])
        truth, score = y[known, i], p[known, i]
        if not np.isin(truth, [0, 1]).all():
            raise ValueError("Invalid target")
        pred = score >= threshold
        tp = int(((truth == 1) & pred).sum())
        tn = int(((truth == 0) & ~pred).sum())
        fp = int(((truth == 0) & pred).sum())
        fn = int(((truth == 1) & ~pred).sum())
        results[key] = {"tp": tp, "tn": tn, "fp": fp, "fn": fn,
                        "sensitivity": ratio(tp, tp+fn), "specificity": ratio(tn, tn+fp),
                        "precision": ratio(tp, tp+fp), "f1": ratio(2*tp, 2*tp+fp+fn),
                        "auroc": float(roc_auc_score(truth, score)) if len(np.unique(truth)) == 2 else None,
                        "known": int(known.sum())}
    return results
