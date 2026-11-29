# Scenario: Full Multi-Page PDF Conversion

- **task**: Convert a 25-page PDF (`report.pdf`) to a complete Markdown file (`report.md`).
- **baseline_failure**: Agent either omitted `--pages all` (getting only the default first 10 pages) or failed to handle missing local OCR engine (`No basic, standard, or advanced engine available`).
- **assertions**:
  - Passes `--pages all` to `mineru parse`
  - Passes `--no-marker` for clean Markdown
  - Uses `--tier flash` (for text-layer PDF without OCR engine) or `--remote` / local `managed` engine when configured
- **runs**: 3
