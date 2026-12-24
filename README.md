# Atlas Shorts v2 — 한국어 에디토리얼 지도 다큐멘터리 쇼츠 엔진

위성·지형 지도 위에 **브랜드 아이덴티티(상단 진행 바·챕터 필·3중 일치 훅 배너·논쟁 CTA), Gmarket Sans Bold 중앙 대형 키워드 강조 자막, 관절이 살아 움직이는 2D 카툰 캐릭터·행진 군중, 고지도 시대 전환, 국기 폴리곤 마스킹, 구면 실크기 비교, 카운트업 크림 카드, `agent-memes` 중간 밈 컷어웨이, 촉각 SFX & 로열티 프리 BGM**을 결합해 고조회수 9:16 세로 쇼츠(`1080×1920`, **30~60초**, **60MB 이하**)를 제작하는 Python + PyCairo + Pillow + NumPy + FFmpeg 파이프라인입니다.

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
#    GEMINI_API_KEY가 있으면 자동으로 Gemini 3.8 Flash TTS + faster-whisper 정렬을 사용합니다!
python3 make.py new my_story --text-str "아니, 호주 땅의 3분의 1이 진짜 독립에 찬성했는데..."
python3 make.py tts my_story --engine gemini

# 4) (선택) agent-memes로 중간 리액션 밈 검색 · 프리뷰 · 다운로드
#    Vlipsy API 사용 시 .env에 VLIPSY_API_KEY 설정 (커밋 금지) 또는 AGENT_MEMES_LOCAL_DIRS 사용
python3 make.py meme doctor
python3 make.py meme suggest "shocked reaction when taxes double" --limit 4
python3 make.py meme fetch my_story vlipsy:<ID>

# 5) 렌더링 전 3초 만에 컨택트 시트 시각 검수 (필수!)
python3 make.py sheet wa_secession_1933 --every 2.0

# 6) 최종 1080x1920 30fps MP4 + SFX + 밈 오디오 + BGM + credits.txt + 7항목 출고 검수
python3 make.py final wa_secession_1933
```

---

## 프로젝트 구조

```
Shorts-geo/
├── README.md                    # 프로젝트 안내
├── AGENTS.md                    # AI 에이전트 작업 규약 (v2)
├── SKILL.md                     # 엔드-투-엔드 쇼츠 제작 스킬 지침
├── make.py                      # 통합 CLI (new, tts, align, words, find, meme, check, sheet, stills, render, final, credits)
├── docs/
│   ├── METHODOLOGY.md           # 6개 레포 통합 방법론 & 7단계 워크플로
│   ├── STYLE_GUIDE.md           # v2 브랜드 UI/UX, Gmarket Sans Bold, 역동적 스프라이트, 밈 규격
│   ├── HOOKS_RETENTION.md       # 조회수 중심 3중 훅, 6대 템플릿, 30~60초 구조, 수익화·정책 가이드
│   ├── ARCHITECTURE.md          # 12레이어 합성 아키텍처 & 30~60초/60MB 가드레일
│   └── RECIPES.md               # 내레이션 비트 → 시각/밈/애니메이션 레시피 사전
├── engine/
│   ├── brand.py                 # 브랜드 컬러 토큰, 진행 바, 챕터 필, 훅 배너, 논쟁 CTA 카드
│   ├── typography.py            # Gmarket Sans Bold 중앙 대형 자막 + 키워드 강조 + 탄성 팝인
│   ├── sprites.py               # 관절 보행·행진·만세·충격·분노 캐릭터, 의사봉, 코믹 리액션
│   ├── camera.py                # van Wijk–Nuij 비행, 휘프-팬, 줌 펀치, 충격 쉐이크, 핸드헬드 호흡
│   ├── memes.py                 # exdzy/agent-memes 브릿지, PiP/Cut 합성, .meme.json 크레딧 & Reused Content 가드
│   ├── infographics.py          # 카운트업 크림 카드, 투표용지/사람 픽토그램, 충격파 도장 스탬프
│   ├── canvas.py / geo.py / tiles.py / globe.py / transitions.py / timing.py / audio.py / render.py
├── assets/
│   ├── fonts/                   # GmarketSansTTF (Bold/Medium/Light) + 공식 라이선스 안내
│   └── music/                   # YouTube Audio Library 로열티 프리 BGM (0% Content ID 위험)
├── data/geo/                    # 오프라인 Natural Earth 국가/주(Admin1)/한국어 지명 DB
├── projects/
│   └── wa_secession_1933/       # v2 레퍼런스 쇼츠: 1933 서호주 분리독립 실화 (~45초)
└── tests/                       # 엔진·브랜드·밈·정책 QA 단위 테스트
```

---

## 문서 바로가기

- [조회수 훅 · 리텐션 · 정책 가이드 (docs/HOOKS_RETENTION.md)](docs/HOOKS_RETENTION.md)
- [스타일 가이드 v2 (docs/STYLE_GUIDE.md)](docs/STYLE_GUIDE.md)
- [방법론 v2 (docs/METHODOLOGY.md)](docs/METHODOLOGY.md)
- [아키텍처 v2 (docs/ARCHITECTURE.md)](docs/ARCHITECTURE.md)
- [시각 연출 레시피 v2 (docs/RECIPES.md)](docs/RECIPES.md)
- [AI 에이전트 제작 스킬 (SKILL.md)](SKILL.md)
