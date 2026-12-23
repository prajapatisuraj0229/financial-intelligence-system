#!/usr/bin/env python
# coding: utf-8
"""
Deterministic Business Financial Health Engine.

Provides accounting validation, revenue/expense analysis, financial ratio
calculations, composite health scoring, and verified insight generation.
All financial metrics are computed deterministically in Python; optional LLM
narration receives only pre-computed, validated figures.
"""

from __future__ import annotations

import logging
import math
import os
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


# =============================================================================
# Input Schemas
# =============================================================================

class FinancialPeriod(BaseModel):
    """Single fiscal period financial statement snapshot."""

    period: str = Field(..., min_length=1, description="Period label, e.g. FY2024 or Q4 2024")
    revenue: float = Field(..., description="Total revenue")
    cogs: float = Field(0.0, description="Cost of goods sold / cost of revenue")
    operating_expenses: float = Field(0.0, description="Operating expenses excluding COGS")
    interest_expense: float = Field(0.0, description="Interest expense")
    net_income: float = Field(..., description="Net income after tax")
    total_assets: float = Field(..., description="Total assets")
    current_assets: float = Field(0.0, description="Current assets")
    inventory: float = Field(0.0, description="Inventory (used for Quick Ratio)")
    cash_and_equivalents: float = Field(0.0, description="Cash and cash equivalents")
    total_liabilities: float = Field(..., description="Total liabilities")
    current_liabilities: float = Field(0.0, description="Current liabilities")
    total_debt: float = Field(0.0, description="Total short- and long-term debt")
    shareholders_equity: float = Field(..., description="Total shareholders' equity")
    operating_cash_flow: float = Field(0.0, description="Cash flow from operations")
    capex: float = Field(0.0, description="Capital expenditures (positive number)")


class FinancialHealthRequest(BaseModel):
    """Request payload for business financial health analysis."""

    company_name: str = Field(..., min_length=1, max_length=160)
    currency: str = Field("USD", min_length=3, max_length=6)
    industry: str = Field("General", max_length=80)
    periods: List[FinancialPeriod] = Field(..., min_length=1, max_length=20)
    use_ai: bool = Field(False, description="Optionally enrich narrative with configured LLM")
    is_sample: bool = Field(False, description="Whether this dataset is sample/demo data")


# =============================================================================
# Curated Sample Datasets (Clearly labeled as Sample Data)
# =============================================================================

SAMPLE_DATASETS: Dict[str, Dict[str, Any]] = {
    "enterprise_saas": {
        "id": "enterprise_saas",
        "label": "CloudLedger Technologies (Sample SaaS)",
        "company_name": "CloudLedger Technologies Inc.",
        "currency": "USD",
        "industry": "Enterprise Software / SaaS",
        "is_sample": True,
        "periods": [
            {
                "period": "FY2022",
                "revenue": 14200000,
                "cogs": 3976000,
                "operating_expenses": 8662000,
                "interest_expense": 310000,
                "net_income": 980000,
                "total_assets": 18500000,
                "current_assets": 9200000,
                "inventory": 0,
                "cash_and_equivalents": 5800000,
                "total_liabilities": 7400000,
                "current_liabilities": 3600000,
                "total_debt": 3500000,
                "shareholders_equity": 11100000,
                "operating_cash_flow": 2450000,
                "capex": 480000,
            },
            {
                "period": "FY2023",
                "revenue": 19800000,
                "cogs": 5148000,
                "operating_expenses": 10692000,
                "interest_expense": 280000,
                "net_income": 2880000,
                "total_assets": 24200000,
                "current_assets": 13100000,
                "inventory": 0,
                "cash_and_equivalents": 8400000,
                "total_liabilities": 8900000,
                "current_liabilities": 4300000,
                "total_debt": 3100000,
                "shareholders_equity": 15300000,
                "operating_cash_flow": 4520000,
                "capex": 610000,
            },
            {
                "period": "FY2024",
                "revenue": 26400000,
                "cogs": 6336000,
                "operating_expenses": 13200000,
                "interest_expense": 240000,
                "net_income": 5180000,
                "total_assets": 31800000,
                "current_assets": 18400000,
                "inventory": 0,
                "cash_and_equivalents": 12200000,
                "total_liabilities": 10200000,
                "current_liabilities": 5100000,
                "total_debt": 2700000,
                "shareholders_equity": 21600000,
                "operating_cash_flow": 7150000,
                "capex": 740000,
            },
            {
                "period": "FY2025",
                "revenue": 33900000,
                "cogs": 7797000,
                "operating_expenses": 16272000,
                "interest_expense": 190000,
                "net_income": 7560000,
                "total_assets": 41200000,
                "current_assets": 25100000,
                "inventory": 0,
                "cash_and_equivalents": 16900000,
                "total_liabilities": 11800000,
                "current_liabilities": 6200000,
                "total_debt": 2200000,
                "shareholders_equity": 29400000,
                "operating_cash_flow": 9840000,
                "capex": 890000,
            },
        ],
    },
    "retail_commerce": {
        "id": "retail_commerce",
        "label": "NorthStar Retail Group (Sample Retail)",
        "company_name": "NorthStar Retail Group",
        "currency": "USD",
        "industry": "Retail & E-Commerce",
        "is_sample": True,
        "periods": [
            {
                "period": "FY2022",
                "revenue": 48500000,
                "cogs": 32495000,
                "operating_expenses": 12610000,
                "interest_expense": 920000,
                "net_income": 1850000,
                "total_assets": 36000000,
                "current_assets": 18200000,
                "inventory": 9600000,
                "cash_and_equivalents": 3100000,
                "total_liabilities": 21500000,
                "current_liabilities": 11800000,
                "total_debt": 12000000,
                "shareholders_equity": 14500000,
                "operating_cash_flow": 3200000,
                "capex": 1450000,
            },
            {
                "period": "FY2023",
                "revenue": 52100000,
                "cogs": 34386000,
                "operating_expenses": 13546000,
                "interest_expense": 980000,
                "net_income": 2340000,
                "total_assets": 39200000,
                "current_assets": 20100000,
                "inventory": 10400000,
                "cash_and_equivalents": 3900000,
                "total_liabilities": 22400000,
                "current_liabilities": 12300000,
                "total_debt": 11500000,
                "shareholders_equity": 16800000,
                "operating_cash_flow": 4100000,
                "capex": 1600000,
            },
            {
                "period": "FY2024",
                "revenue": 55800000,
                "cogs": 36828000,
                "operating_expenses": 14508000,
                "interest_expense": 910000,
                "net_income": 2610000,
                "total_assets": 42100000,
                "current_assets": 21800000,
                "inventory": 11100000,
                "cash_and_equivalents": 4800000,
                "total_liabilities": 22900000,
                "current_liabilities": 12700000,
                "total_debt": 10800000,
                "shareholders_equity": 19200000,
                "operating_cash_flow": 4650000,
                "capex": 1520000,
            },
        ],
    },
    "manufacturing": {
        "id": "manufacturing",
        "label": "Apex Industrial Corp. (Sample Manufacturing)",
        "company_name": "Apex Industrial Corp.",
        "currency": "INR",
        "industry": "Industrial Manufacturing",
        "is_sample": True,
        "periods": [
            {
                "period": "FY2023",
                "revenue": 84000000,
                "cogs": 58800000,
                "operating_expenses": 15120000,
                "interest_expense": 3400000,
                "net_income": 4950000,
                "total_assets": 112000000,
                "current_assets": 38000000,
                "inventory": 16500000,
                "cash_and_equivalents": 6200000,
                "total_liabilities": 68000000,
                "current_liabilities": 24500000,
                "total_debt": 44000000,
                "shareholders_equity": 44000000,
                "operating_cash_flow": 9200000,
                "capex": 5800000,
            },
            {
                "period": "FY2024",
                "revenue": 91500000,
                "cogs": 62220000,
                "operating_expenses": 16470000,
                "interest_expense": 3200000,
                "net_income": 7120000,
                "total_assets": 119500000,
                "current_assets": 42500000,
                "inventory": 17200000,
                "cash_and_equivalents": 8900000,
                "total_liabilities": 68400000,
                "current_liabilities": 25200000,
                "total_debt": 41500000,
                "shareholders_equity": 51100000,
                "operating_cash_flow": 12100000,
                "capex": 6100000,
            },
            {
                "period": "FY2025",
                "revenue": 102000000,
                "cogs": 68340000,
                "operating_expenses": 17340000,
                "interest_expense": 2900000,
                "net_income": 9950000,
                "total_assets": 128000000,
                "current_assets": 48400000,
                "inventory": 18000000,
                "cash_and_equivalents": 12400000,
                "total_liabilities": 67000000,
                "current_liabilities": 24800000,
                "total_debt": 37800000,
                "shareholders_equity": 61000000,
                "operating_cash_flow": 15400000,
                "capex": 6400000,
            },
        ],
    },
}


# =============================================================================
# Safe Math Helpers
# =============================================================================

def _safe_div(numerator: float, denominator: float, scale: float = 1.0) -> Optional[float]:
    if denominator is None or not math.isfinite(denominator) or denominator == 0:
        return None
    if numerator is None or not math.isfinite(numerator):
        return None
    return round((numerator / denominator) * scale, 2)


def _is_finite_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _fmt_currency(value: float, currency: str = "USD") -> str:
    symbol = {"USD": "$", "INR": "₹", "EUR": "€", "GBP": "£"}.get(currency.upper(), f"{currency.upper()} ")
    abs_val = abs(value)
    sign = "-" if value < 0 else ""
    if abs_val >= 1e9:
        return f"{sign}{symbol}{abs_val / 1e9:.2f}B"
    if abs_val >= 1e6:
        return f"{sign}{symbol}{abs_val / 1e6:.2f}M"
    if abs_val >= 1e3:
        return f"{sign}{symbol}{abs_val / 1e3:.1f}K"
    return f"{sign}{symbol}{abs_val:,.0f}"


def _clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, value))


# =============================================================================
# 1. Financial Data Validation
# =============================================================================

def validate_financial_periods(periods: List[FinancialPeriod], balance_tolerance_pct: float = 0.02) -> Dict[str, Any]:
    """Validate financial statement inputs for accounting consistency and anomalies."""
    issues: List[Dict[str, str]] = []
    checks_total = 0
    checks_passed = 0
    seen_periods = set()

    for p in periods:
        # Duplicate period label check
        checks_total += 1
        key = p.period.strip().lower()
        if key in seen_periods:
            issues.append({
                "severity": "error",
                "code": "DUPLICATE_PERIOD",
                "period": p.period,
                "message": f"Duplicate period label '{p.period}' detected.",
            })
        else:
            seen_periods.add(key)
            checks_passed += 1

        # Finite values check
        numeric_fields = [
            ("revenue", p.revenue),
            ("cogs", p.cogs),
            ("operating_expenses", p.operating_expenses),
            ("interest_expense", p.interest_expense),
            ("net_income", p.net_income),
            ("total_assets", p.total_assets),
            ("current_assets", p.current_assets),
            ("inventory", p.inventory),
            ("cash_and_equivalents", p.cash_and_equivalents),
            ("total_liabilities", p.total_liabilities),
            ("current_liabilities", p.current_liabilities),
            ("total_debt", p.total_debt),
            ("shareholders_equity", p.shareholders_equity),
            ("operating_cash_flow", p.operating_cash_flow),
            ("capex", p.capex),
        ]
        checks_total += 1
        non_finite = [name for name, val in numeric_fields if not _is_finite_number(val)]
        if non_finite:
            issues.append({
                "severity": "error",
                "code": "NON_FINITE_VALUE",
                "period": p.period,
                "message": f"Non-finite values found in: {', '.join(non_finite)}.",
            })
            continue
        checks_passed += 1

        # Non-negative revenue and assets check
        checks_total += 1
        if p.revenue < 0 or p.total_assets < 0:
            issues.append({
                "severity": "error",
                "code": "NEGATIVE_CORE_LINE",
                "period": p.period,
                "message": "Revenue and Total Assets must be non-negative.",
            })
        else:
            checks_passed += 1

        # Non-negative cost/expense/cash/debt check
        checks_total += 1
        neg_fields = [
            name for name, val in [
                ("cogs", p.cogs),
                ("operating_expenses", p.operating_expenses),
                ("interest_expense", p.interest_expense),
                ("cash_and_equivalents", p.cash_and_equivalents),
                ("inventory", p.inventory),
                ("total_debt", p.total_debt),
                ("capex", p.capex),
            ] if val < 0
        ]
        if neg_fields:
            issues.append({
                "severity": "warning",
                "code": "NEGATIVE_EXPENSE_OR_BALANCE",
                "period": p.period,
                "message": f"Unexpected negative values in: {', '.join(neg_fields)}.",
            })
        else:
            checks_passed += 1

        # Accounting identity: Assets = Liabilities + Shareholders' Equity
        checks_total += 1
        rhs = p.total_liabilities + p.shareholders_equity
        diff = abs(p.total_assets - rhs)
        baseline = max(abs(p.total_assets), abs(rhs), 1.0)
        if diff / baseline > balance_tolerance_pct:
            issues.append({
                "severity": "warning",
                "code": "BALANCE_SHEET_IMBALANCE",
                "period": p.period,
                "message": (
                    f"Balance sheet discrepancy of {diff:,.2f} "
                    f"({(diff / baseline) * 100:.2f}%): Assets ({p.total_assets:,.2f}) != "
                    f"Liabilities + Equity ({rhs:,.2f})."
                ),
            })
        else:
            checks_passed += 1

        # Sub-balance consistency checks
        checks_total += 1
        if p.current_assets > p.total_assets and p.total_assets > 0:
            issues.append({
                "severity": "warning",
                "code": "CURRENT_EXCEEDS_TOTAL_ASSETS",
                "period": p.period,
                "message": "Current Assets exceed Total Assets.",
            })
        elif p.current_liabilities > p.total_liabilities and p.total_liabilities > 0:
            issues.append({
                "severity": "warning",
                "code": "CURRENT_EXCEEDS_TOTAL_LIABILITIES",
                "period": p.period,
                "message": "Current Liabilities exceed Total Liabilities.",
            })
        else:
            checks_passed += 1

        # Zero revenue informational notice
        checks_total += 1
        if p.revenue == 0:
            issues.append({
                "severity": "info",
                "code": "ZERO_REVENUE",
                "period": p.period,
                "message": "Revenue is zero; margin ratios are unavailable for this period.",
            })
        else:
            checks_passed += 1

    has_errors = any(i["severity"] == "error" for i in issues)
    quality_score = round((checks_passed / checks_total) * 100, 1) if checks_total else 0.0

    return {
        "is_valid": not has_errors,
        "quality_score": quality_score,
        "checks_passed": checks_passed,
        "checks_total": checks_total,
        "error_count": sum(1 for i in issues if i["severity"] == "error"),
        "warning_count": sum(1 for i in issues if i["severity"] == "warning"),
        "info_count": sum(1 for i in issues if i["severity"] == "info"),
        "issues": issues,
    }


# =============================================================================
# 2. Revenue & Expense Analysis
# =============================================================================

def analyze_revenue_and_expenses(periods: List[FinancialPeriod]) -> Dict[str, Any]:
    """Compute per-period P&L breakdowns and multi-period growth metrics."""
    series: List[Dict[str, Any]] = []
    prev_revenue: Optional[float] = None
    prev_net_income: Optional[float] = None

    for p in periods:
        gross_profit = p.revenue - p.cogs
        operating_income = gross_profit - p.operating_expenses
        total_expenses = p.cogs + p.operating_expenses + p.interest_expense
        fcf = p.operating_cash_flow - p.capex

        rev_growth = (
            _safe_div(p.revenue - prev_revenue, abs(prev_revenue), 100.0)
            if prev_revenue is not None and prev_revenue != 0
            else None
        )
        ni_growth = (
            _safe_div(p.net_income - prev_net_income, abs(prev_net_income), 100.0)
            if prev_net_income is not None and prev_net_income != 0
            else None
        )

        series.append({
            "period": p.period,
            "revenue": round(p.revenue, 2),
            "cogs": round(p.cogs, 2),
            "operating_expenses": round(p.operating_expenses, 2),
            "interest_expense": round(p.interest_expense, 2),
            "total_expenses": round(total_expenses, 2),
            "gross_profit": round(gross_profit, 2),
            "operating_income": round(operating_income, 2),
            "net_income": round(p.net_income, 2),
            "operating_cash_flow": round(p.operating_cash_flow, 2),
            "capex": round(p.capex, 2),
            "free_cash_flow": round(fcf, 2),
            "gross_margin_pct": _safe_div(gross_profit, p.revenue, 100.0),
            "operating_margin_pct": _safe_div(operating_income, p.revenue, 100.0),
            "net_margin_pct": _safe_div(p.net_income, p.revenue, 100.0),
            "cogs_ratio_pct": _safe_div(p.cogs, p.revenue, 100.0),
            "opex_ratio_pct": _safe_div(p.operating_expenses, p.revenue, 100.0),
            "expense_ratio_pct": _safe_div(total_expenses, p.revenue, 100.0),
            "revenue_growth_pct": rev_growth,
            "net_income_growth_pct": ni_growth,
        })
        prev_revenue = p.revenue
        prev_net_income = p.net_income

    first_rev = periods[0].revenue
    last_rev = periods[-1].revenue
    n_intervals = len(periods) - 1
    cagr_pct: Optional[float] = None
    if n_intervals > 0 and first_rev > 0 and last_rev > 0:
        cagr_pct = round(((last_rev / first_rev) ** (1.0 / n_intervals) - 1.0) * 100.0, 2)

    valid_gross = [s["gross_margin_pct"] for s in series if s["gross_margin_pct"] is not None]
    valid_op = [s["operating_margin_pct"] for s in series if s["operating_margin_pct"] is not None]
    valid_net = [s["net_margin_pct"] for s in series if s["net_margin_pct"] is not None]

    return {
        "series": series,
        "summary": {
            "period_count": len(periods),
            "latest_period": periods[-1].period,
            "revenue_cagr_pct": cagr_pct,
            "latest_revenue_growth_pct": series[-1]["revenue_growth_pct"],
            "cumulative_revenue": round(sum(p.revenue for p in periods), 2),
            "cumulative_expenses": round(sum(s["total_expenses"] for s in series), 2),
            "cumulative_net_income": round(sum(p.net_income for p in periods), 2),
            "avg_gross_margin_pct": round(sum(valid_gross) / len(valid_gross), 2) if valid_gross else None,
            "avg_operating_margin_pct": round(sum(valid_op) / len(valid_op), 2) if valid_op else None,
            "avg_net_margin_pct": round(sum(valid_net) / len(valid_net), 2) if valid_net else None,
        },
    }


# =============================================================================
# 3. Financial Ratio Calculations
# =============================================================================

def calculate_financial_ratios(period: FinancialPeriod) -> Dict[str, Any]:
    """Calculate core liquidity, profitability, leverage, efficiency, and cash flow ratios."""
    gross_profit = period.revenue - period.cogs
    operating_income = gross_profit - period.operating_expenses
    fcf = period.operating_cash_flow - period.capex

    return {
        "period": period.period,
        "liquidity": {
            "current_ratio": _safe_div(period.current_assets, period.current_liabilities),
            "quick_ratio": _safe_div(period.current_assets - period.inventory, period.current_liabilities),
            "cash_ratio": _safe_div(period.cash_and_equivalents, period.current_liabilities),
        },
        "profitability": {
            "gross_margin_pct": _safe_div(gross_profit, period.revenue, 100.0),
            "operating_margin_pct": _safe_div(operating_income, period.revenue, 100.0),
            "net_margin_pct": _safe_div(period.net_income, period.revenue, 100.0),
            "roa_pct": _safe_div(period.net_income, period.total_assets, 100.0),
            "roe_pct": _safe_div(period.net_income, period.shareholders_equity, 100.0)
            if period.shareholders_equity > 0 else None,
        },
        "leverage": {
            "debt_to_equity": _safe_div(period.total_debt, period.shareholders_equity)
            if period.shareholders_equity > 0 else None,
            "debt_to_assets": _safe_div(period.total_debt, period.total_assets),
            "interest_coverage": _safe_div(operating_income, period.interest_expense)
            if period.interest_expense > 0 else None,
        },
        "efficiency": {
            "asset_turnover": _safe_div(period.revenue, period.total_assets),
            "opex_ratio_pct": _safe_div(period.operating_expenses, period.revenue, 100.0),
        },
        "cash_flow": {
            "operating_cf_margin_pct": _safe_div(period.operating_cash_flow, period.revenue, 100.0),
            "free_cash_flow": round(fcf, 2),
            "fcf_margin_pct": _safe_div(fcf, period.revenue, 100.0),
        },
    }


# =============================================================================
# 4. Composite Financial Health Score
# =============================================================================

def compute_health_score(ratios: Dict[str, Any], rev_summary: Dict[str, Any]) -> Dict[str, Any]:
    """Compute a transparent, deterministic 0-100 financial health score."""
    prof = ratios["profitability"]
    liq = ratios["liquidity"]
    lev = ratios["leverage"]
    cf = ratios["cash_flow"]

    # Profitability (0-100): net margin benchmark 0-20%, operating margin 0-25%
    net_m = prof["net_margin_pct"]
    op_m = prof["operating_margin_pct"]
    prof_parts = []
    if net_m is not None:
        prof_parts.append(_clamp(50.0 + net_m * 2.5))
    if op_m is not None:
        prof_parts.append(_clamp(45.0 + op_m * 2.2))
    prof_score = round(sum(prof_parts) / len(prof_parts), 1) if prof_parts else 50.0

    # Liquidity (0-100): current ratio target 1.5 - 3.0x
    cr = liq["current_ratio"]
    if cr is None:
        liq_score = 50.0
    elif cr >= 1.5 and cr <= 4.0:
        liq_score = _clamp(80.0 + (cr - 1.5) * 8.0, 80.0, 100.0)
    elif cr > 4.0:
        liq_score = 88.0  # Very high liquidity may indicate under-deployed cash
    elif cr >= 1.0:
        liq_score = _clamp(55.0 + (cr - 1.0) * 50.0)
    else:
        liq_score = _clamp(cr * 55.0)
    liq_score = round(liq_score, 1)

    # Leverage (0-100): lower debt-to-equity is healthier
    dte = lev["debt_to_equity"]
    if dte is None:
        lev_score = 50.0
    elif dte <= 0.3:
        lev_score = 96.0
    elif dte <= 1.0:
        lev_score = round(_clamp(96.0 - (dte - 0.3) * 32.0), 1)
    elif dte <= 2.0:
        lev_score = round(_clamp(73.6 - (dte - 1.0) * 30.0), 1)
    else:
        lev_score = round(_clamp(43.6 - (dte - 2.0) * 15.0, 10.0, 43.6), 1)

    # Growth (0-100): based on revenue CAGR or latest YoY growth
    growth_ref = rev_summary.get("revenue_cagr_pct")
    if growth_ref is None:
        growth_ref = rev_summary.get("latest_revenue_growth_pct")
    if growth_ref is None:
        growth_score = 50.0
    else:
        growth_score = round(_clamp(55.0 + growth_ref * 1.8), 1)

    # Cash Flow (0-100): based on FCF margin
    fcf_m = cf["fcf_margin_pct"]
    if fcf_m is None:
        cf_score = 50.0
    else:
        cf_score = round(_clamp(50.0 + fcf_m * 2.5), 1)

    overall = round(
        prof_score * 0.30
        + liq_score * 0.20
        + lev_score * 0.20
        + growth_score * 0.15
        + cf_score * 0.15,
        1,
    )

    if overall >= 80:
        grade, status = "A", "Strong"
    elif overall >= 68:
        grade, status = "B", "Healthy"
    elif overall >= 55:
        grade, status = "C", "Watch"
    elif overall >= 40:
        grade, status = "D", "Weak"
    else:
        grade, status = "F", "Critical"

    return {
        "overall_score": overall,
        "grade": grade,
        "status": status,
        "components": {
            "profitability": {"score": prof_score, "weight_pct": 30},
            "liquidity": {"score": liq_score, "weight_pct": 20},
            "leverage": {"score": lev_score, "weight_pct": 20},
            "growth": {"score": growth_score, "weight_pct": 15},
            "cash_flow": {"score": cf_score, "weight_pct": 15},
        },
    }


# =============================================================================
# 5. Verified Insights Generator (Deterministic + Optional LLM Narration)
# =============================================================================

def generate_deterministic_insights(
    company_name: str,
    currency: str,
    latest: FinancialPeriod,
    ratios: Dict[str, Any],
    rev_analysis: Dict[str, Any],
    validation: Dict[str, Any],
    health: Dict[str, Any],
) -> List[Dict[str, str]]:
    """Generate audit-grounded insights referencing exact computed metrics."""
    insights: List[Dict[str, str]] = []
    summary = rev_analysis["summary"]

    # Growth insight
    cagr = summary.get("revenue_cagr_pct")
    yoy = summary.get("latest_revenue_growth_pct")
    if cagr is not None and summary["period_count"] >= 2:
        tone = "positive" if cagr >= 10 else ("warning" if cagr < 0 else "neutral")
        yoy_text = f" (latest period YoY: {yoy:+.1f}%)" if yoy is not None else ""
        insights.append({
            "category": "Growth",
            "severity": tone,
            "title": "Revenue Trajectory",
            "detail": (
                f"{company_name} generated {_fmt_currency(latest.revenue, currency)} in "
                f"{latest.period}, with a {cagr:+.1f}% CAGR across {summary['period_count']} periods{yoy_text}."
            ),
        })

    # Profitability insight
    net_m = ratios["profitability"]["net_margin_pct"]
    gross_m = ratios["profitability"]["gross_margin_pct"]
    if net_m is not None:
        tone = "positive" if net_m >= 12 else ("negative" if net_m < 0 else "warning")
        gm_str = f" and gross margin of {gross_m:.1f}%" if gross_m is not None else ""
        insights.append({
            "category": "Profitability",
            "severity": tone,
            "title": "Margin Profile",
            "detail": (
                f"Net margin stood at {net_m:.1f}%{gm_str} in {latest.period}, "
                f"delivering {_fmt_currency(latest.net_income, currency)} in net income."
            ),
        })

    # Liquidity insight
    cr = ratios["liquidity"]["current_ratio"]
    if cr is not None:
        if cr >= 1.5:
            tone, msg = "positive", "comfortably covers short-term obligations"
        elif cr >= 1.0:
            tone, msg = "warning", "meets short-term obligations with limited buffer"
        else:
            tone, msg = "negative", "falls below 1.0x and signals near-term liquidity pressure"
        insights.append({
            "category": "Liquidity",
            "severity": tone,
            "title": "Working Capital Coverage",
            "detail": f"Current ratio is {cr:.2f}x in {latest.period}, which {msg}.",
        })

    # Leverage insight
    dte = ratios["leverage"]["debt_to_equity"]
    if dte is not None:
        if dte <= 0.5:
            tone, desc = "positive", "conservative capital structure"
        elif dte <= 1.25:
            tone, desc = "neutral", "moderate leverage profile"
        else:
            tone, desc = "warning", "elevated leverage requiring close debt-service monitoring"
        insights.append({
            "category": "Leverage",
            "severity": tone,
            "title": "Balance Sheet Leverage",
            "detail": (
                f"Debt-to-Equity ratio is {dte:.2f}x with total debt of "
                f"{_fmt_currency(latest.total_debt, currency)}, reflecting a {desc}."
            ),
        })

    # Cash flow insight
    fcf = ratios["cash_flow"]["free_cash_flow"]
    fcf_m = ratios["cash_flow"]["fcf_margin_pct"]
    if latest.operating_cash_flow != 0 or latest.capex != 0:
        tone = "positive" if fcf > 0 else "negative"
        margin_text = f" ({fcf_m:.1f}% FCF margin)" if fcf_m is not None else ""
        insights.append({
            "category": "Cash Flow",
            "severity": tone,
            "title": "Free Cash Flow Generation",
            "detail": (
                f"Free cash flow reached {_fmt_currency(fcf, currency)}{margin_text} "
                f"from {_fmt_currency(latest.operating_cash_flow, currency)} operating cash flow "
                f"and {_fmt_currency(latest.capex, currency)} CapEx."
            ),
        })

    # Data quality insight
    if validation["warning_count"] > 0 or validation["error_count"] > 0:
        insights.append({
            "category": "Data Quality",
            "severity": "warning" if validation["error_count"] == 0 else "negative",
            "title": "Validation Notices Detected",
            "detail": (
                f"Input validation scored {validation['quality_score']:.1f}% with "
                f"{validation['error_count']} error(s) and {validation['warning_count']} warning(s). "
                "Review flagged periods before executive reporting."
            ),
        })
    else:
        insights.append({
            "category": "Data Quality",
            "severity": "positive",
            "title": "Statement Integrity Verified",
            "detail": (
                f"All {validation['checks_passed']}/{validation['checks_total']} automated validation "
                f"checks passed ({validation['quality_score']:.1f}% data quality score)."
            ),
        })

    return insights


def _try_llm_executive_summary(
    request: FinancialHealthRequest,
    ratios: Dict[str, Any],
    rev_analysis: Dict[str, Any],
    health: Dict[str, Any],
) -> Optional[str]:
    """Optionally generate a concise executive summary using OpenAI if configured."""
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return None
    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key, base_url=os.getenv("OPENAI_BASE_URL") or None)
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        prompt = (
            "Write a concise 3-sentence institutional financial executive summary using ONLY "
            "the pre-computed figures below. Do not invent any numbers.\n"
            f"Company: {request.company_name} ({request.industry}, {request.currency})\n"
            f"Health Score: {health['overall_score']}/100 (Grade {health['grade']}, {health['status']})\n"
            f"Latest Period: {rev_analysis['summary']['latest_period']}\n"
            f"Revenue CAGR: {rev_analysis['summary']['revenue_cagr_pct']}%\n"
            f"Ratios: {ratios}\n"
        )
        completion = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a senior financial analyst summarizing verified Python-computed metrics."},
                {"role": "user", "content": prompt},
            ],
            max_tokens=220,
            temperature=0.2,
        )
        content = completion.choices[0].message.content
        return content.strip() if content else None
    except Exception as exc:
        logger.warning("LLM summary generation skipped: %s", exc)
        return None


def run_financial_health_analysis(request: FinancialHealthRequest) -> Dict[str, Any]:
    """Run the full deterministic financial health analysis pipeline."""
    validation = validate_financial_periods(request.periods)
    rev_analysis = analyze_revenue_and_expenses(request.periods)
    latest = request.periods[-1]
    latest_ratios = calculate_financial_ratios(latest)
    all_ratios = [calculate_financial_ratios(p) for p in request.periods]
    health = compute_health_score(latest_ratios, rev_analysis["summary"])
    insights = generate_deterministic_insights(
        company_name=request.company_name,
        currency=request.currency,
        latest=latest,
        ratios=latest_ratios,
        rev_analysis=rev_analysis,
        validation=validation,
        health=health,
    )

    ai_summary: Optional[str] = None
    ai_mode = "deterministic"
    if request.use_ai:
        ai_summary = _try_llm_executive_summary(request, latest_ratios, rev_analysis, health)
        if ai_summary:
            ai_mode = "llm_assisted"

    if not ai_summary:
        cagr = rev_analysis["summary"].get("revenue_cagr_pct")
        cagr_clause = f", with a {cagr:+.1f}% revenue CAGR" if cagr is not None else ""
        ai_summary = (
            f"{request.company_name} achieves a composite Financial Health Score of "
            f"{health['overall_score']:.1f}/100 (Grade {health['grade']} — {health['status']}) "
            f"based on verified {latest.period} figures{cagr_clause}. "
            f"Data validation passed {validation['checks_passed']}/{validation['checks_total']} "
            f"checks ({validation['quality_score']:.1f}% quality score)."
        )

    return {
        "company_name": request.company_name,
        "currency": request.currency,
        "industry": request.industry,
        "is_sample": request.is_sample,
        "data_label": "Sample Dataset" if request.is_sample else "User-Submitted Data",
        "latest_period": latest.period,
        "kpis": {
            "revenue": round(latest.revenue, 2),
            "net_income": round(latest.net_income, 2),
            "gross_margin_pct": latest_ratios["profitability"]["gross_margin_pct"],
            "net_margin_pct": latest_ratios["profitability"]["net_margin_pct"],
            "current_ratio": latest_ratios["liquidity"]["current_ratio"],
            "debt_to_equity": latest_ratios["leverage"]["debt_to_equity"],
            "free_cash_flow": latest_ratios["cash_flow"]["free_cash_flow"],
            "revenue_growth_pct": rev_analysis["summary"]["latest_revenue_growth_pct"],
        },
        "health_score": health,
        "validation": validation,
        "revenue_expense_analysis": rev_analysis,
        "latest_ratios": latest_ratios,
        "period_ratios": all_ratios,
        "insights": insights,
        "executive_summary": ai_summary,
        "ai_mode": ai_mode,
        "disclaimer": (
            "All numerical metrics are deterministically computed from submitted or sample data. "
            "AI-assisted summaries are informational and do not constitute financial or investment advice."
        ),
    }
