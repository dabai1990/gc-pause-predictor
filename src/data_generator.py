"""Synthetic garbage-collection work-packet trace generator.

The generator is intentionally small and transparent. It creates per-GC-cycle
summaries that resemble measurements a researcher could derive from a runtime
instrumentation log: allocation pressure, heap occupancy, work-packet queue
shape, remembered-set traffic, and observed pause time.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

FEATURE_COLUMNS = [
    "heap_occupancy_before",
    "allocation_rate_mb_s",
    "survivor_ratio",
    "mutator_threads",
    "gc_worker_threads",
    "remembered_set_cards_k",
    "work_packets_created",
    "work_packets_stolen",
    "mean_packet_size_kb",
    "packet_size_cv",
    "queue_imbalance",
]


def generate_gc_trace(n_cycles: int = 2500, seed: int = 7) -> pd.DataFrame:
    """Generate a synthetic per-cycle GC trace.

    Args:
        n_cycles: Number of GC cycles to simulate.
        seed: Random seed for reproducibility.

    Returns:
        DataFrame containing features, continuous pause time, and a binary
        long-pause target.
    """
    rng = np.random.default_rng(seed)

    mutator_threads = rng.choice([4, 8, 12, 16, 24, 32], size=n_cycles, p=[0.1, 0.25, 0.22, 0.2, 0.15, 0.08])
    gc_worker_threads = np.maximum(2, np.round(mutator_threads * rng.uniform(0.35, 0.85, n_cycles))).astype(int)

    phase = np.sin(np.linspace(0, 10 * np.pi, n_cycles))
    allocation_rate = np.clip(rng.normal(380 + 60 * phase, 95, n_cycles), 80, 760)
    heap_occupancy = np.clip(rng.beta(5.0, 2.2, n_cycles) + 0.08 * phase, 0.35, 0.98)
    survivor_ratio = np.clip(rng.beta(2.4, 5.5, n_cycles) + 0.15 * (heap_occupancy > 0.78), 0.02, 0.85)

    remembered_set_cards = np.clip(
        rng.lognormal(mean=3.15, sigma=0.55, size=n_cycles) * (0.7 + survivor_ratio), 8, 140
    )
    work_packets_created = np.clip(
        rng.poisson(55 + 0.055 * allocation_rate + 42 * survivor_ratio + 0.9 * remembered_set_cards), 20, 360
    )
    packet_size_cv = np.clip(rng.gamma(2.0, 0.28, n_cycles) + 0.55 * survivor_ratio, 0.08, 2.6)
    mean_packet_size = np.clip(rng.normal(5.0 + 10.5 * survivor_ratio + 0.018 * allocation_rate, 2.0), 1.0, 28.0)

    load_factor = work_packets_created / np.maximum(gc_worker_threads, 1)
    queue_imbalance = np.clip(
        rng.beta(2.0, 5.0, n_cycles) + 0.18 * packet_size_cv + 0.0025 * load_factor, 0.0, 1.0
    )
    work_packets_stolen = np.clip(
        rng.poisson(3 + 0.09 * work_packets_created * queue_imbalance), 0, work_packets_created
    )

    # Latency is a nonlinear function of pressure, imbalance, and packet granularity.
    base_pause_ms = 3.5
    pause_ms = (
        base_pause_ms
        + 42 * heap_occupancy**2
        + 16 * survivor_ratio
        + 0.038 * allocation_rate
        + 0.17 * remembered_set_cards
        + 0.45 * load_factor
        + 18 * queue_imbalance
        + 5.5 * packet_size_cv
        - 1.1 * gc_worker_threads
        + rng.normal(0, 6.5, n_cycles)
    )
    pause_ms = np.clip(pause_ms, 1.0, None)

    threshold = np.quantile(pause_ms, 0.80)
    long_pause = (pause_ms >= threshold).astype(int)

    return pd.DataFrame(
        {
            "cycle_id": np.arange(n_cycles),
            "heap_occupancy_before": heap_occupancy,
            "allocation_rate_mb_s": allocation_rate,
            "survivor_ratio": survivor_ratio,
            "mutator_threads": mutator_threads,
            "gc_worker_threads": gc_worker_threads,
            "remembered_set_cards_k": remembered_set_cards,
            "work_packets_created": work_packets_created,
            "work_packets_stolen": work_packets_stolen,
            "mean_packet_size_kb": mean_packet_size,
            "packet_size_cv": packet_size_cv,
            "queue_imbalance": queue_imbalance,
            "pause_ms": pause_ms,
            "long_pause": long_pause,
        }
    )


def save_gc_trace(path: str | Path, n_cycles: int = 2500, seed: int = 7) -> pd.DataFrame:
    """Generate and save a trace CSV."""
    df = generate_gc_trace(n_cycles=n_cycles, seed=seed)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return df


if __name__ == "__main__":
    save_gc_trace(Path("data") / "synthetic_gc_trace.csv")
