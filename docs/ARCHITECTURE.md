# 시스템 아키텍처 v2.1 (Architecture)

`atlas-shorts`는 결정적(Deterministic) **Python + PyCairo + OpenCV + Shapely + CairoSVG + FFmpeg** 기본 렌더러와, 선택적 **P2 WebGL 하이브리드 렌더러(`Python Timeline JSON → MapLibre GL JS + Remotion 4`)** 를 함께 제공하는 지도 쇼츠 제작·검증 엔진입니다.

---

## 1. 전체 파이프라인 흐름

```text
script.txt + metadata.json
   │
   ├─► [make.py tts / align]     ──► vo/voice.wav + vo/words.json (Gemini 3.8 TTS + faster-whisper)
   ├─► [make.py asset fetch]     ──► projects/<name>/assets/cutouts/*.png|.svg + .asset.json (누끼·스티커)
   ├─► [make.py meme fetch]      ──► projects/<name>/assets/memes/<clip>.mp4 + .meme.json (GIPHY/Vlipsy)
   │
scene.py (단어 앵커 + camera + FRAME_CHECKS + WORLD_PINS + CALLOUTS + MEMES + SFX + HIGHLIGHTS)
   │
   ├─► [make.py sheet / stills]  ──► contact_sheet.png & 다국가 프레이밍 시각 검수
   ├─► [make.py check]           ──► 8항목 출고 검수 (길이·용량·훅·CTA·밈·BGM·메타·세이프존 프레이밍)
   │
   ├─► [경로 A: 기본 PyCairo CPU 렌더러]
   │     [make.py render / final]──► Sentinel-2/NASA/VIIRS 타일 + 2초 청크 멀티프로세스 + 2.5D 원근 와핑
   │                             ──► VO + 절차적 SFX + 밈 효과음 + 로열티프리 BGM (-14 LUFS)
   │                             ──► out/<project>.mp4 (≤60MB) + out/<project>_credits.txt
   │
   └─► [경로 B: P2 WebGL 하이브리드 렌더러 (docs/HYBRID_RENDERER.md)]
         [make.py export-timeline] ──► out/<project>_timeline.json (atlas-shorts/timeline/v1)
         [make.py render-hybrid]   ──► web-renderer/ (MapLibre GL JS + Remotion 4) + Python 오디오 믹스
                                   ──► out/<project>_hybrid.mp4 (≤60MB) + out/<project>_credits.txt
```

---

## 2. 프레임 합성 레이어 스택 (Bottom → Top)

매 프레임(`render_frame`)은 아래 레이어로 결정적 합성됩니다:

1. **Satellite / Night / Blueprint Base** (`engine/tiles.py`, `engine/canvas.py`): EOxCloudless Sentinel-2 2016 (`s2`, CC BY 4.0), NASA Blue Marble (`nasa`), NASA VIIRS Black Marble 야간 불빛 (`viirs`), 청사진 모눈 배경(`blueprint_backdrop`).
2. **Dynamic 2D/2.5D Camera Transform** (`engine/camera.py`, `engine/canvas.py`): `View.fit_points` 자동 프레이밍, van Wijk–Nuij 비행(`fly`), 고속 휘프-팬(`whip`), 줌 펀치(`punch`), 충격 진동(`shake`), 핸드헬드 호흡(`breathe`), 2.5D 틸트/회전(`pitch`, `bearing`, `apply_perspective_25d` + `project_25d`).
3. **Era Grade & Vignette**: 현대 위성(`vintage=0.0`) ↔ 고지도 양피지(`vintage=1.0`) 실시간 NumPy 그레이딩.
4. **Borders, Masks & Maritime Buffers** (`engine/canvas.py`, `engine/geo.py`): 행정/국가 경계선, 스포트라이트 디밍, 화이트보드 마스크(`fill_canvas_mask`), 사선 해칭(`fill_hatch`), 12해리 영해 버퍼(`buffer_polygon_km`), 거리장 영역 확산(`flood_reveal_mask`).
5. **Flag Masking, Arcs & Collision VFX**: 본토 최적화 국기 폴리곤 마스킹(`fill_flag(..., fit_main_ring=True)`), 구면 실크기 비교(`moved_to`), 대권 경로(`arc`), 경계선 충돌 스파크(`boundary_sparks`), 동심원 파동(`ripple_waves`).
6. **World-Space Cutouts & Articulated 2D Sprites** (`engine/assets.py`, `engine/sprites.py`): 위경도 고정 실사 누끼·SVG 로고 스티커(`WorldLayer`, `WorldPin`, `pack_points_in_polygon`) + 관절 보행·행진·감정 캐릭터 및 3D 데이터 기둥.
7. **Map Place Labels & Speech Callouts** (`engine/typography.py`): Gmarket Sans Bold 지명 라벨, 맥동 비콘, 지도 위 말풍선 콜아웃(`speech_callout`).
8. **Infographics & Stamps** (`engine/infographics.py`): Gmarket Sans Bold 크림 카드, 카운트업 숫자, 픽토그램, 도장 스탬프.
9. **Brand Hook, CTA & Transient Year** (`engine/brand.py`, `engine/typography.py`): 0~2.5초 중앙 훅 배너(`hook_banner`), 일시적 연도 팝업(`year_header`, 1.5~2.2초), 엔딩 논쟁 CTA 카드(`cta_question_card`). *(공통 기본값 기준 상단 진행 바·챕터 필 미사용 — [`STYLE_GUIDE.md`](STYLE_GUIDE.md) 참조)*
10. **Organic & Analog Transitions** (`engine/transitions.py`): 구름 와이프 시대 전환(`cloud_wipe`) & VHS 수평 스캔라인(`vhs_fast_forward`).
11. **Real Reaction Memes & Meme SFX** (`engine/memes.py`, `engine/audio.py`): GIPHY API / Vlipsy(`agent-memes`) / 로컬 클립 PiP·Cut 합성 + 밈 전용 효과음(`what`, `bwek`, `applause`, `vine_boom` 등) 자동 믹싱.
12. **Subtitles & CC BY Attribution**: 중앙 정렬 키네틱 자막(`style="kinetic"`) 또는 Mapledge 하단 바 자막(`style="bottom_bar"`) + 좌상단 CC BY 4.0 위성 출처.

---

## 3. 하드 가드레일 (30~60초 / ≤60MB / 8항목 검수 / 수익화 안전)

- **길이 30~60초 (하드 상한 `60.0s`)**: 60초를 초과하면 외부 음원 클레임 시 전 세계 차단 리스크가 생기므로 `render.py`가 `DURATION > 60.0`을 하드 차단합니다.
- **용량 ≤ 60.0MB**: `render.py`가 목표 용량(`55 MB` 마진) 기준으로 `-maxrate` / `-bufsize`를 자동 계산합니다.
- **8번 게이트 세이프존 프레이밍 (`FRAME_CHECKS`)**: 다국가 나열 시점의 모든 좌표가 세이프존(`x:62~948`, `y:140~1460`) 안에 들어오지 않으면 `make.py check`가 즉시 FAIL 처리합니다.
- **저작권·크레딧 안전**:
  - 위성 타일: EOxCloudless Sentinel-2 2016 (`CC BY 4.0`, `ATTRIBUTION = True` 강제) / NASA Blue Marble & VIIRS (Public Domain)
  - 폰트: `assets/fonts/GmarketSansTTF*.ttf` (Gmarket Inc., 상업/영상/재배포 무료) + Noto CJK KR (SIL OFL)
  - BGM: YouTube Audio Library (로열티 프리, 0% Content ID 클레임)
  - 밈·에셋 크레딧: `assets/memes/*.meme.json` + `assets/cutouts/*.asset.json` 자동 수집 → `out/<project>_credits.txt`.

