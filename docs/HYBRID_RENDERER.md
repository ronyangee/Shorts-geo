# P2 WebGL 3D 하이브리드 렌더러 가이드 (Python Timeline → MapLibre GL JS 3D + Remotion)

`Atlas Shorts v2.2`는 기본 **PyCairo CPU 결정론적 렌더러**(네이티브 `engine/globe3d.py` + `engine/buildings.py` 포함)와 함께, **3D 지형 DEM(`raster-dem`) · 3D 건물 압출(`fill-extrusion`) · WebGL 카메라 비행**을 지원하는 **WebGL 하이브리드 렌더러(`web-renderer/`)** 를 제공합니다.

---

## 1. 역할 분리 아키텍처

```text
projects/<name>/
  ├── script.txt + metadata.json
  ├── vo/voice.wav + vo/words.json        (Python: Gemini 3.8 TTS + faster-whisper)
  ├── assets/cutouts/*.png|.svg           (Python: make.py asset fetch --cutout --sticker)
  ├── assets/memes/*.mp4 + .meme.json     (Python: make.py meme fetch)
  └── scene.py 또는 storyboard.yaml        (단어 앵커, camera, SUBTITLES, BUILDINGS, WORLD_PINS, CALLOUTS, MEMES)
          │
          ▼  python3 make.py export-timeline <project>
out/<project>_timeline.json               (schema: "atlas-shorts/timeline/v1")
          │
          ▼  python3 make.py render-hybrid <project>
  1) Remotion + MapLibre GL JS  ──► 1080×1920 30fps 무음 WebGL MP4
                                    (EOX 2024 위성 + AWS Terrarium 3D DEM + OpenFreeMap 3D 건물
                                     + 실사 건물/스티커 + 밈 + 박스 없는 키네틱 자막)
  2) Python audio.mix_project   ──► VO + 벡터화 SFX + 밈 효과음 + 사이드체인 덕킹 BGM (-14 LUFS)
  3) FFmpeg mux                 ──► out/<project>_hybrid.mp4 (≤60MB) + out/<project>_credits.txt
```

---

## 2. 타임라인 JSON 스키마 (`atlas-shorts/timeline/v1`)

[`engine/timeline_export.py`](../engine/timeline_export.py)가 `scene.py` 또는 `storyboard.yaml`을 분석해 아래 결정론적 JSON을 생성합니다:

- `schema`: `"atlas-shorts/timeline/v1"`
- `width`, `height`, `fps`, `duration`: 캔버스 규격 (`1080`, `1920`, `30`, `30–58s`)
- `tile_provider`: `"s2"` (EOX Sentinel-2 2024) | `"nasa"` | `"viirs"`
- `terrain_3d`, `buildings_3d`, `globe_3d`: AWS Terrarium 3D DEM 지형·OpenFreeMap 3D 건물 압출·구체 투영 토글
- `camera_samples`: 10Hz 간격으로 샘플링된 `{t, lon, lat, width_deg, zoom, pitch, bearing}` 배열
- `subtitles`: `{start, end, text}` (`SUBTITLES` / `SUBS` 모두 지원, 기본 박스 없는 `"kinetic"` 스타일 + `highlights` 키워드 컬러)
- `highlights`: 키워드별 강조 컬러 매핑 (`#FFD44C`, `#FF6B59` 등)
- `hook`: `{kicker, lines, start, end}`
- `buildings`: `scene.BUILDINGS`에서 추출한 위경도 고정 2.8D 실사 건물 목록
- `world_pins`: `scene.WORLD_PINS`에서 추출한 위경도 고정 이미지/로고 스티커 배열 (`pin.src` 실제 `<img>` 렌더링)
- `callouts`: `scene.CALLOUTS`에서 추출한 지도 위 말풍선 배열
- `transitions`: `scene.TRANSITIONS` (`cloud_wipe`, `vhs_ff`)
- `memes`: `scene.MEMES` PiP/Cut 밈 카드 목록

---

## 3. 설치 및 실행 방법

```bash
# 1) Node.js 의존성 설치 및 타입체크 (최초 1회, Node 20+ 권장)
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

> **참고**:
> - `AtlasShortComposition.tsx`는 `delayRender`에 4초 안전 타임아웃과 언마운트 시 `map.off("idle")` 정리를 내장해 헤드리스 환경에서 타일 지연으로 렌더가 멈추지 않습니다.
> - Headless 환경이나 CI에서 `esbuild` 포스트인스톨 스크립트가 차단된 경우 `cd web-renderer && npm rebuild esbuild`를 1회 실행하세요.
