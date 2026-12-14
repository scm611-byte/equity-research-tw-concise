# S7 雙檔交付附加規則

本文件為 `equity-research-tw-concise` 的專屬規則；若原版 `reference/s7-synthesis.md` 仍寫「查證紀錄必須寫進最終報告」，以本文件為準。

## 必須輸出兩份檔案

1. 讀者版：`outputs/{公司}_{代號}_equity_research_concise_{YYYYMMDD}.md`
2. 稽核版：`outputs/{公司}_{代號}_audit_{YYYYMMDD}.md`

兩份檔案缺一不可。讀者版正文 6,000–8,000 字元為目標，不含參考資料；稽核版不設字數上限。

## 讀者版內容

包含評等摘要、執行摘要、公司與產業、競爭地位、同業比較、財務、估值、投資論點、主要風險、資料缺口摘要及逐條參考資料。須有連結指向稽核檔。不得內嵌完整 V1–V8、C1–C10、L1–L7、D1–D5、Q1–Q3、時效表、紅隊挑戰及工作流程紀錄。

## 稽核版內容

讀取 `templates/audit_report_template.md`，獨立保存完整的 Evidence Pool、V1–V8 明細、C1–C10、L1–L7、D1–D5、Q1–Q3、時效稽核、衝突裁決、紅隊挑戰及逐項處理結果、結論影響追蹤、公式覆算、資料缺口明細與完整參考資料。不得抽樣、不得只留總分或只貼連結。

紅隊若未真正使用獨立 context，必須寫明是同一分析脈絡的自我檢查，不能宣稱獨立 Agent 3 通過。

## 兩檔同步

兩檔首頁互相連結。公司、資料截止日、分析日期、股價、EPS、情境、目標價與評等須一致；修正任一檔的核心值時，另一檔必須同步修正並重新驗證。

## 驗證

```bash
python3 scripts/validate_equity_report.py --report [report.md] --audit [audit.md]
python3 scripts/check_number_consistency.py --report [report.md] --audit [audit.md]
```
