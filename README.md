# MinerU Skill

A Claude Code / Antigravity skill that converts **PDF, HTML, PNG, JPG, and Office documents** into clean Markdown (`.md`) using the globally installed **MinerU 4.x** CLI.

## Features

- **Automatic daemon management**: Checks `mineru server status` and runs `mineru server start` automatically before parsing.
- **Full-document PDF conversion**: Passes `--pages all` by default (avoiding MinerU's default 10-page limit).
- **Clean Markdown output**: Passes `--no-marker` and strips residual `<a id="html-..."></a>` / `page-` / `doc-` anchor tags unless `--keep-anchors` is specified.
- **Engine & tier guardrails**: Distinguishes text-layer PDFs (`--tier flash` works locally) from images / scanned PDFs (requires local `managed` OCR/VLM engine or `--remote` API key) and blocks invalid `--tier flash` image runs.

## Prerequisites

Install MinerU globally (Python 3.12 recommended via `uv`):

```bash
uv tool install --python 3.12 mineru
```

For OCR/VLM parsing of **images (`.png`, `.jpg`)** and **scanned PDFs**, configure either:

- **Local managed engine (offline)**:
  ```bash
  mineru server start
  mineru config set parse_server.local.mode managed
  mineru-models-download --tier standard
  ```
- **Remote `mineru.net` API**:
  ```bash
  mineru server start
  mineru config set parse_server.remote.api_key <YOUR_API_KEY>
  ```

## Install This Skill

Via `skills` CLI:

```bash
npx skills add ChenNachuan/mineru-skill -g --yes
```

Or clone directly into your skills directory:

```bash
git clone https://github.com/ChenNachuan/mineru-skill.git ~/.claude/skills/mineru
```

## CLI Wrapper Usage

```bash
# HTML to clean Markdown
python3 scripts/convert_to_md.py input.html -o output.md

# Full text-layer PDF (when no local OCR engine is configured)
python3 scripts/convert_to_md.py report.pdf -o report.md --tier flash

# Scanned PDF or image via remote service
python3 scripts/convert_to_md.py slide.png -o slide.md --remote
```

## Repository Structure

```text
.
├── SKILL.md                   # Skill definition, rules, and workflow
├── README.md                  # Project documentation
├── scripts/
│   └── convert_to_md.py       # Deterministic MinerU CLI wrapper
├── references/
│   └── mineru-cli.md          # MinerU 4.x flags, tier matrix, and troubleshooting
└── evals/
    ├── triggers.json          # Positive, near-miss, and holdout trigger evals
    └── scenarios/             # Behavioral eval scenarios
```
