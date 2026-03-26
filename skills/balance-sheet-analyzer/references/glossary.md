# 中英術語對照表與科目解說
# Balance Sheet Glossary (zh-TW / English)

本文件供 Claude 在解讀資產負債表科目時參考，提供中英對照、定義、與教學提示。

---

## 資產科目 Asset Items

### 流動資產 Current Assets
在一年內可變現或耗用的資產。

| 中文 | English | 說明 | 教學提示 |
|------|---------|------|----------|
| 現金及約當現金 | Cash & Cash Equivalents | 銀行存款、三個月內到期的短期投資 | 過高可能代表資金閒置，過低可能有流動性風險 |
| 短期投資 | Short-term Investments | 一年內到期的有價證券 | 與「現金」合稱為速動資產的一部分 |
| 應收帳款 | Accounts Receivable (A/R) | 客戶尚未支付的貨款 | 應收帳款周轉天數是營運效率指標 |
| 應收帳款備抵呆帳 | Allowance for Doubtful Accounts | 預估無法收回的應收帳款（減項） | 比率過高代表客戶信用風險大 |
| 存貨 | Inventory | 原料、在製品、製成品 | 半導體業存貨週期長；零售業週轉快 |
| 預付費用 | Prepaid Expenses | 已支付但尚未耗用的費用 | 通常金額不大，分析時可忽略 |

### 非流動資產 Non-current Assets
超過一年才能變現的長期資產。

| 中文 | English | 說明 | 教學提示 |
|------|---------|------|----------|
| 不動產、廠房及設備 | Property, Plant & Equipment (PP&E) | 土地、建物、機器設備（扣除折舊後淨額） | 台積電 PP&E 占總資產 ~55%，反映資本密集 |
| 使用權資產 | Right-of-use Assets | IFRS 16 租賃資產 | 2019 年起強制入表，影響負債比 |
| 無形資產 | Intangible Assets | 專利、商標、軟體 | IC 設計公司此項可能較高 |
| 商譽 | Goodwill | 併購溢價 | 不攤銷但須做減損測試 |
| 長期投資 | Long-term Investments | 持有超過一年的股權或債券 | 金控公司此項占比極高 |

---

## 負債科目 Liability Items

### 流動負債 Current Liabilities
一年內須清償的債務。

| 中文 | English | 說明 | 教學提示 |
|------|---------|------|----------|
| 應付帳款 | Accounts Payable (A/P) | 尚未支付給供應商的貨款 | 應付帳款天數反映議價能力 |
| 短期借款 | Short-term Borrowings | 一年內到期的銀行借款 | 利率敏感，升息時成本增加 |
| 應付費用 | Accrued Expenses | 已發生但尚未支付的費用 | 包含應付薪資、應付利息等 |
| 預收貨款 | Unearned Revenue | 已收款但尚未交貨/提供服務 | 超商、航空業此項較高 |
| 一年內到期長期負債 | Current Portion of Long-term Debt | 長期借款中一年內需償還的部分 | 突然增加可能是再融資風險訊號 |

### 非流動負債 Non-current Liabilities
超過一年才需清償的長期債務。

| 中文 | English | 說明 | 教學提示 |
|------|---------|------|----------|
| 長期借款 | Long-term Debt / Bonds Payable | 到期日超過一年的借款或公司債 | 利率固定 vs 浮動影響利息支出 |
| 遞延所得稅負債 | Deferred Tax Liabilities | 暫時性差異產生的未來稅負 | 會計與稅法差異的結果 |
| 退休金負債 | Pension Obligations | 確定給付制退休金的未提撥部分 | 老牌製造業此項可能顯著 |

---

## 股東權益科目 Shareholders' Equity Items

| 中文 | English | 說明 | 教學提示 |
|------|---------|------|----------|
| 股本 | Common Stock / Share Capital | 已發行股份的面額總和 | 台灣面額通常為 NT$10 |
| 資本公積 | Additional Paid-in Capital (APIC) | 股票發行溢價 | 反映市場對公司的估值 |
| 保留盈餘 | Retained Earnings | 歷年累積未分配利潤 | 持續成長代表公司獲利能力好 |
| 庫藏股 | Treasury Stock | 公司買回自家股票（權益減項） | 減少流通股數，可提升 EPS |
| 其他權益 | Other Comprehensive Income (OCI) | 外幣換算、金融資產未實現損益 | 波動大但不影響本業獲利 |

---

## 財務比率公式速查 Ratio Quick Reference

### 短期償債能力 Short-term Solvency
| 中文 | English | 公式 | 基準 |
|------|---------|------|------|
| 流動比率 | Current Ratio | 流動資產 ÷ 流動負債 | ≥ 2.0 |
| 速動比率 | Quick Ratio | (流動資產 - 存貨) ÷ 流動負債 | ≥ 1.0 |
| 現金比率 | Cash Ratio | (現金 + 短期投資) ÷ 流動負債 | 視產業 |

### 長期償債能力 Long-term Solvency
| 中文 | English | 公式 | 基準 |
|------|---------|------|------|
| 負債比率 | Debt Ratio | 總負債 ÷ 總資產 | ≤ 0.5 |
| 負債權益比 | Debt-to-Equity (D/E) | 總負債 ÷ 股東權益 | 視產業 |
| 權益乘數 | Equity Multiplier | 總資產 ÷ 股東權益 | DuPont |
| 利息保障倍數 | Interest Coverage | EBIT ÷ 利息費用 | ≥ 3.0 |

### 獲利能力 Profitability
| 中文 | English | 公式 |
|------|---------|------|
| 股東權益報酬率 | ROE | 淨利 ÷ 股東權益 |
| 資產報酬率 | ROA | 淨利 ÷ 總資產 |
| DuPont 分解 | DuPont Analysis | ROE = 淨利率 × 資產周轉率 × 權益乘數 |

---

## 產業別基準參考 Industry Benchmarks

不同產業的「正常」範圍差異很大，教學時務必提醒學生：

| 產業 | 負債比 | 流動比 | 特殊說明 |
|------|--------|--------|----------|
| 半導體製造 | 30-45% | 1.5-2.5 | PP&E 占比高（50-60%），資本密集 |
| IC 設計 | 15-30% | 2.0-4.0 | 輕資產，現金充裕 |
| 電子代工 (EMS) | 50-65% | 1.0-1.5 | 薄利多銷，應收帳款大 |
| 金融控股 | 85-95% | N/A | 高負債是正常商業模式 |
| 零售/超商 | 55-70% | 0.8-1.2 | 預收款多，流動比低不代表危機 |
| 石化/鋼鐵 | 40-55% | 1.0-1.8 | 景氣循環，負債隨景氣波動 |
| 生技醫療 | 15-35% | 2.0-5.0 | 研發期公司可能無營收但有高現金 |
