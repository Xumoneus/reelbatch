import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from reelbatch.core import Idea, Queue, caption, hashtags, posting_plan, slugify


class TestHashtags(unittest.TestCase):
    def test_exactly_five_and_unique(self):
        idea = Idea("The Wiggling Tail Pot", niche="Golden Retriever",
                    keywords=["funny puppy", "dog rescue"])
        tags = hashtags(idea)
        self.assertEqual(len(tags), 5)
        self.assertEqual(len({t.lower() for t in tags}), 5)
        self.assertEqual(tags[0], "#GoldenRetriever")

    def test_fills_up_when_title_is_short(self):
        self.assertEqual(len(hashtags(Idea("Wow"))), 5)


class TestCaption(unittest.TestCase):
    def test_caption_has_five_hashtags(self):
        text = caption(Idea("Bubble Sneeze", niche="Golden Retriever"))
        self.assertEqual(text.count("#"), 5)

    def test_hinglish_caption(self):
        text = caption(Idea("Bubble Sneeze"), lang="hinglish")
        self.assertIn("dekho", text)


class TestPlan(unittest.TestCase):
    def test_plan_groups_by_day(self):
        ideas = [Idea(f"Video {i}") for i in range(1, 8)]
        plan = posting_plan(ideas, per_day=5, start=date(2026, 12, 26))
        self.assertIn("## 2026-12-26", plan)
        self.assertIn("## 2026-12-27", plan)
        self.assertIn("2026-12-26-1-video-1.mp4", plan)


class TestQueue(unittest.TestCase):
    def test_no_repeats_across_queued_and_done(self):
        with tempfile.TemporaryDirectory() as tmp:
            queue = Queue(Path(tmp) / "queue.json")
            self.assertEqual(queue.add(["Alpha", "Beta"]), ["Alpha", "Beta"])
            self.assertEqual(queue.add(["alpha", "Gamma"]), ["Gamma"])
            self.assertEqual(queue.next_batch(2), ["Alpha", "Beta"])
            self.assertEqual(queue.mark_done(["Alpha"]), ["Alpha"])
            self.assertEqual(queue.add(["Alpha"]), [])
            # State survives a reload.
            reloaded = Queue(Path(tmp) / "queue.json")
            self.assertEqual(reloaded.state["done"], ["Alpha"])


class TestSlugify(unittest.TestCase):
    def test_slugify(self):
        self.assertEqual(slugify("Santa's Cookies!"), "santa-s-cookies")
        self.assertEqual(slugify("!!!"), "untitled")


if __name__ == "__main__":
    unittest.main()
