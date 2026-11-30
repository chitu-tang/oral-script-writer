#!/usr/bin/env python3
"""Deterministic AI-tone & oral-broadcast readability guard.

Scans an oral broadcast script (either raw text or the <!-- SPOKEN_START --> ...
<!-- SPOKEN_END --> teleprompter block of a deliverable Markdown file) against:
  1. Literal AI-slop blacklist phrases (including '——' ban)
  2. Structural AI regex patterns ('不是X而是Y', '三个维度', '首先…其次…最后…', '()', 'A/B')
  3. High-frequency verbal tic repetition ('repeat3:<phrase>')
  4. Breath-unit clause length (> max_clause_hanzi without a spoken pause)
  5. Visual Markdown / stage-cue leaks inside clean teleprompter text
  6. Hanzi count window (default 800-1300) and speaking duration estimate
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import List, Optional, Tuple

SPOKEN_BLOCK_RE = re.compile(
    r"<!--\s*SPOKEN_START\s*-->([\s\S]*?)<!--\s*SPOKEN_END\s*-->"
)
HANZI_RE = re.compile(r"[\u4e00-\u9fff]")
PAUSE_SPLIT_RE = re.compile(r"[，。！？；：…\n]+")
REPEAT_RULE_RE = re.compile(r"^repeat(\d+):(.+)$")
REGEX_MAX_RULE_RE = re.compile(r"^regex_max(\d+):(.+)$")


@dataclass
class Violation:
    gate: str
    line: int
    matched: str
    message: str
    snippet: str = ""


@dataclass
class AuditReport:
    passed: bool
    extracted_from_markers: bool
    hanzi_count: int
    estimated_duration: str
    clause_count: int
    max_clause_hanzi: int
    long_clause_ratio: float
    violations: List[Violation] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)


def count_hanzi(text: str) -> int:
    return len(HANZI_RE.findall(text))


def format_duration(hanzi_count: int, cpm: int = 250) -> str:
    if cpm <= 0:
        cpm = 250
    total_seconds = round(hanzi_count / cpm * 60)
    minutes, seconds = divmod(total_seconds, 60)
    return f"{minutes}分{seconds:02d}秒"


def extract_spoken_body(raw_text: str) -> Tuple[str, int, bool]:
    """Return (spoken_text, start_line_offset_1based, used_markers)."""
    match = SPOKEN_BLOCK_RE.search(raw_text)
    if not match:
        return raw_text, 1, False
    prefix = raw_text[: match.start(1)]
    start_line = prefix.count("\n") + 1
    return match.group(1), start_line, True


def load_blacklist(
    path: Path,
) -> Tuple[
    List[str],
    List[Tuple[re.Pattern[str], str, int]],
    List[Tuple[str, int]],
]:
    literals: List[str] = []
    regex_rules: List[Tuple[re.Pattern[str], str, int]] = []
    repeat_rules: List[Tuple[str, int]] = []

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        rmax_match = REGEX_MAX_RULE_RE.match(line)
        if rmax_match:
            max_allowed = int(rmax_match.group(1))
            body = rmax_match.group(2)
            if "===" in body:
                pattern_str, reason = body.split("===", 1)
            else:
                pattern_str, reason = body, f"结构性句式全篇超过上限 {max_allowed} 处"
            regex_rules.append(
                (re.compile(pattern_str.strip(), re.MULTILINE), reason.strip(), max_allowed)
            )
            continue
        if line.startswith("regex:"):
            body = line[len("regex:") :]
            if "===" in body:
                pattern_str, reason = body.split("===", 1)
            else:
                pattern_str, reason = body, "命中结构性 AI 句式正则"
            regex_rules.append(
                (re.compile(pattern_str.strip(), re.MULTILINE), reason.strip(), 0)
            )
            continue
        rep_match = REPEAT_RULE_RE.match(line)
        if rep_match:
            threshold = int(rep_match.group(1))
            phrase = rep_match.group(2).strip()
            if phrase:
                repeat_rules.append((phrase, threshold))
            continue
        literals.append(line)

    return literals, regex_rules, repeat_rules


def offset_to_line(text: str, pos: int, base_line: int) -> int:
    return base_line + text[:pos].count("\n")


def make_snippet(text: str, start: int, end: int, radius: int = 16) -> str:
    left = max(0, start - radius)
    right = min(len(text), end + radius)
    snippet = text[left:right].replace("\n", "↵")
    return snippet.strip()


def audit_text(
    raw_text: str,
    blacklist_path: Path,
    min_hanzi: int = 500,
    max_hanzi: int = 1100,
    max_clause_hanzi: int = 32,
    cpm: int = 215,
) -> AuditReport:
    spoken, base_line, used_markers = extract_spoken_body(raw_text)
    literals, regex_rules, repeat_rules = load_blacklist(blacklist_path)

    violations: List[Violation] = []
    warnings: List[str] = []

    # Gate 1: Literal blacklist
    for phrase in literals:
        search_from = 0
        while True:
            idx = spoken.find(phrase, search_from)
            if idx == -1:
                break
            line_no = offset_to_line(spoken, idx, base_line)
            violations.append(
                Violation(
                    gate="LITERAL_BLACKLIST",
                    line=line_no,
                    matched=phrase,
                    message=f"命中黑名单禁用词「{phrase}」，请删去或改写为自然大白话",
                    snippet=make_snippet(spoken, idx, idx + len(phrase)),
                )
            )
            search_from = idx + len(phrase)

    # Gate 2: Regex structural patterns (0-tolerance or max-N cap)
    for pattern, reason, max_allowed in regex_rules:
        matches = list(pattern.finditer(spoken))
        if len(matches) <= max_allowed:
            continue
        for m in matches:
            matched_preview = m.group(0).replace("\n", " ")
            if len(matched_preview) > 42:
                matched_preview = matched_preview[:39] + "..."
            line_no = offset_to_line(spoken, m.start(), base_line)
            violations.append(
                Violation(
                    gate="REGEX_PATTERN",
                    line=line_no,
                    matched=matched_preview,
                    message=reason,
                    snippet=make_snippet(spoken, m.start(), m.end()),
                )
            )

    # Gate 3: High-frequency verbal tic repetition
    for phrase, threshold in repeat_rules:
        count = spoken.count(phrase)
        if count >= threshold:
            first_idx = spoken.find(phrase)
            line_no = offset_to_line(spoken, max(0, first_idx), base_line)
            violations.append(
                Violation(
                    gate="SLOT_REPEAT",
                    line=line_no,
                    matched=f"{phrase} (×{count})",
                    message=f"伪口语槽位词「{phrase}」全篇出现 {count} 次（上限 < {threshold} 次），请打散或删减",
                    snippet=make_snippet(
                        spoken, max(0, first_idx), max(0, first_idx) + len(phrase)
                    ),
                )
            )

    # Gate 4: Breath-unit clause length
    clause_lengths: List[int] = []
    cursor = 0
    for part_match in re.finditer(r"[^，。！？；：…\n]+", spoken):
        clause_text = part_match.group(0).strip()
        cursor = part_match.start()
        if not clause_text:
            continue
        c_hanzi = count_hanzi(clause_text)
        if c_hanzi == 0:
            continue
        clause_lengths.append(c_hanzi)
        if c_hanzi > max_clause_hanzi:
            line_no = offset_to_line(spoken, cursor, base_line)
            violations.append(
                Violation(
                    gate="BREATH_LENGTH",
                    line=line_no,
                    matched=f"{c_hanzi}汉字长句",
                    message=(
                        f"单句连续 {c_hanzi} 汉字无停顿（红线 ≤ {max_clause_hanzi} 字），"
                        "真人口播易憋气，请按自然气口切短"
                    ),
                    snippet=clause_text,
                )
            )

    clause_count = len(clause_lengths)
    max_obs_clause = max(clause_lengths) if clause_lengths else 0
    medium_long_count = sum(1 for n in clause_lengths if n > 24)
    long_ratio = (medium_long_count / clause_count) if clause_count else 0.0
    if clause_count >= 8 and long_ratio > 0.20:
        warnings.append(
            f"超过 24 汉字的偏长分句占比 {long_ratio:.0%}（建议 ≤ 20%），可适当增加短促判断句提升口播节奏"
        )

    # Gate 5: Visual Markdown or stage-cue leaks inside pure teleprompter text
    visual_checks: List[Tuple[re.Pattern[str], str]] = [
        (re.compile(r"^\s*#{1,6}\s+.+$", re.MULTILINE), "纯净提词器版混入 Markdown 标题，请移除小标题改为口语过渡"),
        (re.compile(r"\*\*[^*\n]+\*\*"), "纯净提词器版混入 **加粗** 符号，提词器无需视觉加粗"),
        (re.compile(r"^\s*[-*+]\s+.+$", re.MULTILINE), "纯净提词器版混入列表符，请连成自然说话段落"),
        (re.compile(r"^\s*\d+\.\s+.+$", re.MULTILINE), "纯净提词器版混入数字编号列表，请改为口语自然推进"),
        (re.compile(r"【停顿】|【重音[：:][^】]+】|｜"), "纯净提词器版混入气口演绎标记，请仅在演绎版保留此类符号"),
    ]
    for v_pat, v_msg in visual_checks:
        for vm in v_pat.finditer(spoken):
            line_no = offset_to_line(spoken, vm.start(), base_line)
            violations.append(
                Violation(
                    gate="VISUAL_MARKDOWN_LEAK",
                    line=line_no,
                    matched=vm.group(0).strip()[:36],
                    message=v_msg,
                    snippet=make_snippet(spoken, vm.start(), vm.end()),
                )
            )

    # Gate 6: Hanzi count window
    total_hanzi = count_hanzi(spoken)
    est_duration = format_duration(total_hanzi, cpm=cpm)
    if min_hanzi > 0 and total_hanzi < min_hanzi:
        violations.append(
            Violation(
                gate="HANZI_RANGE",
                line=base_line,
                matched=f"{total_hanzi}汉字",
                message=f"正文字数不足：当前 {total_hanzi} 汉字，低于目标下限 {min_hanzi} 汉字",
                snippet="",
            )
        )
    if max_hanzi > 0 and total_hanzi > max_hanzi:
        violations.append(
            Violation(
                gate="HANZI_RANGE",
                line=base_line,
                matched=f"{total_hanzi}汉字",
                message=f"正文字数超限：当前 {total_hanzi} 汉字，高于目标上限 {max_hanzi} 汉字，请删减水词",
                snippet="",
            )
        )

    return AuditReport(
        passed=(len(violations) == 0),
        extracted_from_markers=used_markers,
        hanzi_count=total_hanzi,
        estimated_duration=est_duration,
        clause_count=clause_count,
        max_clause_hanzi=max_obs_clause,
        long_clause_ratio=round(long_ratio, 4),
        violations=violations,
        warnings=warnings,
    )


def build_parser() -> argparse.ArgumentParser:
    default_blacklist = (
        Path(__file__).resolve().parent.parent / "references" / "ai-blacklist.txt"
    )
    parser = argparse.ArgumentParser(
        description="口播稿 AI 腔黑名单与气口可读性机械校验器"
    )
    parser.add_argument(
        "--draft",
        required=True,
        type=Path,
        help="待校验的口播稿或终稿交付 Markdown 文件路径",
    )
    parser.add_argument(
        "--blacklist",
        type=Path,
        default=default_blacklist,
        help="黑名单规则文件路径（默认读取 references/ai-blacklist.txt）",
    )
    parser.add_argument(
        "--min-hanzi",
        type=int,
        default=500,
        help="口播正文字数下限（默认 500；传 0 关闭下限检查）",
    )
    parser.add_argument(
        "--max-hanzi",
        type=int,
        default=1100,
        help="口播正文字数上限（默认 1100；传 0 关闭上限检查）",
    )
    parser.add_argument(
        "--max-clause-hanzi",
        type=int,
        default=32,
        help="单句无标点停顿最大汉字数红线（默认 32）",
    )
    parser.add_argument(
        "--cpm",
        type=int,
        default=215,
        help="预估口播语速（汉字/分钟，默认 215 隔壁桌从容语速）",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="以 JSON 格式输出完整报告",
    )
    return parser


def print_human_report(report: AuditReport, draft_path: Path) -> None:
    status = "✅ PASS (0 拦截)" if report.passed else f"❌ FAIL ({len(report.violations)} 处拦截)"
    mode = "SPOKEN_START..END 提词器区块" if report.extracted_from_markers else "全文模式"
    print(f"[ai_tone_guard] {status} | 文件: {draft_path}")
    print(
        f"  范围: {mode} | 汉字数: {report.hanzi_count} 字 | "
        f"预估时长: {report.estimated_duration} | "
        f"分句数: {report.clause_count} | 最长单句: {report.max_clause_hanzi} 字"
    )
    if report.warnings:
        for w in report.warnings:
            print(f"  ⚠️ 节奏提示: {w}")
    if report.violations:
        print("\n违规明细（请逐条改写后重跑校验）：")
        for idx, v in enumerate(report.violations, 1):
            loc = f"L{v.line}"
            snip = f"  -> 片段: {v.snippet}" if v.snippet else ""
            print(f"  {idx}. [{v.gate}] {loc} | {v.matched} : {v.message}{snip}")


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.draft.exists():
        print(f"Error: 找不到待检文件 {args.draft}", file=sys.stderr)
        return 2
    if not args.blacklist.exists():
        print(f"Error: 找不到黑名单文件 {args.blacklist}", file=sys.stderr)
        return 2

    raw_text = args.draft.read_text(encoding="utf-8")
    report = audit_text(
        raw_text=raw_text,
        blacklist_path=args.blacklist,
        min_hanzi=args.min_hanzi,
        max_hanzi=args.max_hanzi,
        max_clause_hanzi=args.max_clause_hanzi,
        cpm=args.cpm,
    )

    if args.json:
        print(json.dumps(asdict(report), ensure_ascii=False, indent=2))
    else:
        print_human_report(report, args.draft)

    return 0 if report.passed else 1


if __name__ == "__main__":
    sys.exit(main())
