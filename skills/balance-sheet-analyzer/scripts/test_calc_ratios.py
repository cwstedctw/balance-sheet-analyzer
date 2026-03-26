#!/usr/bin/env python3
"""calc_ratios.py 回歸測試"""

import unittest
from calc_ratios import calc_ratios, format_report


def _base_data(**overrides):
    """建立基本測試資料，可覆寫任意欄位"""
    data = {
        "company_name": "測試公司",
        "report_date": "2024-12-31",
        "currency": "NTD",
        "unit": "十億元",
        "cash": 100,
        "short_term_investments": 20,
        "accounts_receivable": 50,
        "inventory": 30,
        "total_current_assets": 200,
        "net_ppe": 300,
        "total_assets": 500,
        "accounts_payable": 40,
        "total_current_liabilities": 80,
        "long_term_debt": 70,
        "total_liabilities": 150,
        "total_equity": 350,
        "net_income": 50,
    }
    data.update(overrides)
    return data


class TestNormalCompany(unittest.TestCase):
    def setUp(self):
        self.results = calc_ratios(_base_data())

    def test_balance_check_passes(self):
        bc = self.results["balance_check"]
        self.assertTrue(bc["balanced"])

    def test_current_ratio(self):
        cr = self.results["ratios"]["current_ratio"]["value"]
        self.assertAlmostEqual(cr, 200 / 80, places=2)

    def test_quick_ratio(self):
        qr = self.results["ratios"]["quick_ratio"]["value"]
        self.assertAlmostEqual(qr, (200 - 30) / 80, places=2)

    def test_cash_ratio(self):
        cash_r = self.results["ratios"]["cash_ratio"]["value"]
        self.assertAlmostEqual(cash_r, (100 + 20) / 80, places=2)

    def test_debt_ratio(self):
        dr = self.results["ratios"]["debt_ratio"]["value"]
        self.assertAlmostEqual(dr, 150 / 500, places=4)

    def test_roe(self):
        roe = self.results["ratios"]["roe"]["value"]
        self.assertAlmostEqual(roe, 50 / 350, places=4)

    def test_roa(self):
        roa = self.results["ratios"]["roa"]["value"]
        self.assertAlmostEqual(roa, 50 / 500, places=4)


class TestLossCompany(unittest.TestCase):
    """虧損公司：net_income 為負"""

    def setUp(self):
        self.results = calc_ratios(_base_data(net_income=-100))

    def test_roe_is_negative(self):
        roe = self.results["ratios"]["roe"]
        self.assertLess(roe["value"], 0)
        self.assertEqual(roe["status"], "❌")
        self.assertIn("虧損", roe["interpretation"])

    def test_roa_is_negative(self):
        roa = self.results["ratios"]["roa"]
        self.assertLess(roa["value"], 0)
        self.assertEqual(roa["status"], "❌")
        self.assertIn("虧損", roa["interpretation"])


class TestZeroNetIncome(unittest.TestCase):
    """net_income=0 不應被跳過"""

    def setUp(self):
        self.results = calc_ratios(_base_data(net_income=0))

    def test_roe_exists_and_is_zero(self):
        self.assertIn("roe", self.results["ratios"])
        self.assertAlmostEqual(self.results["ratios"]["roe"]["value"], 0.0)

    def test_roa_exists_and_is_zero(self):
        self.assertIn("roa", self.results["ratios"])
        self.assertAlmostEqual(self.results["ratios"]["roa"]["value"], 0.0)


class TestZeroTotalLiabilities(unittest.TestCase):
    """total_liabilities=0 的無負債公司"""

    def setUp(self):
        self.results = calc_ratios(_base_data(
            total_liabilities=0, total_equity=500
        ))

    def test_balance_check_runs(self):
        bc = self.results["balance_check"]
        self.assertIsNotNone(bc)

    def test_debt_ratio_is_zero(self):
        dr = self.results["ratios"]["debt_ratio"]
        self.assertAlmostEqual(dr["value"], 0.0)
        self.assertEqual(dr["status"], "✅")


class TestHighStiZeroCash(unittest.TestCase):
    """cash=0, short_term_investments=500"""

    def setUp(self):
        self.results = calc_ratios(_base_data(
            cash=0, short_term_investments=500,
            total_current_assets=550
        ))

    def test_cash_ratio_calculated(self):
        self.assertIn("cash_ratio", self.results["ratios"])
        cash_r = self.results["ratios"]["cash_ratio"]["value"]
        self.assertAlmostEqual(cash_r, 500 / 80, places=2)


class TestZeroCashAndZeroSti(unittest.TestCase):
    """cash=0 且 short_term_investments=0 時仍應計算 cash_ratio=0"""

    def setUp(self):
        self.results = calc_ratios(_base_data(cash=0, short_term_investments=0))

    def test_cash_ratio_exists(self):
        self.assertIn("cash_ratio", self.results["ratios"])

    def test_cash_ratio_is_zero(self):
        self.assertAlmostEqual(self.results["ratios"]["cash_ratio"]["value"], 0.0)
        self.assertEqual(self.results["ratios"]["cash_ratio"]["display"], "0.00x")


class TestUnbalancedSheet(unittest.TestCase):
    """資產不平衡"""

    def setUp(self):
        self.results = calc_ratios(_base_data(
            total_assets=1000, total_liabilities=150, total_equity=350
        ))

    def test_warning_generated(self):
        self.assertTrue(any("不平衡" in w for w in self.results["warnings"]))

    def test_balanced_is_false(self):
        self.assertFalse(self.results["balance_check"]["balanced"])


class TestZeroInventory(unittest.TestCase):
    """inventory=0 時 quick_ratio 應等於 current_ratio"""

    def setUp(self):
        self.results = calc_ratios(_base_data(inventory=0))

    def test_qr_equals_cr(self):
        cr = self.results["ratios"]["current_ratio"]["value"]
        qr = self.results["ratios"]["quick_ratio"]["value"]
        self.assertAlmostEqual(cr, qr)


class TestMissingNetIncome(unittest.TestCase):
    """net_income=None 時不計算 ROE/ROA，但其他正常"""

    def setUp(self):
        self.results = calc_ratios(_base_data(net_income=None))

    def test_roe_missing(self):
        self.assertNotIn("roe", self.results["ratios"])

    def test_roa_missing(self):
        self.assertNotIn("roa", self.results["ratios"])

    def test_other_ratios_present(self):
        self.assertIn("current_ratio", self.results["ratios"])
        self.assertIn("debt_ratio", self.results["ratios"])


class TestNegativeQuickRatio(unittest.TestCase):
    """inv > tca 時產出警告"""

    def setUp(self):
        self.results = calc_ratios(_base_data(
            inventory=300, total_current_assets=200
        ))

    def test_qr_is_negative(self):
        qr = self.results["ratios"]["quick_ratio"]["value"]
        self.assertLess(qr, 0)

    def test_warning_generated(self):
        self.assertTrue(any("速動比率為負" in w for w in self.results["warnings"]))


class TestTeachingNotesMissingTA(unittest.TestCase):
    """total_assets 缺值時不產生假教學提示"""

    def test_no_false_notes(self):
        data = {
            "company_name": "缺值公司",
            "net_ppe": 3000,
            "cash": 1500,
            # total_assets 故意不提供
        }
        results = calc_ratios(data)
        for note in results["teaching_notes"]:
            self.assertNotIn("PP&E 占總資產超過", note)
            self.assertNotIn("現金占總資產超過", note)


class TestMissingRatioExplanation(unittest.TestCase):
    """缺值時 format_report 有缺值說明"""

    def test_missing_ratio_shown(self):
        results = calc_ratios({"company_name": "空公司"})
        report = format_report(results)
        self.assertIn("⏭️", report)
        self.assertIn("缺少必要資料", report)


if __name__ == "__main__":
    unittest.main()
