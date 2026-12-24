# AGENTS.md — Atlas Shorts v2 작업 규약

이 저장소에서 새 한국어 지도 다큐멘터리 쇼츠를 기획·구현·렌더링하는 모든 AI 에이전트는 아래 규약을 따릅니다.

1. **문서 우선 숙지**: 코드를 작성하기 전에 [`docs/HOOKS_RETENTION.md`](docs/HOOKS_RETENTION.md), [`docs/STYLE_GUIDE.md`](docs/STYLE_GUIDE.md), [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md), [`SKILL.md`](SKILL.md)를 반드시 확인합니다.
2. **하드 가드레일 준수**:
   - 해상도: `1080 × 1920` (9:16), `30 fps`
   - 길이: **30~60초 (최적 38~52초, 하드 상한 `60.0초` 엄수 — 60초 초과 음원 클레임 글로벌 차단 방지)**
   - 용량: **반드시 `60.0 MB` 이하**
   - 세이프존: 우측 `12.2%`(x>948) 및 하단 `24%`(y>1460)에 핵심 그래픽·자막 절대 배치 금지
3. **브랜드 & 타이포그래피 규약**:
   - 모든 핵심 한국어 텍스트(훅 배너, 자막, 카드, 지명)는 **중앙 정렬 + 두꺼운 `Gmarket Sans Bold` (`assets/fonts/GmarketSansTTFBold.ttf`)** 를 사용합니다.
   - 상단 진행 게이지 바, 상단 소제목/챕터 블럭은 **넣지 않으며**, 연도 헤더(`year_header`)는 해당 연도가 언급·전환될 때만 1.5~2.2초 동안 일시적으로 표시 후 페이드아웃합니다. (대시보드 HUD·네온 박스·자막 배경 상자도 금지!)
4. **역동적 애니메이션 & 밈 삽입**:
   - 정적 캐릭터 금지: 모든 캐릭터는 `action` (`walk`/`wave`/`cheer`/`shock`/`angry`/`talk`)과 `t=fr.t`, `pop_p`를 연결해 살아 움직이게 합니다. 카메라에는 `punch`/`shake`/`whip`/`breathe`를 활용합니다.
   - 중반 마이크로 훅에 `MEMES` (GIPHY API 또는 Vlipsy/`agent-memes` 실제 리액션 클립 — `make.py meme search` → `preview` 시각 확인 → `fetch`)를 1~2회 배치하되, 총 비중 `≤20%` 및 단일 클립 `≤3.5s`를 지켜 `Reused Content` 정책을 통과합니다. **AI 생성 이미지를 실제 밈 클립으로 대체하는 것은 절대 금지합니다.**
   - `GEMINI_API_KEY`, `GIPHY_API_KEY`, `VLIPSY_API_KEY` 등 비밀키는 절대 코드나 커밋에 넣지 않고 `.env`(gitignore)에만 보관합니다.
5. **단어 앵커 & 조회수 훅 원칙**:
   - 첫 0~1.5초 3중 일치 훅(시각+음성+중앙 대형 2줄 텍스트), 무인사 오프닝, 구걸형 CTA("구독 좋아요") 금지.
   - 모든 씬 타이밍은 `Words` (`w("키워드")`)에 바인딩합니다.
6. **시각 QA + 7항목 사전 검수 의무화**:
   - `make.py final` 전 반드시 `make.py sheet <project>`로 시각 검수하고, `make.py check <project>`의 7항목 게이트(길이·용량·훅·CTA·밈·로열티프리 BGM·메타데이터/AI표시)를 통과합니다.
   - `TILE_PROVIDER = "s2"` + `ATTRIBUTION = True` 및 `out/<project>_credits.txt` 출력을 유지합니다.
