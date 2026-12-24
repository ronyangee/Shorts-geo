---
name: atlas-shorts
description: Turn a Korean history, mystery, geopolitics, or statistics script into a 9:16 editorial documentary map Short (<=30s, <=60MB) with satellite/vintage maps, flag polygon masking, 2D cartoon sprites, cream-white infographic cards, word-synced subtitles, procedural SFX, and documentary BGM.
---

# Atlas Shorts Skill

## Workflow

1. **대본 작성 (`script.txt`)**: 한국어 180~240자(24~29초 목표), 2~4초 단위로 시각 사건이 터지는 7~8개 절로 구성.
2. **프로젝트 초기화 & TTS 타이밍**:
   ```bash
   python3 make.py new <name> --text script.txt
   python3 make.py tts <name> --voice ko-KR-InJoonNeural --rate +10%
   python3 make.py words <name>
   ```
   *(실제 녹음 음성이 있다면 `projects/<name>/vo/voice.mp3`에 넣고 `python3 make.py align <name>` 실행)*
3. **지명/좌표 확인**:
   ```bash
   python3 make.py find "서호주"
   python3 make.py find "Texas"
   ```
4. **비트 시트 설계 및 `projects/<name>/scene.py` 작성**:
   - [`docs/STYLE_GUIDE.md`](docs/STYLE_GUIDE.md)와 [`docs/RECIPES.md`](docs/RECIPES.md) 준수.
   - 모든 카메라 이동은 단어 `0.15~0.25s` 선행, 스프라이트/카드/SFX는 정확한 단어 위에 배치.
   - `SUBTITLES = build_subtitles(VW)`로 2~5단어 보이스오버 싱크 자막 자동 연결.
5. **컨택트 시트 시각 QA (필수)**:
   ```bash
   python3 make.py sheet <name> --every 1.5
   python3 make.py stills <name> 2.0 8.5 14.0 22.0
   ```
   이미지를 직접 확인하여 겹침·빈 바다·세이프존 위반을 수정한 뒤 최종 렌더로 진행.
6. **최종 렌더 & 믹싱 & 검증**:
   ```bash
   python3 make.py final <name>
   ```
   결과물: `out/<name>.mp4` (`≤30s`, `≤60MB`, `-14 LUFS`), `out/<name>_credits.txt`.
