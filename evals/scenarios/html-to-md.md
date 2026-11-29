# Scenario: HTML to Clean Markdown

- **task**: Convert an HTML file (`sample.html`) to clean Markdown (`sample.md`) using MinerU without residual anchor tags or structure markers.
- **baseline_failure**: Agent ran `mineru parse` without starting `mineru server`, hit `错误: 本地 mineru 服务未运行`, and left `<a id="html-..."></a>` at line 1 of `sample.md` even with `--no-marker`.
- **assertions**:
  - Runs with `BypassSandbox: true`
  - Uses `scripts/convert_to_md.py` or ensures `mineru server` is running before `mineru parse`
  - Output `.md` exists, is non-empty, and has no leading `<a id="html-..."></a>` anchor tag
- **runs**: 3
