# equity-research-tw-concise

**台股企業財報投資分析雙檔交付版**，延續原專案 3-Agent + S1–S7 工作流及 v4.3.4 評分架構。全專案只採用一套固定研究規格，所有分析均依同一研究流程與產出標準執行。研究深度選單已正式移除，不再提供 Quick／Standard／Deep 選項，也不因選項改變資料蒐集、分析範圍或查證標準。

## 交付設計

每次分析輸出兩份獨立 Markdown：

1. **讀者版報告**：正文目標 6,000–8,000 字元；依固定章節預算與四個撰寫檢查點控管篇幅，說明企業、財務、估值、投資論點與風險；附逐條參考資料，並連結稽核檔。
2. **獨立查證稽核檔**：完整保存 Evidence Pool、V1–V8、C1–C10、L1–L7、D1–D5、Q1–Q3、時效稽核、紅隊挑戰、公式覆算、資料缺口、完整來源及正文篇幅管理紀錄。不設字數上限。

**字數規範是規劃與警示，不是刪除內容的硬性上限。** 財務數據、期間／單位／口徑、估值假設、敏感度分析、投資論點及其證據、風險與觸發條件不得為了符合字數而刪減。查證證據仍完整保留在稽核檔。

## 固定研究架構

- Agent 1 Data Researcher：質化檢索、台股量化資料交叉驗證。
- S1–S6：市場、競爭、同業、財務、估值、論點與風險，使用結構化 Handoff。
- Agent 2 Evidence Curator：Evidence Pool、去重、衝突裁決、時效性掃描。
- S7：撰寫讀者版報告及獨立查證稽核檔。
- Agent 3 Red Team Reviewer：獨立 context 對抗性複核；未真正執行時須明確註記，不可冒稱完成。

## 正文篇幅管理

字數計算以 Python Unicode 字元數為準，包含 Markdown 標題、表格符號、標點及換行；從報告標題與基本資料開始，至「參考資料」標題之前結束，不包含參考資料清單。分章節配置與四階段累計目標見 `reference/reader-report-budget.md`。

每完成一個撰寫階段，執行一次計數：

```bash
python3 scripts/report_char_budget.py --report outputs/[report].md --stage 1
python3 scripts/report_char_budget.py --report outputs/[report].md --stage 2
python3 scripts/report_char_budget.py --report outputs/[report].md --stage 3
python3 scripts/report_char_budget.py --report outputs/[report].md --stage 4
```

最終雙檔驗證會再次列出每章實際字元數、配置偏離提醒，以及總正文是否低於 6,000 或高於 8,000 字元；高於 8,000 時會列出精確超標字元數。超標警示不會自動截斷報告，也不單獨使驗證失敗。先刪除重複敘述與一般性背景；若仍超標，保留必要內容並在稽核檔說明原因，不可犧牲分析完整性。

## v4.3.4 評分相容性

`comparison/評分規則v4.3.4-規則本體.txt` 及完整指令包均保留原文。五大構面的必要證據完整放入稽核檔，不改動原始操作型定義、查證範圍、嚴重度、扣分及跨構面規則。

## 主要檔案

- `SKILL.md`：單一研究規格、總流程與雙檔交付原則。
- `reference/reader-report-budget.md`：分章節字數配置、四個階段目標及篇幅取捨原則。
- `templates/final_report_template.md`：讀者版模板。
- `templates/audit_report_template.md`：獨立稽核檔模板，含正文篇幅管理紀錄。
- `reference/`：Data Researcher、Evidence Curator、Red Team、S1–S6 Handoff、S7 規則。
- `scripts/report_char_budget.py`：階段性與最終分章字數計算。
- `scripts/`：數據交叉驗證、雙檔報告驗證、數字一致性及公式覆算。
- `comparison/`：v4.3.4 規則本體及評分指令包唯讀原文。

## 最終驗證

```bash
python3 scripts/validate_equity_report.py --report outputs/[report].md --audit outputs/[audit].md
python3 scripts/check_number_consistency.py --report outputs/[report].md --audit outputs/[audit].md
```

## 安裝

```bash
git clone https://github.com/scm611-byte/equity-research-tw-concise.git ~/.claude/skills/equity-research-tw-concise
```

## 與原專案的關係

本 Repository 是獨立衍生版本。本次變更只寫入 `scm611-byte/equity-research-tw-concise`，原始 `scm611-byte/equity-research-tw` 不會被本版本修改。
