# equity-research-tw-concise

**台股企業財報投資分析雙檔交付版**，延續原專案 3-Agent + S1–S7 工作流及 v4.3.4 評分架構。

## 交付設計

每次分析輸出兩份獨立 Markdown：

1. **讀者版報告**：正文目標 6,000–8,000 字元，說明企業、財務、估值、投資論點與風險；附逐條參考資料，並連結稽核檔。
2. **獨立查證稽核檔**：完整保存 Evidence Pool、V1–V8、C1–C10、L1–L7、D1–D5、Q1–Q3、時效稽核、紅隊挑戰、公式覆算、資料缺口及來源明細。不設字數上限。

**查證證據不再放在讀者版報告內。** 兩份檔案各自保留完整參考資料清單並互相連結。

## 架構
- Agent 1 Data Researcher：質化檢索、台股量化資料交叉驗證。
- S1–S6：市場、競爭、同業、財務、估值、論點與風險，使用結構化 Handoff。
- Agent 2 Evidence Curator：Evidence Pool、去重、衝突裁決、時效性掃描。
- S7：撰寫讀者版報告及獨立查證稽核檔。
- Agent 3 Red Team Reviewer：獨立 context 對抗性複核；未真正執行時須明確註記，不可冒稱完成。

## v4.3.4 評分相容性

`comparison/評分規則v4.3.4-規則本體.txt` 及完整指令包均保留原文。五大構面的必要證據完整放入稽核檔，不改動原始操作型定義、查證範圍、嚴重度、扣分及跨構面規則。

## 主要檔案
- `SKILL.md`：總流程與雙檔交付原則。
- `templates/final_report_template.md`：讀者版模板。
- `templates/audit_report_template.md`：獨立稽核檔模板。
- `reference/`：Data Researcher、Evidence Curator、Red Team、S1–S6 Handoff、S7 規則。
- `scripts/`：數據交叉驗證、雙檔報告驗證、數字一致性及公式覆算。
- `comparison/`：v4.3.4 規則本體及評分指令包唯讀原文。

## 驗證

```bash
python3 scripts/validate_equity_report.py --report outputs/[report].md --audit outputs/[audit].md
python3 scripts/check_number_consistency.py --report outputs/[report].md --audit outputs/[audit].md
```

## 安裝

```bash
git clone https://github.com/scm611-byte/equity-research-tw-concise.git ~/.claude/skills/equity-research-tw-concise
```

## 與原專案的關係

本 Repository 是獨立衍生版本，原始 `scm611-byte/equity-research-tw` 不會被本版本修改。
