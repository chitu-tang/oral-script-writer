#!/usr/bin/env python3
"""Replay backtest across authentic gold scripts vs real pre-edit bad drafts.

Usage:
    python3 scripts/backtest_corpus.py
"""

from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from ai_tone_guard import audit_text
from test_ai_tone_guard import USER_SAMPLE_1, USER_SAMPLE_2

REPO_ROOT = SCRIPTS_DIR.parent
BLACKLIST_PATH = REPO_ROOT / "references" / "ai-blacklist.txt"
DRAFTS_DIR = REPO_ROOT / "drafts"
FIXTURES_DIR = REPO_ROOT / "tests" / "fixtures"


def main() -> int:
    gold_items = [
        ("mother-01-聊模仿游戏", USER_SAMPLE_1),
        ("mother-02-聊守规则", USER_SAMPLE_2),
    ]
    for path in sorted(DRAFTS_DIR.glob("*.md")):
        gold_items.append((path.name, path.read_text(encoding="utf-8")))

    bad_items = []
    if FIXTURES_DIR.exists():
        for path in sorted(FIXTURES_DIR.glob("bad-*.md")):
            bad_items.append((path.name, path.read_text(encoding="utf-8")))

    print("=== [1/2] 金标真稿零误伤回放（期望 100% PASS）===")
    gold_passed = 0
    for name, content in gold_items:
        rep = audit_text(content, BLACKLIST_PATH)
        if rep.passed:
            gold_passed += 1
            print(
                f"  ✅ PASS | {name:<36} | {rep.hanzi_count:>3}字 | "
                f"最长句 {rep.max_clause_hanzi:>2}字 | 题眼:「{rep.topic_tag}」"
            )
        else:
            print(f"  ❌ FALSE POSITIVE | {name}: {rep.violations}")

    print("\n=== [2/2] 真实历史未改坏初稿拦截回放（期望 100% 拦截）===")
    bad_caught = 0
    for name, content in bad_items:
        rep = audit_text(content, BLACKLIST_PATH, min_hanzi=0, max_hanzi=0)
        if not rep.passed:
            bad_caught += 1
            summary = ", ".join(f"{v.gate}:{v.matched}" for v in rep.violations)
            print(f"  🛡️ INTERCEPTED ({len(rep.violations)}处) | {name} -> {summary}")
        else:
            print(f"  ❌ MISSED BAD CASE | {name} 竟未被拦截！")

    print("\n--- 回测总账 ---")
    print(f"金标真稿通过率: {gold_passed}/{len(gold_items)} (误伤 {len(gold_items) - gold_passed})")
    print(f"历史坏稿拦截率: {bad_caught}/{len(bad_items)} (漏检 {len(bad_items) - bad_caught})")

    ok = (gold_passed == len(gold_items)) and (len(bad_items) > 0 and bad_caught == len(bad_items))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
