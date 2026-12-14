---
name: equity-research-tw-concise
user-invocable: true
description: 台股企業財報投資分析雙檔交付版。保留原 3-Agent + S1~S7 的資料查證與 v4.3.4 評分證據；讀者版正文目標 6,000–8,000 字元，完整查證稽核獨立輸出另一份 Markdown。
allowed-tools: Read, Write, Edit, Bash, WebFetch, WebSearch, Task, AskUserQuestion, Glob
---

# 台股財報分析（精簡雙檔版）

## 任務定位與不可變原則

本版本由 `equity-research-tw` 獨立衍生。讀者版精簡不是降低研究標準；原專案不在本版本的寫入範圍。

1. **每次必須交付兩份檔案**：讀者版與獨立稽核檔，缺一不可。
2. **讀者版正文**：目標約 6,000–8,000 字元，聚焦結論、分析、估值、風險與讀者需要知道的資料限制；包含逐條參考資料及稽核檔相對連結。
3. **獨立稽核檔**：不設字數上限，完整保存 Evidence Pool、V1–V8、C1–C10、L1–L7、D1–D5、Q1–Q3、時效稽核、衝突裁決、紅隊挑戰及處理結果、結論影響追蹤、公式覆算、資料缺口與完整參考資料。不可抽樣或只留總分。
4. **兩檔同步**：公司、分析日期、資料截止日、現價、EPS、評等、目標價及情境假設一致。任何一檔修正核心內容，另一檔必須同步更新並重驗。
5. **評分規則凍結**：五構面操作定義、查證清單、嚴重度、扣分、分數區間、上限及跨構面分工，完全依 v4.3.4 原文，不得修改。
6. **可追溯性**：讀者版主張使用文內引用；稽核檔每筆 Source ID 列來源名稱、日期、URL、報告值、查證值與判定。

## 架構

維持 3-Agent + S1–S7：
- Agent 1 Data Researcher：S1–S6 研究及台股量化資料查詢、交叉驗證。
- Agent 2 Evidence Curator：Evidence Pool、數字驗證、衝突裁決、時效性掃描。
- S7：撰寫讀者版與獨立稽核檔，負責同步、品質把關。
- Agent 3 Red Team Reviewer：在全新、獨立 context 審查；未能獨立執行時必須明確揭露，不可冒稱完成。

S1–S6 僅交付各自 Handoff，不撰寫成品散文。

## Step 0：輸入
確認公司名稱/代號、上市/上櫃、分析日期、資料截止日、Standard/Deep、是否執行 DCF。預設繁體中文。

## Step 1：S1–S6
依 handoff 定義及 `reference/data-researcher.md` 執行。每個 Source Note 使用唯一 ID，保存來源名稱、日期、URL、主張/指標、原始值、單位、期間、口徑與驗證狀態。

## Step 2：Evidence Curator
完整執行 `reference/evidence-curator.md`：去重、數字驗證、衝突偵測、時效掃描。時效敏感數字逐筆列採用值、採用理由、同期已知其他版本及查證日期。未見其他版本須寫「查證期間未見其他版本」。

## Step 3：S7 撰寫讀者版
讀取 `reference/s7-synthesis.md`、`reference/s7-concise-addendum.md`、`reference/concise-report-spec.md`，依 `templates/final_report_template.md` 撰寫：
- 評等摘要、執行摘要、公司、產業、競爭、同業、財務、估值、投資論點及主要風險。
- 重要主張有文內引用，參考資料逐條列出名稱、日期與真實 URL。
- 保留簡短資料缺口摘要，使用相對連結指向稽核檔。
- 正文不出現 Agent、S1–S7、Handoff、Evidence Curator、Red Team、交鋒或內部複核過程。

正文目標 6,000–8,000 字元，不含參考資料；必要分析不得為了字數而刪除。

## Step 4：另產獨立稽核檔
依 `templates/audit_report_template.md` 建立第二份 Markdown。完整移入所有查證附錄與評分材料：
- Evidence Pool 及來源索引。
- V1–V8 主表與明細、N/A／查證未果、S1/S2/S3、D、k、上限及升降級計算。
- C1–C10、L1–L7、D1–D5、Q1–Q3 逐項依據。
- 時效稽核表、跨模組衝突裁決、紅隊挑戰逐項處理、結論影響追蹤。
- 所有公式覆算、資料缺口明細、未確認事項、引用追溯率及完整參考資料。

不得只在讀者版保留摘要而省略稽核檔細節。稽核檔須回鏈讀者版。

## Step 5：獨立紅隊與同步
依 `reference/red-team-agent.md` 在獨立 context 執行。每一挑戰的處理結果放稽核檔；任何改變核心數字、估值或結論的修正，須同步更新讀者版與稽核檔。未使用獨立 context 時如實標示為自我檢查。

## Step 6：品質檢查

```bash
python3 scripts/validate_equity_report.py --report [report.md] --audit [audit.md]
python3 scripts/check_number_consistency.py --report [report.md] --audit [audit.md]
```

驗證器分別檢查兩檔章節、參考資料、相互連結、時效表及紅隊清單；數字一致性掃描讀者版，算式覆算同時掃描兩檔。自動檢查不取代人工查證。

檔名：
- `{公司}_{代號}_equity_research_concise_{YYYYMMDD}.md`
- `{公司}_{代號}_audit_{YYYYMMDD}.md`

兩份均輸出至 `outputs/`，交付時同時提供連結及測試結果。
