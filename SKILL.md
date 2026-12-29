---
name: atlas-shorts
description: Turn a Korean history, mystery, geopolitics, architecture, or statistics script into a high-retention 9:16 editorial documentary map Short (30–60s, <=60MB) with Gmarket Sans Bold centered kinetic subtitles, 2.8D depth-parallax real building cutouts, dynamic camera punches/shakes, channel signature sidechain-ducked BGM, agent-memes reaction cutaways, and 9-item YouTube policy QA.
---

# Atlas Shorts v2 Skill

## Workflow

1. **포맷별 고유지율 대본(`script.txt`) & `metadata.json` 작성 (`docs/HOOKS_RETENTION.md` §2 SSOT)**:
   - 단일 스토리·비교형 **30~40초** (55~75단어) / TOP 4~5 랭킹·건축 해설형 **42~52초** (70~95단어, 안전 마진 `≤58.0s`).
   - 첫 0~1.8초 충격 대비 훅 선제시, 무인사 오프닝, `HOOK` → `OPEN LOOP` → `BEAT 1` → `MICRO-HOOK + MEME` → `BEAT 2` → `PAYOFF` → `OPINION CTA / LOOP`.
   - `metadata.json`: 21~40자 모바일 제목, 3~5개 니치 해시태그, `containsSyntheticMedia` 명시.
2. **프로젝트 초기화 & Gemini 3.8 Flash TTS 음성 생성 (30~60초 자동 맞춤)**:
   - `script.txt`에 `[style: surprised, casual Korean friend]` 같은 비트별 디렉팅과 `<laugh>` / `<short pause>` 인라인 태그를 넣을 수 있습니다.
   - `.env`에 `GEMINI_API_KEY`가 설정되어 있으면 `assets/voices.json`의 커스텀 디자인 보이스(`korean_20s_casual`)로 자연스러운 사람 톤 음성을 생성하고 `faster-whisper`로 단어별 밀리초 타임스탬프를 정렬합니다.
   ```bash
   python3 make.py new <name> --text script.txt
   python3 make.py tts <name> --engine gemini
   python3 make.py words <name>
   ```
   *(새 페르소나 제작: `python3 make.py voice design <alias> --prompt "..." --preview preview.wav` / 직접 녹음 시 `vo/voice.mp3` 배치 후 `python3 make.py align <name>`)*
3. **지명 조회 & 실제 리액션 밈 준비 (GIPHY API / Vlipsy)**:
   ```bash
   python3 make.py find "서호주"
   python3 make.py meme search "shocked reaction" --limit 6
   python3 make.py meme preview giphy:<ID>   # 반드시 3컷 시각 확인!
   python3 make.py meme fetch <name> giphy:<ID> --name shocked_clip
   ```
   *(AI 생성 이미지를 밈 클립으로 대체 금지. `MEMES` 항목에 `sfx="what"|"bwek"|"applause"|"vine_boom"` 등 밈 전용 효과음을 지정합니다.)*
4. **역동적 `projects/<name>/scene.py` (또는 선언형 `storyboard.yaml`) 작성**:
   - **단일 스타일 기준**: [`docs/STYLE_GUIDE.md`](docs/STYLE_GUIDE.md) §1~§4 공통 기본값 준수(상단 진행 바·챕터 필 기본 미사용, 연도 헤더 `y ≥ 295px` 1.5~2.2초 일시 표시, `brand.hook_banner`, `brand.cta_question_card`, `SUBTITLES` 자동 합성).
   - **다국가 프레이밍 & 2.8D 실사 건물**: 2개국 이상 동시 노출 샷은 반드시 `View.fit_points(...)`와 `FRAME_CHECKS`를 선언하고, 실사 건축물은 `engine/buildings.py`로 지리 좌표(`(lon, lat)`)에 앵커링합니다.
   - 2.5~4초마다 패턴 인터럽트 및 `MEMES` (총 비중 ≤20%, 클립 ≤3.5s) 배치.
5. **컨택트 시트 + 핵심 비트 스틸 시각 QA + 9항목 사전 검수 (필수)**:
   ```bash
   python3 make.py check <name>                 # 9항목 게이트 (2.5D 세이프존 프레이밍·자막·AAC 오디오 검증 포함!)
   python3 make.py sheet <name> --every 2.0
   python3 make.py stills <name> <다국가_비트_초>  # 나열 시점 정밀 시각 확인
   ```
6. **최종 렌더 & 믹싱 & 검증**:
   ```bash
   python3 make.py final <name>
   ```
   결과물: `out/<name>.mp4` (`30~60s`, `≤60MB`, `-14 LUFS`), `out/<name>_credits.txt`.
