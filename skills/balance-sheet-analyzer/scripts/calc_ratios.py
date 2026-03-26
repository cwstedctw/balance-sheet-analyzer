#!/usr/bin/env python3
"""
資產負債表財務比率計算器
Balance Sheet Financial Ratio Calculator

用法：
  python calc_ratios.py --json '{"total_current_assets": 2233, ...}'
  python calc_ratios.py --file data.json

輸入 JSON 格式（單位一致即可，如十億元）：
{
    "company_name": "台積電 TSMC",
    "report_date": "2023-12-31",
    "currency": "NTD",
    "unit": "十億元",
    "cash": 1500,
    "short_term_investments": 51,
    "accounts_receivable": 223,
    "inventory": 262,
    "total_current_assets": 2233,
    "net_ppe": 3133,
    "total_assets": 5555,
    "accounts_payable": 310,
    "total_current_liabilities": 970,
    "long_term_debt": 937,
    "total_liabilities": 2112,
    "total_equity": 3443,
    "net_income": null,
    "ebit": null,              // 保留欄位，目前未使用
    "interest_expense": null    // 保留欄位，目前未使用
}
"""

import json
import sys
import argparse


# 比率中文名稱對照（用於缺值說明）
RATIO_NAMES = {
    "current_ratio": "流動比率 Current Ratio",
    "quick_ratio": "速動比率 Quick Ratio",
    "cash_ratio": "現金比率 Cash Ratio",
    "debt_ratio": "負債比率 Debt Ratio",
    "de_ratio": "負債權益比 D/E Ratio",
    "equity_multiplier": "權益乘數 Equity Multiplier",
    "roe": "ROE",
    "roa": "ROA",
}


def calc_ratios(data: dict) -> dict:
    """計算所有可算的財務比率"""
    results = {
        "company": data.get("company_name", "未知公司"),
        "report_date": data.get("report_date", "未知"),
        "currency": data.get("currency", "NTD"),
        "unit": data.get("unit", "十億元"),
        "balance_check": None,
        "ratios": {},
        "warnings": [],
        "teaching_notes": []
    }

    # === 資產負債平衡驗證 ===
    ta = data.get("total_assets")
    tl = data.get("total_liabilities")
    te = data.get("total_equity")

    if ta is not None and tl is not None and te is not None:
        expected = tl + te
        diff_pct = abs(ta - expected) / ta * 100 if ta != 0 else 0
        results["balance_check"] = {
            "total_assets": ta,
            "liabilities_plus_equity": expected,
            "difference_pct": round(diff_pct, 2),
            "balanced": diff_pct <= 2.0
        }
        if diff_pct > 2.0:
            results["warnings"].append(
                f"⚠️ 資產負債不平衡！差異 {diff_pct:.1f}%（資產 {ta} vs 負債+權益 {expected}）"
            )

    # === 短期償債能力 Short-term Solvency ===
    tca = data.get("total_current_assets")
    tcl = data.get("total_current_liabilities")
    inv = data.get("inventory", 0) or 0
    raw_cash = data.get("cash")
    raw_sti = data.get("short_term_investments")
    cash = raw_cash or 0
    sti = raw_sti or 0

    if tca is not None and tcl is not None and tcl > 0:
        cr = tca / tcl
        results["ratios"]["current_ratio"] = {
            "name_zh": "流動比率",
            "name_en": "Current Ratio",
            "formula": "流動資產 ÷ 流動負債",
            "value": round(cr, 2),
            "display": f"{cr:.2f}x",
            "benchmark": "≥ 2.0（一般企業）",
            "status": "✅" if cr >= 2.0 else ("⚠️" if cr >= 1.0 else "❌"),
            "interpretation": _interpret_current_ratio(cr)
        }

        qr = (tca - inv) / tcl
        results["ratios"]["quick_ratio"] = {
            "name_zh": "速動比率",
            "name_en": "Quick Ratio",
            "formula": "(流動資產 - 存貨) ÷ 流動負債",
            "value": round(qr, 2),
            "display": f"{qr:.2f}x",
            "benchmark": "≥ 1.0",
            "status": "✅" if qr >= 1.0 else "❌",
            "interpretation": _interpret_quick_ratio(qr)
        }
        if qr < 0:
            results["warnings"].append(
                f"⚠️ 速動比率為負（{qr:.2f}x），存貨 {inv} 大於流動資產 {tca}，請確認輸入資料"
            )

        if raw_cash is not None or raw_sti is not None:
            cash_r = (cash + sti) / tcl
            results["ratios"]["cash_ratio"] = {
                "name_zh": "現金比率",
                "name_en": "Cash Ratio",
                "formula": "(現金 + 短期投資) ÷ 流動負債",
                "value": round(cash_r, 2),
                "display": f"{cash_r:.2f}x",
                "benchmark": "視產業而定",
                "status": "✅" if cash_r >= 0.5 else "⚠️",
                "interpretation": _interpret_cash_ratio(cash_r)
            }

    # === 長期償債能力 Long-term Solvency ===
    if tl is not None and ta is not None and ta > 0:
        dr = tl / ta
        results["ratios"]["debt_ratio"] = {
            "name_zh": "負債比率",
            "name_en": "Debt Ratio",
            "formula": "總負債 ÷ 總資產",
            "value": round(dr, 4),
            "display": f"{dr*100:.1f}%",
            "benchmark": "≤ 50%（非金融業）",
            "status": "✅" if dr <= 0.5 else ("⚠️" if dr <= 0.7 else "❌"),
            "interpretation": _interpret_debt_ratio(dr)
        }

    if tl is not None and te is not None and te > 0:
        de = tl / te
        results["ratios"]["de_ratio"] = {
            "name_zh": "負債權益比",
            "name_en": "Debt-to-Equity Ratio",
            "formula": "總負債 ÷ 股東權益",
            "value": round(de, 2),
            "display": f"{de:.2f}x",
            "benchmark": "視產業而定",
            "status": "✅" if de <= 1.0 else "⚠️",
            "interpretation": _interpret_de_ratio(de)
        }

    if ta is not None and te is not None and te > 0:
        em = ta / te
        results["ratios"]["equity_multiplier"] = {
            "name_zh": "權益乘數",
            "name_en": "Equity Multiplier",
            "formula": "總資產 ÷ 股東權益",
            "value": round(em, 2),
            "display": f"{em:.2f}x",
            "benchmark": "DuPont 分析用",
            "status": "ℹ️",
            "interpretation": f"每 1 元股東權益支撐 {em:.2f} 元資產"
        }

    # === 獲利能力 Profitability ===
    ni = data.get("net_income")
    if ni is not None and te is not None and te > 0:
        roe = ni / te
        results["ratios"]["roe"] = {
            "name_zh": "股東權益報酬率",
            "name_en": "ROE (Return on Equity)",
            "formula": "淨利 ÷ 股東權益",
            "value": round(roe, 4),
            "display": f"{roe*100:.1f}%",
            "benchmark": "越高越好，優良 >15%",
            "status": "❌" if roe < 0 else ("✅" if roe >= 0.15 else ("⚠️" if roe >= 0.05 else "❌")),
            "interpretation": _interpret_roe(roe)
        }

    if ni is not None and ta is not None and ta > 0:
        roa = ni / ta
        results["ratios"]["roa"] = {
            "name_zh": "資產報酬率",
            "name_en": "ROA (Return on Assets)",
            "formula": "淨利 ÷ 總資產",
            "value": round(roa, 4),
            "display": f"{roa*100:.1f}%",
            "benchmark": "越高越好",
            "status": "❌" if roa < 0 else ("✅" if roa >= 0.05 else "⚠️"),
            "interpretation": f"每 1 元資產創造 {roa*100:.1f}% 報酬" + ("（虧損）" if roa < 0 else "")
        }

    # === 結構分析 ===
    if ta is not None and ta > 0:
        structure = {}
        if cash is not None:
            structure["現金占比"] = f"{cash/ta*100:.1f}%"
        if inv is not None:
            structure["存貨占比"] = f"{inv/ta*100:.1f}%"
        if data.get("net_ppe") is not None:
            structure["PP&E占比"] = f"{data['net_ppe']/ta*100:.1f}%"
        if tca is not None:
            structure["流動資產占比"] = f"{tca/ta*100:.1f}%"
        if tl is not None:
            structure["負債占比"] = f"{tl/ta*100:.1f}%"
        if te is not None:
            structure["權益占比"] = f"{te/ta*100:.1f}%"
        results["asset_structure"] = structure

    # === 教學提示 ===
    results["teaching_notes"] = _generate_teaching_notes(data, results["ratios"])

    return results


def _interpret_current_ratio(v):
    if v >= 2.0:
        return f"流動比率 {v:.2f}x，高於 2.0 基準，短期償債能力強健"
    elif v >= 1.0:
        return f"流動比率 {v:.2f}x，介於 1.0-2.0，短期償債能力尚可但偏緊"
    else:
        return f"流動比率 {v:.2f}x，低於 1.0，短期償債能力堪憂"


def _interpret_quick_ratio(v):
    if v < 0:
        return f"速動比率 {v:.2f}x，為負值，存貨超過流動資產，請確認資料"
    elif v >= 1.0:
        return f"速動比率 {v:.2f}x，扣除存貨後仍有充足流動性"
    else:
        return f"速動比率 {v:.2f}x，扣除存貨後流動性偏低，需關注存貨變現能力"


def _interpret_cash_ratio(v):
    if v >= 1.0:
        return f"現金比率 {v:.2f}x，現金充裕，可完全覆蓋短期負債"
    elif v >= 0.5:
        return f"現金比率 {v:.2f}x，現金水位適中"
    else:
        return f"現金比率 {v:.2f}x，現金部位偏低"


def _interpret_debt_ratio(v):
    pct = v * 100
    if pct <= 40:
        return f"負債比 {pct:.1f}%，財務結構保守穩健"
    elif pct <= 50:
        return f"負債比 {pct:.1f}%，在健康範圍內"
    elif pct <= 70:
        return f"負債比 {pct:.1f}%，偏高但視產業可能正常"
    else:
        return f"負債比 {pct:.1f}%，偏高（金融業除外）"


def _interpret_de_ratio(v):
    if v <= 0.5:
        return f"負債權益比 {v:.2f}x，以自有資金為主，槓桿低"
    elif v <= 1.0:
        return f"負債權益比 {v:.2f}x，負債與權益約略均衡"
    else:
        return f"負債權益比 {v:.2f}x，負債大於權益，財務槓桿偏高"


def _interpret_roe(v):
    pct = v * 100
    if pct < 0:
        return f"ROE {pct:.1f}%，公司處於虧損狀態"
    elif pct >= 20:
        return f"ROE {pct:.1f}%，獲利能力優異"
    elif pct >= 10:
        return f"ROE {pct:.1f}%，獲利能力良好"
    else:
        return f"ROE {pct:.1f}%，獲利能力偏低"


def _generate_teaching_notes(data, ratios):
    notes = []
    ppe = data.get("net_ppe", 0)
    ta = data.get("total_assets", 0)
    cash = data.get("cash", 0)

    if ppe is not None and ta is not None and ta > 0 and ppe / ta > 0.4:
        notes.append("📌 PP&E 占總資產超過 40%，屬於資本密集產業。課堂討論：這對折舊費用和未來資本支出有何影響？")
    if cash is not None and ta is not None and ta > 0 and cash / ta > 0.25:
        notes.append("📌 現金占總資產超過 25%，現金部位很高。課堂討論：為何公司持有這麼多現金？是否應增加投資或回饋股東？")

    cr = ratios.get("current_ratio", {})
    dr = ratios.get("debt_ratio", {})
    if cr and cr.get("value", 0) < 1.0:
        notes.append("📌 流動比率低於 1.0，需進一步了解：是否為零售業（預收款多）或有充足銀行額度？")
    if dr and dr.get("value", 0) > 0.8:
        notes.append("📌 負債比超過 80%，請確認是否為金融業。金融業負債比 >90% 是正常的商業模式。")

    if not notes:
        notes.append("📌 整體財務結構看起來穩健，可與同產業其他公司做比較分析。")

    return notes


def format_report(results: dict) -> str:
    """格式化輸出繁體中文報告"""
    lines = []
    lines.append(f"{'='*60}")
    lines.append(f"📊 {results['company']} 資產負債表分析報告")
    lines.append(f"📅 報表日期：{results['report_date']}")
    lines.append(f"💰 幣別/單位：{results['currency']} {results['unit']}")
    lines.append(f"{'='*60}")

    # 平衡驗證
    bc = results.get("balance_check")
    if bc:
        status = "✅ 平衡" if bc["balanced"] else f"⚠️ 不平衡（差異 {bc['difference_pct']}%）"
        lines.append(f"\n【資產負債平衡驗證】{status}")

    # 比率
    lines.append(f"\n{'─'*60}")
    lines.append("【財務比率分析】")
    lines.append(f"{'─'*60}")

    categories = {
        "短期償債能力": ["current_ratio", "quick_ratio", "cash_ratio"],
        "長期償債能力": ["debt_ratio", "de_ratio", "equity_multiplier"],
        "獲利能力": ["roe", "roa"]
    }

    for cat_name, keys in categories.items():
        cat_ratios = {k: results["ratios"][k] for k in keys if k in results["ratios"]}
        missing = [k for k in keys if k not in results["ratios"]]
        if cat_ratios or missing:
            lines.append(f"\n▸ {cat_name}")
            for key, r in cat_ratios.items():
                lines.append(f"  {r['status']} {r['name_zh']} {r['name_en']}：{r['display']}")
                lines.append(f"     公式：{r['formula']}")
                lines.append(f"     基準：{r['benchmark']}")
                lines.append(f"     解讀：{r['interpretation']}")
            for key in missing:
                name = RATIO_NAMES.get(key, key)
                lines.append(f"  ⏭️ {name} — 缺少必要資料，無法計算")

    # 結構分析
    structure = results.get("asset_structure")
    if structure:
        lines.append(f"\n{'─'*60}")
        lines.append("【資產結構分析】")
        for k, v in structure.items():
            lines.append(f"  • {k}：{v}")

    # 教學提示
    notes = results.get("teaching_notes", [])
    if notes:
        lines.append(f"\n{'─'*60}")
        lines.append("【教學提示】")
        for n in notes:
            lines.append(f"  {n}")

    # 警告
    warnings = results.get("warnings", [])
    if warnings:
        lines.append(f"\n{'─'*60}")
        for w in warnings:
            lines.append(f"  {w}")

    lines.append(f"\n{'='*60}")
    lines.append("⚠️ 本分析資料來自公開資訊，僅供教學示範，不構成投資建議。")

    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="資產負債表比率計算器")
    parser.add_argument("--json", type=str, help="JSON 字串輸入")
    parser.add_argument("--file", type=str, help="JSON 檔案路徑")
    parser.add_argument("--output", type=str, choices=["text", "json"], default="text")
    args = parser.parse_args()

    try:
        if args.file:
            with open(args.file, "r", encoding="utf-8") as f:
                data = json.load(f)
        elif args.json:
            data = json.loads(args.json)
        else:
            # Demo mode: 台積電 2023
            data = {
                "company_name": "台積電 TSMC",
                "report_date": "2023-12-31",
                "currency": "NTD",
                "unit": "十億元",
                "cash": 1500,
                "short_term_investments": 51,
                "accounts_receivable": 223,
                "inventory": 262,
                "total_current_assets": 2233,
                "net_ppe": 3133,
                "total_assets": 5555,
                "accounts_payable": 310,
                "total_current_liabilities": 970,
                "long_term_debt": 937,
                "total_liabilities": 2112,
                "total_equity": 3443,
                "net_income": 895
            }
    except FileNotFoundError:
        print(f"❌ 找不到檔案：{args.file}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"❌ JSON 格式錯誤：{e}", file=sys.stderr)
        sys.exit(1)

    results = calc_ratios(data)

    if args.output == "json":
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        print(format_report(results))
