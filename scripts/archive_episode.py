#!/usr/bin/env python3
"""Deterministic Step 5 episode archiver.

Verifies the finalized draft passes ai_tone_guard.py with 0 violations before
appending a row to history.md, preventing silent ledger omissions.
"""

from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from ai_tone_guard import audit_text


def main() -> int:
    repo_root = SCRIPTS_DIR.parent
    parser = argparse.ArgumentParser(description="校验定稿并写入 history.md 台账")
    parser.add_argument("--draft", required=True, type=Path, help="已定稿文件路径")
    parser.add_argument("--title", required=True, help="台账标题（如：目标决定了高度）")
    parser.add_argument("--thesis", required=True, help="核心立论一句话")
    parser.add_argument("--hook", required=True, help="所用钩子公式简述")
    parser.add_argument("--assets", default="-", help="调用的资产卡编号（如 S4）")
    parser.add_argument("--date", default=str(date.today()), help="日期 YYYY-MM-DD")
    parser.add_argument(
        "--history",
        type=Path,
        default=repo_root / "history.md",
        help="history.md 路径",
    )
    parser.add_argument(
        "--blacklist",
        type=Path,
        default=repo_root / "references" / "ai-blacklist.txt",
        help="黑名单路径",
    )
    parser.add_argument(
        "--min-hanzi",
        type=int,
        default=500,
        help="口播正文字数下限（默认 500）",
    )
    parser.add_argument(
        "--max-hanzi",
        type=int,
        default=1100,
        help="口播正文字数上限（默认 1100）",
    )
    parser.add_argument(
        "--no-signature-check",
        action="store_true",
        help="关闭默认固定开场白语法检查（自定义人设时使用）",
    )
    args = parser.parse_args()

    report = audit_text(
        args.draft.read_text(encoding="utf-8"),
        args.blacklist,
        min_hanzi=args.min_hanzi,
        max_hanzi=args.max_hanzi,
        signature_check=(not args.no_signature_check),
    )
    if not report.passed:
        print(
            f"❌ 拒绝归档：{args.draft} 仍有 {len(report.violations)} 处门禁拦截，请先清零再归档。",
            file=sys.stderr,
        )
        return 1

    try:
        rel_path = args.draft.resolve().relative_to(repo_root.resolve())
        path_str = str(rel_path)
    except ValueError:
        path_str = args.draft.name

    hist_text = args.history.read_text(encoding="utf-8")
    if f"`{path_str}`" in hist_text:
        print(f"ℹ️ 台账中已存在 `{path_str}`，跳过重复追加。")
        return 0

    display_title = args.title
    if report.topic_tag and f"聊{report.topic_tag}" not in display_title and report.topic_tag != display_title:
        display_title = f"{args.title}（聊{report.topic_tag}）"

    row = (
        f"| {args.date} | {display_title} | {args.thesis} | {args.hook} | "
        f"{args.assets} | {report.hanzi_count}字 / {report.estimated_duration} | `{path_str}` |\n"
    )
    if not hist_text.endswith("\n"):
        hist_text += "\n"
    args.history.write_text(hist_text + row, encoding="utf-8")
    print(f"✅ 已通过门禁并写入台账：{row.strip()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
