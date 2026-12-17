#!/usr/bin/env python3
"""Validate the concise reader report and its separate audit file.

Usage:
  python3 scripts/validate_equity_report.py --report outputs/report.md --audit outputs/audit.md
"""
import argparse
import re
import sys
from pathlib import Path

from report_char_budget import (
    BIBLIOGRAPHY_HEADING_RE,
    SECTION_ALERT_RATIO,
    SECTION_BUDGETS,
    count_sections,
    report_body,
    section_status,
)

REPORT_SECTIONS = [
    "評等摘要", "執行摘要", "公司概況", "市場與產業展望", "競爭地位",
    "同業比較", "財務分析", "估值分析", "投資論點", "主要風險",
    "資料缺口與限制", "參考資料",
]
AUDIT_SECTIONS = [
    "查證稽核檔", "Evidence Pool 與來源索引", "正確性 V1–V8 查證紀錄",
    "其他四構面評分證據", "完整性 C1–C10", "邏輯連貫性 L1–L7",
    "分析深度 D1–D5", "整體品質 Q1–Q3", "時效稽核表",
    "跨模組衝突裁決", "紅隊挑戰清單", "結論影響追蹤",
    "公式覆算紀錄", "資料缺口與限制明細", "正文篇幅管理紀錄", "參考資料",
]
PLACEHOLDER_PATTERNS = [
    r"\bTBD\b", r"\bTODO\b", r"內容過長省略", r"\.\.\.\(略\)", r"\[待補\]",
    r"\[\d+-\d+\]\s*其餘略",
    # 只抓括號包住的「待…填入／補上」殼層，不誤判「待法規審查完成後再進入市場」這類正常敘述
    r"[（(\[【]\s*待[^）)\]】]{0,30}(?:填入|補上|補入|補充)",
    r"\[(?:公司名稱|股票代號|YYYY-MM-DD|audit_filename)[^\]]*\]",
]
MIN_SECTION_BODY_CHARS = 150
PROCESS_LANGUAGE_PATTERNS = [
    r"Red Team", r"紅隊複核", r"紅隊挑戰", r"跨模組", r"代理人交鋒",
    r"Evidence Curator", r"Data Researcher", r"Agent\s*[123]", r"模組初判",
    r"複核後(?:更新|補充|調整|最終版本|裁決)", r"經.{0,4}複核.{0,4}指出",
    r"S[1-7][^\s，。、」\n]{0,6}模組",
]


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


HEADING_RE = re.compile(r"(?m)^(#{1,6})[ \t]+(.+?)[ \t]*$")
TITLE_SEPARATORS = "：:（( \t｜|—-"


def title_matches(title: str, name: str) -> bool:
    """標題（去除編號後）等於章節名，或章節名後緊接分隔符。

    「財務分析」可匹配「財務分析」「財務分析：近五年」，
    但不匹配「附註：財務分析參考口徑」或「財務分析參考口徑」。
    """
    title = re.sub(r"^\d+[.、][ \t]*", "", title.strip())
    if title == name:
        return True
    return title.startswith(name) and title[len(name)] in TITLE_SEPARATORS


def check_sections(text: str, required, levels=range(1, 7)):
    """只看 Markdown 標題行，不再以整份文字的子字串判斷章節是否存在。"""
    headings = [(len(m.group(1)), m.group(2)) for m in HEADING_RE.finditer(text)]
    return [
        name for name in required
        if not any(level in levels and title_matches(title, name) for level, title in headings)
    ]


def check_placeholders(text: str):
    return [pattern for pattern in PLACEHOLDER_PATTERNS if re.search(pattern, text)]


def bibliography_match(text: str):
    match = BIBLIOGRAPHY_HEADING_RE.search(text)
    if not match:
        return None, None, "找不到「參考資料」二級標題"
    body, bibliography = text[:match.start()], text[match.end():]
    cited = set(map(int, re.findall(r"\[(\d+)\]", body)))
    entries = set(map(int, re.findall(r"^\[(\d+)\]", bibliography, re.MULTILINE)))
    return cited - entries, entries - cited, None


def bibliography_urls(text: str):
    match = BIBLIOGRAPHY_HEADING_RE.search(text)
    if not match:
        return []
    bibliography = re.split(r"(?m)^##\s+", text[match.end():], maxsplit=1)[0]
    missing = []
    for item in re.finditer(r"^\[(\d+)\](.*?)(?=^\[\d+\]|\Z)", bibliography, re.MULTILINE | re.DOTALL):
        if not re.search(r"https?://", item.group(2)):
            missing.append(item.group(1))
    return missing


def section_body(text: str, heading: str) -> str:
    lines = text.splitlines()
    start = None
    level = None
    for i, line in enumerate(lines):
        m = HEADING_RE.match(line)
        if m and title_matches(m.group(2), heading):
            start = i
            level = len(m.group(1))
            break
    if start is None:
        return ""
    body = []
    for line in lines[start + 1:]:
        if line.lstrip().startswith("#"):
            current = len(line) - len(line.lstrip("#"))
            if current <= level:
                break
        body.append(line)
    return "\n".join(body)


def has_table_row(section: str):
    lines = [line.strip() for line in section.splitlines() if line.strip().startswith("|")]
    header_seen = False
    for line in lines:
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if cells and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue
        if not header_seen:
            header_seen = True
            continue
        if cells and any(cells):
            return True
    return False


def check_freshness_redteam(audit_text: str):
    errors = []
    for heading, label in [("時效稽核表", "時效稽核表"), ("紅隊挑戰清單", "紅隊挑戰清單")]:
        body = section_body(audit_text, heading)
        if not body.strip():
            errors.append(f"稽核檔缺少{label}")
        elif len(body.strip()) < MIN_SECTION_BODY_CHARS or not has_table_row(body):
            errors.append(f"{label}須有實際資料列，不能只有標題或空表")
    red = section_body(audit_text, "紅隊挑戰清單")
    if red and not (
        re.search(r"(?m)^\|\s*(?:1|挑戰1)\s*\|", red)
        or re.search(r"(?m)^\|\s*無\s*\|[^\n]*未發現需列入挑戰的項目", red)
    ):
        errors.append("紅隊挑戰清單需有挑戰1或明確無挑戰資料列")
    return errors


def check_correctness_five(audit_text: str):
    """自評正確性 5 分時，V1–V8 不得有未查／查證未果，V6 明細每列須有兩個不同網域且判相符。"""
    # 分數有時寫在「公式覆算紀錄」等後續二級標題之下，故取到「其他四構面」為止
    start = re.search(r"(?m)^#+\s*正確性 V1–V8 查證紀錄", audit_text)
    if not start:
        return []
    section = re.split(r"(?m)^#+\s*(?:其他四構面|完整性 C1)", audit_text[start.end():], maxsplit=1)[0]
    score = None
    for line in section.splitlines():
        if "正確性分數" in line or "計分為" in line:
            found = re.findall(r"\*\*\s*([1-5])\s*(?:分)?\s*\*\*", line)
            if found:
                score = int(found[-1])
    if score != 5:
        return []

    errors = []
    v6_na = False
    for line in section.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not re.fullmatch(r"V[1-8]", cells[0]):
            continue
        if any(re.match(r"\**(?:未查|查證未果)", c) for c in cells[1:]):
            errors.append(f"正確性自評 5 分，但 {cells[0]} 為未查或查證未果（上限 4 分）")
        if cells[0] == "V6" and any(c.strip("*") == "N/A" for c in cells):
            v6_na = True
    if v6_na:
        return errors

    marker = re.search(r"(?m)^(?:#+\s*|\*\*)V6 明細", section)
    rows = []
    if marker:
        started = False
        for line in section[marker.start():].splitlines()[1:]:
            if line.strip().startswith("|"):
                started = True
                rows.append([c.strip() for c in line.strip().strip("|").split("|")])
            elif started:
                break
        rows = [r for r in rows[1:] if not all(re.fullmatch(r":?-{3,}:?", c) for c in r)]
    if not rows:
        return errors + ["正確性自評 5 分，但找不到 V6 明細資料列"]
    for row in rows:
        label = " ".join(row[:2])[:40]
        hosts = {h.lower().removeprefix("www.") for h in re.findall(r"https?://([^/\s)|]+)", " ".join(row))}
        if len(hosts) < 2:
            errors.append(f"正確性自評 5 分，但 V6 主張「{label}」少於兩個不同網域的來源")
        if not row[-1].strip("*").startswith("相符"):
            errors.append(f"正確性自評 5 分，但 V6 主張「{label}」判定為「{row[-1]}」")
    return errors


def _table_after(text: str, title: str):
    """回傳標題（粗體或 # 標題）後第一個表格的 (表頭, 資料列)；找不到回傳 (None, [])。"""
    marker = re.search(rf"(?m)^(?:#+\s*|\*\*){re.escape(title)}", text)
    if not marker:
        return None, []
    rows = []
    for line in text[marker.start():].splitlines()[1:]:
        if line.strip().startswith("|"):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
        elif rows:
            break
    if not rows:
        return None, []
    data = [r for r in rows[1:] if not all(re.fullmatch(r":?-{3,}:?", c) for c in r)]
    return rows[0], data


def check_redteam_v6(audit_text: str):
    """新格式 V6 明細（含來源 B 欄）須附紅隊逐條查核表，且「兩來源源頭」必填。"""
    header, claims = _table_after(audit_text, "V6 明細")
    if not header or not any("來源 B" in c for c in header) or not claims:
        return []
    header, rows = _table_after(audit_text, "紅隊 V6 來源查核")
    if not header:
        return ["稽核檔有 V6 明細但缺少「紅隊 V6 來源查核」表"]
    col = next((i for i, c in enumerate(header) if "源頭" in c), None)
    if col is None:
        return ["紅隊 V6 來源查核表缺少「兩來源源頭」欄"]
    errors = []
    if len(rows) < len(claims):
        errors.append(f"紅隊 V6 來源查核只有 {len(rows)} 列，V6 明細有 {len(claims)} 條")
    for row in rows:
        if len(row) <= col or row[col] in ("", "—", "-"):
            errors.append(f"紅隊 V6 來源查核第 {row[0]} 列未填「兩來源源頭」")
        if not re.match(r"\**(相符|不符|查證未果)", row[-1]):
            errors.append(f"紅隊 V6 來源查核第 {row[0]} 列判定無效：{row[-1]}")
    return errors


def check_budget_record(audit_text: str):
    errors = []
    body = section_body(audit_text, "正文篇幅管理紀錄")
    if not body.strip():
        return ["稽核檔缺少正文篇幅管理紀錄"]

    rows = {}
    for line in body.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells and re.fullmatch(r"Stage [1-4]", cells[0]):
            rows[cells[0]] = cells

    for stage in range(1, 5):
        label = f"Stage {stage}"
        cells = rows.get(label)
        if not cells or len(cells) < 6:
            errors.append(f"正文篇幅管理紀錄缺少 {label} 的完整資料列")
            continue
        for column, field in [(2, "本階段實際字元數"), (3, "本階段配置"), (4, "累計實際字元數"), (5, "累計配置")]:
            if not re.fullmatch(r"[\d,]+", cells[column]):
                errors.append(f"正文篇幅管理紀錄 {label} 缺少有效的{field}")

    final_row = None
    for line in body.splitlines():
        if line.strip().startswith("|"):
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if cells and cells[0] == "最終正文":
                final_row = cells
                break
    if not final_row or len(final_row) < 3 or not re.fullmatch(r"[\d,]+", final_row[2].replace("*", "")):
        errors.append("正文篇幅管理紀錄缺少最終正文實際字元數")
    return errors


def check_report_audit_link(report_text: str, audit_text: str, report_path: Path, audit_path: Path):
    def linked_names(text):
        links = re.findall(r"\[[^\]]+\]\(([^)]+)\)", text)
        return {Path(link.split("#", 1)[0]).name for link in links}

    if re.search(r"(?m)^#+\s*稽核檔案", report_text):
        return "讀者版不應包含「稽核檔案」章節"
    if audit_path.name in linked_names(report_text):
        return f"讀者版不應連結稽核檔：{audit_path.name}"
    if report_path.name not in linked_names(audit_text):
        return f"稽核檔未回鏈讀者版：{report_path.name}"
    return None


def process_language_leakage(report_text: str):
    hits = {}
    for pattern in PROCESS_LANGUAGE_PATTERNS:
        count = len(re.findall(pattern, report_text))
        if count:
            hits[pattern] = count
    return hits


def body_char_count(report_text: str):
    return len(report_body(report_text))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", required=True, help="讀者版報告 Markdown")
    parser.add_argument("--audit", required=True, help="獨立查證稽核 Markdown")
    args = parser.parse_args()

    report_path, audit_path = Path(args.report), Path(args.audit)
    for path in (report_path, audit_path):
        if not path.exists():
            print(f"檔案不存在: {path}")
            sys.exit(1)

    report_text, audit_text = read_text(report_path), read_text(audit_path)
    errors, warnings = [], []

    report_missing = check_sections(report_text, REPORT_SECTIONS, levels=(2,))
    audit_missing = check_sections(audit_text, AUDIT_SECTIONS)
    if report_missing:
        errors.append("讀者版缺少必要章節：" + "、".join(report_missing))
    if audit_missing:
        errors.append("稽核檔缺少必要章節：" + "、".join(audit_missing))

    for label, text in [("讀者版", report_text), ("稽核檔", audit_text)]:
        placeholders = check_placeholders(text)
        if placeholders:
            errors.append(f"{label}含佔位符：{placeholders}")
        missing, extra, error = bibliography_match(text)
        if error:
            errors.append(f"{label}：{error}")
        else:
            if missing:
                errors.append(f"{label}引用但參考資料缺少：{sorted(missing)}")
            if extra:
                warnings.append(f"{label}參考資料有未被引用條目：{sorted(extra)}")
        no_url = bibliography_urls(text)
        if no_url:
            errors.append(f"{label}參考資料缺 URL：{no_url}")

    link_error = check_report_audit_link(report_text, audit_text, report_path, audit_path)
    if link_error:
        errors.append(link_error)

    freshness_errors = check_freshness_redteam(audit_text)
    errors.extend(freshness_errors)
    budget_record_errors = check_budget_record(audit_text)
    errors.extend(budget_record_errors)

    correctness_errors = check_correctness_five(audit_text)
    errors.extend(correctness_errors)

    redteam_v6_errors = check_redteam_v6(audit_text)
    errors.extend(redteam_v6_errors)

    leakage = process_language_leakage(report_text)
    if leakage:
        errors.append(f"讀者版出現內部流程用語：{leakage}")

    body_chars = body_char_count(report_text)
    _, section_counts, other_sections = count_sections(report_text)
    print("=" * 68)
    print(f"讀者版：{report_path}")
    print(f"稽核檔：{audit_path}")
    print(f"讀者版字元數（不含參考資料）：{body_chars}（目標 6,000–8,000；非硬性上限）")
    print("章節字數（實際／配置）：")
    for section_name, target_chars in SECTION_BUDGETS.items():
        actual_chars = section_counts[section_name]
        print(f" - {section_name}：{actual_chars:,}/{target_chars:,}（{section_status(actual_chars, target_chars)}）")
    if other_sections:
        print(" - 未配置章節：" + "、".join(f"{name}({count:,})" for name, count in other_sections.items()))
    print(f"讀者版必要章節：{'PASS' if not report_missing else 'FAIL'}")
    print(f"稽核檔必要章節：{'PASS' if not audit_missing else 'FAIL'}")
    print(f"稽核檔回鏈／讀者版無稽核章節：{'PASS' if not link_error else 'FAIL'}")
    print(f"兩檔引用與 URL：{'PASS' if not any('參考資料' in e or '引用' in e for e in errors) else 'FAIL'}")
    print(f"時效稽核表／紅隊清單：{'PASS' if not freshness_errors else 'FAIL'}")
    print(f"稽核檔正文篇幅管理紀錄：{'PASS' if not budget_record_errors else 'FAIL'}")
    print(f"正確性 5 分條件：{'PASS' if not correctness_errors else 'FAIL'}")
    print(f"紅隊 V6 逐條查核：{'PASS' if not redteam_v6_errors else 'FAIL'}")
    print(f"讀者版流程用語：{'PASS' if not leakage else 'FAIL'}")

    if body_chars < 6000:
        warnings.append(f"讀者版低於 6,000 字元目標 {6000 - body_chars:,} 字元；優先檢查財務資料、估值假設、投資論點及風險是否完整，不可用空泛內容補字。")
    elif body_chars > 8000:
        warnings.append(f"最終超標警示：讀者版為 {body_chars:,} 字元，超出 8,000 字元目標 {body_chars - 8000:,} 字元。先刪除重複敘述與一般性背景；不得刪除重要財務數據、期間／單位／口徑、估值假設、敏感度分析、投資論點及其證據、風險與觸發條件。若精簡後仍超標，保留完整分析並在稽核檔記錄原因。")

    for section_name, target_chars in SECTION_BUDGETS.items():
        actual_chars = section_counts[section_name]
        if actual_chars and abs(actual_chars / target_chars - 1) > SECTION_ALERT_RATIO:
            warnings.append(
                f"章節配置提醒：{section_name} 為 {actual_chars:,} 字元，配置目標 {target_chars:,}；請檢查重複或必要分析是否不足，不能僅為符合配置而刪減內容。"
            )

    if errors:
        print("\nFAILURES")
        for item in errors:
            print(" - " + item)
    if warnings:
        print("\nWARNINGS")
        for item in warnings:
            print(" - " + item)
    if errors:
        print("\nVALIDATION FAILED")
        sys.exit(1)
    print("\nVALIDATION PASSED")
    sys.exit(0)


if __name__ == "__main__":
    main()
