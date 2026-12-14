# 雙檔報告驗證流程

每次分析必須同時提供讀者版與稽核版：

```bash
python3 scripts/validate_equity_report.py --report outputs/[report].md --audit outputs/[audit].md
python3 scripts/check_number_consistency.py --report outputs/[report].md --audit outputs/[audit].md
```

## 驗證器分工

- `validate_equity_report.py`：分別檢查讀者版與稽核版必要章節、佔位符、兩檔相互連結、引用/參考資料對應、每條 URL、時效稽核表、紅隊清單及正文流程用語。正文長度只計讀者版，不包含參考資料。
- `check_number_consistency.py`：跨章節同指標一致性以讀者版為主；算式覆算同時掃描讀者版與稽核版。

## 人工複核不可省略

1. V1–V8 固定八類；V6 產業事實主張全查；V7 所有具名同業/競爭者全查；V8 固定順位及公式重算。
2. C1–C10、L1–L7、D1–D5、Q1–Q3 的逐項依據。
3. 時效稽核表每筆具採用理由、同期其他版本或「查證期間未見其他版本」及查證日期。
4. 紅隊各類攻擊與處理結果；沒有使用獨立 Agent context 時，不得宣稱獨立審查通過。
5. 兩檔中的公司、資料截止日、股價、EPS、評等及目標價一致。
6. 兩檔引用與參考資料逐條對應；每條來源有名稱、日期及真實 URL。
7. 公式覆算與跨章節數字一致性是兩項獨立檢查；腳本未涵蓋之人工判斷不得宣稱已自動完成。
