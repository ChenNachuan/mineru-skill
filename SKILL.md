---
name: mineru
description: >-
  Converts PDF, HTML, PNG, JPG, and Office documents to clean Markdown using the
  globally installed MinerU CLI. Use when the user asks to convert PDF/HTML/PNG/JPG
  or scanned documents into Markdown (.md), extract text/tables/formulas with
  MinerU, or troubleshoot mineru server/tier/page-limit errors (e.g., "本地
  mineru 服务未运行", "No basic, standard, or advanced engine available"). Does NOT
  convert Markdown into other formats (PDF/HTML/DOCX) or perform pure image
  generation/editing.
---

# MinerU Document-to-Markdown

Treat the directory containing this `SKILL.md` as `<skill-base>`.

## Rules

- **Run `mineru` outside the workspace sandbox**: `~/.local/bin/mineru` and the local `mineru server` daemon live outside the workspace sandbox and fail with `operation not permitted` inside it (in sandboxed runners, pass `BypassSandbox: true`).
- **Ensure `mineru server` is running**: `mineru parse` fails if the local daemon is stopped. Use `<skill-base>/scripts/convert_to_md.py` (which checks and starts `mineru server` automatically) or run `mineru server start` first.
- **Pass `--pages all` for full PDFs**: `mineru parse` defaults to `--pages` first 10 pages only. Always pass `--pages all` unless the user explicitly asks for a page subset.
- **Match `--tier` to input format and engine availability**:
  - `.html` / `.htm` / text-based Office files: default `mineru parse` works locally without an OCR/VLM engine.
  - Text-layer `.pdf`: if no local `managed` parse-server or `--remote` API key is configured, use `--tier flash` for local text extraction; otherwise use `standard` (default) or `--remote`.
  - `.png` / `.jpg` / `.jpeg` / scanned `.pdf`: requires `basic`, `standard`, or `advanced` (via local `managed` parse-server + `mineru-models-download`, or `--remote` + `mineru.net` API key). Do NOT silently fall back to `--tier flash` for images because `flash` is text-only and cannot OCR images.
- **Clean Markdown output**: Always pass `--no-marker` to omit MinerU structure markers, and strip residual `<a id="html-..."></a>` anchor tags unless the user asks to keep anchors.

## Workflow

- [ ] Identify input file path(s), file extension(s), desired output `.md` path, and any page range or tier preference.
- [ ] Run `<skill-base>/scripts/convert_to_md.py <input> -o <output.md>` outside the sandbox (e.g., `BypassSandbox: true`; add `--pages <range>` if not `all`, `--tier <tier>` if needed, `--remote` if using cloud parsing).
- [ ] If the script reports `No basic, standard, or advanced engine available`:
  - For text-layer PDFs, retry with `--tier flash` if text-only extraction is acceptable.
  - For PNG/JPG/scanned PDFs, inform the user that an OCR/VLM engine is required and show how to enable local `managed` mode or `--remote` (see `<skill-base>/references/mineru-cli.md`).
- [ ] Verify the generated `.md` file exists and is non-empty, then report the clickable `file://` path and any caveats (e.g., page range, tier used).

## Index

- `<skill-base>/scripts/convert_to_md.py` — Deterministic wrapper that ensures `mineru server` is running, invokes `mineru parse --pages all --no-marker`, and cleans residual anchor tags.
- `<skill-base>/references/mineru-cli.md` — MinerU 4.x CLI flags, tier/engine matrix, model download, and troubleshooting reference.
