from __future__ import annotations

from typing import Tuple

import numpy as np
import pandas as pd


def pearson_correlation(x: pd.Series, y: pd.Series) -> float:
    if len(x) < 2:
        return 0.0
    return float(x.corr(y, method="pearson"))


def spearman_correlation(x: pd.Series, y: pd.Series) -> float:
    if len(x) < 2:
        return 0.0
    return float(x.corr(y, method="spearman"))


def confidence_from_sample_size(n: int, effect_size: float) -> float:
    # heuristic: combine sample size and effect size to produce 0-1 score
    if n <= 0:
        return 0.0
    size_score = min(1.0, np.log10(n + 1) / 3)
    effect_score = min(1.0, abs(effect_size))
    return float(round(0.6 * size_score + 0.4 * effect_score, 4))
