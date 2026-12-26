# 에디토리얼 다큐멘터리 지도 쇼츠 스타일 가이드 v2.1 (Single Source of Truth)

> **📌 유일한 공통 스타일 기준 문서 (Single Source of Truth)**:
> 이 문서의 **§1~§4**가 Atlas Shorts 모든 프로젝트에 공통으로 적용되는 **기본 규칙(Core Defaults)** 입니다.
> `AGENTS.md`, `README.md`, `SKILL.md`, `docs/METHODOLOGY.md`는 이 문서를 참조하며 별도 규칙을 중복 정의하지 않습니다.
> 특정 에피소드에서만 다른 테마나 UI 요소를 쓰고 싶다면 **§5 프로젝트별 스타일 오버라이드** 절차에 따라 명시적으로 선언합니다.
>
> **공통 규격**: 세로 9:16 (`1080 × 1920`), `30 fps`, **30~60초 (최적 38~52초, 하드 상한 60.0초)**, **60 MB 이하**, 한국어 내레이션·자막 기준.

---

## 1. 공통 브랜드 아이덴티티 & UI/UX 기본값 (`engine/brand.py`)

Atlas Shorts는 **대시보드 없는 깨끗한 에디토리얼 다큐멘터리 감성**을 유지하면서도, 시청자가 첫 프레임만 보고 채널 정체성을 즉시 인지할 수 있는 **일관된 시그니처 UI/UX 시스템**을 사용합니다.

- **공통 금지 요소 (Core Defaults)**:
  - 네온 글로우 HUD, 다크 글래스모피즘 창, `REC` 텔레메트리, 자막 뒤 두꺼운 검은 상자.
  - **상단 진행 게이지 바(`progress_bar`)**, **상단 소제목/챕터 알약 블럭(`chapter_pill`)**, 화면 내내 고정되는 연도 헤더. 지도와 시각 서사가 숨 쉴 수 있도록 상단 영역은 깨끗하게 비워 둡니다. *(※ `engine/brand.py`에 헬퍼 함수는 호환성/옵션용으로 남아 있으나 기본 프로젝트에서는 사용하지 않습니다.)*
- **시그니처 컬러 토큰**:
  - **Archival Cream** `#F7F3E9`: 인포그래픽 카드, 투표용지, 배지, 밈 프레임 테두리
  - **Deep Editorial Ink** `#141821`: 모든 2D 일러스트 외곽선, 굵은 자막 아웃라인, 스탬프/카드 테두리
  - **Signature Gold** `#F5BE38` / `#FFD44C`: 핵심 키워드 자막 강조, 훅 2번째 줄, 실크기 배지, 데이터 하이라이트
  - **Editorial Crimson** `#D63830`: 훅 키커 배지, 투표 `[X]` 마크, `기각` 도장 스탬프, 경고 램프, 강대국/핵심 수치 강조
  - **Slate Ocean Dim** `#0B1626`: 주인공 지역 외 스포트라이트 디밍 레이어
- **기본 채널 UI/UX 구성 요소 (전부 중앙 정렬 & 세이프존 엄수)**:
  1. **일시적 연도 팝업 (`typography.year_header`, `y=215`, 1.5~2.2초)**: 연도 전환이나 핵심 연도가 언급되는 순간에만 탄성 팝인으로 잠깐 등장했다가 깔끔하게 페이드아웃.
  2. **중앙 대형 3중 일치 훅 배너 (`brand.hook_banner`, `y=410~450`, 0~2.6초)**: 상단 크림슨 키커 배지 + **Gmarket Sans Bold 82~88px** 2줄 중앙 정렬 초대형 타이틀.
  3. **의견 갈림 논쟁 CTA 카드 (`brand.cta_question_card`, 엔딩 4~6초)**: 구걸형 CTA 대신 선택 칩이 맥동하는 크림 페이퍼 질문 카드로 댓글 유도.

---

## 2. 타이포그래피 & 세로 안전 영역 (Gmarket Sans Bold 중심)

모든 한국어 핵심 타이포그래피는 상업용 무료 두꺼운 기하학 서체인 **Gmarket Sans Bold (`assets/fonts/GmarketSansTTFBold.ttf`)** 를 기본 채택해 모바일 세로 화면에서의 시인성과 펀치감을 극대화합니다.

```
┌───────────────────────────┐  y = 0
│ [CC BY 출처: 좌상단 18px]  │  0 ~ 140px     (깨끗한 상단 안전 여백 — 게이지/소제목 바 없음)
│         2 0 2 6           │  y = 215px     (연도 전환 시 1.5~2.2초만 일시 표시 후 페이드아웃)
├───────────────────────────┤
│    [충격 팩트]             │  310 ~ 1260px  (핵심 지도 무대 · 훅 배너 · 카토그램 · 2D 캐릭터 ·
│   인구로 다시 그린 한국 지도 │                 인포그래픽 카드 · 3D 기둥 · PiP 밈 패널)
│   지도 + 움직이는 그래픽   │                 * 우측 132px(12.2%) UI 안전 여백
├───────────────────────────┤
│    면적 11.8% vs 인구 50.9%│  1310 ~ 1455px (중앙 정렬 Gmarket Bold 70~72px 자막)
├───────────────────────────┤  y = 1460
│  [YouTube Shorts 하단 UI] │  1460 ~ 1920px (하단 24% 절대 비워둠)
└───────────────────────────┘  y = 1920
```

| 텍스트 유형 | 서체 | 크기 & 정렬 | 스타일 규칙 |
|---|---|---|---|
| **오프닝 훅 배너** | `Gmarket Sans Bold` | **82~88px, 중앙 정렬** | 2줄 이내(줄당 8~12자), 1줄 순백 + 2줄 골드(`#FFD44C`), 잉크 외곽선 `9~10px` + 미세 펄스 |
| **보이스오버 자막** | `Gmarket Sans Bold` | **70~72px, 중앙 정렬** | 박스 없음, 잉크 외곽선 `8px` + 소프트 섀도, **키워드 골드/크림슨 부분 강조**, 등장 시 탄성 팝인(`0.86→1.06→1.0`), 11자 초과 시 자동 2줄 균형 줄바꿈 |
| **일시 연도 헤더** | `Gmarket Sans Bold` / `Noto Serif Bold` | **106px, 중앙 정렬** | `y=215~248`, 외곽선 `6px` + 하단 골드 액센트 바, 1.5~2.2초 일시 표시 |
| **지명 라벨** | `Gmarket Sans Bold` | **38~46px, 중앙 정렬** | 지도 위 직접 배치(박스 없음), 외곽선 `5px`, 주요 도시는 맥동하는 골드 레이더 링(`pulse=True`) 결합 |
| **인포그래픽 카드** | `Gmarket Sans Bold / Medium` | **54~62px / 31px, 중앙 정렬** | 크림 페이퍼(`#F7F3E9`) + 굵은 잉크 테두리 + 상단 키커 리본 + 숫자 카운트업 |

---

## 3. 역동적인 2D 애니메이션 & 카메라 모션 (Dynamism v2)

정적인 지도와 뻣뻣한 일러스트를 완전히 탈피해 **매 프레임이 살아 숨 쉬는 역동성**을 구현합니다.

### 3.1 에디토리얼 2D 캐릭터 & 채널 마스코트 시스템 v3 (`engine/asset_pack.py`, `engine/sprites.py`)
- **반복 점프/웃음 금지 원칙**: 장면의 맥락과 무관하게 웃으며 점프(`cheer`)하는 단일 캐릭터를 남발하지 않습니다. 반드시 아래 2가지 스튜디오 캐릭터 시스템 중 상황에 맞는 포즈·감정을 선택합니다.
  1. **전용 채널 마스코트 스티커팩 (`sprites.mascot(ctx, pose, x, y, ...)` / `WorldPin(..., src="mascot:<pose>")`) — 히어로 전경 추천**:
     - 쿠르츠게작트·복스풍으로 통일된 **16종 고퀄리티 다이컷 스티커 포즈**:
       - 상황·감정 12종: `pointing`(지적/설명), `thinking`(추론/의문), `shocked`(충격/반전), `sweating`(폭염/극한 난이도/긴장), `mindblown`(초충격), `rich_cool`(경제/1위/자신감), `detective`(미스터리/팩트체크), `celebrating`(축하/승리), `shrug`(황당/어이없음), `angry`(갈등/분노), `crying`(비싼 학비/패배/비극), `facepalm`(어처구니/역사적 실수)
       - 주제별 코스튬 4종: `graduate`(명문대/입시), `scientist`(과기원/과학), `artist`(예술대/미술), `summer_santa`(여름 크리스마스/휴양)
  2. **관절·표정 벡터 캐릭터 v3 (`sprites.person(..., role, action, mood, prop)`) — 군중·행진·커스텀 팻말용**:
     - **15종 역할**(`explorer`, `citizen`, `voter`, `miner`, `official`, `graduate`, `cosplay`, `professor`, `scientist`, `artist`, `detective`, `tycoon`, `santa`, `chef`, `soldier`), **18종 액션**(`point`, `think`, `shrug`, `mindblown`, `sweat`, `facepalm`, `spy`, `rich`, `cry`, `salute`, `talk`, `walk`, `idle`, `wave`, `protest`, `cheer`, `shock`, `angry`), **10종 표정**, **14종 소품** 지원.
     - `marching_crowd(fr, a_ll, b_ll, ...)`: 여러 캐릭터가 시차를 두고 실제 지도 좌표 A→B 경로를 따라 행진합니다.

### 3.2 주제별 2D 일러스트 24종 · 움직이는 이모지 24종 & 지도 카메라 연출
- **주제별 2D 에디토리얼 일러스트 (`engine/illustrations.py`, `WorldPin(..., src="illus:<name>")`)**:
  - 순위/경제: `trophy`, `crown`, `rocket`, `chart_up`, `chart_down`, `coin_stack`, `diamond`
  - 미스터리/지정학: `magnifying_glass`, `warning`, `radiation`, `missile`, `compass`, `padlock`
  - 과학/예술/교육: `graduation_cap`, `atom`, `palette_brush`, `books_stack`, `lightbulb`
  - 문화/여행/날씨: `airplane`, `palm_tree`, `christmas_tree`, `snowflake`, `bbq_grill`, `fire_flame`
- **움직이는 2D 리액션 이모지 (`engine/emojis.py`, `WorldPin(..., src="emoji:<name>")`)**:
  - `mindblown`, `fire`, `sweat`, `shock`, `skull`, `laugh_cry`, `eyes`, `thinking`, `angry`, `cry`, `money_face`, `sunglasses`, `party`, `star_eyes`, `question`, `exclamation`, `siren`, `hundred`, `heart`, `thumbs_up`, `thumbs_down`, `ghost`, `clown`, `sparkle`
- **클래식 지리 소품 & 카메라**: `polling_place`, `factory`, `mine_tower`, `steamship`, `border_barrier`, `money_stack`, `gavel_slam`, `radar_pulse`, `pillar_3d`, `cam.punch`/`shake`/`whip`/`breathe`. (`python3 make.py catalog --render`로 전체 에셋 시트 조회 가능)

### 3.3 다국가 프레이밍 안전 가드 & 국기 폴리곤 마스킹 (컷오프 방지 필수 규칙)
- **수동 `View.at(...)` 추측 금지 (다국가 샷)**: 2개국 이상을 한 화면에 담을 때는 반드시 **`View.fit_points([ll1, ll2, ...], W=W, H=H)`** 로 자동 계산해 좌측 라벨 여백(12%)·우측 Shorts UI(17%)·하단 자막/UI(28%) 안쪽에 모든 국가가 100% 들어오게 합니다.
- **`FRAME_CHECKS` 선언 의무화 (`make.py check` 8번 게이트)**: `scene.py`에 핵심 국가 나열 시점의 `FRAME_CHECKS = [(t, [(이름, lon, lat), ...]), ...]`를 선언합니다. `make.py check`와 GitHub CI가 한 나라라도 세이프존(`x:62~948`, `y:140~1460`) 밖으로 잘리면 **즉시 FAIL 처리**합니다.
- **순위/국가 나열 시 국기 폴리곤 마스킹**: 국가별 순위·나열·비교 장면에서는 단색 채우기 대신 **`fr.fill_flag(sr, iso2, fit_main_ring=True)`** 로 각 나라 본토 폴리곤에 실제 국기를 선명하게 마스킹합니다(`fit_main_ring=True`가 해외 영토/원거리 섬에 의한 국기 왜곡을 자동 차단).

### 3.4 공식 로고·실사 누끼 & 풀블리드 2.5D 지리 모션 필수 원칙 (v2.2)
- **실제 공식 로고·실사 누끼 의무 (`engine/assets.py`)**:
  - 대학·기업·브랜드·기관·인물을 다룰 때는 **임의로 만든 가짜 방패/플레이스홀더 아이콘 사용을 금지**합니다.
  - 반드시 `make.py asset search` / `fetch` (Wikimedia Commons 등)로 **실제 공식 로고/엠블럼(SVG/PNG) 또는 실사 사진**을 수집하고 **`view_file`로 전수 시각 검수**한 뒤 `stickerize()` 흰색 다이컷 스티커 외곽선을 입혀 `WorldLayer`에 고정합니다.
- **풀블리드 0px 여백 2.5D 원근 지도 (`engine/camera.py`, `engine/canvas.py`)**:
  - `apply_perspective_25d()`를 포함한 모든 2.5D 틸트/회전 샷은 **상·하·좌·우 검은 사다리꼴 여백 0px(100% 풀블리드)** 를 엄수합니다. 지도가 화면 안쪽으로 쪼그라들어 검은 테두리가 보이면 즉시 불합격입니다.
- **생동감 있는 지도 색칠 모션 & 주제 맞춤 캐릭터 (`engine/canvas.py`, `engine/sprites.py`)**:
  - 국가를 소개할 때 칙칙하고 흐릿한 알파 페이드나 국기를 가리는 우유빛 덮개 대신, **`glow_stroke(progress=0→1)` 국경선 실시간 드로잉 + 생생한 `fill_flag(..., wipe=0→1, preserve_relief=0.14)` 발광 웨이브프론트 색칠 모션**을 기본으로 사용합니다. (화이트보드 마스크 `fill_canvas_mask()`는 로고가 5개 이상 밀집해 배경 대비가 꼭 필요할 때만 국기 채우기 이후 선택적으로 보조 적용합니다.)
  - 2D 캐릭터(`sprites.person`)는 주제와 무관한 기본 역할(`voter` 등)을 재탕하지 않고, 주제 전용 역할(`graduate`, `cosplay`, `professor`, `miner`, `official` 등)과 활기찬 액션(`cheer`, `walk`, `protest`)을 사용합니다.
- **시대 전환 & 보조 지리 프리미티브**: `cloud_wipe(fr, progress)` 구름 와이프 시대 전환, `fill_hatch()` 사선 해칭, `flood_reveal_mask()` 영역 확산, `boundary_sparks()` 충돌 스파크, `ripple_waves()` 파동, `TILE_PROVIDER = "viirs"` 야간 불빛, `geo.buffer_polygon_km()` 12해리 버퍼.

---

## 4. 실제 리액션 밈 & 밈 전용 효과음 규격 (`engine/memes.py` × `engine/audio.py`)

지루해지기 쉬운 중반부(14~32초 마이크로 훅)나 반전 순간에 **1.5~2.8초 실제 리액션 밈**을 삽입하고 **밈 전용 효과음(Meme SFX)** 을 동기화해 도파민과 시청 유지율을 끌어올립니다.

- **실제 밈 소스 원칙**:
  1. **GIPHY API (기본 권장)**: `make.py meme search` → `preview`(3컷 시각 검수 필수) → `fetch` (`.meme.json`에 `Powered By GIPHY` 크레딧 자동 저장, `.mp4` 바이너리는 저작권 위생을 위해 gitignore 유지).
  2. **Vlipsy (`agent-memes` CLI)** 또는 **사용자 제공 로컬 밈 클립 (`assets/memes/`)**.
  3. **절대 금지**: AI 생성 이미지를 실제 리액션 밈인 것처럼 대체 사용하는 행위.
- **밈 전용 효과음 (`MEMES` 항목의 `sfx` 필드)**:
  - `MEMES` 딕셔너리에 `sfx="what"` / `sfx="bwek"` / `sfx="applause"` / `sfx="vine_boom"` / `sfx="airhorn"` / `sfx="boing"` / `sfx="dramatic_chord"` 또는 리스트(`sfx=["what", "vine_boom"]`)를 지정하면 `mix_project`가 밈 등장 타이밍에 맞춰 자동 믹싱 + 배경음 자동 덕킹을 수행합니다.
  - 보컬 밈 SFX(`what` "왓?!", `bwek` "붹?!", `heol` "헐?!")는 `assets/sfx/memes/`의 실제 음성 스팅 WAV를 우선 사용합니다.
- **수익화 안전 가드**: 총 밈 비중 **≤ 20%**, 단일 클립 **≤ 3.5초** 준수.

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



