# Contributing to ReelBatch

Thanks for helping! ReelBatch is small on purpose: zero dependencies, plain
Python, and every feature should help a creator publish the next batch faster.

## Getting started

```bash
git clone https://github.com/<your-username>/reelbatch.git
cd reelbatch
pip install -e .
python -m unittest discover -s tests -v
```

## Good first contributions

- New caption or hook templates, especially in other languages
- CSV or plain-text ideas input alongside JSON
- Exporters (CSV, Notion, Google Sheets) for the posting plan
- Better hashtag strategies for specific niches

## Pull requests

- Keep the zero-dependency rule.
- Add or update tests for behavior changes.
- One feature or fix per pull request, with a short description of why.
