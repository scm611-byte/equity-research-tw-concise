#!/usr/bin/env python3
"""Cross-section numeric consistency and arithmetic checks for two-file reports.

Usage:
  python3 scripts/check_number_consistency.py --report outputs/report.md --audit outputs/audit.md
"""
import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

# Tracked metric names used for report-body consistency checks.
METRICS = [
    "EPS", "每股盈餘", "營收", "毛利率", "營業利益率", "淨利率", "淨利",
    "目標價", "本益比", "股價淨值比", "ROE", "ROA", "自由現金流", "FCF",
    "資本支出", "市占率", "市佔率", "終值成長率", "WACC", "折現率", "市值",
]
NUM = re.compile(
    r"(?<![\d,.])(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)"
    r"(?!\s*[月日])\s*(%|％|兆元|兆|億元|億|元|倍|pp|個百分點)?"
)
LIST_SEP = re.compile(r"^[、，,]\s*")
CITATION = re.compile(r"\[\s*\d+(?:\]\s*\[\s*\d+)*\s*\]")
CUMULATIVE_HINTS = ["累計", "再增", "自結", "加計", "合計", "加上", "累加", "計入"]
SCENARIO_HINTS = ["Bear", "Base", "Bull", "悲觀情境", "樂觀情境", "保守情境", "基準情境", "情境（", "情境(", "情境一", "情境二", "情境三"]
EXEMPT_SECTIONS = [
    "稽核檔案", "資料缺口與限制", "參考資料", "同業比較", "競爭地位",
]
PERIOD = re.compile(r"(20\d{2}\s*年?(?:上半年|下半年|全年)?(?:第[一二三四]季)?|[1-4]H\d{2}|H[12]|Q[1-4]|20\d{2}Q[1-4]|TTM|LTM|近四季|單季|全年|上半年)")
CHAIN_CHARS = r"\d,\.\s×xX\*÷/％%\+\-＋－\(\)="
CHAIN_RUN = re.compile(rf"\d[{CHAIN_CHARS}]*")


def split_sections(text):
    lines = text.split("\n")
    out, cur, buf, start = [], "(前言)", [], 1
    for i, line in enumerate(lines, 1):
        if line.startswith("## "):
            out.append((cur, "\n".join(buf), start))
            cur, buf, start = line.lstrip("#").strip(), [], i
        else:
            buf.append(line)
    out.append((cur, "\n".join(buf), start))
    return out


def is_exempt(title):
    return any(key in title for key in EXEMPT_SECTIONS)


def _is_valid_candidate(val, unit):
    if val is None:
        return False
    if unit in ("%","％") and not (0 <= val <= 100):
        return False
    return True


def _safe_eval_arith(expr):
    s = expr.strip()
    s = (s.replace("×", "*").replace("x", "*").replace("X", "*")
           .replace("÷", "/").replace("＋", "+").replace("－", "-")
           .replace("（", "(").replace("）", ")").replace(",", "")
           .replace("，", ""))
    s = re.sub(r"(\d+(?:\.\d+)?)\s*[%％]", r"(\1/100)", s)
    s = s.replace(" ", "")
    if not s or not re.fullmatch(r"[\d\.\+\-\*/\(\)]+", s):
        return None
    if s.count("(") != s.count(")"):
        return None
    try:
        value = eval(s, {"__builtins__": {}}, {})
    except Exception:
        return None
    return float(value) if isinstance(value, (int, float)) else None


def check_arithmetic(text, tolerance=0.02):
    text_norm = text.replace("新台幣", "")
    citation_spans = [(m.start(), m.end()) for m in CITATION.finditer(text_norm)]
    def in_citation(pos):
        return any(start <= pos < end for start, end in citation_spans)
    mismatches, checked = [], []
    for match in CHAIN_RUN.finditer(text_norm):
        span = match.group(0)
        if in_citation(match.start()) or ("＝" not in span and "=" not in span):
            continue
        if not re.search(r"[×xX*÷/＋－+\-]", span):
            continue
        segments = re.split(r"[=＝]", span)
        values = [_safe_eval_arith(segment) for segment in segments]
        for i in range(len(values) - 1):
            left, right = values[i], values[i + 1]
            if left is None or right is None or right == 0:
                continue
            diff = abs(left - right) / abs(right)
            item = (segments[i].strip(), segments[i + 1].strip(), left, right, diff)
            checked.append(item)
            if diff > tolerance:
                mismatches.append(item)
    return checked, mismatches


def _context_hints(text, start, end):
    context = text[max(0, start - 100):min(len(text), end + 100)]
    return (
        any(hint in context for hint in CUMULATIVE_HINTS),
        any(hint in context for hint in SCENARIO_HINTS),
    )


def extract(text):
    # A conservative, compact scanner: it finds numeric candidates near each tracked metric.
    found = defaultdict(lambda: defaultdict(list))
    for metric in METRICS:
        for match in re.finditer(re.escape(metric), text, re.IGNORECASE if metric.isascii() else 0):
            start = match.start()
            window = text[start:min(len(text), match.end() + 90)]
            for num in NUM.finditer(window):
                value = float(num.group(1).replace(",", ""))
                unit = num.group(2) or ""
                if not _is_valid_candidate(value, unit):
                    continue
                absolute_start = start + num.start()
                if any(a <= absolute_start < b for a, b in [(x.start(), x.end()) for x in CITATION.finditer(text)]):
                    continue
                period_match = PERIOD.search(text[max(0, start - 45):start + 20])
                period = period_match.group(0) if period_match else "(未標期間)"
                cumulative, scenario = _context_hints(text, start, start + num.end())
                found[(metric, unit)][value].append((absolute_start, period, cumulative, scenario))
    return found


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", required=True)
    parser.add_argument("--audit", required=True)
    parser.add_argument("--min-occurrences", type=int, default=2)
    args = parser.parse_args()
    report_path, audit_path = Path(args.report), Path(args.audit)
    for path in (report_path, audit_path):
        if not path.exists():
            print(f"檔案不存在：{path}")
            sys.exit(1)

    report_text = report_path.read_text(encoding="utf-8")
    audit_text = audit_path.read_text(encoding="utf-8")
    sections = [(title, body) for title, body, _ in split_sections(report_text) if not is_exempt(title)]
    body = "\n".join(section for _, section in sections)
    arithmetic_text = report_text + "\n" + audit_text
    checked, mismatches = check_arithmetic(arithmetic_text)

    print("=" * 68)
    print(f"讀者版指標一致性：{report_path.name}")
    print(f"稽核版公式覆算：{audit_path.name}")
    print(f"掃描讀者版章節數（排除同業/競爭/稽核連結與參考資料）：{len(sections)}")
    print(f"追蹤指標數：{len(METRICS)}")
    print()
    print(f"算式鏈覆算數：{len(checked)}")
    if mismatches:
        for left, right, lv, rv, diff in mismatches:
            print(f"公式不符：「{left}」={lv:g}，但結果欄「{right}」={rv:g}（誤差 {diff*100:.2f}%）")
    else:
        print("公式覆算：PASS（未發現超過 2% 容許差異的算式）")

    found = extract(body)
    issues = [(metric, unit, values) for (metric, unit), values in found.items()
              if len(values) >= args.min_occurrences]
    if not issues and not mismatches:
        print("讀者版同一指標多版本檢查：未發現候選問題")
        sys.exit(0)

    if issues:
        print("\n同一指標多版本候選（需人工判斷期間/口徑）：")
        for metric, unit, values in issues:
            candidates = sorted(values.items(), key=lambda x: x[0])
            print(f"- {metric} ({unit}): " + ", ".join(str(value) for value, _ in candidates))
    if mismatches:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
