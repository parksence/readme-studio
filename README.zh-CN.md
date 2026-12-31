<p align="center">
  <img src="assets/before-after.svg" alt="readme-studio：GitHub README 改造前后对比" width="100%">
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="https://parksence.github.io/readme-studio/">Website</a>
</p>

`readme-studio` 是一个支持 Claude Code、Antigravity、OpenCode、Codex 的多智能体技能与零依赖 Python CLI，用于给 GitHub README 打分、清除 AI 套话、生成无需外链托管的纯 SVG 动态终端演示，以及输出 Show HN / Reddit / X 发布文案。

## 安装

```bash
# Claude Code
claude plugin install readme-studio --marketplace parksence/readme-studio

# Antigravity / Codex / OpenCode (Agent Skills)
npx skills add parksence/readme-studio
```

## 常用命令

```bash
python3 scripts/studio.py audit /path/to/repo
python3 scripts/studio.py demo /path/to/repo --out assets/demo.svg
python3 scripts/studio.py before-after /path/to/repo --out assets/before-after.svg
python3 scripts/studio.py launch-kit /path/to/repo --out LAUNCH_KIT.md
```

## 开源协议
MIT
