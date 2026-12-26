# AGENTS.md — Atlas Shorts v2 작업 규약

이 저장소에서 새 한국어 지도 다큐멘터리 쇼츠를 기획·구현·렌더링하는 모든 AI 에이전트는 아래 규약을 따릅니다.

1. **유일한 공통 스타일 기준 문서(SSOT)**: 모든 시각·타이포·상단 레이아웃·밈·효과음 공통 규칙은 오직 [`docs/STYLE_GUIDE.md`](docs/STYLE_GUIDE.md) §1~§4를 기준으로 삼습니다. 프로젝트별 예외가 필요할 때만 `docs/STYLE_GUIDE.md` §5 절차에 따라 `metadata.json`의 `style_overrides`와 `scene.py` 독스트링에 명시합니다. 훅·리텐션·정책은 [`docs/HOOKS_RETENTION.md`](docs/HOOKS_RETENTION.md)를 따릅니다.
2. **하드 가드레일 준수**:
   - 해상도: `1080 × 1920` (9:16), `30 fps`
   - 길이: **30~60초 (최적 38~52초, 하드 상한 `60.0초` 엄수 — 60초 초과 음원 클레임 글로벌 차단 방지)**
   - 용량: **반드시 `60.0 MB` 이하**
   - 세이프존: 우측 `12.2%`(x>948) 및 하단 `24%`(y>1460)에 핵심 그래픽·자막 절대 배치 금지
3. **공통 스타일 절대 규칙 (상세 기준: `docs/STYLE_GUIDE.md`)**:
   - **자막은 무조건 박스 없는 `style="kinetic"`** (`Gmarket Sans Bold` 70~72px 중앙 정렬 + 8px 잉크 외곽선 + 키워드 강조). 사각 배경 박스(`bottom_bar`) 사용 금지.
   - **풀블리드 0px 여백**: 2.5D 틸트(`apply_perspective_25d`)를 포함한 모든 프레임에서 상·하·좌·우 검은 사다리꼴 여백 절대 금지.
   - **공식 로고 의무화**: 실제 대학·기업·브랜드를 다룰 때는 가짜 자체 제작 아이콘 금지 — Wikimedia Commons 등에서 실제 공식 로고/엠블럼을 수집해 `view_file`로 전수 검수한 뒤 `stickerize` 적용.
   - **생동감 있는 지도 색칠 & v3.0 상황 맞춤 에셋**: `glow_stroke(progress=...)` 국경선 드로잉 + 발광 웨이브프론트 `fill_flag(wipe=...)` 페인팅 + 대륙 횡단 구름 전환(`cloud_wipe`)을 기본으로 사용합니다. 캐릭터는 맥락 없는 웃음·점프 반복을 금지하고, **16종 고퀄 마스코트 스티커(`sprites.mascot` / `mascot:<pose>`)**, **15역할×18액션 관절 캐릭터(`sprites.person`)**, **주제별 2D 일러스트 24종(`illus:<name>`)**, **움직이는 이모지 24종(`emoji:<name>`)**을 적재적소에 배치합니다(`make.py catalog`로 조회). 깨끗한 상단 여백(진행 바·챕터 필 미사용, 연도 헤더 1.5~2.2초 일시 표시).
4. **실제 리액션 밈 & 밈 효과음**:
   - 중반 마이크로 훅에 `MEMES` (GIPHY API 또는 Vlipsy/`agent-memes` 실제 리액션 클립 — `make.py meme search` → `preview` 시각 검수 → `fetch`) + 밈 전용 효과음(`sfx="what"|"bwek"|"applause"|"vine_boom"` 등)을 1~2회 배치하되, 총 비중 `≤20%` 및 단일 클립 `≤3.5s`를 지킵니다. **AI 생성 이미지를 실제 밈 클립으로 대체하는 것은 절대 금지합니다.**
   - `GEMINI_API_KEY`, `GIPHY_API_KEY`, `VLIPSY_API_KEY` 등 비밀키는 절대 코드나 커밋에 넣지 않고 `.env`(gitignore)에만 보관합니다.
5. **단어 앵커 & 조회수 훅 원칙**:
   - 첫 0~1.5초 3중 일치 훅(시각+음성+중앙 대형 2줄 텍스트), 무인사 오프닝, 구걸형 CTA("구독 좋아요") 금지.
   - 모든 씬 타이밍은 `Words` (`w("키워드")`)에 바인딩합니다.
6. **시각 QA + 9항목 사전 검수 의무화 (컷오프·무음·여백 원천 차단)**:
   - 다국가 나열·비교 샷은 반드시 `View.fit_points(...)`로 자동 프레이밍하고 `scene.py`에 `FRAME_CHECKS`를 선언합니다.
   - `make.py final` 전 반드시 `make.py sheet <project>` + 핵심 시점의 `make.py stills <project> <t...>`로 시각 검수하고, `make.py check <project>`의 **9항목 게이트**(길이·용량·훅·CTA·밈·로열티프리 BGM·메타데이터/AI표시·세이프존 프레이밍·**실제 MP4 AAC 오디오 및 음량 검증**)를 통과합니다.
   - `TILE_PROVIDER = "s2"` + `ATTRIBUTION = True` 및 `out/<project>_credits.txt` 출력을 유지합니다.
