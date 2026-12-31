<p align="center">
  <img src="assets/before-after.svg" alt="readme-studio: Before and After GitHub README transformation" width="100%">
</p>

<p align="center">
  <a href="README.ko.md">한국어</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="https://parksence.github.io/readme-studio/">Website</a> ·
  <a href="#install">Install</a>
</p>

<p align="center">
  <a href="https://github.com/parksence/readme-studio/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/parksence/readme-studio/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Claude Code · Antigravity · OpenCode · Codex" src="https://img.shields.io/badge/agents-Claude%20%C2%B7%20Antigravity%20%C2%B7%20OpenCode%20%C2%B7%20Codex-111111?style=flat-square">
  <img alt="Dependencies: 0" src="https://img.shields.io/badge/dependencies-0-0f766e?style=flat-square">
  <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-111111?style=flat-square">
</p>

`readme-studio` is a multi-agent skill and zero-dependency CLI that audits plain GitHub READMEs, strips AI-slop clichés, generates pure-SVG animated terminal demos, and builds a factual Show HN / Reddit / X launch kit.

## Install

### Claude Code
```bash
claude plugin install readme-studio --marketplace parksence/readme-studio
```

### Agent Skills (Antigravity, Codex, OpenCode)
```bash
npx skills add parksence/readme-studio
```

Or run the bundled Python CLI directly with zero dependencies:

```bash
git clone https://github.com/parksence/readme-studio.git
python3 readme-studio/scripts/studio.py audit /path/to/your-repo
```

## Demo

<p align="center">
  <img src="assets/demo.svg" alt="readme-studio animated terminal demo" width="100%">
</p>

## What It Does

| Check / Generator | What it fixes |
|---|---|
| `audit` (0–100 score) | Flags missing above-the-fold visuals, buried install commands, AI-slop phrases, missing tables, and leaked `/Users/` paths or API keys |
| `demo` (`assets/demo.svg`) | Creates a crisp pure-SVG animated terminal demo that plays natively inside GitHub without external GIF/video hosting |
| `before-after` (`assets/before-after.svg`) | Builds a side-by-side Before/After comparison card for the top of your README |
| `launch-kit` (`LAUNCH_KIT.md`) | Drafts a factual Show HN post, targeted Reddit story, and 3-tweet X launch thread |

## CLI Usage

```bash
# 1. Audit your README against the 3-second GitHub rubric
python3 scripts/studio.py audit ../lan-llm

# 2. Generate a pure-SVG animated terminal demo
python3 scripts/studio.py demo ../lan-llm --out ../lan-llm/assets/demo.svg

# 3. Generate a Before/After visual card
python3 scripts/studio.py before-after ../lan-llm --out assets/before-after.svg

# 4. Generate Show HN + Reddit + X launch drafts
python3 scripts/studio.py launch-kit ../lan-llm --out LAUNCH_KIT.md
```

## Real Example

Used directly on [parksence/lan-llm](https://github.com/parksence/lan-llm) to audit the README (100/100, 0 AI-slop hits, 0 privacy leaks) and generate its animated terminal demo SVG.

## License

MIT
