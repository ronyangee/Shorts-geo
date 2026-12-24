# AGENTS.md — Atlas Shorts v2 작업 규약

이 저장소에서 새 한국어 지도 다큐멘터리 쇼츠를 기획·구현·렌더링하는 모든 AI 에이전트는 아래 규약을 따릅니다.

1. **유일한 공통 스타일 기준 문서(SSOT)**: 모든 시각·타이포·상단 레이아웃·밈·효과음 공통 규칙은 오직 [`docs/STYLE_GUIDE.md`](docs/STYLE_GUIDE.md) §1~§4를 기준으로 삼습니다. 프로젝트별 예외가 필요할 때만 `docs/STYLE_GUIDE.md` §5 절차에 따라 `metadata.json`의 `style_overrides`와 `scene.py` 독스트링에 명시합니다. 훅·리텐션·정책은 [`docs/HOOKS_RETENTION.md`](docs/HOOKS_RETENTION.md)를 따릅니다.
2. **하드 가드레일 준수**:
   - 해상도: `1080 × 1920` (9:16), `30 fps`
   - 길이: **30~60초 (최적 38~52초, 하드 상한 `60.0초` 엄수 — 60초 초과 음원 클레임 글로벌 차단 방지)**
   - 용량: **반드시 `60.0 MB` 이하**
   - 세이프존: 우측 `12.2%`(x>948) 및 하단 `24%`(y>1460)에 핵심 그래픽·자막 절대 배치 금지
3. **공통 스타일 기본값 요약 (상세 기준: `docs/STYLE_GUIDE.md`)**:
   - `Gmarket Sans Bold` 중앙 정렬 타이포그래피, 깨끗한 상단 여백(진행 바·챕터 필 기본 미사용, 연도 헤더 1.5~2.2초 일시 표시), 역동적 캐릭터·카메라 모션 적용.
4. **실제 리액션 밈 & 밈 효과음**:
   - 중반 마이크로 훅에 `MEMES` (GIPHY API 또는 Vlipsy/`agent-memes` 실제 리액션 클립 — `make.py meme search` → `preview` 시각 검수 → `fetch`) + 밈 전용 효과음(`sfx="what"|"bwek"|"applause"|"vine_boom"` 등)을 1~2회 배치하되, 총 비중 `≤20%` 및 단일 클립 `≤3.5s`를 지킵니다. **AI 생성 이미지를 실제 밈 클립으로 대체하는 것은 절대 금지합니다.**
   - `GEMINI_API_KEY`, `GIPHY_API_KEY`, `VLIPSY_API_KEY` 등 비밀키는 절대 코드나 커밋에 넣지 않고 `.env`(gitignore)에만 보관합니다.
5. **단어 앵커 & 조회수 훅 원칙**:
   - 첫 0~1.5초 3중 일치 훅(시각+음성+중앙 대형 2줄 텍스트), 무인사 오프닝, 구걸형 CTA("구독 좋아요") 금지.
   - 모든 씬 타이밍은 `Words` (`w("키워드")`)에 바인딩합니다.
6. **시각 QA + 8항목 사전 검수 의무화 (컷오프 원천 차단)**:
   - 다국가 나열·비교 샷은 반드시 `View.fit_points(...)`로 자동 프레이밍하고 `scene.py`에 `FRAME_CHECKS`를 선언합니다.
   - `make.py final` 전 반드시 `make.py sheet <project>` + 다국가 나열 시점의 `make.py stills <project> <t...>`로 시각 검수하고, `make.py check <project>`의 **8항목 게이트**(길이·용량·훅·CTA·밈·로열티프리 BGM·메타데이터/AI표시·**세이프존 프레이밍 검증**)를 통과합니다.
   - `TILE_PROVIDER = "s2"` + `ATTRIBUTION = True` 및 `out/<project>_credits.txt` 출력을 유지합니다.
