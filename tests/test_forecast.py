"""Unit tests for the forecasting helpers (pure, no data deps)."""
from __future__ import annotations

import numpy as np
import pytest

from src.forecast import linear_trend_forecast, seasonal_forecast


def test_linear_forecast_follows_trend():
    y = [1, 2, 3, 4, 5]
    fc = linear_trend_forecast(y, periods=3)
    assert np.allclose(fc, [6, 7, 8], atol=1e-6)


def test_linear_forecast_clips_at_zero():
    y = [5, 4, 3, 2, 1]
    fc = linear_trend_forecast(y, periods=5)
    assert (fc >= 0).all()


def test_linear_forecast_length():
    assert linear_trend_forecast([1, 2, 3], periods=4).size == 4


def test_too_few_points_raises():
    with pytest.raises(ValueError):
        linear_trend_forecast([1], periods=2)


def test_bad_periods_raises():
    with pytest.raises(ValueError):
        linear_trend_forecast([1, 2, 3], periods=0)


def test_seasonal_falls_back_when_short():
    y = [1, 2, 3, 4]  # shorter than 2 seasons
    fc = seasonal_forecast(y, periods=2, season_length=12)
    assert fc.size == 2


def test_seasonal_with_full_data():
    # 24 months of trend + a repeating seasonal bump.
    season = np.array([0, 1, 2, 3, 2, 1, 0, -1, -2, -3, -2, -1], dtype=float)
    trend = np.arange(24) * 0.5
    y = trend + np.tile(season, 2)
    fc = seasonal_forecast(y, periods=12, season_length=12)
    assert fc.size == 12
    assert (fc >= 0).all()
