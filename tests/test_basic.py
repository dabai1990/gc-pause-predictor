"""Basic smoke tests for the research prototype."""

from src.baseline import OccupancyHeuristicBaseline
from src.data_generator import FEATURE_COLUMNS, generate_gc_trace
from src.model import build_packet_aware_model
from src.preprocessing import make_train_test_split


def test_data_generator_schema():
    df = generate_gc_trace(n_cycles=100, seed=1)
    for column in FEATURE_COLUMNS + ["pause_ms", "long_pause"]:
        assert column in df.columns
    assert len(df) == 100
    assert set(df["long_pause"].unique()).issubset({0, 1})


def test_models_train_and_predict():
    df = generate_gc_trace(n_cycles=200, seed=2)
    split = make_train_test_split(df, seed=2)

    baseline = OccupancyHeuristicBaseline().fit(split.X_train, split.y_train)
    baseline_pred = baseline.predict(split.X_test)
    assert len(baseline_pred) == len(split.y_test)

    model = build_packet_aware_model(seed=2)
    model.fit(split.X_train, split.y_train)
    pred = model.predict(split.X_test)
    assert len(pred) == len(split.y_test)
