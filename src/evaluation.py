"""Evaluation helpers for classification and latency-risk ranking."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, average_precision_score, f1_score, precision_score, recall_score, roc_auc_score


def evaluate_classifier(name: str, y_true, y_pred, y_score) -> dict:
    """Compute a compact set of metrics for long-pause prediction."""
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    y_score = np.asarray(y_score)
    return {
        "method": name,
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred, zero_division=0),
        "f1": f1_score(y_true, y_pred, zero_division=0),
        "roc_auc": roc_auc_score(y_true, y_score),
        "average_precision": average_precision_score(y_true, y_score),
    }


def metrics_to_frame(metrics: list[dict]) -> pd.DataFrame:
    """Convert metric dictionaries to a rounded DataFrame."""
    return pd.DataFrame(metrics).round(4)
