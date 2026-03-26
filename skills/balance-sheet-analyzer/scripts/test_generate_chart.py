#!/usr/bin/env python3
"""generate_chart.py 回歸測試"""

import unittest
from generate_chart import generate_html, _ratio_radar_chart


class TestHtmlEscaping(unittest.TestCase):
    """公司名含特殊字元時 HTML 應被轉義"""

    def test_script_tag_escaped(self):
        data = {
            "company_name": '<script>alert("xss")</script>',
            "total_assets": 100,
            "total_liabilities": 40,
            "total_equity": 60,
            "total_current_assets": 50,
            "total_current_liabilities": 20,
            "cash": 10,
            "inventory": 5,
        }
        html = generate_html(data)
        self.assertNotIn('<script>alert', html)
        self.assertIn('&lt;script&gt;', html)

    def test_ampersand_escaped(self):
        data = {
            "company_name": "A&B Corp",
            "total_assets": 100,
        }
        html = generate_html(data)
        self.assertIn("A&amp;B Corp", html)


class TestCashRatioConsistency(unittest.TestCase):
    """雷達圖 cash_score 應使用 cash + sti"""

    def test_uses_sti(self):
        data = {
            "cash": 0,
            "short_term_investments": 500,
            "total_current_assets": 600,
            "total_current_liabilities": 100,
            "inventory": 50,
            "total_assets": 1000,
            "total_liabilities": 200,
            "total_equity": 800,
        }
        _, js = _ratio_radar_chart(data)
        # cash_score = min(100, ((0 + 500) / 100) / 2.0 * 100) = min(100, 250) = 100
        # Should NOT be 0 (which it would be if only cash was used)
        self.assertNotIn(", 0,", js.split("data:")[1].split("]")[0])


class TestMissingDataScoresZero(unittest.TestCase):
    """缺值時所有 score 應為 0"""

    def test_all_zero_when_no_data(self):
        data = {}
        _, js = _ratio_radar_chart(data)
        # All scores should be 0
        data_line = js.split("data: [")[1].split("]")[0]
        scores = [int(s.strip()) for s in data_line.split(",")]
        self.assertEqual(scores, [0, 0, 0, 0, 0])


class TestNegativeQuickRatioScore(unittest.TestCase):
    """負速動比率在雷達圖應被 clamp 到 0 分"""

    def test_negative_score_clamped_to_zero(self):
        data = {
            "total_current_assets": 100,
            "inventory": 300,
            "total_current_liabilities": 100,
            "cash": 10,
            "short_term_investments": 0,
            "total_assets": 500,
            "total_liabilities": 200,
            "total_equity": 300,
        }
        _, js = _ratio_radar_chart(data)
        data_line = js.split("data: [")[1].split("]")[0]
        scores = [int(s.strip()) for s in data_line.split(",")]
        self.assertEqual(scores[1], 0)


class TestNullTotalsDoNotCrash(unittest.TestCase):
    """顯式 null 值不應讓資產結構圖 crash"""

    def test_null_total_current_assets(self):
        data = {
            "company_name": "NullCA",
            "cash": 1,
            "accounts_receivable": 1,
            "inventory": 1,
            "total_current_assets": None,
            "net_ppe": 2,
            "total_assets": 5,
            "total_current_liabilities": 2,
            "long_term_debt": 1,
            "total_liabilities": 3,
            "total_equity": 2,
        }
        html = generate_html(data)
        self.assertIn("資產結構", html)

    def test_null_total_assets(self):
        data = {
            "company_name": "NullTA",
            "cash": 1,
            "accounts_receivable": 1,
            "inventory": 1,
            "total_current_assets": 3,
            "net_ppe": 2,
            "total_assets": None,
            "total_current_liabilities": 2,
            "long_term_debt": 1,
            "total_liabilities": 3,
            "total_equity": 2,
        }
        html = generate_html(data)
        self.assertIn("資產結構", html)


class TestChartWarnings(unittest.TestCase):
    """輸入資料不一致時應在 HTML 顯示警告"""

    def test_inconsistent_totals_show_warning(self):
        data = {
            "company_name": "WarnCo",
            "cash": 100,
            "accounts_receivable": 80,
            "inventory": 70,
            "total_current_assets": 200,
            "net_ppe": 400,
            "total_assets": 500,
            "total_current_liabilities": 120,
            "long_term_debt": 100,
            "total_liabilities": 180,
            "total_equity": 320,
        }
        html = generate_html(data)
        self.assertIn("資料一致性警告", html)
        self.assertIn("大於流動資產合計", html)


if __name__ == "__main__":
    unittest.main()
