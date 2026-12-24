# 시스템 아키텍처 (Architecture)

`atlas-shorts`는 브라우저 오버헤드를 완전히 제거한 **순수 Python + PyCairo + Pillow + NumPy + FFmpeg** 기반의 결정적(Deterministic) 지도 다큐멘터리 렌더링 엔진입니다.

---

## 1. 전체 파이프라인 흐름

```
script.txt (한국어 대본)
   │
   ├─► [make.py tts / align] ──► vo/placeholder.mp3 (또는 vo/voice.mp3)
   │                         └──► vo/words.json (단어별 start/end + 2~5단어 자막 청크)
   │
scene.py (단어 앵커 기반 선언적 씬 스크립트)
   │
   ├─► [make.py sheet]  ──► contact_sheet.png (2~3초 만에 전체 비트 시각 검수)
   │
   ├─► [make.py render] ──► 위성 타일 프리페치(EOxCloudless S2 / NASA)
   │                    ──► 멀티프로세스 2초 청크 병렬 PyCairo 렌더링
   │                    ──► H.264 1080×1920 30fps (≤60MB 자동 비트레이트 제한)
   │
   └─► [make.py final]  ──► 절차적 SFX 합성 + YouTube Audio Library BGM + VO (-14 LUFS)
                        ──► out/<project>.mp4 + out/<project>_credits.txt
```

---

## 2. 프레임 레이어 합성 스택 (Bottom → Top)

매 프레임(`render_frame`)은 아래 10개 레이어 순서로 결정적으로 합성됩니다.

1. **Satellite / Terrain Base Map** (`engine/tiles.py`): EOxCloudless Sentinel-2 2016 (CC BY 4.0) 또는 NASA Blue Marble ShadedRelief Bathymetry. 줌 레벨 간 알파 블렌딩으로 타일 팝 현상 제거.
2. **Era Grade & Vignette** (`engine/canvas.py`): `vintage_amount` (`0.0` 위성 → `1.0` 빛바랜 양피지/고지도 베이지·회청 톤) 실시간 NumPy 컬러 그레이딩 + 시네마틱 비네트.
3. **Context Borders & Graticule**: 얇은 행정/국가 경계선 (현대 옅은 흰색, 고지도 모드 선명한 다크/베이지 점선·실선).
4. **Spotlight & Outside Dimming Mask** (`fr.spotlight`): 주인공 폴리곤 바깥쪽을 Even-Odd 클리핑으로 반투명 어두운 남회색 디밍 → 주인공 지형이 자연스럽게 부각.
5. **Subject Fills & Flag Masking** (`fr.fill_tint`, `fr.fill_flag`): 폴리곤 내부 위성 텍스처 틴트 또는 국기/주기 텍스처 마스킹(원형 와이프 지원) + 글로우 발광 외곽선.
6. **True-Size Comparison & Routes** (`Shape.moved_to`, `fr.arc`): 구면 회전 실크기 오버레이(드롭 섀도 + 스케일 리프트) 및 곡선/점선 대권 경로.
7. **2D Cartoon Vector Sprites** (`engine/sprites.py`): `(lon, lat)` 지도 좌표에 정확히 앵커링된 PyCairo 2D 일러스트 (인물, 투표소, 공장, 금광 타워, 증기선, 차단기, 지폐, 투표용지).
8. **Map Place Labels & Year Header** (`engine/typography.py`): 외곽선/그림자 지명 라벨(직선 및 해안선 곡선 배치), 상단 클래식 세리프 연도 헤더.
9. **Editorial Infographics & Hook Symbols** (`engine/infographics.py`): 크림 화이트(`#F6F3EB`) 수치 카드, 체크박스, 투표용지/사람 픽토그램 도식, 대형 `?` 훅, 스탬프.
10. **Transitions, Subtitles & Attribution** (`engine/transitions.py`, `engine/typography.py`): VHS 스캔라인 + `>>` 전환, 보이스오버 동기화 한국어 자막(박스 없음), 좌상단 소형 CC BY 4.0 위성 출처.

---

## 3. 하드 가드레일 (30초 / 60MB / 상업용 라이선스)

- **길이 ≤ 30.0초**: `timing.py`가 `edge-tts` 생성 시 총 길이가 `29.2초`를 넘으면 자동으로 속도를 단계 상향하며, 최종 렌더러에서도 `DURATION > 30.0`이면 명시적으로 경고/클램프합니다.
- **용량 ≤ 60.0MB**: `render.py`가 목표 용량 상한(`56 MB` 안전 마진)으로부터 FFmpeg `-maxrate` / `-bufsize`를 자동 산출합니다. (일반적으로 1080×1920 30fps CRF 18 기준 27초 영상이 **8~16 MB**로 출력되어 화질 손실 없이 60MB 이하를 여유롭게 충족합니다.)
- **라이선스 안전**:
  - 기본 위성 타일: **EOxCloudless Sentinel-2 2016** (`CC BY 4.0` — 상업적 수익화 허용, `ATTRIBUTION = True` 고정)
  - 보조 지형/지구본 타일: **NASA Blue Marble** (`Public Domain`)
  - 행정구역/국경/지명 데이터: **Natural Earth** (`Public Domain`)
  - 내장 BGM: **YouTube Audio Library** (`수익화 허용, 출처 표기 불필요`)
  - 모든 렌더마다 `out/<project>_credits.txt` 자동 생성.
