# 精簡版驗證流程

精簡版仍使用原三支腳本。正文/附錄模板有調整時，必須同步確認腳本的章節判定範圍仍適用；不得以移除檢查規則解決相容問題。

```bash
python3 scripts/validate_equity_report.py --report outputs/[report].md
python3 scripts/check_number_consistency.py --report outputs/[report].md
```

人工核對不可省略：
1. 正確性 V1–V8 的主表及明細；V6、V7 全查；V8 公式逐步代入。
2. 完整性 C1–C10、邏輯固定掃描表、分析深度 D1–D5、整體品質 Q 構面證據。
3. 時效稽核表、紅隊五類攻擊及每項處理結果。
4. 正文引用與參考資料逐條 URL 對應。
5. 任何驗證失敗均需修正或明確揭露，不能把未執行寫成 PASS。
