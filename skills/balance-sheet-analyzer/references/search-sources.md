# 財報資料搜尋策略指南
# Financial Data Search Strategy Guide

本文件說明如何透過 WebSearch 取得台灣及國際上市公司的真實財報資料。

---

## 搜尋原則

1. **中英雙語搜尋**：台灣公司先用中文搜尋，再用英文搜尋補充
2. **多次搜尋**：一次搜尋通常不夠，至少搜尋 2-3 次聚焦不同關鍵字
3. **從 snippets 提取數字**：搜尋結果摘要常包含關鍵財務數字
4. **交叉驗證**：確認 資產總計 ≈ 負債總計 + 股東權益

---

## 台灣上市公司搜尋模板

### 第一次搜尋（中文，取得概覽）
```
搜尋詞：「[公司名] [年度] 資產負債表 總資產 總負債 股東權益」
範例：「台積電 2024 資產負債表 總資產 總負債 股東權益」
範例：「鴻海 2024 財報 流動資產 流動負債」
範例：「2330 2024 年報 balance sheet」
```

### 第二次搜尋（英文，取得詳細數字）
```
搜尋詞：「[English name] [year] balance sheet total assets current assets liabilities」
範例：「TSMC 2024 balance sheet total assets current liabilities equity annual report」
範例：「Hon Hai Foxconn 2024 balance sheet total assets liabilities」
範例：「MediaTek 2024 financial statements balance sheet」
```

### 第三次搜尋（補充缺漏科目）
```
搜尋詞：「[公司名] [年度] [缺漏科目]」
範例：「台積電 2024 存貨 inventory 應收帳款」
範例：「TSMC 2024 PP&E capital expenditure」
```

---

## 國際公司搜尋模板

### 美國上市公司
```
「[Company] [year] 10-K balance sheet total assets」
「site:sec.gov [company] 10-K annual report [year]」
```

### 有 ADR 的台灣公司（如 TSM, UMC, ASX）
```
「[Ticker] [year] 20-F balance sheet SEC filing」
「site:sec.gov [company] 20-F [year]」
```

---

## 台灣常見上市公司 — 中英名稱對照

| 股票代碼 | 中文名 | English Name | ADR Ticker |
|----------|--------|--------------|------------|
| 2330 | 台積電 | TSMC / Taiwan Semiconductor | TSM |
| 2317 | 鴻海 | Hon Hai / Foxconn | HNHPF |
| 2454 | 聯發科 | MediaTek | - |
| 2303 | 聯電 | UMC / United Microelectronics | UMC |
| 1301 | 台塑 | Formosa Plastics | - |
| 2882 | 國泰金 | Cathay Financial | - |
| 2881 | 富邦金 | Fubon Financial | - |
| 2886 | 兆豐金 | Mega Financial | - |
| 2912 | 統一超 | Uni-President / 7-Eleven | - |
| 6505 | 台塑化 | Formosa Petrochemical | - |
| 3711 | 日月光投控 | ASE Technology | ASX |
| 2308 | 台達電 | Delta Electronics | - |

---

## 可存取 vs 被封鎖的資料來源

### ✅ 通常可存取（可嘗試 WebFetch）
- **SEC EDGAR** (sec.gov) — 美國上市公司官方申報
- **公司 IR 官網** (investor.tsmc.com 等) — 官方財報 PDF
- **Wikipedia** — 基本財務概覽
- **Reuters** (reuters.com) — 新聞中常附帶財務數字

### ❌ 通常被封鎖（不要嘗試 WebFetch）
- goodinfo.tw — 台灣股市資訊
- macrotrends.net — 歷史財報
- stockanalysis.com — 美股分析
- finviz.com — 美股篩選器
- morningstar.com — 基金/股票分析
- investing.com — 全球金融資訊

### 🔍 僅用 WebSearch snippets（不需進入網站）
- Yahoo 奇摩股市 — 搜尋結果摘要常包含關鍵數字
- 財報狗 — 搜尋結果摘要有比率數據
- MoneyDJ — 搜尋結果摘要有營收/獲利數據

---

## 搜尋結果數字提取技巧

搜尋結果 snippet 中常見的數字格式：

```
台灣來源格式：
- 「總資產 5.55 兆元」 → NT$5,550 B
- 「資產總額 55,550 億元」 → NT$5,555 B
- 「合併總資產達新臺幣 5 兆 5,550 億元」
- 「負債比率 38.0%」

國際來源格式（美元）：
- 「Total assets: $173.5 billion」 → US$173.5 B
- 「Total assets of $173,452 million」 → US$173.5 B
- 匯率換算基準：搜尋「USD TWD exchange rate」取得當日匯率
```

---

## 資料時效與標注規範

- 優先使用**最近完整會計年度**（如 2025 年查詢時，優先用 2024 年報）
- 若只找到季報，標注「Q3 2024」而非「2024 年度」
- 每次輸出必須標注：
  ```
  📎 資料來源：[來源名稱/網址]
  📅 報表日期：[YYYY年MM月DD日]
  🔍 查詢時間：[今日日期]
  💱 匯率基準：[如有匯率換算]
  ```
