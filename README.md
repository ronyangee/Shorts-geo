# Atlas Shorts v2 — 한국어 에디토리얼 지도 다큐멘터리 쇼츠 엔진

위성·지형 지도 위에 **깨끗한 상단 화면 + 3중 일치 훅 배너·논쟁 CTA, Gmarket Sans Bold 중앙 대형 키워드 강조 자막, 관절이 살아 움직이는 2D 카툰 캐릭터·행진 군중, 고지도 시대 전환, 카토그램/3D 막대 시각화, GIPHY·Vlipsy 실제 리액션 밈 + 밈 전용 효과음(왓?!·붹?!·박수·Vine Boom), Gemini 3.8 TTS 커스텀 보이스 & 로열티 프리 BGM**을 결합해 고조회수 9:16 세로 쇼츠(`1080×1920`, **30~60초**, **60MB 이하**)를 제작하는 파이프라인입니다.

> **공통 스타일 기준 문서 (SSOT)**: 모든 시각·레이아웃·밈 규칙은 [`docs/STYLE_GUIDE.md`](docs/STYLE_GUIDE.md)를 단일 기준으로 따르며, 에피소드별 테마 차이는 프로젝트별 `style_overrides`로 분리 관리합니다.
>
> **6개 오픈소스 레퍼런스 통합 + YouTube Shorts 알고리즘/수익화 마스터 가이드 반영**:
> `ozguryrr-design/map-shorts` · `LazyMapLayers` · `Manim` · `Revideo` · `short-video-maker` · `exdzy/agent-memes`

---

## 빠른 시작

```bash
# 1) 의존성 설치 (Ubuntu/Debian 기준)
sudo apt-get install -y ffmpeg libcairo2-dev pkg-config fonts-noto-cjk
pip install -r requirements.txt

# 2) (선택) Gemini 3.8 Flash TTS 커스텀 보이스 디자인 (.env에 GEMINI_API_KEY 설정, 커밋 금지)
python3 make.py voice list
python3 make.py voice design my_host --prompt "A young Korean man in his mid-20s..." --preview preview.wav

# 3) 새 v2 프로젝트 생성 (+ metadata.json & assets/memes/) 및 30~60초 TTS + 단어 타임스탬프 추출
python3 make.py new my_story --text-str "아니, 호주 땅의 3분의 1이 진짜 독립에 찬성했는데..."
python3 make.py tts my_story --engine gemini

# 4) 실제 리액션 밈 검색 · 3컷 시각 프리뷰 · 다운로드 (GIPHY_API_KEY 또는 VLIPSY_API_KEY를 .env에 설정)
python3 make.py meme doctor --online
python3 make.py meme search "mind blown reaction" --limit 6
python3 make.py meme preview giphy:<ID>
python3 make.py meme fetch my_story giphy:<ID> --name mind_blown

# 5) 렌더링 전 3초 만에 컨택트 시트 시각 검수 (필수!)
python3 make.py sheet korea_population_cartogram --every 2.0

# 6) 최종 1080x1920 30fps MP4 + SFX + 밈 효과음 + BGM + credits.txt + 7항목 출고 검수
python3 make.py final korea_population_cartogram
```

---

## 프로젝트 구조

```
Shorts-geo/
├── README.md                    # 프로젝트 안내
├── AGENTS.md                    # AI 에이전트 작업 규약 (STYLE_GUIDE.md 단일 기준 참조)
├── SKILL.md                     # 엔드-투-엔드 쇼츠 제작 스킬 지침
├── make.py                      # 통합 CLI (new, voice, tts, align, words, find, meme, check, sheet, stills, render, final, credits)
├── docs/
│   ├── STYLE_GUIDE.md           # ★ 공통 스타일 단일 기준 문서 (SSOT) + 프로젝트별 오버라이드 규약
│   ├── HOOKS_RETENTION.md       # 조회수 중심 3중 훅, 6대 템플릿, 30~60초 구조, 수익화·정책 가이드
│   ├── METHODOLOGY.md           # 6개 레포 통합 방법론 & 7단계 워크플로
│   ├── ARCHITECTURE.md          # 12레이어 합성 아키텍처 & 30~60초/60MB 가드레일
│   └── RECIPES.md               # 내레이션 비트 → 시각/밈/애니메이션 레시피 사전
├── engine/
│   ├── brand.py                 # 브랜드 컬러 토큰, 훅 배너, 논쟁 CTA 카드 (+ 프로젝트 오버라이드용 선택 크롬)
│   ├── typography.py            # Gmarket Sans Bold 중앙 대형 자막 + 키워드 강조 + 탄성 팝인 + 일시 연도 헤더
│   ├── sprites.py               # 관절 보행·행진·만세·충격·분노 캐릭터, 소품, 3D 기둥
│   ├── cartogram.py             # 연속 면적 카토그램 (Dougenik–Chrisman–Niemeyer)
│   ├── camera.py                # van Wijk–Nuij 비행, 휘프-팬, 줌 펀치, 충격 쉐이크, 핸드헬드 호흡
│   ├── memes.py                 # GIPHY API + Vlipsy/agent-memes 브릿지, PiP/Cut 합성, .meme.json 크레딧 & Reused Content 가드
│   ├── audio.py                 # 촉각 SFX + 밈 전용 효과음(왓?!·붹?!·박수·Vine Boom·핵경보) + 로열티프리 BGM 믹서
│   ├── gemini_tts.py            # Gemini 3.8 Flash TTS 커스텀 보이스 디자인 & faster-whisper 정렬
│   ├── infographics.py / canvas.py / geo.py / tiles.py / globe.py / transitions.py / timing.py / render.py
├── assets/
│   ├── fonts/                   # GmarketSansTTF (Bold/Medium/Light) + 공식 라이선스 안내
│   ├── sfx/memes/               # 밈 전용 보컬 스팅 효과음 (what, bwek, heol 등)
│   └── music/                   # YouTube Audio Library 로열티 프리 BGM (0% Content ID 위험)
├── data/geo/                    # 오프라인 Natural Earth 국가/주(Admin1)/한국어 지명 DB
├── projects/
│   ├── wa_secession_1933/       # Ep.1: 1933 서호주 분리독립 실화 (고지도 테마 오버라이드)
│   ├── korea_population_cartogram/ # Ep.2: 한국 인구 카토그램 (연속 카토그램 + GIPHY 밈)
│   └── nuclear_top5_2026/       # Ep.3: 2026 핵탄두 서열 TOP 5 (다크 레이더 + 3D 기둥 + GIPHY 밈/효과음)
└── tests/                       # 엔진·브랜드·밈·효과음·정책 QA 단위 테스트
```

---

## 문서 바로가기

- [조회수 훅 · 리텐션 · 정책 가이드 (docs/HOOKS_RETENTION.md)](docs/HOOKS_RETENTION.md)
- [스타일 가이드 v2 (docs/STYLE_GUIDE.md)](docs/STYLE_GUIDE.md)
- [방법론 v2 (docs/METHODOLOGY.md)](docs/METHODOLOGY.md)
- [아키텍처 v2 (docs/ARCHITECTURE.md)](docs/ARCHITECTURE.md)
- [시각 연출 레시피 v2 (docs/RECIPES.md)](docs/RECIPES.md)
- [AI 에이전트 제작 스킬 (SKILL.md)](SKILL.md)
