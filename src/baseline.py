"""Baseline heuristic for long-pause prediction."""

from __future__ import annotations

import numpy as np
import pandas as pd


class OccupancyHeuristicBaseline:
    """Predict long pauses using heap occupancy before collection.

    The threshold is selected on the training set to match the observed long
    pause rate. This imitates a simple operational rule: high heap occupancy is
    risky, regardless of queue shape or packet granularity.
    """

    def __init__(self) -> None:
        self.threshold_: float | None = None

    def fit(self, X: pd.DataFrame, y: pd.Series) -> "OccupancyHeuristicBaseline":
        if "heap_occupancy_before" not in X:
            raise ValueError("X must contain heap_occupancy_before")
        positive_rate = float(np.mean(y))
        self.threshold_ = float(np.quantile(X["heap_occupancy_before"], 1.0 - positive_rate))
        return self

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        if self.threshold_ is None:
            raise RuntimeError("Baseline must be fitted before predict().")
        return (X["heap_occupancy_before"].to_numpy() >= self.threshold_).astype(int)

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        if self.threshold_ is None:
            raise RuntimeError("Baseline must be fitted before predict_proba().")
        raw = X["heap_occupancy_before"].to_numpy()
        # Convert standardized or raw occupancy into a monotonic pseudo-probability.
        centered = raw - self.threshold_
        prob = 1.0 / (1.0 + np.exp(-centered))
        return np.column_stack([1 - prob, prob])
