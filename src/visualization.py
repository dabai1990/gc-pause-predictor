"""Visualization helpers for experiment outputs."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def plot_metrics(metrics_df: pd.DataFrame, output_path: str | Path) -> None:
    """Save a bar chart comparing core metrics."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plot_df = metrics_df.set_index("method")[["precision", "recall", "f1", "roc_auc"]]
    ax = plot_df.plot(kind="bar", figsize=(8, 4), rot=0)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("score")
    ax.set_title("Long-pause prediction performance")
    ax.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(output_path, dpi=160)
    plt.close()


def plot_feature_importance(model, feature_names: list[str], output_path: str | Path) -> None:
    """Save feature-importance chart for models exposing feature_importances_."""
    if not hasattr(model, "feature_importances_"):
        return
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    importance = pd.Series(model.feature_importances_, index=feature_names).sort_values(ascending=True)
    ax = importance.plot(kind="barh", figsize=(7, 5))
    ax.set_title("Packet-aware model feature importance")
    ax.set_xlabel("importance")
    plt.tight_layout()
    plt.savefig(output_path, dpi=160)
    plt.close()
