# 에디토리얼 다큐멘터리 지도 쇼츠 스타일 가이드 v2.1 (Single Source of Truth)

> **📌 유일한 공통 스타일 기준 문서 (Single Source of Truth)**:
> 이 문서의 **§1~§4**가 Atlas Shorts 모든 프로젝트에 공통으로 적용되는 **기본 규칙(Core Defaults)** 입니다.
> `AGENTS.md`, `README.md`, `SKILL.md`, `docs/METHODOLOGY.md`는 이 문서를 참조하며 별도 규칙을 중복 정의하지 않습니다.
> 특정 에피소드에서만 다른 테마나 UI 요소를 쓰고 싶다면 **§5 프로젝트별 스타일 오버라이드** 절차에 따라 명시적으로 선언합니다.
>
> **공통 규격**: 세로 9:16 (`1080 × 1920`), `30 fps`, **포맷별 적정 길이 (`docs/HOOKS_RETENTION.md` §2 기준: 단일 스토리 30~40초 / TOP 4~5 랭킹·건축 42~52초, 안전 마진 ≤58.0초, 하드 상한 60.0초)**, **60 MB 이하**, 한국어 내레이션·자막 기준.

---

## 1. 공통 브랜드 아이덴티티 & UI/UX 기본값 (`engine/brand.py`)

Atlas Shorts는 **대시보드 없는 깨끗한 에디토리얼 다큐멘터리 감성**을 유지하면서도, 시청자가 첫 프레임만 보고 채널 정체성을 즉시 인지할 수 있는 **일관된 시그니처 UI/UX 시스템**을 사용합니다.

- **공통 금지 요소 (Core Defaults)**:
  - 네온 글로우 HUD, 다크 글래스모피즘 창, `REC` 텔레메트리, 자막 뒤 두꺼운 검은 상자(`bottom_bar` 영구 금지).
  - **상단 진행 게이지 바(`progress_bar`)**, **상단 소제목/챕터 알약 블럭(`chapter_pill`)**, 화면 내내 고정되는 연도 헤더. 지도와 시각 서사가 숨 쉴 수 있도록 상단 영역(`y < 275px`)은 깨끗하게 비워 둡니다. *(※ `engine/brand.py`에 헬퍼 함수는 호환성/옵션용으로 남아 있으나 기본 프로젝트에서는 사용하지 않습니다.)*
  - **실사 건물 누끼 주변의 네온 그라데이션 후광(rim glow)·발광 패드·반짝이 비콘(sparkle/beacon)**: 실사 건물 컷아웃은 자연스러운 접촉 그림자·투영 그림자·대기 안개만으로 사실적으로 배치합니다.
- **시그니처 컬러 토큰**:
  - **Archival Cream** `#F7F3E9`: 인포그래픽 카드, 투표용지, 배지, 밈 프레임 테두리
  - **Deep Editorial Ink** `#141821`: 모든 2D 일러스트 외곽선, 굵은 자막 아웃라인, 스탬프/카드 테두리
  - **Signature Gold** `#F5BE38` / `#FFD44C`: 핵심 키워드 자막 강조, 훅 2번째 줄, 실크기 배지, 데이터 하이라이트
  - **Editorial Crimson** `#D63830`: 훅 키커 배지, 투표 `[X]` 마크, `기각` 도장 스탬프, 경고 램프, 강대국/핵심 수치 강조
  - **Slate Ocean Dim** `#0B1626`: 주인공 지역 외 스포트라이트 디밍 레이어
- **기본 채널 UI/UX 구성 요소 (전부 중앙 정렬 & 세이프존 `x: 62~920px, y: 275~1460px` 엄수)**:
  1. **일시적 연도 팝업 (`typography.year_header`, `y=295`, 1.5~2.2초)**: 연도 전환이나 핵심 연도가 언급되는 순간에만 상단 안전 영역 아래(`y ≥ 275px`)에 탄성 팝인으로 잠깐 등장했다가 깔끔하게 페이드아웃.
  2. **중앙 대형 3중 일치 훅 배너 (`brand.hook_banner`, `y=340~440`, 0~2.6초)**: 상단 크림슨 키커 배지 + **Gmarket Sans Bold 82~88px** 2줄 중앙 정렬 초대형 타이틀.
  3. **의견 갈림 논쟁 CTA 카드 (`brand.cta_question_card`, 엔딩 3.5~5초)**: 구걸형 CTA 대신 선택 칩이 맥동하는 크림 페이퍼 질문 카드로 댓글 유도.

---

## 2. 타이포그래피 & 세로 안전 영역 (`engine/brand.py` SSOT: `SAFE_TOP=275, SAFE_RIGHT=920, SAFE_BOTTOM=1460`)

모든 한국어 핵심 타이포그래피는 상업용 무료 두꺼운 기하학 서체인 **Gmarket Sans Bold (`assets/fonts/GmarketSansTTFBold.ttf`)** 를 기본 채택해 모바일 세로 화면에서의 시인성과 펀치감을 극대화합니다.

```
┌───────────────────────────┐  y = 0
│ [CC BY 출처: 좌상단 18px]  │  0 ~ 275px     (모바일 상단 UI 안전 여백 — 헤더·카드 배치 금지)
├───────────────────────────┤  y = 275 (SAFE_TOP)
│         2 0 2 6           │  y = 295px     (연도/상단 헤더: 275px 아래에만 배치)
│    [충격 팩트]             │  330 ~ 1260px  (핵심 지도 무대 · 훅 배너 · 실사 건물 2.8D ·
│   인구로 다시 그린 한국 지도 │                 인포그래픽 카드 · PiP 밈 패널)
│   지도 + 움직이는 그래픽   │                 * 좌측 62px / 우측 160px(x <= 920) UI 안전 여백
├───────────────────────────┤
│    면적 11.8% vs 인구 50.9%│  1310 ~ 1455px (중앙 정렬 Gmarket Bold 70~72px 박스 없는 자막)
├───────────────────────────┤  y = 1460 (SAFE_BOTTOM)
│  [YouTube Shorts 하단 UI] │  1460 ~ 1920px (하단 24% 절대 비워둠)
└───────────────────────────┘  y = 1920
```

| 텍스트 유형 | 서체 | 크기 & 정렬 | 스타일 규칙 |
|---|---|---|---|
| **오프닝 훅 배너** | `Gmarket Sans Bold` | **82~88px, 중앙 정렬** | 2줄 이내(줄당 8~12자), 1줄 순백 + 2줄 골드(`#FFD44C`), 잉크 외곽선 `9~10px` + 미세 펄스 |
| **보이스오버 자막** | `Gmarket Sans Bold` | **70~72px, 중앙 정렬** | 박스 없음(`engine/render.py` 자동 합성), 잉크 외곽선 `8px` + 소프트 섀도, **키워드 골드/크림슨 부분 강조**, 탄성 팝인 |
| **일시 연도 헤더** | `Gmarket Sans Bold` / `Noto Serif Bold` | **96~106px, 중앙 정렬** | `y=295~315` (`≥ 275px`), 외곽선 `6px` + 하단 골드 액센트 바, 1.5~2.2초 일시 표시 |
| **지명 라벨** | `Gmarket Sans Bold` | **38~46px, 중앙 정렬** | 지도 위 직접 배치(박스 없음), 외곽선 `5px`, 주요 도시는 맥동하는 골드 레이더 링(`pulse=True`) 결합 |
| **인포그래픽 카드** | `Gmarket Sans Bold / Medium` | **54~62px / 31px, 중앙 정렬** | 크림 페이퍼(`#F7F3E9`) + 굵은 잉크 테두리 + 상단 키커 리본 + 숫자 카운트업 |

---

## 3. 역동적인 2D 애니메이션 & 카메라 모션 (Dynamism v2)

정적인 지도와 뻣뻣한 일러스트를 완전히 탈피해 **매 프레임이 살아 숨 쉬는 역동성**을 구현합니다.

### 3.1 관절·표정 기반 2D 벡터 캐릭터 (`engine/sprites.py`) — 절제된 맥락 배치 원칙
- **투머치 스티커·이모지 전면 금지**: 화면 구석에 상주하는 마스코트 스티커나 지도 위에 둥둥 떠다니는 원형 이모지·클립아트 배지는 다큐멘터리 몰입감을 해치므로 사용하지 않습니다.
- **관절 벡터 캐릭터 (`sprites.person(..., role, action, mood, prop)`)**:
  - **15종 역할**(`explorer`, `citizen`, `voter`, `miner`, `official`, `graduate`, `cosplay`, `professor`, `scientist`, `artist`, `detective`, `tycoon`, `santa`, `chef`, `soldier`), **18종 액션**(`point`, `think`, `shrug`, `mindblown`, `sweat`, `facepalm`, `spy`, `rich`, `cry`, `salute`, `talk`, `walk`, `idle`, `wave`, `protest`, `cheer`, `shock`, `angry`), **10종 표정**, **14종 소품** 지원(`python3 make.py catalog --render`로 조회).
  - **절제 원칙**: 맥락 없는 웃음·점프(`cheer`) 반복을 금지하며, 지도 위 행진(`marching_crowd`)·국경 통과·시위 등 **서사상 인물 동작이 꼭 필요한 장면에서만** 담백하게 배치합니다.

### 3.2 에디토리얼 지도 모션 · 실사 사진 · 미니멀 카드 중심 연출
- **역동성의 주축은 지도 그 자체 (초반 0~10초 2~3초 단위 전환 의무)**:
  - `glow_stroke(progress=...)` 국경선 드로잉, `fill_flag(wipe=...)` 웨이브프론트 색칠, 발광 비행/경로 아크(`fr.arc`), `cloud_wipe` 대륙 전환, `cam.punch`/`shake`/`whip`/`breathe` 카메라 다이내믹스로 화면을 지배합니다.
  - **초반 정체 금지**: 특히 `0~10초` 구간에 같은 구도·같은 효과가 3초 이상 그대로 이어지면 이탈률이 급증합니다. 반드시 **2~3초마다** 줌 레벨·시점·지도 레이어·핵심 시각 요소를 전환합니다.
- **풀-엣지 기준선 (`fr.meridian_line` / `fr.parallel_line`)**: 날짜변경선·적도·자오선·위선 등은 특정 위경도에서 화면 중간에 뚝 끊기지 않도록 반드시 `fr.meridian_line(lon)` / `fr.parallel_line(lat)`로 화면 끝에서 끝까지 연장합니다.
- **1화면 텍스트 절제 · 최소 체류시간(≥2.5초) · 자동 피팅**:
  - 모바일 Shorts 상단 UI(`<`·검색·`...`) 침범을 막기 위해 상단 헤더는 **`y ≥ 275px`** 아래에만 배치합니다.
  - 자막·지도 지명 외에 한 화면에 동시에 띄우는 카드·텍스트 블럭은 **최대 1~2개**로 제한하고, 텍스트 카드는 최소 **2.5초 이상** 유지해 시청자가 실제로 읽을 수 있게 합니다(밈 직전 짧은 구간에 긴 카드 삽입 금지).
  - `infographics.cream_card`와 `brand.cta_question_card`는 `typography.fit_font_size`로 내부 여백을 자동 보장하며, 체크박스가 불필요한 일반 수치 카드는 `show_checkbox=False`로 깔끔하게 출력합니다.
- **포맷별 길이 최적화 (`docs/HOOKS_RETENTION.md` §2 SSOT)**: 단일 스토리·비교형은 **30~40초**, TOP 4~5 랭킹·건축 해설형은 **42~52초**(`≤58.0초` 안전 마진, 하드 상한 `60.0초`)로 설계합니다.

### 3.3 다국가 프레이밍 안전 가드 & 국기 폴리곤 마스킹 (컷오프 방지 필수 규칙)
- **수동 `View.at(...)` 추측 금지 (다국가 샷)**: 2개국 이상을 한 화면에 담을 때는 반드시 **`View.fit_points([ll1, ll2, ...], W=W, H=H)`** 로 자동 계산해 세이프존 안쪽에 모든 국가가 100% 들어오게 합니다.
- **`FRAME_CHECKS` 선언 의무화 (`make.py check` 8번 게이트)**: `scene.py`에 핵심 국가/도시 시점의 `FRAME_CHECKS = [(t, [(이름, lon, lat), ...]), ...]`를 선언합니다. `make.py check`와 GitHub CI가 2.5D 원근 투영 후 한 지점이라도 세이프존(`x: 62~920`, `y: 275~1460`) 밖으로 잘리면 **즉시 FAIL 처리**합니다.
- **순위/국가 나열 시 국기 폴리곤 마스킹**: 국가별 순위·나열·비교 장면에서는 단색 채우기 대신 **`fr.fill_flag(sr, iso2, fit_main_ring=True)`** 로 각 나라 본토 폴리곤에 실제 국기를 선명하게 마스킹합니다.

### 3.4 공식 로고·실사 건물 2.5D 패럴랙스 (`engine/buildings.py`) & 풀블리드 지리 모션 (v2.3)
- **실제 공식 로고·실사 건물 누끼 의무 (`engine/assets.py`, `engine/buildings.py`)**:
  - 대학·기업·브랜드·건축물을 다룰 때는 임의 플레이스홀더 아이콘이나 **타 도시 건물 사진 재탕(예: 고양 장면에 광명·울산 사진 대체)을 절대 금지**합니다. 모든 도시/랜드마크는 실제 해당 지역 실사 누끼를 `engine/buildings.py`의 `(lon, lat)` + `project_25d` 좌표에 고정합니다.
  - 실사 건물 누끼는 **네온 림글로우·발광 패드·반짝이 비콘 없이** 자연스러운 투영 그림자·대기 안개(`apply_ground_haze`)·**2.5D 뎁스 패럴랙스(`parallax_strength`)** 및 5종 개별 상승 변주(`ground_rise`, `popup_unfold`, `blueprint_reveal`, `spring_drop`, `construction_morph`)로 생동감을 줍니다.
  - **자막·대본 재발 방지**: 모든 씬은 `SUBTITLES`를 필수 선언(`engine/render.py` 자동 합성 + `make.py check` 검증, 폰트는 `gmarket_bold`/`gmarket_med`만 사용)하고, `0~1.8초` 최강 대비 훅 + 중반 마이크로 훅 + 일상어 치환 + 실제 지리·교통 거리(도보 vs 전철) 팩트체크를 TTS 생성 전 완료합니다.
- **풀블리드 0px 여백 2.5D 원근 지도 & 최신 위성 타일 (`engine/canvas.py`, `engine/tiles.py`)**:
  - `apply_perspective_25d()`는 회전과 원근을 단일 `3×3` 호모그래피로 합성해 검은 사다리꼴 여백 0px와 선명한 화질을 보장하며, 기본 위성 타일은 연안 결측이 없는 **EOX Sentinel-2 Cloudless 2024 (`s2`)** 를 사용합니다.
- **생동감 있는 지도 색칠 모션 & 주제 맞춤 캐릭터 (`engine/canvas.py`, `engine/sprites.py`)**:
  - `glow_stroke(progress=0→1)` 국경선 실시간 드로잉 + 생생한 `fill_flag(..., wipe=0→1, preserve_relief=0.14)` 웨이브프론트 색칠 모션, `cloud_wipe()` 전환 등을 활용합니다.

---

## 4. 채널 시그니처 BGM(사이드체인 덕킹·108 BPM 싱크) & 실제 리액션 밈 (`engine/audio.py` × `engine/memes.py`)

- **채널 시그니처 BGM & 방송급 사이드체인 덕킹**:
  - 기본 BGM은 `MUSIC = ("signature", -15.0)` (`assets/music/signature_mystery.mp3`, 108 BPM 미스터리·장난스러운 피치카토/마림바 오리지널 트랙)을 사용합니다.
  - `engine/audio.py:mix_project()`는 내레이션 및 밈 오디오 발화 시 FFmpeg `sidechaincompress`로 BGM을 자동 덕킹(`-4~5 dB`)하고 무음 호흡에서 자연스럽게 복원하며, `engine/timing.py:snap_to_beat(..., bpm=108.0)`으로 주요 등장 비트를 음악 박자에 정렬할 수 있습니다.
- **실제 밈 소스 & 밈 전용 효과음**:
  1. **GIPHY API / Vlipsy / 로컬 클립**: `make.py meme search` → `preview` 시각 검수 → `fetch` (`.meme.json` 크레딧 자동 저장). **AI 생성 이미지를 실제 밈으로 대체 금지.**
  2. `MEMES`의 `sfx` 필드(`"what"`, `"bwek"`, `"applause"`, `"vine_boom"` 등) 자동 믹싱, 총 밈 비중 **≤ 20%**, 단일 클립 **≤ 3.5초** 준수.

---

## 5. 프로젝트별 스타일 오버라이드 (Project-Specific Overrides)

모든 프로젝트는 위 **§1~§4 공통 기본값**을 따르는 것이 원칙입니다. 특히 **박스 없는 자막(`style="kinetic"`)·0px 풀블리드 2.5D·실제 공식 로고 원칙은 모든 프로젝트의 절대 규칙이며 오버라이드 불가**입니다.

| 오버라이드 항목 | 공통 기본값 (Core Default) | 프로젝트별 오버라이드 예시 |
|---|---|---|
| **자막 스타일 (고정, 오버라이드 금지)** | **박스 없는 `style="kinetic"`** (`Gmarket Sans Bold` 70~72px + 8px 잉크 외곽선 + 키워드 강조) | **예외 없음** (`bottom_bar` 등 사각 배경 박스 자막 영구 금지) |
| **배경 톤 & 팔레트** | 위성 지도 + 슬레이트 디밍 + 생생한 국기 와이프 | `wa_secession_1933`: 고지도 양피지(`vintage=0.72`)<br>`korea_population_cartogram`: 연속 면적 카토그램 왜곡 격자<br>`nuclear_top5_2026`: 다크 레이더 전술 지도 + 방사능 크림슨 글로우 |
| **카메라 투영 & 전환** | 풀블리드 2D / 풀블리드 2.5D (`pitch=18~26°`, 0px 여백) | 구름 와이프(`cloud_wipe`) / VHS 전환(`vhs_fast_forward`) / P2 WebGL 하이브리드(`web-renderer/`) |
| **데이터 시각화 & 콜아웃** | 크림 카드 + 픽토그램 + 지도 위 `speech_callout()` | 카토그램 모핑, 3D 수직 막대 기둥, 추이 그래프, 시·도 히트맵, `flood_reveal_mask`, `fill_hatch` + `buffer_polygon_km` |
| **선택적 상단 크롬** | **OFF** (상단 게이지·챕터 필 없음) | 특수 기획(예: 다단계 튜토리얼)에서만 명시적으로 Opt-in 가능 |
| **각주/출처 표시** | 좌상단 `CC BY 4.0`만 표시 | 통계·군사력 영상은 상단 안전여백에 작은 `※ 2026.1 SIPRI/FAS 추정치` 추가 가능 |

- **오버라이드 선언 방법**: 프로젝트의 `metadata.json`에 `"style_overrides": {...}`를 기록하고, `projects/<name>/scene.py` 최상단 독스트링에 공통 규칙과 다른 점만 1~2줄로 명시합니다. 선언이 없는 항목은 무조건 **§1~§4 공통 기본값**을 따릅니다.



