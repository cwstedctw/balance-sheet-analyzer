# Changelog

## 0.2.0 (2026-03-26)

- 重組為 Claude Code Plugin Marketplace 格式
- 修正所有 review findings（#1-#13）
- 修正 truthy 判斷：虧損公司 ROE/ROA 不再被跳過
- 修正雷達圖缺值預設值 1→0
- 統一 Cash Ratio 定義為 (現金+短投)÷流動負債
- 加 HTML escaping、JSON 錯誤處理
- 加缺值說明輸出
- 補 28 個回歸測試

## 0.1.0 (2026-03-26)

Initial release.

- 支援資產負債表比率計算（流動比率、速動比率、現金比率、負債比率、D/E、權益乘數、ROE、ROA）
- Chart.js 視覺化（資產結構堆疊圖、負債權益環形圖、財務健康雷達圖）
- 台灣上市公司教學資料（台積電示範資料、12 家常見教學公司）
- 中英術語對照表與產業基準
- 中英雙語搜尋策略指南
- 中英對照輸出
