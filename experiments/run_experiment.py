"""Run the reproducible GC pause-risk experiment.

Usage:
    python experiments/run_experiment.py
"""

from __future__ import annotations

import sys
from pathlib import Path

# Allow running as a script from the repository root without installation.
REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

import pandas as pd

from src.baseline import OccupancyHeuristicBaseline
from src.data_generator import FEATURE_COLUMNS, save_gc_trace
from src.evaluation import evaluate_classifier, metrics_to_frame
from src.model import build_packet_aware_model
from src.preprocessing import make_train_test_split
from src.visualization import plot_feature_importance, plot_metrics


def main() -> None:
    data_path = REPO_ROOT / "data" / "synthetic_gc_trace.csv"
    output_dir = REPO_ROOT / "outputs"
    output_dir.mkdir(exist_ok=True)

    df = save_gc_trace(data_path, n_cycles=2500, seed=7)
    split = make_train_test_split(df, test_size=0.30, seed=7, scale=True)

    baseline = OccupancyHeuristicBaseline().fit(split.X_train, split.y_train)
    baseline_pred = baseline.predict(split.X_test)
    baseline_score = baseline.predict_proba(split.X_test)[:, 1]

    model = build_packet_aware_model(seed=7)
    model.fit(split.X_train, split.y_train)
    model_pred = model.predict(split.X_test)
    model_score = model.predict_proba(split.X_test)[:, 1]

    metrics = metrics_to_frame(
        [
            evaluate_classifier("occupancy_heuristic", split.y_test, baseline_pred, baseline_score),
            evaluate_classifier("packet_aware_random_forest", split.y_test, model_pred, model_score),
        ]
    )

    metrics_path = output_dir / "metrics.csv"
    metrics.to_csv(metrics_path, index=False)
    plot_metrics(metrics, output_dir / "metric_comparison.png")
    plot_feature_importance(model, FEATURE_COLUMNS, output_dir / "feature_importance.png")

    print("Saved synthetic trace to:", data_path)
    print("Saved metrics to:", metrics_path)
    print(metrics.to_string(index=False))


if __name__ == "__main__":
    main()
