---
name: atlas-shorts
description: Turn a Korean history, mystery, geopolitics, or statistics script into a high-retention 9:16 editorial documentary map Short (30–60s, <=60MB) with Gmarket Sans Bold centered typography, consistent brand UI/UX chrome, articulated moving 2D cartoon characters, dynamic camera punches/shakes, agent-memes reaction cutaways, word-synced subtitles, procedural SFX, royalty-free BGM, and 7-item YouTube policy QA.
---

# Atlas Shorts v2 Skill

## Workflow

1. **고유지율 38~52초 대본(`script.txt`) & `metadata.json` 작성**:
   - [`docs/HOOKS_RETENTION.md`](docs/HOOKS_RETENTION.md)의 6대 훅 중 선택, 무인사 오프닝, `0~2.5s HOOK` → `OPEN LOOP` → `BEAT 1` → `MICRO-HOOK + MEME` → `BEAT 2` → `PAYOFF` → `OPINION CTA / LOOP`.
   - 한국어 약 65~85단어 (공백 포함 240~340자).
   - `metadata.json`: 21~40자 모바일 제목, 3~5개 니치 해시태그, 고정 댓글 질문, `containsSyntheticMedia` 명시.
2. **프로젝트 초기화 & Gemini 3.8 Flash TTS 음성 생성 (30~60초 자동 맞춤)**:
   - `script.txt`에 `[style: surprised, casual Korean friend]` 같은 비트별 디렉팅과 `<laugh>` / `<short pause>` 인라인 태그를 넣을 수 있습니다.
   - `.env`에 `GEMINI_API_KEY`가 설정되어 있으면 `assets/voices.json`의 커스텀 디자인 보이스(`korean_20s_casual`)로 자연스러운 사람 톤 음성을 생성하고 `faster-whisper`로 단어별 밀리초 타임스탬프를 정렬합니다.
   ```bash
   python3 make.py new <name> --text script.txt
   python3 make.py tts <name> --engine gemini
   python3 make.py words <name>
   ```
   *(새 페르소나 제작: `python3 make.py voice design <alias> --prompt "..." --preview preview.wav` / 직접 녹음 시 `vo/voice.mp3` 배치 후 `python3 make.py align <name>`)*
3. **지명 조회 & 밈 후보 준비 (`agent-memes` 연동)**:
   ```bash
   python3 make.py find "서호주"
   python3 make.py meme suggest "shocked reaction taxes doubled" --limit 4
   python3 make.py meme preview vlipsy:<ID>
   python3 make.py meme fetch <name> vlipsy:<ID>
   ```
   *(API 키가 없다면 `AGENT_MEMES_LOCAL_DIRS` 로컬 폴더 또는 내장 `comic:shocked|angry|cheer` 컷어웨이 사용)*
4. **역동적 `projects/<name>/scene.py` 작성**:
   - [`docs/STYLE_GUIDE.md`](docs/STYLE_GUIDE.md) & [`docs/RECIPES.md`](docs/RECIPES.md) 준수.
   - `brand.progress_bar`, `brand.chapter_pill`, `brand.hook_banner`, `brand.cta_question_card`, `voiceover_subtitle(..., highlights=HIGHLIGHTS)` 적용.
   - 살아 움직이는 캐릭터(`walk`, `marching_crowd`, `wave`, `cheer`, `shock`, `angry`) + `cam.punch` / `cam.shake` / `cam.whip` / `cam.breathe`.
   - 2.5~4초마다 패턴 인터럽트 및 `MEMES` (총 비중 ≤20%, 클립 ≤3.5s) 배치.
5. **컨택트 시트 시각 QA + 7항목 사전 검수 (필수)**:
   ```bash
   python3 make.py sheet <name> --every 2.0
   python3 make.py check <name>
   ```
6. **최종 렌더 & 믹싱 & 검증**:
   ```bash
   python3 make.py final <name>
   ```
   결과물: `out/<name>.mp4` (`30~60s`, `≤60MB`, `-14 LUFS`), `out/<name>_credits.txt`.
