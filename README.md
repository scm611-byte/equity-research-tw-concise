# equity-research-tw-concise

**台股企業財報投資分析精簡報告版**，延續原專案的 3-Agent + S1–S7 工作流、證據驗證工具與品質控管。

## 設計目標
正文以約 **6,000–8,000 字元**為目標；完整查證與評分證據保留在同一份 Markdown 的附錄，不因精簡正文而縮小查核範圍。正文目標不是硬上限，必要內容不得刪除。

## 與原專案的關係
本 Repository 是獨立衍生版本。原專案 `scm611-byte/equity-research-tw` 不會被本版本修改。保留核心架構與工具，研究報告規格調整為精簡正文＋完整稽核附錄。

## 架構
- Agent 1 Data Researcher：質化檢索、台股量化資料交叉驗證。
- S1–S6：市場、競爭、同業、財務、估值、論點與風險，使用結構化 Handoff。
- Agent 2 Evidence Curator：Evidence Pool、去重、衝突裁決、時效性掃描。
- S7：精簡敘事報告、逐項回應紅隊挑戰、品質把關。
- Agent 3 Red Team Reviewer：獨立 context 對抗性複核。

## v4.3.4 評分相容性
`comparison/評分規則-指令包v4.3.4.txt` 與 `comparison/評分規則v4.3.4-規則本體.txt` 均保留原始內容，作為唯讀評分依據。完整性 C1–C10、邏輯矛盾固定掃描、分析深度 D1–D5、正確性 V1–V8（含 V6/V7 全查及 V8 覆算）、整體品質 Q 構面均依原文，不可因報告精簡而變更。附錄保留所有必要紀錄，且跨構面不得重複計分。

## 主要檔案
- `SKILL.md`：精簡版總流程與不可變原則。
- `templates/final_report_template.md`：正文與 A–F 稽核附錄模板。
- `reference/`：Data Researcher、Evidence Curator、Red Team、S1–S6 Handoff。
- `scripts/`：數據交叉驗證、報告驗證、跨章節數字一致性檢查。
- `comparison/`：v4.3.4 規則本體原文（唯讀評分依據）及完整評分指令包。
- `reference/concise-report-spec.md`：正文篇幅與五構面評分證據的不可刪減規格。
- `reference/s7-concise-addendum.md`：S7 正文精簡、附錄保留與定稿後覆核的補充規則。
- `scripts/README-concise-validation.md`：精簡版驗證流程。

## 安裝與執行
在 macOS / Linux 的 Claude Code 環境，可將此 Repository 安裝為獨立 skill：

```bash
git clone https://github.com/scm611-byte/equity-research-tw-concise.git ~/.claude/skills/equity-research-tw-concise
```

之後在支援 Claude Code Skills 的環境中呼叫此 skill，輸入台股公司名稱/代號。分析需依當次資料截止日重新查證。若原版 skill 同時存在，請明確選擇 `equity-research-tw-concise`，避免呼叫錯版本。

## 來源
核心工作流與工具衍生自 [equity-research-tw](https://github.com/scm611-byte/equity-research-tw)。本版本不包含原專案的大量樣本報告、評分結果或實驗資料集。
