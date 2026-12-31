# Contributing to readme-studio

Contributions that improve audit accuracy, SVG visual quality, or agent skill compatibility are welcome.

## Rules
1. Zero external runtime dependencies in `scripts/studio.py`.
2. Run tests and self-audit before opening a PR:
   ```bash
   python3 -m unittest discover -s tests -v
   python3 scripts/studio.py audit .
   ```
3. Never introduce AI-slop clichés, fabricated benchmarks, or private paths.
