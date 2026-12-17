<!-- last-reviewed: 2026-12-16 -->
# linkblog-commons

A small Python library and CLI for home-lab blog projects. It takes one link post and writes a Hugo content file and an Atom feed. See `docs/CONTRACT.md` for the design rules and `README.md` for use. Python imports it, and non-Python callers (a Hugo pre-build script) use the CLI.

## What is built

- `record.py`: `LinkPost`, the one record. It checks the URL, the timestamp and the tags when you build it.
- `render.py`: `hugo_render` writes one Markdown file with front matter.
- `feed.py`: `generate_feed` writes an Atom feed that holds only link posts.
- `cli.py`: the `render` and `feed` commands. Each prints one JSON line.

The first consumer is `pres-ber-blog`. The record is a real design decision: keep the schema in `docs/CONTRACT.md` and change it with care, because consumers pin this repo by git SHA.

## How it differs from its siblings

`scraper-commons` holds scraping logic, `api-clients-commons` holds credentialed API clients and `feed-commons` polls an incoming feed. This repo only produces outgoing content. It never fetches anything. The sibling repos never import each other, and a future reachability check here would be a plain `requests` call.

## Remotes

`origin` is the GitHub repo `preston-bernstein/linkblog-commons`. The repo is public.

## Secret scan

Run `scripts/install-hooks.sh` once per clone. It points git at `.githooks/`. The pre-commit hook runs the gates, which include a gitleaks scan. The pre-push hook scans the commits you push. Both fail closed when `gitleaks` is missing. The rules are in `.gitleaks.toml`.
