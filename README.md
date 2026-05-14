# gc-pause-predictor

A lightweight research prototype for predicting long garbage-collection pauses from synthetic work-packet trace summaries.

## Project overview

This repository implements a small, reproducible experiment around one focused runtime-systems question: can packet-level GC work summaries improve early prediction of long collection pauses compared with a simple heap-occupancy heuristic?

The prototype generates synthetic per-GC-cycle traces, trains two methods, evaluates them with classification and ranking metrics, and saves plots for comparison. It is designed to run in a few minutes on a normal laptop.

## Research problem

Modern garbage collectors often decompose marking, evacuation, scanning, or related runtime work into smaller units of work. In such systems, high heap occupancy alone may not explain latency: pause risk can also depend on work-packet count, packet-size variability, queue imbalance, work stealing, survivor ratio, and remembered-set pressure.

This prototype studies a narrow problem:

> Predict whether a GC cycle will become a long-pause event using per-cycle work-packet and heap-pressure features.

## Why the topic matters

Low-latency, high-throughput collection requires understanding not only how much work exists, but how that work is represented and distributed. A simple operational rule such as "high heap occupancy means high pause risk" is interpretable but incomplete. A packet-aware predictor offers a compact way to test whether extra trace features carry useful signal.

## Repository structure

```text
gc-pause-predictor/
├── README.md
├── requirements.txt
├── LICENSE
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── data_generator.py
│   ├── preprocessing.py
│   ├── baseline.py
│   ├── model.py
│   ├── evaluation.py
│   └── visualization.py
├── experiments/
│   └── run_experiment.py
├── docs/
│   ├── methodology.md
│   ├── limitations.md
│   └── research_positioning.md
└── tests/
    └── test_basic.py
```

## Installation

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

## Quick start

Run the reproducible experiment from the repository root:

```bash
python experiments/run_experiment.py
```

Run tests:

```bash
pytest
```

## Methodology summary

The experiment has four steps:

1. Generate a synthetic trace of 2,500 GC cycles with heap, allocation, survivor, remembered-set, and work-packet features.
2. Label the top 20 percent of observed pause times as `long_pause` events.
3. Compare a baseline heap-occupancy heuristic with a packet-aware random forest classifier.
4. Evaluate accuracy, precision, recall, F1, ROC-AUC, and average precision.

The baseline method uses only `heap_occupancy_before`. The improved method uses all trace features, including packet counts, packet-size variability, work stealing, and queue imbalance.

## Example output

A typical run creates:

```text
data/synthetic_gc_trace.csv
outputs/metrics.csv
outputs/metric_comparison.png
outputs/feature_importance.png
```

Example console output will look like:

```text
method                       accuracy precision recall     f1 roc_auc average_precision
occupancy_heuristic          ...      ...       ...    ...    ...     ...
packet_aware_random_forest   ...      ...       ...    ...    ...     ...
```

Exact values may vary slightly with library versions, but the experiment uses a fixed random seed.

## Limitations

This is not a production GC monitor. It uses synthetic data rather than traces from a real JVM, VM, or language runtime. The pause-time equation is deliberately transparent and simplified. The random forest may identify relationships that are present in the synthetic generator but absent from real systems.

## Future work

Useful extensions include validating the method on open runtime traces, adding temporal features across consecutive GC cycles, testing online calibration, comparing against logistic regression or gradient boosting, and evaluating whether packet-aware signals remain predictive across workload families.

## Disclaimer

This repository is a research prototype. It is intended to demonstrate a reproducible technical implementation of a narrow runtime-systems idea, not to claim deployment readiness or broad real-world impact.
