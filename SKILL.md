---
name: equity-research-tw-concise
user-invocable: true
description: 台股企業財報投資分析雙檔交付版。採單一固定研究規格，保留原 3-Agent + S1~S7 的資料查證與 v4.3.4 評分證據；讀者版正文目標 6,000–8,000 字元，依章節預算與階段檢查控管，完整稽核另存一份 Markdown。
allowed-tools: Read, Write, Edit, Bash, WebFetch, WebSearch, Task, AskUserQuestion, Glob
---

# 台股財報分析（精簡雙檔版）

## 任務定位與不可變原則

本版本由 `equity-research-tw` 獨立衍生。全專案只採用一套固定研究規格，所有分析均依同一研究流程與產出標準執行。研究深度選單已正式移除，不得詢問或提供 Quick／Standard／Deep 選項；所有案件使用相同研究範圍、查證要求與產出標準。讀者版精簡不是降低研究標準；原專案不在本版本的寫入範圍。

1. **每次必須交付兩份檔案**：讀者版與獨立稽核檔，缺一不可。
2. **讀者版正文**：目標 6,000–8,000 字元，依 `reference/reader-report-budget.md` 分配章節預算並執行四階段字數計算；包含逐條參考資料及稽核檔相對連結。
3. **獨立稽核檔**：不設字數上限，完整保存 Evidence Pool、V1–V8、C1–C10、L1–L7、D1–D5、Q1–Q3、時效稽核、衝突裁決、紅隊挑戰及處理結果、結論影響追蹤、公式覆算、資料缺口、完整參考資料及正文篇幅管理紀錄。不可抽樣或只留總分。
4. **兩檔同步**：公司、分析日期、資料截止日、現價、EPS、評等、目標價及情境假設一致。任何一檔修正核心內容，另一檔必須同步更新並重驗。
5. **評分規則凍結**：五構面操作定義、查證清單、嚴重度、扣分、分數區間、上限及跨構面分工，完全依 v4.3.4 原文，不得修改。
6. **完整性優先**：不得為了符合總字數或單章預算而刪除重要財務數據、比較期間、單位／口徑、估值方法及假設、敏感度分析、投資論點與支持證據、反證、風險及觸發條件。
7. **可追溯性**：讀者版重要主張使用文內引用；稽核檔每筆 Source ID 列來源名稱、日期、URL、報告值、查證值與判定。

## 架構

維持 3-Agent + S1–S7：
- Agent 1 Data Researcher：S1–S6 研究及台股量化資料查詢、交叉驗證。
- Agent 2 Evidence Curator：Evidence Pool、數字驗證、衝突裁決、時效性掃描。
- S7：撰寫讀者版與獨立稽核檔，負責同步、品質把關。
- Agent 3 Red Team Reviewer：在全新、獨立 context 審查；未能獨立執行時必須明確揭露，不可冒稱完成。

S1–S6 僅交付各自 Handoff，不撰寫成品散文。

## Step 0：輸入

確認公司名稱／代號、上市／上櫃、分析日期、資料截止日、是否執行 DCF。不得詢問研究深度或呈現模式選單；所有研究均使用本專案唯一固定規格。讀者版 6,000–8,000 字元為規劃目標，Handoff 與獨立稽核檔不設字數上限。預設繁體中文。

## Step 1：S1–S6

依 handoff 定義及 `reference/data-researcher.md` 執行。每個 Source Note 使用唯一 ID，保存來源名稱、日期、URL、主張／指標、原始值、單位、期間、口徑與驗證狀態。不得因讀者版有字數目標而降低資料蒐集、交叉驗證或研究範圍。

## Step 2：Evidence Curator

完整執行 `reference/evidence-curator.md`：去重、數字驗證、衝突偵測、時效掃描。時效敏感數字逐筆列採用值、採用理由、同期已知其他版本及查證日期。未見其他版本須寫「查證期間未見其他版本」。

## Step 3：S7 撰寫讀者版與階段性字數檢查

讀取 `reference/s7-synthesis.md`、`reference/s7-concise-addendum.md`、`reference/concise-report-spec.md` 及 `reference/reader-report-budget.md`，依 `templates/final_report_template.md` 撰寫。

讀者版必須包含評等摘要、執行摘要、公司、產業、競爭、同業、財務、估值、投資論點、主要風險、稽核檔連結、資料缺口摘要及參考資料。正文不出現 Agent、S1–S7、Handoff、Evidence Curator、Red Team、交鋒或內部複核過程。

**分四個階段逐步撰寫並計數**。每一階段完成後先保存草稿，再執行對應命令；不可等全文完成才第一次計數：

```bash
python3 scripts/report_char_budget.py --report outputs/[report].md --stage 1
python3 scripts/report_char_budget.py --report outputs/[report].md --stage 2
python3 scripts/report_char_budget.py --report outputs/[report].md --stage 3
python3 scripts/report_char_budget.py --report outputs/[report].md --stage 4
```

階段內容及累計目標依 `reference/reader-report-budget.md`。計數包含標題、Markdown 標記、表格符號、標點與換行；不含「參考資料」標題及其後的參考資料清單。每章配置是軟性規劃值，計數工具只提醒偏離，不會截斷文字或阻止交付。

若累計超出階段目標，先檢查是否有重複敘述、背景過度鋪陳或同一結論多次表達；若低於目標，檢查指定分析是否完整，不可為補字加入空泛文字。不得因任何單章預算而刪除必要內容。

## Step 4：另產獨立稽核檔

依 `templates/audit_report_template.md` 建立第二份 Markdown。完整移入所有查證附錄與評分材料：
- Evidence Pool 及來源索引。
- V1–V8 主表與明細、N/A／查證未果、S1/S2/S3、D、k、上限及升降級計算。
- C1–C10、L1–L7、D1–D5、Q1–Q3 逐項依據。
- 時效稽核表、跨模組衝突裁決、紅隊挑戰逐項處理、結論影響追蹤。
- 所有公式覆算、資料缺口明細、未確認事項、引用追溯率及完整參考資料。
- **正文篇幅管理紀錄**：記錄四階段各自及累計實際字元數、配置目標、最終正文總字元數，以及任何低於／高於目標的原因與處理方式。若最終超過 8,000 字元，記錄超標字數、已嘗試的去重／精簡方式及仍保留的必要分析。

不得只在讀者版保留摘要而省略稽核檔細節。稽核檔須回鏈讀者版，且不設字數上限。

## Step 5：獨立紅隊與同步

依 `reference/red-team-agent.md` 在獨立 context 執行。每一挑戰的處理結果放稽核檔；任何改變核心數字、估值或結論的修正，須同步更新讀者版與稽核檔。未使用獨立 context 時如實標示為自我檢查。

## Step 6：最終字數警示與品質檢查

完成兩份文件後，先檢查最終分章配置及總字數：

```bash
python3 scripts/report_char_budget.py --report outputs/[report].md
```

再執行雙檔與數字驗證：

```bash
python3 scripts/validate_equity_report.py --report [report.md] --audit [audit.md]
python3 scripts/check_number_consistency.py --report [report.md] --audit [audit.md]
```

- 正文在 6,000–8,000 字元：記錄最終總數及章節分配。
- 正文低於 6,000 字元：檢查財務、估值、論點及風險是否遺漏；不可用空泛內容補足。
- 正文高於 8,000 字元：發出超標警示，優先刪除重複敘述、一般性背景及冗長轉折；不得刪除必要財務數據、估值假設、敏感度分析、投資論點證據或風險條件。
- 若精簡後仍超標：**保留完整分析，不強制截稿**；在稽核檔寫明超標原因及已嘗試的精簡方式。超標只構成警示，不單獨造成驗證失敗。

驗證器分別檢查兩檔章節、參考資料、相互連結、時效表及紅隊清單；數字一致性掃描讀者版，算式覆算同時掃描兩檔。自動檢查不取代人工查證。

檔名：
- `{公司}_{代號}_equity_research_concise_{YYYYMMDD}.md`
- `{公司}_{代號}_audit_{YYYYMMDD}.md`

兩份均輸出至 `outputs/`，交付時同時提供連結及測試結果。
