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
3. **지명 조회 & 실제 리액션 밈 준비 (GIPHY API / Vlipsy)**:
   ```bash
   python3 make.py find "서호주"
   python3 make.py meme search "shocked reaction" --limit 6
   python3 make.py meme preview giphy:<ID>   # 반드시 3컷 시각 확인!
   python3 make.py meme fetch <name> giphy:<ID> --name shocked_clip
   ```
   *(AI 생성 이미지를 밈 클립으로 대체 금지. `MEMES` 항목에 `sfx="what"|"bwek"|"applause"|"vine_boom"` 등 밈 전용 효과음을 지정합니다.)*
4. **역동적 `projects/<name>/scene.py` 작성**:
   - **단일 스타일 기준**: [`docs/STYLE_GUIDE.md`](docs/STYLE_GUIDE.md) §1~§4 공통 기본값 준수(상단 진행 바·챕터 필 기본 미사용, 연도 헤더 1.5~2.2초 일시 표시, `brand.hook_banner`, `brand.cta_question_card`, `voiceover_subtitle(..., highlights=HIGHLIGHTS)`). 프로젝트별 테마/시각화 예외는 §5 절차에 따라 `style_overrides`로 선언합니다.
   - **다국가 프레이밍 & 국기 마스킹**: 2개국 이상 동시 노출 샷은 반드시 `View.fit_points(...)`를 사용하고 `FRAME_CHECKS`를 선언합니다. 순위·국가 나열 장면은 `fr.fill_flag(sr, iso2, fit_main_ring=True)`로 국기를 채웁니다.
   - 살아 움직이는 캐릭터(`walk`, `marching_crowd`, `wave`, `cheer`, `shock`, `angry`) + `cam.punch` / `cam.shake` / `cam.whip` / `cam.breathe`.
   - 2.5~4초마다 패턴 인터럽트 및 `MEMES` (총 비중 ≤20%, 클립 ≤3.5s) 배치.
5. **컨택트 시트 + 핵심 비트 스틸 시각 QA + 8항목 사전 검수 (필수)**:
   ```bash
   python3 make.py check <name>                 # 8항목 게이트 (세이프존 프레이밍 컷오프 검증 포함!)
   python3 make.py sheet <name> --every 2.0
   python3 make.py stills <name> <다국가_비트_초>  # 나열 시점 정밀 시각 확인
   ```
6. **최종 렌더 & 믹싱 & 검증**:
   ```bash
   python3 make.py final <name>
   ```
   결과물: `out/<name>.mp4` (`30~60s`, `≤60MB`, `-14 LUFS`), `out/<name>_credits.txt`.
