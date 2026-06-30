"""Lightweight, dependency-free forecasting.

A linear trend fit plus an additive month-of-year seasonal adjustment — enough
to demonstrate predictive KPI forecasting without pulling in heavy ML libraries.
Pure functions, unit-tested in tests/test_forecast.py.
"""
from __future__ import annotations

import numpy as np


def linear_trend_forecast(y: list[float] | np.ndarray, periods: int) -> np.ndarray:
    """Fit a degree-1 trend to y and project `periods` steps ahead.

    Returns the forecast values (length `periods`), clipped at zero.
    """
    y = np.asarray(y, dtype=float)
    if y.size < 2:
        raise ValueError("need at least 2 points to fit a trend")
    if periods < 1:
        raise ValueError("periods must be >= 1")

    x = np.arange(y.size)
    slope, intercept = np.polyfit(x, y, 1)
    future_x = np.arange(y.size, y.size + periods)
    forecast = slope * future_x + intercept
    return np.clip(forecast, 0.0, None)


def seasonal_forecast(
    y: list[float] | np.ndarray, periods: int, season_length: int = 12
) -> np.ndarray:
    """Linear trend + additive seasonal component (month-of-year).

    Falls back to a pure linear forecast when there isn't a full season of data.
    """
    y = np.asarray(y, dtype=float)
    if y.size < 2 * season_length:
        return linear_trend_forecast(y, periods)

    x = np.arange(y.size)
    slope, intercept = np.polyfit(x, y, 1)
    detrended = y - (slope * x + intercept)

    # Average the detrended residual within each season slot.
    seasonal = np.zeros(season_length)
    for s in range(season_length):
        seasonal[s] = detrended[s::season_length].mean()

    future_x = np.arange(y.size, y.size + periods)
    base = slope * future_x + intercept
    season_idx = future_x % season_length
    return np.clip(base + seasonal[season_idx], 0.0, None)
