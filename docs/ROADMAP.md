# Atlas Shorts v2.1 고도화 로드맵 & 구현 현황 (Mapledge 벤치마크)

이 문서는 맵리지(Mapledge)급 실사 누끼·브랜드 로고 콜라주·2.5D 원근 지도·유기적 모션·WebGL 하이브리드 렌더링 역량을 `Shorts-geo`에 통합하기 위한 **P0 · P1 · P2** 실행 계획과 구현 완료 현황을 정리합니다.

---

## 1. 구현 완료 매트릭스 (P0 · P1 · P2 전체 구현 완료)

| 단계 | 핵심 기능 | 구현 모듈 / CLI | 상태 |
|---|---|---|---|
| **P0** | 실사 누끼 자동 배경제거 (`rembg` 선택 + OpenCV 코너 플러드/GrabCut 폴백) | [`engine/assets.py`](../engine/assets.py) — `remove_background()` | ✅ 완료 |
| **P0** | 다이컷 흰색 스티커 외곽선(`cv2.dilate`) + 드롭섀도우 + SVG(`cairosvg`) 로더 | [`engine/assets.py`](../engine/assets.py) — `stickerize()`, `load_asset_surface()` | ✅ 완료 |
| **P0** | 위경도 고정 영속 스티커 레이어 (줌 연동 + 2.5D 원근 투영 지원) | [`engine/assets.py`](../engine/assets.py) — `WorldPin`, `WorldLayer` | ✅ 완료 |
| **P0** | 폴리곤 내부 로고 겹침 방지 자동 패킹 (Shapely) | [`engine/assets.py`](../engine/assets.py) — `pack_points_in_polygon()` | ✅ 완료 |
| **P0** | Wikimedia Commons/URL/로컬 에셋 수집 + `.asset.json` 크레딧 자동 적재 | `make.py asset search\|fetch\|credits` + [`engine/render.py`](../engine/render.py) | ✅ 완료 |
| **P0** | 화이트보드형 밝은 미색 폴리곤 마스크 (`#ECECE6`) | [`engine/canvas.py`](../engine/canvas.py) — `Frame.fill_canvas_mask()` | ✅ 완료 |
| **P0** | 하단 반투명 바 자막 프리셋 (훅 코랄레드 / 본문 다크) + 지도 위 말풍선 콜아웃 | [`engine/typography.py`](../engine/typography.py) — `voiceover_subtitle(style="bottom_bar")`, `speech_callout()` | ✅ 완료 |
| **P1** | 2.5D 원근 틸트(`pitch`) & 회전(`bearing`) 카메라 보간 및 투영 | [`engine/camera.py`](../engine/camera.py) (`View.tilted`), [`engine/canvas.py`](../engine/canvas.py) (`apply_perspective_25d`, `project_25d`) | ✅ 완료 |
| **P1** | 구름 와이프(Cloud Wipe) 시대 전환 트랜지션 | [`engine/transitions.py`](../engine/transitions.py) — `cloud_wipe()` | ✅ 완료 |
| **P1** | 사선 해칭 채우기 (영해·분쟁지역 표현) | [`engine/canvas.py`](../engine/canvas.py) — `Frame.fill_hatch()` | ✅ 완료 |
| **P1** | 거리장 기반 영역 확산 마스크, 경계선 충돌 스파크, 동심원 파동, 청사진 모눈 배경 | [`engine/canvas.py`](../engine/canvas.py) — `flood_reveal_mask()`, `boundary_sparks()`, `ripple_waves()`, `blueprint_backdrop()` | ✅ 완료 |
| **P1** | NASA VIIRS Black Marble 야간 불빛 타일 프로바이더 | [`engine/tiles.py`](../engine/tiles.py) — `TILE_PROVIDER = "viirs"` | ✅ 완료 |
| **P1** | 영해 12해리(22.224km) 정확 구면 버퍼 폴리곤 (Shapely + PyProj AEQD) | [`engine/geo.py`](../engine/geo.py) — `buffer_polygon_km()` | ✅ 완료 |
| **P2** | `scene.py` → 버전 관리 타임라인 JSON 익스포터 (`atlas-shorts/timeline/v1`) | [`engine/timeline_export.py`](../engine/timeline_export.py), `make.py export-timeline` | ✅ 완료 |
| **P2** | MapLibre GL JS + Remotion 4 하이브리드 2.5D/3D WebGL 렌더러 | [`web-renderer/`](../web-renderer/), `make.py render-hybrid`, [`docs/HYBRID_RENDERER.md`](HYBRID_RENDERER.md) | ✅ 완료 |

---

## 2. 기술 스택 진화 구조

### 2.1 Python CPU 결정론적 엔진 (기본, 빠른 CI & 100% 재현성)
- **추가된 핵심 라이브러리 (`requirements.txt`)**:
  - `opencv-python-headless`: 2.5D 원근 와핑(`cv2.warpPerspective`), 스티커 외곽선(`cv2.dilate`), 거리장 기반 확산 마스크(`flood_reveal_mask`), 고속 배경제거 폴백
  - `shapely` + `pyproj`: 12해리 영해 버퍼 폴리곤(`buffer_polygon_km`), 폴리곤 내부 충돌 방지 로고 자동 패킹(`pack_points_in_polygon`)
  - `cairosvg`: 기업 SVG 로고·벡터 아이콘의 해상도 무손실 PyCairo 서피스 변환
  - *(선택)* `rembg[cpu]` / `onnxruntime`: 인물·사물 복잡한 배경의 고품질 ONNX 누끼 추출 시 설치하면 `remove_background(..., backend="auto")`가 자동 감지

### 2.2 P2 하이브리드 렌더링 파이프라인 (`Python 전처리 → MapLibre GL JS + Remotion`)
- **Python 계층 유지**: Gemini 3.8 TTS, `faster-whisper` 단어 정렬, `audio.py` SFX/밈 효과음/BGM 믹싱, `geo.py` 지리 데이터, `assets.py` 누끼/스티커, `make.py check` 8항목 출고 검수.
- **WebGL + React 렌더링 계층 (`web-renderer/`)**: `make.py export-timeline <project>`로 내보낸 `out/<project>_timeline.json`을 입력받아 MapLibre GL JS(2.5D/3D 카메라 비행·DEM 릴리프)와 Remotion 4(스프링 물리 스티커·말풍선·하단 바 자막·구름 전환)가 프레임 단위로 MP4를 합성하고 Python 오디오 트랙을 최종 머지합니다.

---

## 3. 향후 선택적 확장 아이디어
- MapLibre GL JS용 3D 지형(DEM Terrain RGB) 및 3D 건물 압출(Extrusion) 스타일 프리셋 확장
- `skia-python` 기반 GPU/CPU 네이티브 컬러 이모지 & 초고속 블러 렌더링 옵션 검토
