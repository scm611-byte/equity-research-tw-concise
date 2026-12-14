# S7 雙檔交付與正文篇幅管理附加規則

本文件為 `equity-research-tw-concise` 的專屬規則；若原版 `reference/s7-synthesis.md` 仍寫「查證紀錄必須寫進最終報告」，以本文件為準。本專案只有一套固定研究規格，不提供 Quick／Standard／Deep 研究深度選項，所有案件均依相同研究標準執行。

## 必須輸出兩份檔案

1. 讀者版：`outputs/{公司}_{代號}_equity_research_concise_{YYYYMMDD}.md`
2. 稽核版：`outputs/{公司}_{代號}_audit_{YYYYMMDD}.md`

兩份檔案缺一不可。讀者版正文目標 6,000–8,000 字元，不含參考資料；稽核版不設字數上限。

## 讀者版內容

包含評等摘要、執行摘要、公司與產業、競爭地位、同業比較、財務、估值、投資論點、主要風險、資料缺口摘要及逐條參考資料。須有連結指向稽核檔。不得內嵌完整 V1–V8、C1–C10、L1–L7、D1–D5、Q1–Q3、時效表、紅隊挑戰及工作流程紀錄。

## 分章預算與四階段計數

唯一分章預算依據為 `reference/reader-report-budget.md`。總字數目標仍為 6,000–8,000 字元，建議中心值約 7,250 字元；依序完成以下四階段，並在每一階段完成後儲存草稿及執行計數：

1. Stage 1：投資結論與公司定位（報告基本資料、評等摘要、執行摘要、公司概況）。
2. Stage 2：產業與競爭環境（市場與產業展望、競爭地位、同業比較）。
3. Stage 3：財務表現與估值（財務分析、估值分析）。
4. Stage 4：投資判斷與最終收尾（投資論點、主要風險、稽核檔案、資料缺口與限制）。

每完成一階段執行：

```bash
python3 scripts/report_char_budget.py --report outputs/[report].md --stage 1
python3 scripts/report_char_budget.py --report outputs/[report].md --stage 2
python3 scripts/report_char_budget.py --report outputs/[report].md --stage 3
python3 scripts/report_char_budget.py --report outputs/[report].md --stage 4
```

計數包含報告標題、Markdown 標題、表格符號、引用標記、標點及換行；不包含「參考資料」標題及其後清單。每階段顯示截至該階段的累計字元數、累計配置目標及逐章實際／預算字元數。單章配置偏離 ±30%、階段累計偏離 25% 僅觸發提醒，不是刪減指令，也不構成驗證失敗。

## 內容完整性優先

字數配置不得凌駕於分析完整性。不得為了符合總字數或單章預算而刪除或簡化到無法追溯：
- 財務數據、期間、單位、會計口徑及必要跨期比較。
- 估值方法、假設依據、關鍵參數、Bear／Base／Bull 情境、敏感度及可覆算算式。
- 投資論點的因果鏈、支持證據、反證與可證偽的改變看法條件。
- 重大風險、發生機制、影響、監測指標與觸發條件。
- 讀者理解分析所需的引用、來源及數字說明。

超過 8,000 字元時先去除重複結論、重複背景及不影響判斷的冗長轉折；若仍超標，保留必要分析，不強制截斷，並在稽核檔記錄超標字元數、原因與已嘗試的精簡方式。低於 6,000 字元時檢查必要分析是否缺漏，不得灌水。

最終執行：

```bash
python3 scripts/report_char_budget.py --report outputs/[report].md
```

## 稽核版內容

讀取 `templates/audit_report_template.md`，獨立保存完整的 Evidence Pool、V1–V8 明細、C1–C10、L1–L7、D1–D5、Q1–Q3、時效稽核、衝突裁決、紅隊挑戰及逐項處理結果、結論影響追蹤、公式覆算、資料缺口明細、完整參考資料與正文篇幅管理紀錄。不得抽樣、不得只留總分或只貼連結。

正文篇幅管理紀錄必須列出各階段的本階段及累計實際字元數、配置目標、最終正文總字元數；若低於／高於目標，需說明原因及處理方式。若超標仍保留完整分析，須明確記錄超標及不可刪除的必要內容類型。

紅隊若未真正使用獨立 context，必須寫明是同一分析脈絡的自我檢查，不能宣稱獨立 Agent 3 通過。

## 兩檔同步

兩檔首頁互相連結。公司、資料截止日、分析日期、股價、EPS、情境、目標價與評等須一致；修正任一檔的核心值時，另一檔必須同步修正並重新驗證。

## 最終驗證

```bash
python3 scripts/validate_equity_report.py --report outputs/[report].md --audit outputs/[audit].md
python3 scripts/check_number_consistency.py --report outputs/[report].md --audit outputs/[audit].md
```

總字數超標或單章配置偏離只發出警示，不單獨使驗證失敗。
