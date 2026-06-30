"""Sanity tests for the synthetic SaaS data generator (deterministic)."""
from __future__ import annotations

from src.data import (
    MONTHS,
    acquisition_by_channel,
    customers_by_region,
    monthly_metrics,
    mrr_by_plan,
)


def test_metrics_length_and_columns():
    m = monthly_metrics()
    assert len(m) == MONTHS
    for col in ["month", "active_customers", "mrr", "nrr", "churn_rate"]:
        assert col in m.columns


def test_deterministic():
    assert monthly_metrics()["mrr"].tolist() == monthly_metrics()["mrr"].tolist()


def test_values_are_sane():
    m = monthly_metrics()
    assert (m["mrr"] > 0).all()
    assert (m["active_customers"] > 0).all()
    assert m["churn_rate"].between(0, 10).all()
    assert m["nrr"].between(90, 130).all()


def test_business_grows_over_time():
    m = monthly_metrics()
    assert m["mrr"].iloc[-1] > m["mrr"].iloc[0]


def test_plan_mrr_reconciles_with_total():
    m = monthly_metrics()
    pm = mrr_by_plan(m)
    grouped = pm.groupby("month")["mrr"].sum()
    for month, total in zip(m["month"], m["mrr"]):
        # within 6% of the headline MRR (jitter is applied per plan)
        assert abs(grouped[month] - total) / total < 0.06


def test_region_and_channel_tables():
    m = monthly_metrics()
    r = customers_by_region(m)
    c = acquisition_by_channel(m)
    assert r["customers"].sum() > 0
    assert c["new_customers"].sum() > 0
    assert len(r) == 5 and len(c) == 5
