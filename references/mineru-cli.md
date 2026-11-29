# MinerU 4.x CLI & Engine Reference

## Common `mineru parse` Options

| Option | Purpose | Default / Note |
|---|---|---|
| `-o, --output <path>` | Output Markdown file path | Auto-creates parent directories |
| `--pages, -p <str>` | PDF page range (e.g. `'1-5,8'`, `'r3-r1'`, `'all'`) | Defaults to first 10 pages; pass `all` for full PDF |
| `--tier <tier>` | Parsing tier: `flash`, `basic`, `standard`, `advanced` | `standard` |
| `--remote` | Use `https://mineru.net/api` remote parsing service | Requires `parse_server.remote.api_key` |
| `--no-marker` | Omit MinerU document structure markers | Recommended for clean Markdown |
| `--force` | Ignore cache and re-parse | Useful after changing tier or config |
| `--wait <int>` | Max seconds to wait for parsing | `mineru parse` default `60` (`convert_to_md.py` defaults to `120`) |

## Engine & Tier Matrix

| Input Type | Local Default (no OCR engine) | Local Managed (`parse_server.local.mode=managed`) | Remote (`--remote`) |
|---|---|---|---|
| `.html` / `.htm` | Works directly | Works | Works |
| Text-layer `.pdf` | Works with `--tier flash` (text-only) | Works (`basic` / `standard` / `advanced`) | Works |
| Scanned `.pdf` | Fails (requires OCR/VLM engine) | Works (`standard` / `advanced`) | Works |
| `.png` / `.jpg` / images | Fails (`flash` cannot OCR images) | Works (`standard` / `advanced`) | Works |

## Enabling Local or Remote OCR/VLM Engines

### Option A: Local managed engine (offline)
```bash
mineru server start
mineru config set parse_server.local.mode managed
mineru-models-download --tier standard
```

### Option B: Remote `mineru.net` API
```bash
mineru server start
mineru config set parse_server.remote.api_key <YOUR_API_KEY>
mineru parse input.pdf --pages all --remote -o output.md --no-marker
```

## Troubleshooting

- **`错误: 本地 mineru 服务未运行。请先运行 'mineru server start'。`**: Start the local daemon with `mineru server start` (or use `scripts/convert_to_md.py`).
- **`operation not permitted: mineru`**: Re-run with `BypassSandbox: true`; `~/.local/bin/mineru` and daemon sockets sit outside the workspace sandbox.
- **`No basic, standard, or advanced engine available`**: Neither local `managed` parse-server nor remote API key is configured. Use `--tier flash` for text-layer PDFs, or configure Option A / Option B above for images and scanned PDFs.
- **Leading `<a id="html-..."></a>` in output**: `mineru parse --no-marker` still emits anchor tags on HTML inputs; `scripts/convert_to_md.py` strips them automatically unless `--keep-anchors` is passed.
