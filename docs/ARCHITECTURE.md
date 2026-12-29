# 시스템 아키텍처 v2.2 (Architecture)

`atlas-shorts`는 결정적(Deterministic) **Python + PyCairo + OpenCV + Shapely + CairoSVG + FFmpeg** 기본 렌더러(3D 구체 지구본 + 2.5D 깊이맵 시차 건물 + 선언형 `storyboard.yaml` 포함)와, **WebGL 3D 하이브리드 렌더러(`Python Timeline JSON → MapLibre GL JS 3D Terrain/Buildings + Remotion 4`)** 를 함께 제공하는 지도 쇼츠 제작·검증 엔진입니다.

---

## 1. 전체 파이프라인 흐름

```text
script.txt + metadata.json (+ data/channel_metrics.json VPH 훅 가중치)
   │
   ├─► [make.py tts / align]     ──► vo/voice.wav + vo/words.json (Gemini 3.8 TTS + faster-whisper)
   ├─► [make.py asset fetch]     ──► projects/<name>/assets/cutouts/*.png|.svg + .asset.json (누끼·스티커)
   ├─► [make.py meme fetch]      ──► projects/<name>/assets/memes/<clip>.mp4 + .meme.json (GIPHY/Vlipsy)
   │
scene.py 또는 storyboard.yaml (단어 앵커 + camera + FRAME_CHECKS + BUILDINGS + MEMES + SFX + HIGHLIGHTS)
   │
   ├─► [make.py sheet / stills]  ──► contact_sheet.png & 다국가 프레이밍 시각 검수
   ├─► [make.py check]           ──► 9항목 출고 검수 (길이·용량·훅·자막·CTA·밈·BGM·메타·세이프존 2.5D 프레이밍·오디오)
   │
   ├─► [경로 A: 기본 PyCairo CPU 렌더러]
   │     [make.py render / final]──► EOX Sentinel-2 2024/NASA/VIIRS + 3D 지구본 + 단일 패스 2.5D 와핑 + 워커 풀 재사용
   │                             ──► VO + 벡터화 SFX + 밈 효과음 + 사이드체인 덕킹 BGM (-14 LUFS)
   │                             ──► out/<project>.mp4 (≤60MB) + out/<project>_credits.txt
   │
   └─► [경로 B: WebGL 3D 하이브리드 렌더러 (docs/HYBRID_RENDERER.md)]
         [make.py export-timeline] ──► out/<project>_timeline.json (atlas-shorts/timeline/v1)
         [make.py render-hybrid]   ──► web-renderer/ (MapLibre GL JS 3D DEM/Buildings + Remotion 4) + Python 오디오 믹스
                                   ──► out/<project>_hybrid.mp4 (≤60MB) + out/<project>_credits.txt
```

---

## 2. 프레임 합성 레이어 스택 (Bottom → Top)

매 프레임(`render_frame`)은 아래 레이어로 결정적 합성됩니다:

1. **Satellite / Night / Blueprint / 3D Globe Base** (`engine/tiles.py`, `engine/globe3d.py`, `engine/canvas.py`): EOxCloudless Sentinel-2 2024 (`s2`, CC BY 4.0 — 해안 가짜 육지 결함 제거), NASA Blue Marble (`nasa`), NASA VIIRS Black Marble (`viirs`), 네이티브 3D 정사투영 지구본(`draw_globe_3d`).
2. **Dynamic 2D/2.5D Camera Transform** (`engine/camera.py`, `engine/canvas.py`): `View.fit_points` 자동 프레이밍, van Wijk–Nuij 비행(`fly`), 휘프-팬(`whip`), 줌 펀치(`punch`), 충격 진동(`shake`), 핸드헬드 호흡(`breathe`), 단일 패스 3×3 `warpPerspective` 2.5D 틸트/회전(`apply_perspective_25d` + `project_25d`).
3. **Era Grade & Vignette**: 현대 위성(`vintage=0.0` 정수 LUT 고속 경로) ↔ 고지도 양피지(`vintage=1.0`) 실시간 그레이딩.
4. **Borders, Masks & Maritime Buffers** (`engine/canvas.py`, `engine/geo.py`): 행정/국가 경계선, 스포트라이트 디밍, 화이트보드 마스크, 사선 해칭, 12해리 영해 버퍼, 거리장 영역 확산.
5. **Flag Masking, Arcs & Collision VFX**: 본토 최적화 국기 폴리곤 마스킹(`fill_flag(..., fit_main_ring=True)`), 구면 실크기 비교(`moved_to`), 대권 경로(`arc`), 경계선 충돌 스파크, 동심원 파동.
6. **2.8D Real Buildings, Cutouts & Articulated Sprites** (`engine/buildings.py`, `engine/assets.py`, `engine/sprites.py`):
   - **실사 건물 공용 모듈(`engine/buildings.py`)**: 위경도 `(lon, lat)` + `project_25d` 앵커링, 카메라 회전 연동 2.5D 깊이맵 메시 시차(parallax), 지면 안개(ground haze) + 매트 그림자(네온 글로우·반짝임 전면 금지), 5종 단건 상승 연출(`ground_rise`, `popup_unfold`, `blueprint_reveal`, `spring_drop`, `construction_morph`).
   - **관절 2D 캐릭터(`engine/sprites.py`)**: 15역할·18액션·10표정 관절 캐릭터(마스코트·이모지 배지 금지).
7. **Map Place Labels & Speech Callouts** (`engine/typography.py`): Gmarket Sans Bold/Medium 지명 라벨, 지도 위 말풍선 콜아웃(`speech_callout`).
8. **Infographics & Stamps** (`engine/infographics.py`): Gmarket Sans Bold 크림 카드, 카운트업 숫자, 픽토그램, 도장 스탬프.
9. **Brand Hook, CTA & Transient Year** (`engine/brand.py`, `engine/typography.py`): 0~2.5초 중앙 훅 배너(`hook_banner`), 일시적 연도 팝업(`year_header`, `y=295`), 엔딩 논쟁 CTA 카드(`cta_question_card`). *(상단 진행 바·챕터 필 금지 — [`STYLE_GUIDE.md`](STYLE_GUIDE.md) 참조)*
10. **Organic & Analog Transitions** (`engine/transitions.py`): 구름 와이프(`cloud_wipe`) & VHS 수평 스캔라인(`vhs_fast_forward`).
11. **Real Reaction Memes & Meme SFX** (`engine/memes.py`, `engine/audio.py`): GIPHY API / Vlipsy / 로컬 클립 PiP·Cut 합성 + 밈 효과음 자동 믹싱.
12. **Auto-Composited Boxless Kinetic Subtitles & CC BY Attribution** (`engine/render.py`, `engine/typography.py`): 씬이 `SUBTITLES`/`SUBS`를 선언하면 엔진이 자동으로 **박스 없는 중앙 정렬 키네틱 자막**(`style="kinetic"`)을 합성하며, 좌상단에 CC BY 4.0 출처를 표기합니다.

---

## 3. 하드 가드레일 (30~60초 / ≤60MB / 9항목 검수 / 수익화 안전)

- **길이 30~60초 (권장 30~40초 단일 스토리 / 42~52초 TOP 4–5 랭킹, 안전 마진 `≤58.0s`, 하드 상한 `60.0s`)**.
- **용량 ≤ 60.0MB**: `render.py`가 목표 용량(`55 MB` 마진) 기준으로 `-maxrate` / `-bufsize`를 자동 계산합니다.
- **세이프존 단일 진실 공급원(SSOT, `engine/brand.py`)**: `x: 62~920`, `y: 275~1460`. `make.py check` 8번 게이트가 2.5D 원근 투영까지 반영해 모든 `FRAME_CHECKS` 좌표의 이탈 여부를 검증합니다.
- **오디오 믹싱 (`engine/audio.py`)**: 108 BPM 비트 그리드(`engine/timing.py:BeatGrid`) 스냅 + FFmpeg `sidechaincompress` 보이스오버 연동 BGM 자동 덕킹 + `-14 LUFS` 마스터링.
- **저작권·크레딧 안전**:
  - 위성 타일: EOxCloudless Sentinel-2 2024 (`CC BY 4.0`, `ATTRIBUTION = True` 강제) / NASA Blue Marble & VIIRS (Public Domain)
  - 폰트: `assets/fonts/GmarketSansTTF*.ttf` (Gmarket Inc., 상업/영상/재배포 무료) + Noto CJK KR (SIL OFL)
  - BGM: `assets/music/CATALOG.json` (채널 시그니처 `signature` + YouTube Audio Library, 0% Content ID 클레임)
  - 밈·에셋 크레딧: `assets/memes/*.meme.json` + `assets/cutouts/*.asset.json` 자동 수집 → `out/<project>_credits.txt`.
