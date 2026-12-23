"""Unit tests for the deterministic Business Financial Health Engine."""
import math
import os
import sys
import unittest

CORE_SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
if CORE_SRC not in sys.path:
    sys.path.insert(0, CORE_SRC)

from modules.financial_health import (
    SAMPLE_DATASETS,
    FinancialHealthRequest,
    FinancialPeriod,
    analyze_revenue_and_expenses,
    calculate_financial_ratios,
    compute_health_score,
    run_financial_health_analysis,
    validate_financial_periods,
)


def _sample_period(**overrides) -> FinancialPeriod:
    base = {
        "period": "FY2025",
        "revenue": 1000.0,
        "cogs": 400.0,
        "operating_expenses": 300.0,
        "interest_expense": 50.0,
        "net_income": 200.0,
        "total_assets": 2000.0,
        "current_assets": 800.0,
        "inventory": 200.0,
        "cash_and_equivalents": 300.0,
        "total_liabilities": 1000.0,
        "current_liabilities": 400.0,
        "total_debt": 500.0,
        "shareholders_equity": 1000.0,
        "operating_cash_flow": 320.0,
        "capex": 70.0,
    }
    base.update(overrides)
    return FinancialPeriod(**base)


class TestFinancialValidation(unittest.TestCase):
    def test_sample_datasets_are_valid(self):
        for name, ds in SAMPLE_DATASETS.items():
            req = FinancialHealthRequest(**ds)
            validation = validate_financial_periods(req.periods)
            self.assertTrue(validation["is_valid"], f"{name} should be valid")
            self.assertEqual(validation["error_count"], 0, f"{name} should have no errors")

    def test_duplicate_period_is_flagged_as_error(self):
        periods = [_sample_period(period="FY2024"), _sample_period(period="fy2024")]
        result = validate_financial_periods(periods)
        self.assertFalse(result["is_valid"])
        codes = {i["code"] for i in result["issues"]}
        self.assertIn("DUPLICATE_PERIOD", codes)

    def test_negative_revenue_is_error(self):
        result = validate_financial_periods([_sample_period(revenue=-100.0)])
        self.assertFalse(result["is_valid"])
        self.assertEqual(result["error_count"], 1)
        self.assertEqual(result["issues"][0]["code"], "NEGATIVE_CORE_LINE")

    def test_balance_sheet_imbalance_warning(self):
        result = validate_financial_periods([_sample_period(total_assets=2500.0)])
        self.assertTrue(result["is_valid"])
        codes = {i["code"] for i in result["issues"]}
        self.assertIn("BALANCE_SHEET_IMBALANCE", codes)

    def test_current_exceeds_total_assets_warning(self):
        result = validate_financial_periods([_sample_period(current_assets=2500.0)])
        codes = {i["code"] for i in result["issues"]}
        self.assertIn("CURRENT_EXCEEDS_TOTAL_ASSETS", codes)


class TestRevenueExpenseAndRatios(unittest.TestCase):
    def test_exact_ratio_calculations(self):
        ratios = calculate_financial_ratios(_sample_period())
        self.assertEqual(ratios["liquidity"]["current_ratio"], 2.0)
        self.assertEqual(ratios["liquidity"]["quick_ratio"], 1.5)
        self.assertEqual(ratios["liquidity"]["cash_ratio"], 0.75)
        self.assertEqual(ratios["profitability"]["gross_margin_pct"], 60.0)
        self.assertEqual(ratios["profitability"]["operating_margin_pct"], 30.0)
        self.assertEqual(ratios["profitability"]["net_margin_pct"], 20.0)
        self.assertEqual(ratios["profitability"]["roa_pct"], 10.0)
        self.assertEqual(ratios["profitability"]["roe_pct"], 20.0)
        self.assertEqual(ratios["leverage"]["debt_to_equity"], 0.5)
        self.assertEqual(ratios["leverage"]["debt_to_assets"], 0.25)
        self.assertEqual(ratios["leverage"]["interest_coverage"], 6.0)
        self.assertEqual(ratios["efficiency"]["asset_turnover"], 0.5)
        self.assertEqual(ratios["efficiency"]["opex_ratio_pct"], 30.0)
        self.assertEqual(ratios["cash_flow"]["free_cash_flow"], 250.0)
        self.assertEqual(ratios["cash_flow"]["fcf_margin_pct"], 25.0)

    def test_zero_denominators_do_not_raise(self):
        zero_p = _sample_period(
            revenue=0.0,
            total_assets=0.0,
            current_liabilities=0.0,
            shareholders_equity=0.0,
            interest_expense=0.0,
        )
        ratios = calculate_financial_ratios(zero_p)
        self.assertIsNone(ratios["liquidity"]["current_ratio"])
        self.assertIsNone(ratios["profitability"]["gross_margin_pct"])
        self.assertIsNone(ratios["profitability"]["roe_pct"])
        self.assertIsNone(ratios["leverage"]["debt_to_equity"])
        self.assertIsNone(ratios["leverage"]["interest_coverage"])
        self.assertIsNone(ratios["efficiency"]["asset_turnover"])

    def test_negative_equity_suppresses_roe_and_debt_to_equity(self):
        ratios = calculate_financial_ratios(_sample_period(shareholders_equity=-500.0))
        self.assertIsNone(ratios["profitability"]["roe_pct"])
        self.assertIsNone(ratios["leverage"]["debt_to_equity"])

    def test_revenue_growth_and_cagr(self):
        periods = [
            _sample_period(period="FY2023", revenue=100.0, net_income=10.0),
            _sample_period(period="FY2024", revenue=121.0, net_income=15.0),
        ]
        analysis = analyze_revenue_and_expenses(periods)
        self.assertIsNone(analysis["series"][0]["revenue_growth_pct"])
        self.assertEqual(analysis["series"][1]["revenue_growth_pct"], 21.0)
        self.assertEqual(analysis["summary"]["revenue_cagr_pct"], 21.0)
        self.assertEqual(analysis["summary"]["cumulative_revenue"], 221.0)

    def test_health_score_bounds_and_end_to_end(self):
        req = FinancialHealthRequest(**SAMPLE_DATASETS["enterprise_saas"])
        result = run_financial_health_analysis(req)
        score = result["health_score"]["overall_score"]
        self.assertTrue(0.0 <= score <= 100.0)
        self.assertIn(result["health_score"]["grade"], {"A", "B", "C", "D", "F"})
        self.assertEqual(result["ai_mode"], "deterministic")
        self.assertGreaterEqual(len(result["insights"]), 4)
        self.assertEqual(result["data_label"], "Sample Dataset")


if __name__ == "__main__":
    unittest.main()
