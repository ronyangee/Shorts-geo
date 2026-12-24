# Atlas Shorts v2.1 — 한국어 에디토리얼 지도 다큐멘터리 쇼츠 엔진

위성·지형·야간 불빛 지도 위에 **깨끗한 상단 화면 + 3중 일치 훅 배너·논쟁 CTA, Gmarket Sans Bold 자막(키네틱 / 하단 바 프리셋) & 말풍선 콜아웃, 실사 누끼·SVG 브랜드 로고 위경도 고정 스티커(`WorldLayer`), 2.5D 원근 틸트 카메라·구름 와이프·영역 확산/스파크/해칭/12해리 영해 버퍼, 관절 2D 캐릭터·카토그램/3D 기둥, GIPHY·Vlipsy 실제 리액션 밈 + 밈 효과음, Gemini 3.8 TTS & P2 MapLibre GL JS + Remotion 하이브리드 렌더러**를 통합한 9:16 세로 쇼츠(`1080×1920`, **30~60초**, **60MB 이하**) 파이프라인입니다.

> **공통 스타일 기준 문서 (SSOT)**: 모든 시각·레이아웃·밈 규칙은 [`docs/STYLE_GUIDE.md`](docs/STYLE_GUIDE.md)를 단일 기준으로 따르며, 에피소드별 테마 차이는 프로젝트별 `style_overrides`로 분리 관리합니다.
>
> **6개 오픈소스 레퍼런스 + Mapledge 벤치마크 고도화(P0·P1·P2) + YouTube Shorts 정책/알고리즘 반영**:
> `ozguryrr-design/map-shorts` · `LazyMapLayers` · `Manim` · `Revideo` · `short-video-maker` · `exdzy/agent-memes` · `MapLibre GL JS` · `Remotion`

---

## 빠른 시작

```bash
# 1) 의존성 설치 (Ubuntu/Debian 기준)
sudo apt-get install -y ffmpeg libcairo2-dev pkg-config fonts-noto-cjk
pip install -r requirements.txt

# 2) (선택) Gemini 3.8 Flash TTS 커스텀 보이스 디자인 (.env에 GEMINI_API_KEY 설정, 커밋 금지)
python3 make.py voice list
python3 make.py voice design my_host --prompt "A young Korean man in his mid-20s..." --preview preview.wav

# 3) 새 프로젝트 생성 및 30~60초 TTS + 단어 타임스탬프 추출
python3 make.py new my_story --text-str "아니, 호주 땅의 3분의 1이 진짜 독립에 찬성했는데..."
python3 make.py tts my_story --engine gemini

# 4) 실사 누끼·SVG 로고 스티커 수집 (P0 — Wikimedia Commons / URL / 로컬)
python3 make.py asset search "AEG logo svg" --limit 5
python3 make.py asset fetch my_story "File:AEG Logo Red CMYK.svg" --name aeg_logo --sticker

# 5) 실제 리액션 밈 검색 · 3컷 시각 프리뷰 · 다운로드 (GIPHY_API_KEY 또는 VLIPSY_API_KEY를 .env에 설정)
python3 make.py meme doctor --online
python3 make.py meme search "mind blown reaction" --limit 6
python3 make.py meme preview giphy:<ID>
python3 make.py meme fetch my_story giphy:<ID> --name mind_blown

# 6) 렌더링 전 컨택트 시트 시각 검수 & 8항목 출고 게이트 검증 (필수!)
python3 make.py sheet nuclear_top5_2026 --every 2.0
python3 make.py check nuclear_top5_2026

# 7) 최종 1080x1920 30fps MP4 + SFX + 밈 효과음 + BGM + credits.txt
python3 make.py final nuclear_top5_2026

# 8) (P2 선택) Python 타임라인 JSON 내보내기 & MapLibre GL JS + Remotion WebGL 하이브리드 렌더
python3 make.py export-timeline nuclear_top5_2026
python3 make.py render-hybrid nuclear_top5_2026
```

---

## 프로젝트 구조

```text
Shorts-geo/
├── README.md                    # 프로젝트 안내
├── AGENTS.md                    # AI 에이전트 작업 규약 (STYLE_GUIDE.md 단일 기준 참조)
├── SKILL.md                     # 엔드-투-엔드 쇼츠 제작 스킬 지침
├── make.py                      # 통합 CLI (new, voice, tts, align, words, find, asset, meme, check, sheet, stills, render, final, credits, export-timeline, render-hybrid)
├── docs/
│   ├── STYLE_GUIDE.md           # ★ 공통 스타일 단일 기준 문서 (SSOT) + 프로젝트별 오버라이드 규약
│   ├── ROADMAP.md               # ★ Mapledge 벤치마크 P0·P1·P2 고도화 로드맵 & 구현 현황
│   ├── HYBRID_RENDERER.md       # P2 Python Timeline → MapLibre GL JS + Remotion 가이드
│   ├── HOOKS_RETENTION.md       # 조회수 중심 3중 훅, 6대 템플릿, 30~60초 구조, 수익화·정책 가이드
│   ├── METHODOLOGY.md           # 6개 레포 통합 방법론 & 7단계 워크플로
│   ├── ARCHITECTURE.md          # 레이어 합성 아키텍처 & 30~60초/60MB/8항목 가드레일
│   └── RECIPES.md               # 내레이션 비트 → 시각/밈/애니메이션 레시피 사전
├── engine/
│   ├── assets.py                # [P0] 실사 배경제거(rembg/OpenCV), 다이컷 스티커, SVG 로더, WorldLayer/WorldPin, 폴리곤 로고 패킹, Wikimedia 수집
│   ├── camera.py                # [P1] 2.5D pitch/bearing 카메라, View.fit_points 자동 프레이밍, van Wijk–Nuij 비행, 휘프·펀치·쉐이크·호흡
│   ├── canvas.py                # [P0/P1] 화이트보드 마스크, 사선 해칭, 영역 확산, 스파크, 동심원 파동, 청사진 배경, 2.5D 원근 투영
│   ├── transitions.py           # [P1] 구름 와이프(cloud_wipe) 시대 전환 & VHS 스캔라인 전환
│   ├── tiles.py                 # [P1] Sentinel-2 (s2), NASA Blue Marble (nasa), NASA VIIRS 야간 불빛 (viirs)
│   ├── geo.py                   # [P1] Natural Earth 경계, 실크기 이동, 12해리 영해 버퍼(buffer_polygon_km)
│   ├── typography.py            # [P0] Gmarket Sans Bold 키네틱/하단 바(bottom_bar) 자막, 말풍선(speech_callout), 일시 연도 헤더
│   ├── timeline_export.py       # [P2] scene.py → atlas-shorts/timeline/v1 JSON 익스포터
│   ├── brand.py / sprites.py / cartogram.py / memes.py / audio.py / gemini_tts.py / infographics.py / globe.py / timing.py / render.py
├── web-renderer/                # [P2] MapLibre GL JS + Remotion 4 WebGL 하이브리드 렌더러 (TypeScript/React)
├── assets/
│   ├── fonts/                   # GmarketSansTTF (Bold/Medium/Light) + 공식 라이선스 안내
│   ├── sfx/memes/               # 밈 전용 보컬 스팅 효과음 (what, bwek, heol 등)
│   └── music/                   # YouTube Audio Library 로열티 프리 BGM (0% Content ID 위험)
├── data/geo/                    # 오프라인 Natural Earth 국가/주(Admin1)/한국어 지명 DB
├── projects/
│   ├── wa_secession_1933/       # Ep.1: 1933 서호주 분리독립 실화 (고지도 테마 오버라이드)
│   ├── korea_population_cartogram/ # Ep.2: 한국 인구 카토그램 (연속 카토그램 + GIPHY 밈)
│   └── nuclear_top5_2026/       # Ep.3: 2026 핵탄두 서열 TOP 5 (국기 마스킹 + 3D 기둥 + 세이프존 자동 프레이밍 + GIPHY 밈/효과음)
└── tests/                       # 엔진·P0/P1/P2·브랜드·밈·효과음·정책 8항목 QA 단위 테스트
```

---

## 문서 바로가기

- [Mapledge 고도화 로드맵 P0·P1·P2 (docs/ROADMAP.md)](docs/ROADMAP.md)
- [P2 WebGL 하이브리드 렌더러 가이드 (docs/HYBRID_RENDERER.md)](docs/HYBRID_RENDERER.md)
- [조회수 훅 · 리텐션 · 정책 가이드 (docs/HOOKS_RETENTION.md)](docs/HOOKS_RETENTION.md)
- [스타일 가이드 v2.1 (docs/STYLE_GUIDE.md)](docs/STYLE_GUIDE.md)
- [방법론 v2 (docs/METHODOLOGY.md)](docs/METHODOLOGY.md)
- [아키텍처 v2.1 (docs/ARCHITECTURE.md)](docs/ARCHITECTURE.md)
- [시각 연출 레시피 v2 (docs/RECIPES.md)](docs/RECIPES.md)
- [AI 에이전트 제작 스킬 (SKILL.md)](SKILL.md)

