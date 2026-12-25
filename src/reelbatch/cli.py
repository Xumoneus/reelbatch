"""Command-line interface for ReelBatch."""

from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from .core import Queue, caption, hook, load_ideas, posting_plan


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="reelbatch",
        description="Captions, hashtags, posting plans, and a no-repeat queue "
        "for creators who publish short videos in batches.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_plan = sub.add_parser("plan", help="Render a Markdown posting plan from ideas JSON")
    p_plan.add_argument("ideas", help="Path to ideas JSON file")
    p_plan.add_argument("--per-day", type=int, default=5)
    p_plan.add_argument("--start", help="First posting date, YYYY-MM-DD (default: today)")
    p_plan.add_argument("--lang", choices=["en", "hinglish"], default="en")
    p_plan.add_argument("--out", help="Write to this file instead of stdout")

    p_cap = sub.add_parser("captions", help="Print hook + caption for each idea")
    p_cap.add_argument("ideas", help="Path to ideas JSON file")
    p_cap.add_argument("--lang", choices=["en", "hinglish"], default="en")

    p_queue = sub.add_parser("queue", help="Manage the no-repeat idea queue")
    p_queue.add_argument("--state", default="reelbatch-queue.json")
    qsub = p_queue.add_subparsers(dest="queue_command", required=True)
    q_add = qsub.add_parser("add", help="Queue titles (duplicates are skipped)")
    q_add.add_argument("titles", nargs="+")
    q_next = qsub.add_parser("next", help="Show the next batch")
    q_next.add_argument("--size", type=int, default=5)
    q_done = qsub.add_parser("done", help="Mark titles as done")
    q_done.add_argument("titles", nargs="+")
    qsub.add_parser("list", help="Show queued and done titles")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "plan":
        ideas = load_ideas(args.ideas)
        start = date.fromisoformat(args.start) if args.start else None
        text = posting_plan(ideas, per_day=args.per_day, start=start, lang=args.lang)
        if args.out:
            Path(args.out).write_text(text, encoding="utf-8")
            print(f"Wrote plan for {len(ideas)} videos to {args.out}")
        else:
            print(text, end="")
        return 0

    if args.command == "captions":
        for i, idea in enumerate(load_ideas(args.ideas)):
            print(f"## {i + 1}. {idea.title}")
            print(f"On-screen hook: {hook(i)}")
            print(caption(idea, index=i, lang=args.lang))
            print()
        return 0

    if args.command == "queue":
        queue = Queue(args.state)
        if args.queue_command == "add":
            added = queue.add(args.titles)
            print(f"Queued {len(added)} new title(s); skipped {len(args.titles) - len(added)} duplicate(s).")
        elif args.queue_command == "next":
            for title in queue.next_batch(args.size):
                print(title)
        elif args.queue_command == "done":
            moved = queue.mark_done(args.titles)
            print(f"Marked {len(moved)} title(s) done.")
        elif args.queue_command == "list":
            print("Queued:")
            for title in queue.state["queued"]:
                print(f"  - {title}")
            print("Done:")
            for title in queue.state["done"]:
                print(f"  - {title}")
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
