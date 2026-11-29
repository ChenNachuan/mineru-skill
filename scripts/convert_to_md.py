#!/usr/bin/env python3
"""Deterministic wrapper around the MinerU CLI for converting documents to clean Markdown."""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ANCHOR_LINE_RE = re.compile(r'^(?:<a\s+id="(?:html|page|doc)-[^"]*"\s*></a>\s*\n?)+', re.MULTILINE)
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff", ".tif"}


def find_mineru() -> str:
    """Locate the mineru executable in PATH or ~/.local/bin."""
    found = shutil.which("mineru")
    if found:
        return found
    fallback = Path.home() / ".local" / "bin" / "mineru"
    if fallback.is_file() and os.access(fallback, os.X_OK):
        return str(fallback)
    raise FileNotFoundError("mineru executable not found in PATH or ~/.local/bin/mineru")


def ensure_server_running(mineru_bin: str) -> None:
    """Check `mineru server status` and start the local server if it is not running."""
    status = subprocess.run(
        [mineru_bin, "server", "status"],
        capture_output=True,
        text=True,
    )
    if status.returncode == 0:
        return
    start = subprocess.run(
        [mineru_bin, "server", "start"],
        capture_output=True,
        text=True,
    )
    if start.returncode != 0:
        detail = (start.stderr or start.stdout).strip()
        raise RuntimeError(f"Failed to start mineru server: {detail}")


def clean_markdown_anchors(md_path: Path) -> bool:
    """Strip MinerU's residual <a id="..."></a> anchor tags from the generated Markdown."""
    text = md_path.read_text(encoding="utf-8")
    cleaned = ANCHOR_LINE_RE.sub("", text).lstrip("\n")
    if cleaned != text:
        md_path.write_text(cleaned, encoding="utf-8")
        return True
    return False


def build_parse_cmd(mineru_bin: str, args: argparse.Namespace, output_path: Path) -> list[str]:
    """Build the `mineru parse` command line."""
    cmd = [mineru_bin, "parse", str(args.input), "-o", str(output_path)]
    if not args.keep_markers:
        cmd.append("--no-marker")
    if args.input.suffix.lower() == ".pdf":
        cmd.extend(["--pages", args.pages])
    if args.tier:
        cmd.extend(["--tier", args.tier])
    if args.remote:
        cmd.append("--remote")
    if args.force:
        cmd.append("--force")
    if args.wait is not None:
        cmd.extend(["--wait", str(args.wait)])
    return cmd


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert PDF, HTML, PNG, JPG, or Office files to clean Markdown using MinerU."
    )
    parser.add_argument("input", type=Path, help="Input document path (.pdf, .html, .png, .jpg, etc.)")
    parser.add_argument("-o", "--output", type=Path, default=None, help="Output .md path (default: <input_stem>.md)")
    parser.add_argument("--pages", default="all", help="PDF page range (default: all)")
    parser.add_argument(
        "--tier",
        choices=["flash", "basic", "standard", "advanced"],
        default=None,
        help="MinerU parsing tier",
    )
    parser.add_argument("--remote", action="store_true", help="Use mineru.net remote parsing service")
    parser.add_argument("--force", action="store_true", help="Force re-parse, ignoring cache")
    parser.add_argument("--wait", type=int, default=120, help="Max seconds to wait for parsing (default: 120)")
    parser.add_argument("--keep-anchors", action="store_true", help="Keep residual <a id='...'></a> anchor tags")
    parser.add_argument("--keep-markers", action="store_true", help="Keep MinerU document structure markers")
    args = parser.parse_args()

    if not args.input.is_file():
        print(f"Error: input file not found: {args.input}", file=sys.stderr)
        return 2

    if args.input.suffix.lower() in IMAGE_EXTS and args.tier == "flash":
        print("Error: --tier flash is text-only and cannot OCR image files.", file=sys.stderr)
        return 2

    output_path = args.output or args.input.with_suffix(".md")
    if output_path.resolve() == args.input.resolve():
        print(f"Error: output path must differ from input path: {output_path}", file=sys.stderr)
        return 2
    output_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        mineru_bin = find_mineru()
        ensure_server_running(mineru_bin)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    cmd = build_parse_cmd(mineru_bin, args, output_path)
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        err = (res.stderr or res.stdout).strip()
        print(f"Error running mineru parse (exit {res.returncode}):\n{err}", file=sys.stderr)
        if "No basic, standard, or advanced engine available" in err:
            print(
                "\nHint: Configure local managed engine (`mineru config set parse_server.local.mode managed` "
                "+ `mineru-models-download`), set a remote key (`mineru config set parse_server.remote.api_key <KEY>` "
                "and pass `--remote`), or pass `--tier flash` for text-layer PDFs only.",
                file=sys.stderr,
            )
        return res.returncode

    if not output_path.is_file() or output_path.stat().st_size == 0:
        print(f"Error: expected non-empty output file at {output_path}", file=sys.stderr)
        return 1

    stripped = False
    if not args.keep_anchors:
        stripped = clean_markdown_anchors(output_path)

    print(f"OK: wrote {output_path} ({output_path.stat().st_size} bytes, anchors_stripped={stripped})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
