# Atlas Shorts 방법론 v2 (Methodology)

> **목표**: 6개 오픈소스 레퍼런스의 강점과 YouTube Shorts 최신 알고리즘·수익화 전략(Part 3 & 4)을 결합하여, **한국어 에디토리얼 지도 다큐멘터리 쇼츠(9:16, 1080×1920, 30~60초, 60MB 이하)** 를 높은 조회수와 안정적 수익화 기준으로 제작·관리하는 통합 방법론입니다.

---

## 1. 참조 오픈소스 6종 통합 구조

| # | 참조 프로젝트 | 핵심 채택 요소 |
|---|---|---|
| 1 | [`ozguryrr-design/map-shorts`](https://github.com/ozguryrr-design/map-shorts) | Python + PyCairo + NumPy + FFmpeg 청크 병렬 엔진, Sentinel-2 위성 타일(`s2`), 단어 앵커(`Words`), 구면 실크기 이동(`moved_to`), 컨택트 시트 QA |
| 2 | [`raisulsohan/LazyMapLayers`](https://github.com/raisulsohan/LazyMapLayers) | 오프라인 Natural Earth 국가·Admin1 폴리곤, 한국어 지명 DB(`labels.json`), van Wijk–Nuij 카메라 비행 수학, 세이프존 설계 |
| 3 | [`ManimCommunity/manim`](https://github.com/ManimCommunity/manim) | Cairo 벡터 도식·픽토그램·탄성/스쿼시-스트레치 이징·카운트업·프로그레시브 스트로크 |
| 4 | [`midrender/revideo`](https://github.com/midrender/revideo) | Scene-as-Code 선언적 컴포넌트 분리 (`scene.py` vs `engine/` 모듈화) |
| 5 | [`gyoridavid/short-video-maker`](https://github.com/gyoridavid/short-video-maker) | 로열티 프리 YouTube Audio Library 무드별 BGM, 단어 단위 자막 동기화 |
| 6 | [`exdzy/agent-memes`](https://github.com/exdzy/agent-memes) | **실전 밈 검색·프리뷰·다운로드(`make.py meme`), PiP/Cut 합성, `.meme.json` 자동 크레딧 수집, 에이전트-퍼스트 리포 구조** |

---

## 2. 7단계 프로덕션 워크플로 (v2)

```
[1. 훅 중심 38~52초 대본 + metadata.json] → [2. TTS / 음성 정렬 (words.json)]
                       ↓                                      ↓
[4. 비트 시트 & 역동적 scene.py 작성]     ← [3. 밈 후보 선정 (make.py meme / comic:*)]
                       ↓
[5. 컨택트 시트 시각 QA (make.py sheet)]  → [6. 청크 병렬 렌더 & 믹싱 (make.py final)]
                                                              ↓
                                            [7. 7항목 사전 검수 게이트 (make.py check)]
```

### 단계 1: 조회수 중심 대본 & 메타데이터 설계 (`script.txt`, `metadata.json`)
- **목표 길이**: **30~60초** (한국어 스토리형 최적 구간 **38~52초**, 약 65~85단어 / 공백 포함 240~340자).
- **필수 구조** (`docs/HOOKS_RETENTION.md` 참조):
  - `0~2.5s HOOK` (무인사, 3중 일치 훅) → `2.5~8s OPEN LOOP` → `8~19s BEAT 1` → `19~24s MICRO-HOOK + MEME` → `24~35s BEAT 2` → `35~43s PAYOFF` → `43~48s OPINION CTA / LOOP`.
- **메타데이터**: 21~40자 모바일 제목, 중복 없는 니치 해시태그 3~5개, 고정 댓글 질문, `containsSyntheticMedia` 플래그 명시.

### 단계 2: 음성 생성 및 단어 타임스탬프 (`make.py tts` / `make.py align`)
- `make.py tts <project>`는 30~60초 구간(`min_sec=28.5`, `max_sec=54.0`)에 맞게 한국어 발화 속도를 자동 조절하고 `vo/words.json`을 생성합니다.
- 상업 발행 시 실제 녹음 음성(`vo/voice.mp3`)을 넣고 `make.py align <project>`만 실행하면 모든 애니메이션과 자막이 코드 수정 없이 자동 재동기화됩니다.

### 단계 3: 밈 리액션 삽입 (`make.py meme` & `scene.MEMES`)
- **Vlipsy API 사용 시** (`.env` 또는 환경변수 `VLIPSY_API_KEY` 설정, 커밋 절대 금지):
  ```bash
  python3 make.py meme suggest "when taxes double unexpectedly" --limit 4
  python3 make.py meme preview vlipsy:<ID>
  python3 make.py meme fetch <project> vlipsy:<ID>
  ```
- **API 키가 없거나 오프라인일 때**:
  - 로컬 밈 폴더(`AGENT_MEMES_LOCAL_DIRS=/path/to/clips`)를 연결하거나,
  - 내장 저작권 프리 코믹 리액션(`src="comic:shocked"`)으로 즉시 PiP/Cut 밈 펀치라인을 배치할 수 있습니다.
- `scene.py`의 `MEMES = [...]`에 선언하면 렌더러와 오디오 믹서가 영상·오디오·크레딧(`.meme.json`)을 자동 통합합니다.

### 단계 4: 역동적 씬 & 브랜드 UI/UX 구성 (`scene.py`)
- **브랜드 정체성**: `brand.progress_bar` + `brand.chapter_pill` + `brand.hook_banner` + `brand.cta_question_card`.
- **타이포그래피**: 중앙 정렬 **Gmarket Sans Bold 70~72px** 자막 + 핵심 단어 골드/크림슨 부분 강조(`HIGHLIGHTS`) + 탄성 팝인.
- **캐릭터·소품·카메라 역동성**: 보행(`walk`)·행진(`marching_crowd`)·만세(`cheer`)·충격(`shock`)·분노(`angry`) 캐릭터와 `cam.punch` / `cam.shake` / `cam.whip` / `cam.breathe` 결합.

### 단계 5~7: 컨택트 시트 QA → 최종 렌더 → 7항목 출고 검수
```bash
python3 make.py sheet <project> --every 2.0   # 3초 만에 전 구간 시각 검수
python3 make.py final <project>               # 1080x1920 30fps MP4 + SFX + BGM + credits.txt + 7항목 자동 검수
python3 make.py check <project>               # 정책·훅·CTA·밈·용량·길이 단독 검수
```
