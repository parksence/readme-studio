<p align="center">
  <img src="assets/before-after.svg" alt="readme-studio: GitHub README Before/After 변환" width="100%">
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="https://parksence.github.io/readme-studio/">웹사이트</a> ·
  <a href="#설치">설치</a>
</p>

`readme-studio`는 텍스트만 빼곡한 GitHub README를 점검하고, AI 티 나는 상투 표현을 제거하며, GitHub에서 바로 재생되는 순수 SVG 애니메이션 터미널 데모와 런칭 초안(Show HN·Reddit·X)을 만들어 주는 멀티 에이전트 스킬 및 무의존성 CLI입니다.

## 설치

### Claude Code
```bash
claude plugin install readme-studio --marketplace parksence/readme-studio
```

### Antigravity · Codex · OpenCode (Agent Skills)
```bash
npx skills add parksence/readme-studio
```

또는 별도 설치 없이 포함된 Python CLI를 바로 실행할 수 있습니다.

```bash
git clone https://github.com/parksence/readme-studio.git
python3 readme-studio/scripts/studio.py audit /path/to/your-repo
```

## 데모

<p align="center">
  <img src="assets/demo.svg" alt="readme-studio 터미널 데모" width="100%">
</p>

## 주요 기능

| 명령어 | 역할 |
|---|---|
| `audit` (100점 채점) | 상단 시각 요소 누락, 설치 명령어 위치, AI 상투 표현, 비교표 유무, 로컬 경로(`/Users/...`)·토큰 유출 검사 |
| `demo` (`assets/demo.svg`) | 외부 영상 호스팅 없이 GitHub README 안에서 바로 재생되는 순수 SVG 애니메이션 터미널 데모 생성 |
| `before-after` | README 최상단용 Before/After 비교 카드 SVG 생성 |
| `launch-kit` | Show HN·Reddit·X(트위터) 24시간 집중 런칭용 영문 초안 생성 |

## 사용법

```bash
python3 scripts/studio.py audit ../lan-llm
python3 scripts/studio.py demo ../lan-llm --out ../lan-llm/assets/demo.svg
python3 scripts/studio.py before-after ../lan-llm --out assets/before-after.svg
python3 scripts/studio.py launch-kit ../lan-llm --out LAUNCH_KIT.md
```

## 실제 적용 사례
[parksence/lan-llm](https://github.com/parksence/lan-llm) 저장소에 직접 적용해 README 점수 100/100(AI 슬롭 0건, 프라이버시 유출 0건)과 애니메이션 터미널 데모를 생성했습니다.

## 라이선스
MIT
