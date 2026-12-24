# Atlas Shorts — 한국어 에디토리얼 지도 다큐멘터리 쇼츠 엔진

위성·지형 지도 위에 **고지도 시대 전환, 스포트라이트 디밍, 국기 폴리곤 마스킹, 구면 실크기 비교, 2D 카툰 스프라이트, 크림 화이트 인포그래픽 카드, 픽토그램 도식, VHS 스캔라인 전환, 단어 동기화 한국어 자막 및 촉각적 SFX/BGM**을 결합해 9:16 세로 쇼츠(`1080×1920`, **30초 이내**, **60MB 이하**)를 제작하는 Python + PyCairo + Pillow + NumPy + FFmpeg 기반 프로덕션 파이프라인입니다.

> **6개 오픈소스 레퍼런스의 장점만 통합**:
> `ozguryrr-design/map-shorts` (PyCairo 위성 타일·단어 앵커·실크기 이동·컨택트 시트 QA) + `LazyMapLayers` (오프라인 Natural Earth 폴리곤·한국어 지명 DB·van Wijk–Nuij 비행) + `Manim` (Cairo 벡터 도식·이징) + `Revideo` (선언적 컴포넌트 분리) + `short-video-maker` (로열티 프리 다큐멘터리 BGM) + `agent-memes` (에이전트-퍼스트 리포 구조·자동 크레딧).

---

## 빠른 시작

```bash
# 1) 의존성 설치 (Ubuntu/Debian 기준)
sudo apt-get install -y ffmpeg libcairo2-dev pkg-config fonts-noto-cjk
pip install -r requirements.txt

# 2) 새 프로젝트 생성 및 한국어 TTS + 단어 타임스탬프 추출 (30초 자동 맞춤)
python3 make.py new my_story --text-str "1933년, 호주 대륙의 3분의 1이..."
python3 make.py tts my_story

# 3) 단어 타임스탬프 확인
python3 make.py words my_story

# 4) 렌더링 전 3초 만에 컨택트 시트로 시각 검수 (필수!)
python3 make.py sheet wa_secession_1933 --every 1.5

# 5) 최종 1080x1920 30fps MP4 + SFX + 다큐멘터리 BGM + credits.txt 생성
python3 make.py final wa_secession_1933
```

---

## 프로젝트 구조

```
atlas-shorts/
├── README.md                 # 프로젝트 안내
├── AGENTS.md                 # AI 에이전트 작업 규약
├── SKILL.md                  # 엔드-투-엔드 쇼츠 제작 스킬 지침
├── make.py                   # 통합 CLI (new, tts, align, words, find, sheet, stills, render, final, credits)
├── docs/
│   ├── METHODOLOGY.md        # 6개 레포 비교 및 최종 방법론
│   ├── STYLE_GUIDE.md        # 에디토리얼 다큐멘터리 시각·자막·오디오 명세
│   ├── ARCHITECTURE.md       # 10레이어 합성 아키텍처 & 30초/60MB 가드레일
│   └── RECIPES.md            # 내레이션 비트 → 시각 연출 레시피 사전
├── engine/                   # Python + PyCairo + Pillow + NumPy + FFmpeg 엔진
├── assets/music/             # YouTube Audio Library 무출처 다큐멘터리 BGM (상업용 허용)
├── data/geo/                 # 오프라인 Natural Earth 국가/주(Admin1)/한국어 지명 DB
├── projects/
│   └── wa_secession_1933/    # 레퍼런스 쇼츠 1호: 서호주 1933년 분리독립 실화
└── tests/                    # 핵심 수학·타이밍·안전영역·스프라이트 단위 테스트
```

---

## 문서 바로가기

- [방법론 (docs/METHODOLOGY.md)](docs/METHODOLOGY.md)
- [스타일 가이드 (docs/STYLE_GUIDE.md)](docs/STYLE_GUIDE.md)
- [아키텍처 (docs/ARCHITECTURE.md)](docs/ARCHITECTURE.md)
- [시각 연출 레시피 (docs/RECIPES.md)](docs/RECIPES.md)
- [AI 에이전트 제작 스킬 (SKILL.md)](SKILL.md)
