# ReelBatch

Batch planning tools for short-video creators who publish every day.

If you make Reels, Shorts, or TikToks in batches — five videos today, five
tomorrow — ReelBatch turns your idea list into copy-paste-ready captions with
exactly five hashtags, a day-by-day posting plan, and a queue that refuses to
repeat a title you already used.

No dependencies. Python 3.10+.

## Quick start

```bash
git clone https://github.com/<your-username>/reelbatch.git
cd reelbatch
pip install -e .
```

Create an ideas file:

```json
[
  {"title": "The Wiggling Tail Pot", "niche": "Golden Retriever",
   "keywords": ["funny puppy", "dog rescue"]},
  {"title": "The Bubble Sneeze", "niche": "Golden Retriever",
   "keywords": ["bubble puppy", "puppy sneeze"]}
]
```

Make a posting plan (5 videos per day by default):

```bash
reelbatch plan examples/ideas.json --start 2026-12-26 --lang hinglish --out plan.md
```

Just captions:

```bash
reelbatch captions examples/ideas.json --lang hinglish
```

## The no-repeat queue

Keep a running queue of ideas so a later batch never repeats an earlier one:

```bash
reelbatch queue add "The Roomba Rodeo" "The Mirror Puppy" "The Giant Plush"
reelbatch queue next --size 5
reelbatch queue done "The Roomba Rodeo"
reelbatch queue list
```

Adding a title that is already queued or done is skipped, case-insensitively.

## Features

- Exactly five unique hashtags per video, from niche, keywords, and title
- Rotating on-screen hooks and caption templates (English and Hinglish)
- Markdown posting plan grouped by day, with a suggested filename per video
- Persistent JSON queue with duplicate protection
- Zero dependencies; works offline

## Development

```bash
python -m unittest discover -s tests -v
```

## Contributing

Issues and pull requests are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).
Good first contributions: new caption templates, new languages, CSV input,
and exporters for other schedulers.

## License

MIT — see [LICENSE](LICENSE).
