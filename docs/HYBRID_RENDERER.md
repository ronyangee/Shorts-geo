# P2 하이브리드 렌더러 가이드 (Python Timeline → MapLibre GL JS + Remotion)

`Atlas Shorts v2.1`은 기존 **PyCairo CPU 결정론적 렌더러**와 함께, 2.5D/3D WebGL 지도 비행과 React 스프링 모션을 지원하는 **P2 하이브리드 렌더러(`web-renderer/`)** 를 제공합니다.

---

## 1. 역할 분리 아키텍처

```text
projects/<name>/
  ├── script.txt + metadata.json
  ├── vo/voice.wav + vo/words.json        (Python: Gemini 3.8 TTS + faster-whisper)
  ├── assets/cutouts/*.png|.svg           (Python: make.py asset fetch --cutout --sticker)
  ├── assets/memes/*.mp4 + .meme.json     (Python: make.py meme fetch)
  └── scene.py                            (단어 앵커, camera, SUBTITLES, WORLD_PINS, CALLOUTS, TRANSITIONS, MEMES)
          │
          ▼  python3 make.py export-timeline <project>
out/<project>_timeline.json               (schema: "atlas-shorts/timeline/v1")
          │
          ▼  python3 make.py render-hybrid <project>
  1) Remotion + MapLibre GL JS  ──► 1080×1920 30fps 무음 WebGL MP4 (스프링 스티커·말풍선·자막·구름 와이프)
  2) Python audio.mix_project   ──► VO + SFX + 밈 효과음 + 로열티프리 BGM (-14 LUFS)
  3) FFmpeg mux                 ──► out/<project>_hybrid.mp4 (≤60MB) + out/<project>_credits.txt
```

---

## 2. 타임라인 JSON 스키마 (`atlas-shorts/timeline/v1`)

[`engine/timeline_export.py`](../engine/timeline_export.py)가 `scene.py`를 분석해 아래 구조의 결정론적 JSON을 생성합니다:

- `schema`: `"atlas-shorts/timeline/v1"`
- `width`, `height`, `fps`, `duration`: 캔버스 규격 (`1080`, `1920`, `30`, `30~60s`)
- `tile_provider`: `"s2"` | `"nasa"` | `"viirs"`
- `camera_samples`: 10Hz 간격으로 샘플링된 `{t, lon, lat, width_deg, zoom, pitch, bearing}` 배열 (Remotion에서 매 프레임 선형 보간)
- `subtitles`: `{t0, t1, text, style, bar_mode}` (`"bottom_bar"` 또는 `"kinetic"`)
- `highlights`: 키워드별 강조 컬러 매핑 (`#FFD44C`, `#D63830` 등)
- `hook`: `{kicker, lines, t0, t1}`
- `world_pins`: `scene.WORLD_PINS`에서 추출한 위경도 고정 스티커 배열 (`lon, lat, src, appear_t, disappear_t, base_px, label`)
- `callouts`: `scene.CALLOUTS`에서 추출한 지도 위 말풍선 배열 (`lon, lat, text, t0, t1, pointer`)
- `transitions`: `scene.TRANSITIONS` (`cloud_wipe`, `vhs_fast_forward`)
- `memes`: `scene.MEMES` 목록

---

## 3. 설치 및 실행 방법

```bash
# 1) Node.js 의존성 설치 (최초 1회, Node 20+ 권장)
cd web-renderer
npm install
npm run typecheck

# 2) 프로젝트 타임라인 JSON 내보내기 (저장소 루트에서 실행)
cd ..
python3 make.py export-timeline nuclear_top5_2026

# 3) Remotion 프리뷰 스튜디오로 브라우저에서 실시간 확인 (선택)
cd web-renderer && npm run studio

# 4) 헤드리스 WebGL 하이브리드 렌더링 + Python 오디오 믹싱
cd ..
python3 make.py render-hybrid nuclear_top5_2026
```

> **참고**: Headless 환경이나 CI에서 `esbuild` 포스트인스톨 스크립트가 차단된 경우 `cd web-renderer && npm rebuild esbuild`를 1회 실행하세요. MapLibre GL JS WebGL 렌더링에는 Chromium/Chrome 및 GPU(또는 SwiftShader WebGL) 환경이 필요합니다.
