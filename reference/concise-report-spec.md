# 雙檔交付規格、正文篇幅管理與 v4.3.4 評分相容性

## 固定研究規格

本專案只採用一套固定研究規格，不提供 Quick／Standard／Deep 研究深度選單，也不因使用情境改變研究範圍、資料查證要求或報告標準。讀者版精簡只改變資訊呈現方式，不降低 S1–S6 的研究及查證深度。

## 交付形式：兩份獨立 Markdown

每次完整分析必須同時輸出兩個檔案，不可將完整查證資料塞回讀者版，也不可只交其中一份：

1. **讀者版報告**：`{公司}_{代號}_equity_research_concise_{YYYYMMDD}.md`
   - 正文總目標 6,000–8,000 字元，建議中心值約 7,250 字元；不含「參考資料」標題及其後清單。
   - 依 `reference/reader-report-budget.md` 分配 13 個區塊的預算，分四階段計數。
   - 包含評等摘要、執行摘要、公司、產業、競爭、同業、財務、估值、投資論點、風險、稽核檔連結、資料限制摘要及逐條參考資料。
   - 以相對連結指向稽核檔案。
   - 不放 V1–V8 明細、完整 Evidence Pool、固定掃描表、紅隊挑戰過程或工作稿紀錄。

2. **獨立查證稽核檔**：`{公司}_{代號}_audit_{YYYYMMDD}.md`
   - 不受 6,000–8,000 字元限制。
   - 必須足以讓第三方重做五構面判定。
   - 包含 Evidence Pool、V1–V8、C1–C10、L1–L7、D1–D5、Q1–Q3、時效稽核、衝突裁決、紅隊挑戰及處理結果、結論影響追蹤、公式覆算、資料缺口明細、完整參考資料及正文篇幅管理紀錄。

## 讀者版正文的章節預算與階段計數

- 章節目標與四階段配置依 `reference/reader-report-budget.md`，該文件是分章預算的單一依據。
- 每完成 Stage 1–4 的指定章節，必須保存草稿並執行 `scripts/report_char_budget.py --report [report.md] --stage N`。階段檢查顯示本階段實際字元數、本階段配置、累計實際字元數、累計配置及分章實際／目標。
- 完稿後再執行該工具不帶 `--stage` 的最終檢查，並執行雙檔驗證器。
- 所有字數檢查均為警示與規劃，不是硬性截稿。章節偏離 ±30%、階段累計偏離 25% 時提醒重新檢查內容安排，不自動刪除、不造成驗證失敗。
- 正文超過 8,000 字元時，先刪除重複敘述與非必要背景；若仍超標，保留完整分析並在稽核檔記錄超標原因及精簡處理。低於 6,000 字元時，檢查研究要件是否缺漏，不可灌水。
- 財務數據、期間／單位／口徑、估值方法與假設、敏感度分析、投資論點與證據、反證、風險及觸發條件均不得因字數而刪減。

## 評分證據不得刪減

- 完整性 C1–C10：每項列判定、實質證據與位置。
- 邏輯連貫性 L1–L7：固定七個位置逐項記錄有／無矛盾、位置與處理。
- 分析深度 D1–D5：逐項列成立與否及依據。
- 正確性 V1–V8：固定八類；V6 全部產業事實主張查核；V7 全部具名同業／競爭者逐家查核；V8 依固定順位核對並覆算公式。
- S1/S2/S3 嚴重度、D、k、N/A、查證未果、V7 上限、S3 上限、升降級及其他補充規則，完全依 v4.3.4 原文。
- 整體品質 Q1–Q3 與工作稿痕跡計數依原文；不得跨構面重複扣分。
- 時效稽核表逐筆列採用值、採用理由、同期版本及查證日期；未見其他版本須明寫「查證期間未見其他版本」。

## 檔案間追溯關係

- 讀者版每個重要主張仍要有文內引用及完整參考資料。
- 稽核檔另含 Evidence Pool 的 Source ID、報告採用值、查證值、來源日期與 URL，並附獨立可讀的參考資料清單。
- 兩檔需使用相同公司代號、分析日、資料截止日、現價、評等與目標價；若複核後改動其中一檔，必須同步更新另一檔及重新驗證。
- 讀者版以相對路徑連結稽核檔；稽核檔首頁回鏈讀者版。

## 正文語氣

正文只呈現最終分析、結論、證據與理由；內部工作流、Agent、Handoff、查證過程及紅隊處理只放稽核檔。

## 驗證方式

```bash
python3 scripts/report_char_budget.py --report outputs/[report].md --stage 1
python3 scripts/report_char_budget.py --report outputs/[report].md --stage 2
python3 scripts/report_char_budget.py --report outputs/[report].md --stage 3
python3 scripts/report_char_budget.py --report outputs/[report].md --stage 4
python3 scripts/report_char_budget.py --report outputs/[report].md
python3 scripts/validate_equity_report.py --report outputs/[report].md --audit outputs/[audit].md
python3 scripts/check_number_consistency.py --report outputs/[report].md --audit outputs/[audit].md
```

`validate_equity_report.py` 必須同時接收 `--report` 與 `--audit`，列出讀者版總字數及分章預算偏離。超標僅警示，不單獨造成驗證失敗。 `check_number_consistency.py` 使用 `--report` 做正文同指標一致性，並使用 `--audit` 把兩檔的公式合併覆算。兩檔均須檢查引用與參考資料可追溯性。
