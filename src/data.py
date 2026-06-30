"""Deterministic synthetic SaaS metrics.

All figures are fabricated for demonstration only — they represent a fictional
SaaS product ("Nimbus") and no real company. The generator is seeded so the
dashboard renders identically on every run and for every viewer.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

# Anchor to a fixed, month-aligned end so the demo is stable and reproducible.
END_MONTH = pd.Timestamp(2026, 5, 1)
MONTHS = 24

PLANS = ["Starter", "Pro", "Enterprise"]
PLAN_PRICE = {"Starter": 29, "Pro": 99, "Enterprise": 499}
PLAN_SHARE = {"Starter": 0.58, "Pro": 0.32, "Enterprise": 0.10}

REGIONS = ["North America", "Europe", "APAC", "MENA", "LATAM"]
REGION_SHARE = [0.40, 0.27, 0.18, 0.09, 0.06]

CHANNELS = ["Organic", "Paid", "Referral", "Partnerships", "Outbound"]
CHANNEL_SHARE = [0.34, 0.26, 0.17, 0.13, 0.10]


def _months() -> pd.DatetimeIndex:
    start = END_MONTH - pd.DateOffset(months=MONTHS - 1)
    return pd.date_range(start=start, end=END_MONTH, freq="MS")


def monthly_metrics(seed: int = 42) -> pd.DataFrame:
    """Core monthly KPI series: customers, MRR, ARPU, NRR, churn rate."""
    rng = np.random.default_rng(seed)
    months = _months()
    n = len(months)

    active = 380.0          # starting customer base
    arpu = 118.0            # starting average revenue per account ($/mo)
    rows = []
    for t in range(n):
        # Customer acquisition grows; churn is a small monthly fraction.
        growth = 0.085 - 0.0015 * t          # decelerating growth, healthy
        churn_rate = 0.030 + rng.normal(0, 0.003)
        churn_rate = float(np.clip(churn_rate, 0.018, 0.05))

        churned = active * churn_rate
        new = active * (growth + churn_rate) + rng.normal(0, 4)
        new = max(new, 0.0)

        active = active + new - churned
        # ARPU drifts up as customers expand to higher plans.
        arpu = arpu * (1 + rng.normal(0.006, 0.004))

        mrr = active * arpu
        # Net revenue retention: expansion outpaces churn + contraction.
        nrr = 100 + (growth * 100) - (churn_rate * 100) + rng.normal(2.5, 0.8)
        nrr = float(np.clip(nrr, 96, 125))

        rows.append(
            {
                "month": months[t],
                "active_customers": int(round(active)),
                "new_customers": int(round(new)),
                "churned_customers": int(round(churned)),
                "mrr": float(round(mrr, 2)),
                "arpu": float(round(arpu, 2)),
                "nrr": round(nrr, 1),
                "churn_rate": round(churn_rate * 100, 2),
            }
        )
    return pd.DataFrame(rows)


def mrr_by_plan(metrics: pd.DataFrame, seed: int = 11) -> pd.DataFrame:
    """Split each month's MRR across plans (long format: month, plan, mrr)."""
    rng = np.random.default_rng(seed)
    rows = []
    months = list(metrics["month"])
    for _, r in metrics.iterrows():
        # Enterprise share grows slowly over time (upmarket motion).
        idx = months.index(r["month"])
        drift = 0.0008 * idx
        shares = {
            "Starter": PLAN_SHARE["Starter"] - drift,
            "Pro": PLAN_SHARE["Pro"],
            "Enterprise": PLAN_SHARE["Enterprise"] + drift,
        }
        total = sum(shares.values())
        for plan in PLANS:
            jitter = 1 + rng.normal(0, 0.02)
            rows.append(
                {
                    "month": r["month"],
                    "plan": plan,
                    "mrr": round(r["mrr"] * (shares[plan] / total) * jitter, 2),
                }
            )
    return pd.DataFrame(rows)


def customers_by_region(metrics: pd.DataFrame, seed: int = 5) -> pd.DataFrame:
    """Latest-month customer split by region."""
    rng = np.random.default_rng(seed)
    latest = int(metrics["active_customers"].iloc[-1])
    shares = np.array(REGION_SHARE) * (1 + rng.normal(0, 0.03, len(REGION_SHARE)))
    shares = shares / shares.sum()
    counts = (shares * latest).round().astype(int)
    return pd.DataFrame({"region": REGIONS, "customers": counts})


def acquisition_by_channel(metrics: pd.DataFrame, seed: int = 9) -> pd.DataFrame:
    """New customers over the trailing 3 months, split by acquisition channel."""
    rng = np.random.default_rng(seed)
    recent_new = int(metrics["new_customers"].tail(3).sum())
    shares = np.array(CHANNEL_SHARE) * (1 + rng.normal(0, 0.04, len(CHANNEL_SHARE)))
    shares = shares / shares.sum()
    counts = (shares * recent_new).round().astype(int)
    return pd.DataFrame({"channel": CHANNELS, "new_customers": counts})
