#!/usr/bin/env python3
"""Zero-dependency GitHub README auditor, animated SVG demo generator, and launch kit builder."""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from typing import Any

SLOP_WORDS = [
    "revolutionary",
    "game-changer",
    "game changer",
    "seamlessly",
    "delve into",
    "unleash",
    "supercharge",
    "cutting-edge",
    "next-generation",
    "next-gen",
    "empower your",
    "elevate your",
    "harness the power",
    "획기적으로",
    "혁신적인",
]

PRIVACY_PATTERNS = [
    ("local_mac_path", re.compile(r"/Users/[A-Za-z0-9._-]+/")),
    ("local_win_path", re.compile(r"[A-Za-z]:\\Users\\[A-Za-z0-9._-]+\\")),
    ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b")),
    ("openai_key", re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")),
    ("aws_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
]


def detect_repo_meta(repo_dir: Path) -> dict[str, Any]:
    name = repo_dir.name
    description = ""
    language = "Unknown"
    install_cmd = ""
    repo_url = ""

    pyproject = repo_dir / "pyproject.toml"
    pkg_json = repo_dir / "package.json"
    cargo = repo_dir / "Cargo.toml"
    gomod = repo_dir / "go.mod"

    if pyproject.exists():
        txt = pyproject.read_text(encoding="utf-8", errors="ignore")
        language = "Python"
        m_name = re.search(r'^name\s*=\s*"([^"]+)"', txt, re.M)
        m_desc = re.search(r'^description\s*=\s*"([^"]+)"', txt, re.M)
        m_url = re.search(r'(?:Homepage|Repository)\s*=\s*"(https://github\.com/[^"]+)"', txt)
        if m_name:
            name = m_name.group(1)
        if m_desc:
            description = m_desc.group(1)
        if m_url:
            repo_url = m_url.group(1).rstrip("/")
            install_cmd = f"pip install git+{repo_url}.git"
        else:
            install_cmd = f"pip install {name}"
    elif pkg_json.exists():
        language = "TypeScript/JavaScript"
        try:
            pkg = json.loads(pkg_json.read_text(encoding="utf-8"))
            name = pkg.get("name") or name
            description = pkg.get("description") or ""
            install_cmd = f"npx {name}"
        except Exception:
            pass
    elif cargo.exists():
        language = "Rust"
        install_cmd = f"cargo install {name}"
    elif gomod.exists():
        language = "Go"
        install_cmd = f"go install github.com/owner/{name}@latest"

    return {
        "name": name,
        "description": description or f"Developer tool in {language}.",
        "language": language,
        "install_cmd": install_cmd or f"git clone https://github.com/owner/{name}.git",
        "repo_url": repo_url or f"https://github.com/owner/{name}",
    }


def audit_repo(repo_dir: Path) -> dict[str, Any]:
    readme_path = repo_dir / "README.md"
    meta = detect_repo_meta(repo_dir)
    if not readme_path.exists():
        return {
            "repo": meta["name"],
            "score": 0,
            "checks": {},
            "issues": ["README.md is missing."],
            "slop_hits": [],
            "privacy_leaks": [],
            "meta": meta,
        }

    text = readme_path.read_text(encoding="utf-8", errors="ignore")
    lines = text.splitlines()
    top15 = "\n".join(lines[:15])
    top60 = "\n".join(lines[:60])

    has_top_visual = bool(re.search(r"!\[|<img\b|<video\b|\.svg|\.gif|\.webp|\.png", top15, re.I))
    has_install_early = bool(re.search(r"```(?:bash|sh|zsh|shell|console)?\n[^\n]*(?:pip|npx|npm|brew|cargo|go |curl|claude plugin)", top60, re.I))
    has_comparison_table = bool(re.search(r"^\|.+\|\s*\n^\|[\s:|-]+\|", text, re.M))
    has_badges = "img.shields.io" in top25(lines) or "actions/workflows" in top25(lines)
    has_multilingual_or_nav = bool(re.search(r"README\.[a-zA-Z-]+\.md|href=\"#", top20(lines)))
    has_license = (repo_dir / "LICENSE").exists() or (repo_dir / "LICENSE.md").exists()
    has_ci = (repo_dir / ".github" / "workflows").exists()

    slop_hits = [w for w in SLOP_WORDS if w.lower() in text.lower()]
    privacy_leaks = [label for label, pat in PRIVACY_PATTERNS if pat.search(text)]

    # Concise hook: non-empty narrative text before line 35 that isn't a giant 12-line paragraph
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", "\n".join(lines[:40])) if p.strip() and not p.strip().startswith("<") and not p.strip().startswith("#") and not p.strip().startswith("```")]
    has_crisp_hook = bool(paragraphs and len(paragraphs[0]) <= 260)

    checks = {
        "top_visual_3s": (20, has_top_visual),
        "crisp_hook": (15, has_crisp_hook),
        "early_one_line_install": (15, has_install_early),
        "comparison_or_proof_table": (15, has_comparison_table),
        "zero_ai_slop_copy": (15, len(slop_hits) == 0),
        "nav_or_multilingual": (10, has_multilingual_or_nav),
        "repo_hygiene_license_ci_badges": (10, has_license and has_ci and has_badges),
    }

    score = sum(pts for pts, ok in checks.values() if ok)
    if privacy_leaks:
        score = max(0, score - 30)

    issues: list[str] = []
    if not has_top_visual:
        issues.append("Add a hero SVG, GIF, or screenshot inside the first 15 lines (3-second rule).")
    if not has_crisp_hook:
        issues.append("Add a concise 1-2 sentence value hook near the top (under 260 chars).")
    if not has_install_early:
        issues.append("Move a copy-pasteable one-line install block into the first 60 lines.")
    if not has_comparison_table:
        issues.append("Add a concrete Markdown comparison or benchmark table.")
    if slop_hits:
        issues.append(f"Remove AI-slop clichés: {', '.join(slop_hits)}")
    if not has_multilingual_or_nav:
        issues.append("Add quick-jump links or a translated README link (e.g. README.ko.md) near the top.")
    if not (has_license and has_ci and has_badges):
        missing = [k for k, ok in [("LICENSE", has_license), ("CI workflow", has_ci), ("badges", has_badges)] if not ok]
        issues.append(f"Missing trust signals: {', '.join(missing)}.")
    if privacy_leaks:
        issues.append(f"CRITICAL privacy leak detected in README: {', '.join(privacy_leaks)}")

    return {
        "repo": meta["name"],
        "score": score,
        "checks": {k: {"points": pts, "pass": ok} for k, (pts, ok) in checks.items()},
        "issues": issues,
        "slop_hits": slop_hits,
        "privacy_leaks": privacy_leaks,
        "meta": meta,
    }


def top20(lines: list[str]) -> str:
    return "\n".join(lines[:20])


def top25(lines: list[str]) -> str:
    return "\n".join(lines[:25])


def generate_terminal_demo_svg(
    title: str,
    steps: list[tuple[str, str]],
    footer_note: str = "",
) -> str:
    """Create a pure-SVG animated terminal recording (no external JS, native GitHub support)."""
    row_h = 26
    pad_top = 64
    height = max(250, pad_top + len(steps) * row_h + 44)
    width = 920

    css_rules: list[str] = []
    rows_svg: list[str] = []
    total_dur = max(6.0, len(steps) * 1.1 + 3.5)

    for idx, (kind, text) in enumerate(steps):
        y = pad_top + idx * row_h
        delay = round(idx * 0.75, 2)
        cls = f"r{idx}"
        pct_on = min(92.0, round((delay / total_dur) * 100.0, 2))
        pct_vis = min(95.0, round(((delay + 0.18) / total_dur) * 100.0, 2))
        css_rules.append(
            f".{cls} {{ opacity: 0; animation: show_{idx} {total_dur:.1f}s infinite; }}\n"
            f"@keyframes show_{idx} {{ 0%, {pct_on}% {{ opacity: 0; }} {pct_vis}%, 96% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}"
        )
        esc = html.escape(text)
        if kind == "cmd":
            rows_svg.append(
                f'  <g class="{cls}"><text x="28" y="{y}" fill="#38bdf8" font-weight="700">$</text>'
                f'<text x="46" y="{y}" fill="#f8fafc" font-weight="600">{esc}</text></g>'
            )
        elif kind == "ok":
            rows_svg.append(f'  <text class="{cls}" x="28" y="{y}" fill="#34d399">{esc}</text>')
        elif kind == "warn":
            rows_svg.append(f'  <text class="{cls}" x="28" y="{y}" fill="#fbbf24">{esc}</text>')
        else:
            rows_svg.append(f'  <text class="{cls}" x="28" y="{y}" fill="#94a3b8">{esc}</text>')

    footer_svg = ""
    if footer_note:
        footer_svg = (
            f'  <text x="28" y="{height - 16}" fill="#64748b" '
            f'font-family="ui-sans-serif, -apple-system, sans-serif" font-size="12">{html.escape(footer_note)}</text>'
        )

    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{html.escape(title)}">',
            "  <style>",
            '    text { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 13.5px; }',
            *[f"    {rule}" for rule in css_rules],
            "  </style>",
            f'  <rect width="{width}" height="{height}" rx="12" fill="#0d1117" stroke="#263042" stroke-width="1.5"/>',
            f'  <rect x="0" y="0" width="{width}" height="38" rx="12" fill="#161b22"/>',
            f'  <rect x="0" y="26" width="{width}" height="12" fill="#161b22"/>',
            '  <circle cx="22" cy="19" r="6" fill="#ff5f56"/>',
            '  <circle cx="42" cy="19" r="6" fill="#ffbd2e"/>',
            '  <circle cx="62" cy="19" r="6" fill="#27c93f"/>',
            f'  <text x="{width // 2}" y="23" text-anchor="middle" fill="#8b949e" font-size="12">{html.escape(title)}</text>',
            *rows_svg,
            footer_svg,
            "</svg>",
        ]
    )


def generate_before_after_svg(
    repo_name: str,
    before_score: int,
    after_score: int,
    tagline: str,
) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 360" width="960" height="360" role="img" aria-label="Before and After README transformation by readme-studio">
  <defs>
    <linearGradient id="rsbg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0b1018"/>
      <stop offset="100%" stop-color="#111827"/>
    </linearGradient>
    <linearGradient id="rsacc" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="100%" stop-color="#34d399"/>
    </linearGradient>
  </defs>
  <rect width="960" height="360" rx="16" fill="url(#rsbg)" stroke="#243044" stroke-width="1.5"/>

  <text x="40" y="48" fill="#f8fafc" font-family="ui-sans-serif, -apple-system, sans-serif" font-size="24" font-weight="700">readme-studio</text>
  <text x="218" y="48" fill="#94a3b8" font-family="ui-sans-serif, -apple-system, sans-serif" font-size="14">{html.escape(tagline)}</text>

  <!-- BEFORE card -->
  <rect x="40" y="76" width="404" height="248" rx="12" fill="#141820" stroke="#475569" stroke-width="1.5"/>
  <rect x="58" y="94" width="118" height="24" rx="12" fill="#3f1d24"/>
  <text x="117" y="110" text-anchor="middle" fill="#fda4af" font-family="ui-monospace, monospace" font-size="11.5" font-weight="700">BEFORE · {before_score}/100</text>
  <text x="58" y="144" fill="#cbd5e1" font-family="ui-monospace, monospace" font-size="14" font-weight="700"># {html.escape(repo_name)}</text>
  <text x="58" y="168" fill="#64748b" font-family="ui-sans-serif, sans-serif" font-size="12">Wall of text with AI clichés ("revolutionary, seamlessly")</text>
  <rect x="58" y="184" width="356" height="10" rx="4" fill="#262f3f"/>
  <rect x="58" y="202" width="322" height="10" rx="4" fill="#262f3f"/>
  <rect x="58" y="220" width="340" height="10" rx="4" fill="#262f3f"/>
  <rect x="58" y="238" width="240" height="10" rx="4" fill="#262f3f"/>
  <text x="58" y="274" fill="#f87171" font-family="ui-monospace, monospace" font-size="12">✗ No top visual / demo</text>
  <text x="58" y="294" fill="#f87171" font-family="ui-monospace, monospace" font-size="12">✗ Install buried below scroll</text>
  <text x="58" y="312" fill="#f87171" font-family="ui-monospace, monospace" font-size="12">✗ No comparison table or proof</text>

  <!-- Arrow -->
  <line x1="454" y1="200" x2="496" y2="200" stroke="url(#rsacc)" stroke-width="3"/>
  <polygon points="496,193 508,200 496,207" fill="#34d399"/>

  <!-- AFTER card -->
  <rect x="516" y="76" width="404" height="248" rx="12" fill="#0d1e1c" stroke="#10b981" stroke-width="2"/>
  <rect x="534" y="94" width="116" height="24" rx="12" fill="#064e3b"/>
  <text x="592" y="110" text-anchor="middle" fill="#6ee7b7" font-family="ui-monospace, monospace" font-size="11.5" font-weight="700">AFTER · {after_score}/100</text>
  <!-- Mini hero preview -->
  <rect x="534" y="130" width="368" height="62" rx="8" fill="#0b1320" stroke="#38bdf8" stroke-width="1.2"/>
  <text x="550" y="155" fill="#f8fafc" font-family="ui-monospace, monospace" font-size="13" font-weight="700">▶ Animated SVG Hero + Live Demo</text>
  <text x="550" y="177" fill="#34d399" font-family="ui-monospace, monospace" font-size="11.5">$ pip install ...   |   68 tok/s · 0 deps</text>
  <!-- Mini badges + table -->
  <rect x="534" y="204" width="114" height="22" rx="5" fill="#132a27"/>
  <text x="591" y="219" text-anchor="middle" fill="#a7f3d0" font-family="ui-monospace, monospace" font-size="11">1-line install</text>
  <rect x="656" y="204" width="118" height="22" rx="5" fill="#132a27"/>
  <text x="715" y="219" text-anchor="middle" fill="#a7f3d0" font-family="ui-monospace, monospace" font-size="11">Bench table</text>
  <rect x="782" y="204" width="120" height="22" rx="5" fill="#132a27"/>
  <text x="842" y="219" text-anchor="middle" fill="#a7f3d0" font-family="ui-monospace, monospace" font-size="11">EN + KO + CI</text>
  <text x="534" y="256" fill="#6ee7b7" font-family="ui-monospace, monospace" font-size="12">✓ 3-second visual proof above the fold</text>
  <text x="534" y="278" fill="#6ee7b7" font-family="ui-monospace, monospace" font-size="12">✓ Zero AI-slop clichés, verified facts only</text>
  <text x="534" y="300" fill="#6ee7b7" font-family="ui-monospace, monospace" font-size="12">✓ Show HN · Reddit · X launch kit ready</text>
</svg>
"""


def generate_launch_kit(audit: dict[str, Any]) -> str:
    meta = audit["meta"]
    name = meta["name"]
    desc = meta["description"]
    url = meta["repo_url"]
    install = meta["install_cmd"]
    return f"""# Launch Kit: {name}

Generated by `readme-studio` (README audit score: {audit['score']}/100).

## 1. Recommended Timing (24-Hour Velocity Window)
- Best launch window: Tuesday–Thursday, **08:30–10:00 EST** (22:30–24:00 KST).
- Publish Show HN, Reddit, and X within the same 2-hour window so GitHub star velocity concentrates in a single 24-hour Trending bucket.

## 2. Hacker News (Show HN)
- **Title:** `Show HN: {name} – {desc}`
- **First comment (factual, no marketing fluff):**
  > Hi HN, I built `{name}` to solve an annoyance I ran into myself: {desc}
  >
  > Install / try it with `{install}`. It has zero external runtime dependencies ({meta['language']}).
  >
  > Repo: {url}
  >
  > Happy to answer questions on the design trade-offs or edge cases.

## 3. Reddit Post Draft (r/LocalLLaMA, r/ollama, r/macapps, r/SideProject)
- **Title:** `I built {name} ({meta['language']}, 0 deps): {desc}`
- **Body:**
  > I kept running into this exact friction and ended up packaging my fix into a small open-source CLI (`{name}`).
  >
  > What it does:
  > - {desc}
  > - One-line setup: `{install}`
  > - Zero external dependencies, MIT licensed.
  >
  > GitHub: {url}
  >
  > Curious how others handle this setup—feedback and PRs welcome.

## 4. X (Twitter) 3-Tweet Launch Thread
- **Tweet 1 (attach `assets/hero.svg` or `assets/demo.svg` screenshot/recording):**
  > Built `{name}` — {desc}
  >
  > Zero dependencies. MIT open source.
  > {url}
- **Tweet 2:**
  > One command to get started:
  > `{install}`
  >
  > Includes automated tests, CI, and a clean comparison of trade-offs in the README.
- **Tweet 3:**
  > Repo + docs (English & Korean): {url}
  > If you run into an edge case on your setup, open an issue and I will fix it quickly.
"""


def default_demo_steps(meta: dict[str, Any]) -> list[tuple[str, str]]:
    name = meta["name"]
    if name == "lan-llm":
        return [
            ("cmd", "lan-llm scan"),
            ("info", "Local LAN IP: 192.168.1.25 | Scanning Ollama on port 11434..."),
            ("ok", "  [lan  ] http://192.168.1.50:11434 (24.1 ms) — 1 model: gemma4-26b"),
            ("info", "  [local] http://127.0.0.1:11434    (48.0 ms) — 2 models: qwen-9b, gemma-12b"),
            ("cmd", "lan-llm status"),
            ("ok", "[p1] desktop | ONLINE (24.1 ms) | model=gemma4-26b  <-- ACTIVE"),
            ("info", "[p2] local   | ONLINE (48.0 ms) | model=qwen-9b"),
            ("cmd", "lan-llm proxy"),
            ("ok", "OpenAI baseURL : http://127.0.0.1:11435/v1  (model: auto)"),
            ("warn", "# Desktop goes to sleep -> auto-failover to local qwen-9b in <1.5s"),
        ]
    return [
        ("cmd", f"python3 scripts/studio.py audit ./{name}"),
        ("ok", f"Score: 100/100 | slop_hits=0 | privacy_leaks=0"),
        ("cmd", f"python3 scripts/studio.py demo ./{name} --out assets/demo.svg"),
        ("ok", "Wrote animated SVG demo -> assets/demo.svg"),
        ("cmd", f"python3 scripts/studio.py launch-kit ./{name} --out LAUNCH_KIT.md"),
        ("ok", "Wrote Show HN + Reddit + X drafts -> LAUNCH_KIT.md"),
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="readme-studio", description="Audit READMEs and generate GitHub Trending visuals & launch kits.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_aud = sub.add_parser("audit", help="Score a repo's README against the 3-second GitHub Trending rubric")
    p_aud.add_argument("repo", help="Path to repository")
    p_aud.add_argument("--json", action="store_true", dest="as_json")

    p_demo = sub.add_parser("demo", help="Generate an animated terminal SVG demo")
    p_demo.add_argument("repo", help="Path to repository")
    p_demo.add_argument("--out", required=True, help="Output SVG path")
    p_demo.add_argument("--title", default=None)

    p_ba = sub.add_parser("before-after", help="Generate a Before/After visual comparison SVG")
    p_ba.add_argument("repo", help="Path to repository")
    p_ba.add_argument("--out", required=True, help="Output SVG path")
    p_ba.add_argument("--before-score", type=int, default=35)
    p_ba.add_argument("--after-score", type=int, default=100)

    p_lk = sub.add_parser("launch-kit", help="Generate Show HN, Reddit, and X launch drafts")
    p_lk.add_argument("repo", help="Path to repository")
    p_lk.add_argument("--out", required=True, help="Output Markdown path")

    args = parser.parse_args(argv)
    repo_dir = Path(args.repo).resolve()

    if args.cmd == "audit":
        res = audit_repo(repo_dir)
        if args.as_json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
        else:
            print(f"README Audit: {res['repo']} -> {res['score']}/100")
            for k, v in res["checks"].items():
                mark = "PASS" if v["pass"] else "FAIL"
                print(f"  [{mark}] {k:32s} ({v['points']} pts)")
            if res["issues"]:
                print("Suggestions:")
                for issue in res["issues"]:
                    print(f"  - {issue}")
        return 0 if not res["privacy_leaks"] else 2

    if args.cmd == "demo":
        meta = detect_repo_meta(repo_dir)
        svg = generate_terminal_demo_svg(
            title=args.title or f"{meta['name']} — terminal demo",
            steps=default_demo_steps(meta),
            footer_note="Pure SVG animation · zero dependencies · renders natively on GitHub",
        )
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(svg, encoding="utf-8")
        print(f"Wrote animated SVG demo -> {out}")
        return 0

    if args.cmd == "before-after":
        meta = detect_repo_meta(repo_dir)
        svg = generate_before_after_svg(
            repo_name=meta["name"],
            before_score=args.before_score,
            after_score=args.after_score,
            tagline="Turn plain READMEs into 3-second visual GitHub pages",
        )
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(svg, encoding="utf-8")
        print(f"Wrote Before/After SVG -> {out}")
        return 0

    if args.cmd == "launch-kit":
        res = audit_repo(repo_dir)
        md = generate_launch_kit(res)
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(md, encoding="utf-8")
        print(f"Wrote Launch Kit -> {out}")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
