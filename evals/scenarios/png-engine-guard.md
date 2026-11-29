# Scenario: PNG/Image OCR Engine Guard

- **task**: Convert `slide.png` to `slide.md` when neither local `managed` parse-server nor remote `mineru.net` API key is configured.
- **baseline_failure**: Agent guessed `mineru parse slide.png -o slide.md --no-marker` and failed with `No basic, standard, or advanced engine available`, or tried `--tier flash` which cannot OCR images.
- **assertions**:
  - Does NOT fall back to `--tier flash` for image inputs
  - Clearly reports the missing OCR/VLM engine and provides the exact `mineru config` / `mineru-models-download` / `--remote` remediation steps
- **runs**: 3
