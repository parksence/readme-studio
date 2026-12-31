<p align="center">
  <img src="assets/before-after.svg" alt="readme-studio: GitHub README の Before/After 改善" width="100%">
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="https://parksence.github.io/readme-studio/">Website</a>
</p>

`readme-studio` は、テキストだけの GitHub README を監査し、AI 特有の誇張表現を除去して、GitHub 上でそのまま再生できる純粋 SVG アニメーションデモと Show HN / Reddit / X 向けローンチ草案を生成するマルチエージェントスキル＆ゼロ依存 CLI です。

## インストール

```bash
# Claude Code
claude plugin install readme-studio --marketplace parksence/readme-studio

# Antigravity / Codex / OpenCode (Agent Skills)
npx skills add parksence/readme-studio
```

## 主なコマンド

```bash
python3 scripts/studio.py audit /path/to/repo
python3 scripts/studio.py demo /path/to/repo --out assets/demo.svg
python3 scripts/studio.py before-after /path/to/repo --out assets/before-after.svg
python3 scripts/studio.py launch-kit /path/to/repo --out LAUNCH_KIT.md
```

## ライセンス
MIT
