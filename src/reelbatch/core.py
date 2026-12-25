"""Core logic for ReelBatch: captions, hashtags, posting plans, and a queue.

ReelBatch helps short-video creators who publish in batches. It turns a list
of video ideas into copy-paste-ready captions with exactly five hashtags, a
day-by-day posting plan, and a small persistent queue that never repeats a
title that was already used.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in",
    "into", "is", "it", "of", "on", "or", "the", "to", "vs", "with",
}

DEFAULT_TAGS = ["Shorts", "Reels", "ViralVideo", "CreatorLife", "DailyPost"]

HOOK_TEMPLATES = [
    "Wait for the end",
    "Nobody expected this",
    "Watch till the last second",
    "This went wrong fast",
    "The ending is the best part",
]

CAPTION_TEMPLATES_EN = [
    "{title} — and the ending is everything. Would you post this?",
    "POV: {title}. Tell me this is not relatable.",
    "{title}. Save this for your next scroll break.",
    "Day made: {title}. Who else needed this today?",
]

CAPTION_TEMPLATES_HINGLISH = [
    "{title} — end tak dekho, maza aa jayega. Kaisa laga?",
    "{title}. Ye wala toh replay pakka hai!",
    "Aaj ka best moment: {title}. Tumhare saath bhi hota hai kya?",
    "{title} — bade bhai ki entry hi alag hai. Comment karo!",
]


@dataclass
class Idea:
    """One short-video idea."""

    title: str
    niche: str = ""
    keywords: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict) -> "Idea":
        return cls(
            title=str(data["title"]).strip(),
            niche=str(data.get("niche", "")).strip(),
            keywords=[str(k).strip() for k in data.get("keywords", []) if str(k).strip()],
        )


def slugify(text: str) -> str:
    """Return a lowercase, hyphenated slug for a title."""
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "untitled"


def _tag_word(word: str) -> str:
    parts = re.split(r"[^A-Za-z0-9]+", word)
    return "".join(p[:1].upper() + p[1:] for p in parts if p)


def hashtags(idea: Idea, count: int = 5) -> list[str]:
    """Return exactly ``count`` hashtags for an idea.

    Tags come from the niche first, then explicit keywords, then meaningful
    title words, and finally a small set of generic creator tags so the
    result always has the requested length without duplicates.
    """
    candidates: list[str] = []
    if idea.niche:
        candidates.append(_tag_word(idea.niche))
    candidates.extend(_tag_word(k) for k in idea.keywords)
    candidates.extend(
        _tag_word(w) for w in idea.title.split() if w.lower() not in STOPWORDS
    )
    candidates.extend(DEFAULT_TAGS)

    seen: set[str] = set()
    result: list[str] = []
    for tag in candidates:
        key = tag.lower()
        if tag and key not in seen:
            seen.add(key)
            result.append("#" + tag)
        if len(result) == count:
            break
    return result


def hook(index: int) -> str:
    """Return a rotating on-screen hook for the idea at ``index``."""
    return HOOK_TEMPLATES[index % len(HOOK_TEMPLATES)]


def caption(idea: Idea, index: int = 0, lang: str = "en") -> str:
    """Return a copy-paste caption with exactly five hashtags."""
    templates = CAPTION_TEMPLATES_HINGLISH if lang == "hinglish" else CAPTION_TEMPLATES_EN
    text = templates[index % len(templates)].format(title=idea.title)
    return f"{text}\n{' '.join(hashtags(idea))}"


def load_ideas(path: str | Path) -> list[Idea]:
    """Load ideas from a JSON file: a list of objects with a ``title``."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("ideas file must contain a JSON list")
    return [Idea.from_dict(item) for item in data]


def posting_plan(
    ideas: list[Idea],
    per_day: int = 5,
    start: date | None = None,
    lang: str = "en",
) -> str:
    """Render a Markdown posting plan, ``per_day`` videos per day."""
    if per_day < 1:
        raise ValueError("per_day must be at least 1")
    start = start or date.today()
    lines = ["# Posting plan", ""]
    for offset in range(0, len(ideas), per_day):
        day = start + timedelta(days=offset // per_day)
        lines.append(f"## {day.isoformat()}")
        lines.append("")
        for i, idea in enumerate(ideas[offset : offset + per_day], start=offset):
            lines.append(f"### {i + 1}. {idea.title}")
            lines.append(f"On-screen hook: {hook(i)}")
            lines.append(caption(idea, index=i, lang=lang))
            lines.append(f"File: {day.isoformat()}-{i + 1}-{slugify(idea.title)}.mp4")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


class Queue:
    """A tiny JSON-backed queue that refuses to repeat a title.

    State shape: ``{"queued": [title, ...], "done": [title, ...]}``.
    Titles are compared case-insensitively with whitespace collapsed.
    """

    def __init__(self, path: str | Path):
        self.path = Path(path)
        if self.path.exists():
            self.state = json.loads(self.path.read_text(encoding="utf-8"))
        else:
            self.state = {"queued": [], "done": []}

    @staticmethod
    def _key(title: str) -> str:
        return re.sub(r"\s+", " ", title.strip().lower())

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(self.state, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    def add(self, titles: list[str]) -> list[str]:
        """Queue new titles, skipping anything queued or already done."""
        known = {self._key(t) for t in self.state["queued"] + self.state["done"]}
        added = []
        for title in titles:
            title = title.strip()
            if title and self._key(title) not in known:
                known.add(self._key(title))
                self.state["queued"].append(title)
                added.append(title)
        if added:
            self._save()
        return added

    def next_batch(self, size: int = 5) -> list[str]:
        """Return the next ``size`` queued titles without removing them."""
        return list(self.state["queued"][:size])

    def mark_done(self, titles: list[str]) -> list[str]:
        """Move titles from queued to done. Returns the titles moved."""
        wanted = {self._key(t) for t in titles}
        moved = [t for t in self.state["queued"] if self._key(t) in wanted]
        self.state["queued"] = [t for t in self.state["queued"] if self._key(t) not in wanted]
        self.state["done"].extend(moved)
        if moved:
            self._save()
        return moved
