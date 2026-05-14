"""Preprocessing utilities for GC pause-risk experiments."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from src.data_generator import FEATURE_COLUMNS


@dataclass
class DatasetSplit:
    """Container for train/test arrays and their associated scaler."""

    X_train: pd.DataFrame
    X_test: pd.DataFrame
    y_train: pd.Series
    y_test: pd.Series
    scaler: StandardScaler


def make_train_test_split(
    df: pd.DataFrame,
    test_size: float = 0.30,
    seed: int = 7,
    scale: bool = True,
) -> DatasetSplit:
    """Create a stratified train/test split.

    Tree models do not need scaling, but standardized features make the
    baseline and alternative classifiers easier to compare.
    """
    X = df[FEATURE_COLUMNS].copy()
    y = df["long_pause"].astype(int).copy()

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=seed, stratify=y
    )

    scaler = StandardScaler()
    if scale:
        X_train = pd.DataFrame(scaler.fit_transform(X_train), columns=FEATURE_COLUMNS, index=X_train.index)
        X_test = pd.DataFrame(scaler.transform(X_test), columns=FEATURE_COLUMNS, index=X_test.index)
    else:
        scaler.fit(X_train)

    return DatasetSplit(X_train=X_train, X_test=X_test, y_train=y_train, y_test=y_test, scaler=scaler)
