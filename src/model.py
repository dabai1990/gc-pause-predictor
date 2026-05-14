"""Improved model for GC pause-risk prediction."""

from __future__ import annotations

from sklearn.ensemble import RandomForestClassifier


def build_packet_aware_model(seed: int = 7) -> RandomForestClassifier:
    """Create a lightweight packet-aware classifier.

    A small random forest is used because it captures nonlinear interactions
    among occupancy, work-packet imbalance, survivor ratio, and allocation
    pressure while remaining fast on a laptop.
    """
    return RandomForestClassifier(
        n_estimators=120,
        max_depth=6,
        min_samples_leaf=8,
        class_weight="balanced",
        random_state=seed,
        n_jobs=-1,
    )
