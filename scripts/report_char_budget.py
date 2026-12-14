#!/usr/bin/env python3
"""Count reader-report characters by section and drafting checkpoint.

The count uses Python Unicode code points, includes Markdown headings and line
breaks, and excludes the bibliography beginning at the H2 heading 參考資料.
Section allocations are soft planning targets, never content limits.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

MIN_TOTAL_CHARS = 6000
TARGET_TOTAL_CHARS = 7250
MAX_TOTAL_CHARS = 8000
SECTION_BUDGETS = {
    "報告基本資料": 150,
    "評等摘要": 350,
    "執行摘要": 700,
    "公司概況": 450,
    "市場與產業展望": 700,
    "競爭地位": 450,
    "同業比較": 450,
    "財務分析": 1100,
    "估值分析": 1200,
    "投資論點": 750,
    "主要風險": 550,
    "稽核檔案": 150,
    "資料缺口與限制": 250,
}
STAGES = {
    1: ("投資結論與公司定位", ["報告基本資料", "評等摘要", "執行摘要", "公司概況"]),
    2: ("產業與競爭環境", ["市場與產業展望", "競爭地位", "同業比較"]),
    3: ("財務表現與估值", ["財務分析", "估值分析"]),
    4: ("投資判斷與最終收尾", ["投資論點", "主要風險", "稽核檔案", "資料缺口與限制"]),
}
SECTION_ALERT_RATIO = 0.30
CHECKPOINT_ALERT_RATIO = 0.25


BIBLIOGRAPHY_HEADING_RE = re.compile(r"(?m)^##[ \t]+(?:\d+[.、][ \t]*)?參考資料[ \t]*$")


def report_body(text: str) -> str:
    match = BIBLIOGRAPHY_HEADING_RE.search(text)
    return text[:match.start()] if match else text


def canonical_heading(raw_heading: str) -> str:
    heading = raw_heading.strip()
    heading = re.sub(r"^\d+[.、][ \t]*", "", heading)
    return heading


def count_sections(text: str):
    body = report_body(text)
    headings = list(re.finditer(r"(?m)^##[ \t]+(.+?)[ \t]*$", body))
    counts = {name: 0 for name in SECTION_BUDGETS}
    unknown = {}

    if not headings:
        counts["報告基本資料"] = len(body)
        return body, counts, unknown

    preamble = body[:headings[0].start()]
    counts["報告基本資料"] = len(preamble)

    for index, match in enumerate(headings):
        start = match.start()
        end = headings[index + 1].start() if index + 1 < len(headings) else len(body)
        section_text = body[start:end]
        heading = canonical_heading(match.group(1))
        if heading in counts:
            counts[heading] += len(section_text)
        else:
            unknown[heading] = unknown.get(heading, 0) + len(section_text)

    return body, counts, unknown


def cumulative_stage_sections(stage: int):
    names = []
    for number in range(1, stage + 1):
        names.extend(STAGES[number][1])
    return names


def section_status(actual: int, target: int) -> str:
    if actual == 0:
        return "尚未出現"
    ratio = actual / target
    if ratio < 1 - SECTION_ALERT_RATIO:
        return "低於配置提醒"
    if ratio > 1 + SECTION_ALERT_RATIO:
        return "高於配置提醒"
    return "配置範圍內"


def render_stage(text: str, stage: int) -> int:
    body, counts, unknown = count_sections(text)
    included = cumulative_stage_sections(stage)
    current_names = STAGES[stage][1]
    target = sum(SECTION_BUDGETS[name] for name in included)
    actual = sum(counts[name] for name in included)
    current_target = sum(SECTION_BUDGETS[name] for name in current_names)
    current_actual = sum(counts[name] for name in current_names)
    missing = [name for name in included if counts[name] == 0]

    print("=" * 72)
    print(f"讀者版階段字數檢查：Stage {stage}／4－{STAGES[stage][0]}")
    print(f"計數方式：Unicode 字元數；含標題、Markdown 標記與換行；不含參考資料。")
    print(f"本階段實際：{current_actual:,}／配置：{current_target:,}｜差額：{current_actual - current_target:+,}")
    print(f"截至本階段累計實際：{actual:,}／累計配置：{target:,}｜差額：{actual - target:+,}")
    if target and abs(actual - target) / target > CHECKPOINT_ALERT_RATIO:
        print("階段提醒：目前累計字數與階段配置差距超過 25%；先檢查內容是否完整及是否有重複。")
    print("\n本階段及先前階段明細：")
    for name in included:
        value = counts[name]
        budget = SECTION_BUDGETS[name]
        print(f"- {name}: {value:,}/{budget:,} 字元（{section_status(value, budget)}）")
    if missing:
        print("\n尚未出現的階段章節：" + "、".join(missing))
    if unknown:
        print("\n未配置的其他 H2 章節：" + "、".join(f"{k}({v:,})" for k, v in unknown.items()))
    print("\n注意：配置是撰寫規劃與提醒，不是截稿上限；不得為符合配置而刪除必要分析。")
    return 0


def render_final(text: str) -> int:
    body, counts, unknown = count_sections(text)
    total = len(body)
    print("=" * 72)
    print("讀者版最終字數檢查")
    print(f"正文總字元數（不含參考資料）：{total:,}｜目標區間：{MIN_TOTAL_CHARS:,}–{MAX_TOTAL_CHARS:,}｜建議中心值：約 {TARGET_TOTAL_CHARS:,}")
    print("\n章節配置明細（實際／目標）：")
    for name, target in SECTION_BUDGETS.items():
        actual = counts[name]
        print(f"- {name}: {actual:,}/{target:,}（{section_status(actual, target)}）")
    if unknown:
        print("\n未配置的其他 H2 章節：" + "、".join(f"{k}({v:,})" for k, v in unknown.items()))

    print("\n字數提醒：")
    if total < MIN_TOTAL_CHARS:
        print(f"- 低於 6,000 字元目標 {MIN_TOTAL_CHARS - total:,} 字元。檢查財務分析、估值假設、投資論點與風險是否完整；不可用空泛內容補字。")
    elif total > MAX_TOTAL_CHARS:
        print(f"- 最終超標警示：高於 8,000 字元目標 {total - MAX_TOTAL_CHARS:,} 字元（目前 {total:,} 字元）。")
        print("- 先刪除重複敘述、一般性背景與重複結論；不得刪除重要財務數據、期間／單位／口徑、估值假設、敏感度分析、投資論點及其證據、風險與觸發條件。")
        print("- 若完成去重與精簡後仍超標，保留完整分析，在稽核檔記錄超標字元數、原因及已嘗試的精簡方式。")
    else:
        print("- 總字數位於 6,000–8,000 字元目標區間。")

    deviated = [
        name for name, target in SECTION_BUDGETS.items()
        if counts[name] and abs(counts[name] / target - 1) > SECTION_ALERT_RATIO
    ]
    if deviated:
        print("- 章節配置偏離提醒：" + "、".join(deviated) + "。先確認有無重複或重要分析不足；配置本身不是刪減理由。")
    print("\n完整性優先：字數目標不得凌駕於財務數據、估值假設、投資論點、關鍵證據及必要風險揭露。")
    return 0


def main():
    parser = argparse.ArgumentParser(description="讀者版報告分章預算與階段性字數計算")
    parser.add_argument("--report", required=True, help="讀者版 Markdown 草稿或最終報告")
    parser.add_argument("--stage", type=int, choices=range(1, 5), help="階段檢查；累計計算至指定階段")
    args = parser.parse_args()

    path = Path(args.report)
    if not path.is_file():
        print(f"檔案不存在：{path}", file=sys.stderr)
        return 1
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        print(f"讀取失敗：{exc}", file=sys.stderr)
        return 1

    if args.stage:
        return render_stage(text, args.stage)
    return render_final(text)


if __name__ == "__main__":
    raise SystemExit(main())
