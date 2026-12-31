---
name: readme-studio
description: Audit any GitHub repository README and upgrade it into a visual-first, GitHub Trending-ready page with an animated terminal SVG demo, Before/After visual, comparison table, zero AI-slop copy, multilingual support, and a ready-to-post Show HN / Reddit / X launch kit. Works in Claude Code, Google Antigravity, OpenCode, and Codex.
---

# readme-studio

Transform a wall-of-text GitHub README into a high-conversion, 3-second visual landing page grounded strictly in verified repository facts.

## When to use
- Preparing an open-source repository for launch on GitHub, Hacker News (Show HN), Reddit, X, or Product Hunt.
- Auditing an existing `README.md` for AI-slop clichés, missing above-the-fold visuals, or installation friction.
- Generating lightweight, pure-SVG animated terminal demos (`assets/demo.svg`) and Before/After cards that render natively on GitHub without external video hosting.

## Procedure

1. **Audit first (facts only)**
   Run the bundled zero-dependency analyzer against the target repository:
   ```bash
   python3 scripts/studio.py audit /path/to/repo
   ```
   Inspect the score (0-100), detected install command, AI-slop hits, privacy scan, and concrete checklist gaps. Never invent benchmarks, star counts, or features that are not in the repository.

2. **Generate native GitHub visuals**
   - Generate an animated SVG terminal demo using real commands from the repository:
     ```bash
     python3 scripts/studio.py demo /path/to/repo --out assets/demo.svg
     ```
   - Generate a Before/After visual card when showcasing a transformation:
     ```bash
     python3 scripts/studio.py before-after /path/to/repo --out assets/before-after.svg
     ```

3. **Rewrite README following the 3-Second Rule**
   - Top 15 lines: Hero visual or animated SVG demo, one crisp value-proposition sentence, minimal flat badges, and optional language links (`README.ko.md`, `README.ja.md`, `README.zh-CN.md`).
   - Top 60 lines: A copy-pasteable one-line install block and a concise comparison table (`Alternative vs This tool`) showing concrete trade-offs.
   - Strip all AI-slop marketing words (`revolutionary`, `seamlessly`, `game-changer`, `delve`, `cutting-edge`, `unleash`, `supercharge`). Use concrete numbers, exact commands, and honest limitations.

4. **Generate the 24-hour launch kit**
   ```bash
   python3 scripts/studio.py launch-kit /path/to/repo --out LAUNCH_KIT.md
   ```
   Review the Show HN title (dry and factual), Reddit story post, and X thread. Never auto-spam communities; let the maintainer review and post during peak US morning hours (08:00-10:00 EST).

5. **Re-audit to confirm >= 90/100 and zero privacy leaks**
   Re-run `python3 scripts/studio.py audit /path/to/repo` and verify `privacy_leaks: 0` and `slop_hits: 0`.
