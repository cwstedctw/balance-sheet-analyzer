#!/usr/bin/env python3
"""
資產負債表視覺化圖表產生器
Balance Sheet Chart Generator

產出獨立 HTML 檔案（使用 Chart.js CDN），可直接在瀏覽器開啟。

用法：
  python generate_chart.py --file data.json --chart asset_structure --output chart.html
  python generate_chart.py --file data.json --chart all --output charts.html

圖表類型：
  asset_structure  — 資產結構堆疊長條圖
  liability_equity — 負債 vs 權益圓餅圖
  ratio_radar      — 財務比率雷達圖
  all              — 所有圖表整合在一個頁面
"""

import html as html_mod
import json
import sys
import argparse
from pathlib import Path


# Chart.js CDN
CHARTJS_CDN = "https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"


def _esc(text):
    """Escape HTML special characters"""
    return html_mod.escape(str(text)) if text else ""


def _collect_chart_warnings(data: dict) -> list[str]:
    """Collect warnings when chart inputs are internally inconsistent."""
    warnings = []

    cash = data.get("cash", 0) or 0
    ar = data.get("accounts_receivable", 0) or 0
    inv = data.get("inventory", 0) or 0
    tca = data.get("total_current_assets")
    ppe = data.get("net_ppe", 0) or 0
    ta = data.get("total_assets")
    tcl = data.get("total_current_liabilities", 0) or 0
    ltd = data.get("long_term_debt", 0) or 0
    tl = data.get("total_liabilities")

    if tca is not None and (cash + ar + inv) > tca:
        warnings.append(
            f"資產結構資料不一致：現金+應收帳款+存貨 ({cash + ar + inv}) 大於流動資產合計 ({tca})"
        )
    if ta is not None and tca is not None and (tca + ppe) > ta:
        warnings.append(
            f"資產結構資料不一致：流動資產+PP&E ({tca + ppe}) 大於資產總計 ({ta})"
        )
    if tl is not None and (tcl + ltd) > tl:
        warnings.append(
            f"負債結構資料不一致：流動負債+長期借款 ({tcl + ltd}) 大於負債總計 ({tl})"
        )

    return warnings


def generate_html(data: dict, chart_type: str = "all") -> str:
    """產生含 Chart.js 圖表的 HTML"""
    company = _esc(data.get("company_name", "未知公司"))
    report_date = _esc(data.get("report_date", ""))
    currency = _esc(data.get("currency", "NTD"))
    unit = _esc(data.get("unit", "十億元"))
    chart_warnings = _collect_chart_warnings(data)

    title = f"{company} 資產負債表分析圖表"
    subtitle = f"報表日期：{report_date} ｜ 單位：{currency} {unit}"

    charts_html = []
    charts_js = []

    if chart_type in ("asset_structure", "all"):
        h, j = _asset_structure_chart(data)
        charts_html.append(h)
        charts_js.append(j)

    if chart_type in ("liability_equity", "all"):
        h, j = _liability_equity_chart(data)
        charts_html.append(h)
        charts_js.append(j)

    if chart_type in ("ratio_radar", "all"):
        h, j = _ratio_radar_chart(data)
        charts_html.append(h)
        charts_js.append(j)

    html = f"""<!DOCTYPE html>
<html lang="zh-TW">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <script src="{CHARTJS_CDN}"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Microsoft JhengHei', 'Noto Sans TC', 'Segoe UI', sans-serif;
            background: #f5f7fa;
            color: #2c3e50;
            padding: 20px;
        }}
        .header {{
            text-align: center;
            margin-bottom: 30px;
            padding: 20px;
            background: linear-gradient(135deg, #1a237e, #283593);
            color: white;
            border-radius: 12px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        .header h1 {{ font-size: 24px; margin-bottom: 8px; }}
        .header p {{ font-size: 14px; opacity: 0.85; }}
        .chart-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(min(500px, 100%), 1fr));
            gap: 20px;
            max-width: 1200px;
            margin: 0 auto;
        }}
        .chart-card {{
            background: white;
            border-radius: 12px;
            padding: 24px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }}
        .warning-card {{
            max-width: 1200px;
            margin: 0 auto 20px;
            background: #fff8e1;
            border: 1px solid #f9a825;
            border-radius: 12px;
            padding: 20px 24px;
            color: #6d4c41;
        }}
        .warning-card h2 {{
            font-size: 18px;
            margin-bottom: 10px;
            color: #bf360c;
        }}
        .warning-card ul {{
            margin-left: 20px;
        }}
        .warning-card li + li {{
            margin-top: 8px;
        }}
        .chart-card h2 {{
            font-size: 18px;
            margin-bottom: 4px;
            color: #1a237e;
        }}
        .chart-card .subtitle {{
            font-size: 13px;
            color: #7f8c8d;
            margin-bottom: 16px;
        }}
        .chart-container {{
            position: relative;
            width: 100%;
            max-height: 400px;
        }}
        .footer {{
            text-align: center;
            margin-top: 30px;
            padding: 16px;
            font-size: 12px;
            color: #95a5a6;
        }}
        @media (max-width: 600px) {{
            .chart-grid {{ grid-template-columns: 1fr; }}
            body {{ padding: 10px; }}
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>📊 {title}</h1>
        <p>{subtitle}</p>
    </div>
    {f'''<div class="warning-card">
        <h2>⚠️ 資料一致性警告</h2>
        <ul>{"".join(f"<li>{_esc(w)}</li>" for w in chart_warnings)}</ul>
    </div>''' if chart_warnings else ""}
    <div class="chart-grid">
        {"".join(charts_html)}
    </div>
    <div class="footer">
        ⚠️ 本圖表資料來自公開資訊，僅供教學示範，不構成投資建議。
    </div>
    <script>
        {"".join(charts_js)}
    </script>
</body>
</html>"""
    return html


def _asset_structure_chart(data: dict):
    """資產結構堆疊長條圖"""
    cash = data.get("cash", 0) or 0
    ar = data.get("accounts_receivable", 0) or 0
    inv = data.get("inventory", 0) or 0
    tca = data.get("total_current_assets", 0) or 0
    ta = data.get("total_assets", 0) or 0
    other_ca = tca - cash - ar - inv
    if other_ca < 0:
        other_ca = 0
    ppe = data.get("net_ppe", 0) or 0
    other_nca = ta - tca - ppe
    if other_nca < 0:
        other_nca = 0

    html = """
    <div class="chart-card">
        <h2>資產結構 Asset Structure</h2>
        <p class="subtitle">流動資產 vs 非流動資產組成</p>
        <div class="chart-container">
            <canvas id="assetChart"></canvas>
        </div>
    </div>"""

    js = f"""
    new Chart(document.getElementById('assetChart'), {{
        type: 'bar',
        data: {{
            labels: ['資產組成 Asset Composition'],
            datasets: [
                {{ label: '現金 Cash', data: [{cash}], backgroundColor: '#2196F3' }},
                {{ label: '應收帳款 A/R', data: [{ar}], backgroundColor: '#4CAF50' }},
                {{ label: '存貨 Inventory', data: [{inv}], backgroundColor: '#FF9800' }},
                {{ label: '其他流動 Other CA', data: [{other_ca}], backgroundColor: '#9C27B0' }},
                {{ label: 'PP&E', data: [{ppe}], backgroundColor: '#F44336' }},
                {{ label: '其他非流動 Other NCA', data: [{other_nca}], backgroundColor: '#607D8B' }}
            ]
        }},
        options: {{
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: true,
            plugins: {{
                legend: {{ position: 'bottom', labels: {{ font: {{ size: 11 }} }} }},
                tooltip: {{ callbacks: {{ label: function(c) {{ return c.dataset.label + ': ' + c.raw.toLocaleString(); }} }} }}
            }},
            scales: {{
                x: {{ stacked: true, title: {{ display: true, text: '金額' }} }},
                y: {{ stacked: true }}
            }}
        }}
    }});
    """
    return html, js


def _liability_equity_chart(data: dict):
    """負債 vs 權益圓餅圖"""
    tcl = data.get("total_current_liabilities", 0) or 0
    ltd = data.get("long_term_debt", 0) or 0
    other_ncl = (data.get("total_liabilities", 0) or 0) - tcl - ltd
    if other_ncl < 0:
        other_ncl = 0
    te = data.get("total_equity", 0) or 0

    html = """
    <div class="chart-card">
        <h2>負債與權益結構 Liabilities & Equity</h2>
        <p class="subtitle">資金來源組成比例</p>
        <div class="chart-container">
            <canvas id="liabilityChart"></canvas>
        </div>
    </div>"""

    js = f"""
    new Chart(document.getElementById('liabilityChart'), {{
        type: 'doughnut',
        data: {{
            labels: ['流動負債 Current Liab.', '長期借款 LT Debt', '其他非流動負債 Other NCL', '股東權益 Equity'],
            datasets: [{{
                data: [{tcl}, {ltd}, {other_ncl}, {te}],
                backgroundColor: ['#FF6384', '#FF9F40', '#FFCD56', '#36A2EB'],
                borderWidth: 2,
                borderColor: '#fff'
            }}]
        }},
        options: {{
            responsive: true,
            maintainAspectRatio: true,
            plugins: {{
                legend: {{ position: 'bottom', labels: {{ font: {{ size: 11 }} }} }},
                tooltip: {{
                    callbacks: {{
                        label: function(c) {{
                            var total = c.dataset.data.reduce((a,b) => a+b, 0);
                            var pct = (c.raw / total * 100).toFixed(1);
                            return c.label + ': ' + c.raw.toLocaleString() + ' (' + pct + '%)';
                        }}
                    }}
                }}
            }}
        }}
    }});
    """
    return html, js


def _ratio_radar_chart(data: dict):
    """財務比率雷達圖（正規化到 0-100 分）"""
    tca = data.get("total_current_assets", 0) or 0
    tcl = data.get("total_current_liabilities", 0) or 0
    inv = data.get("inventory", 0) or 0
    cash = data.get("cash", 0) or 0
    sti = data.get("short_term_investments", 0) or 0
    ta = data.get("total_assets", 0) or 0
    tl = data.get("total_liabilities", 0) or 0
    te = data.get("total_equity", 0) or 0

    # 正規化：將比率轉換為 0-100 分數
    cr_score = min(100, (tca / tcl) / 3.0 * 100) if tcl > 0 else 0
    qr_score = max(0, min(100, ((tca - inv) / tcl) / 2.0 * 100)) if tcl > 0 else 0
    # 現金比率使用 (cash + sti) / tcl，與 calc_ratios.py 一致
    cash_score = min(100, ((cash + sti) / tcl) / 2.0 * 100) if tcl > 0 else 0
    # 負債比越低越好，反轉計分
    dr_score = max(0, (1 - tl / ta) * 100) if ta > 0 else 0
    # D/E score 正規化：D/E=0 → 100分，D/E=2 → 0分（線性映射）
    de_score = max(0, min(100, (1 - tl / te / 2) * 100)) if te > 0 else 0

    html = """
    <div class="chart-card">
        <h2>財務健康雷達圖 Financial Health Radar</h2>
        <p class="subtitle">各項指標正規化為 0-100 分（越高越好）</p>
        <div class="chart-container">
            <canvas id="radarChart"></canvas>
        </div>
    </div>"""

    js = f"""
    new Chart(document.getElementById('radarChart'), {{
        type: 'radar',
        data: {{
            labels: ['流動比率\\nCurrent', '速動比率\\nQuick', '現金比率\\nCash', '資產穩健度\\n(1-負債比)', '權益充足度\\n(低D/E)'],
            datasets: [{{
                label: '財務健康分數',
                data: [{cr_score:.0f}, {qr_score:.0f}, {cash_score:.0f}, {dr_score:.0f}, {de_score:.0f}],
                fill: true,
                backgroundColor: 'rgba(33, 150, 243, 0.2)',
                borderColor: '#2196F3',
                pointBackgroundColor: '#2196F3',
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
                pointRadius: 5
            }}]
        }},
        options: {{
            responsive: true,
            maintainAspectRatio: true,
            scales: {{
                r: {{
                    beginAtZero: true,
                    max: 100,
                    ticks: {{ stepSize: 20, font: {{ size: 10 }} }},
                    pointLabels: {{ font: {{ size: 11 }} }}
                }}
            }},
            plugins: {{
                legend: {{ display: false }}
            }}
        }}
    }});
    """
    return html, js


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="資產負債表圖表產生器")
    parser.add_argument("--file", type=str, help="JSON 資料檔案路徑")
    parser.add_argument("--json", type=str, help="JSON 字串輸入")
    parser.add_argument("--chart", type=str, default="all",
                        choices=["asset_structure", "liability_equity", "ratio_radar", "all"])
    parser.add_argument("--output", type=str, default="balance_sheet_charts.html")
    args = parser.parse_args()

    try:
        if args.file:
            with open(args.file, "r", encoding="utf-8") as f:
                data = json.load(f)
        elif args.json:
            data = json.loads(args.json)
        else:
            # Demo: TSMC 2023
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
                "total_equity": 3443
            }
    except FileNotFoundError:
        print(f"❌ 找不到檔案：{args.file}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"❌ JSON 格式錯誤：{e}", file=sys.stderr)
        sys.exit(1)

    html = generate_html(data, args.chart)

    output_path = Path(args.output)
    output_path.write_text(html, encoding="utf-8")
    print(f"✅ 圖表已產出：{output_path.absolute()}")
