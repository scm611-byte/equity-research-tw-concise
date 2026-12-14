# 雙檔報告驗證與字數計算流程

每次完整分析必須同時提供讀者版與獨立稽核版。讀者版正文目標為 6,000–8,000 字元；本專案只有一套固定研究規格，所有案件均依相同研究標準執行。

## 分階段字數計算

分章節預算及四個階段目標詳見 `reference/reader-report-budget.md`。每完成一階段，先保存讀者版草稿，再執行：

```bash
python3 scripts/report_char_budget.py --report outputs/[report].md --stage 1
python3 scripts/report_char_budget.py --report outputs/[report].md --stage 2
python3 scripts/report_char_budget.py --report outputs/[report].md --stage 3
python3 scripts/report_char_budget.py --report outputs/[report].md --stage 4
```

此工具會列出截至所選階段的累計實際字元數、配置目標與章節實際／目標字元數。階段差距及單章配置偏離只屬提醒，不會自動截字或使流程失敗。

完稿後執行最終字數檢查：

```bash
python3 scripts/report_char_budget.py --report outputs/[report].md
```

計數從標題與基本資料開始，至「參考資料」H2 標題之前結束；包含 Markdown 標記、表格符號、標點、空格及換行，不包含參考資料清單。計數以 Python Unicode 字元數為準。

## 最終雙檔驗證

```bash
python3 scripts/validate_equity_report.py --report outputs/[report].md --audit outputs/[audit].md
python3 scripts/check_number_consistency.py --report outputs/[report].md --audit outputs/[audit].md
```

## 驗證器分工

- `report_char_budget.py`：計算每階段新增字元數、截至該階段的累計實際字元數、累計配置差異、最終總正文字數及分章實際／配置差異。
- `validate_equity_report.py`：分別檢查讀者版與稽核版必要章節、佔位符、兩檔相互連結、引用／參考資料對應、每條 URL、時效稽核表、紅隊清單及正文流程用語；同時輸出正文總字元數與每章配置。低於 6,000 或高於 8,000 字元時發出提醒，超標時列明超出字元數，但字數本身不會造成驗證失敗或截斷報告。
- `check_number_consistency.py`：跨章節同指標一致性以讀者版為主；算式覆算同時掃描讀者版與稽核版。

## 超標處理原則

超過 8,000 字元時，先刪除重複結論、重複背景及冗長轉折；保留重要財務數據及其期間／單位／口徑、估值方法與假設、敏感度分析、投資論點與支持證據、反證、風險及觸發條件。若精簡後仍超標，不得強制截斷；保留完整分析，並在稽核檔「正文篇幅管理紀錄」記載最終字元數、超標字元數、原因與已嘗試的精簡方式。低於 6,000 字元時檢查必要分析，不得灌水。

## 人工複核不可省略

1. V1–V8 固定八類；V6 產業事實主張全查；V7 所有具名同業／競爭者全查；V8 固定順位及公式重算。
2. C1–C10、L1–L7、D1–D5、Q1–Q3 的逐項依據。
3. 時效稽核表每筆具採用理由、同期其他版本或「查證期間未見其他版本」及查證日期。
4. 紅隊各類攻擊與處理結果；沒有使用獨立 Agent context 時，不得宣稱獨立審查通過。
5. 兩檔中的公司、資料截止日、股價、EPS、評等及目標價一致。
6. 兩檔引用與參考資料逐條對應；每條來源有名稱、日期及真實 URL。
7. 公式覆算與跨章節數字一致性是兩項獨立檢查；腳本未涵蓋之人工判斷不得宣稱已自動完成。
