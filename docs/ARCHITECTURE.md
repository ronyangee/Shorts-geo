# 시스템 아키텍처 v2 (Architecture)

`atlas-shorts`는 브라우저 오버헤드를 제거한 **순수 Python + PyCairo + Pillow + NumPy + FFmpeg** 기반의 결정적(Deterministic) 지도 쇼츠 렌더링 및 정책 검증 엔진입니다.

---

## 1. 전체 파이프라인 흐름

```
script.txt + metadata.json
   │
   ├─► [make.py tts / align] ──► vo/placeholder.mp3 (or vo/voice.mp3) + vo/words.json
   ├─► [make.py meme fetch]  ──► projects/<name>/assets/memes/<clip>.mp4 + .meme.json (optional)
   │
scene.py (단어 앵커 + MEMES + SFX + HIGHLIGHTS + HOOK_LINES)
   │
   ├─► [make.py sheet]  ──► contact_sheet.png (전 구간 시각 검수)
   ├─► [make.py render] ──► Sentinel-2 위성 타일 프리페치 → 2초 청크 멀티프로세스 PyCairo 렌더
   │                    ──► H.264 1080×1920 30fps (≤60MB 자동 VBV 비트레이트 제한)
   ├─► [make.py final]  ──► 절차적 SFX + 밈 클립 오디오 + YouTube Audio Library BGM + VO (-14 LUFS)
   │                    ──► out/<project>.mp4 + out/<project>_credits.txt
   └─► [make.py check]  ──► 7항목 YouTube Shorts 정책·훅·CTA·밈·메타데이터 출고 검수
```

---

## 2. 프레임 합성 레이어 스택 (Bottom → Top)

매 프레임(`render_frame`)은 아래 12단계로 결정적 합성됩니다:

1. **Satellite / Terrain Base Map** (`engine/tiles.py`): EOxCloudless Sentinel-2 2016 (CC BY 4.0) 또는 NASA Blue Marble, 줌 레벨 간 부드러운 알파 블렌딩.
2. **Dynamic Camera Transform** (`engine/camera.py`): van Wijk–Nuij 비행(`fly`), 고속 휘프-팬(`whip`), 줌 펀치(`punch`), 충격 진동(`shake`), 핸드헬드 호흡(`breathe`).
3. **Era Grade & Vignette** (`engine/canvas.py`): 현대 위성(`vintage=0.0`) ↔ 고지도 양피지(`vintage=1.0`) 실시간 NumPy 그레이딩.
4. **Borders & Spotlight Mask**: 행정/국가 경계선 + Even-Odd 역클리핑 스포트라이트 디밍.
5. **Flag Masking & True-Size Comparison**: 국기 폴리곤 마스킹 + 구면 실크기 오버레이(`moved_to`) + 대권 경로(`arc`).
6. **Articulated 2D Sprites & Crowds** (`engine/sprites.py`): 보행·행진·만세·충격·분노 캐릭터, 움직이는 공장/금광/증기선/투표소/차단기/의사봉/레이더 링.
7. **Map Place Labels** (`engine/typography.py`): Gmarket Sans Bold 지명 라벨 & 맥동하는 도시 비콘.
8. **Infographics & Stamps** (`engine/infographics.py`): Gmarket Sans Bold 크림 카드, 카운트업 숫자, 투표용지/사람 픽토그램, 충격파 도장 스탬프.
9. **Brand Hook, CTA & Transient Year** (`engine/brand.py`, `engine/typography.py`): 0~2.5초 중앙 훅 배너(`hook_banner`), 일시적 연도 팝업(`year_header`, 1.5~2.2초), 엔딩 논쟁 CTA 카드(`cta_question_card`). *(공통 기본값 기준 상단 진행 바·챕터 필 미사용 — [`STYLE_GUIDE.md`](STYLE_GUIDE.md) 참조)*
10. **Analog Transitions** (`engine/transitions.py`): VHS 수평 스캔라인 + `>>` / `<<` 전환.
11. **Real Reaction Memes & Meme SFX** (`engine/memes.py`, `engine/audio.py`): GIPHY API / Vlipsy(`agent-memes`) / 로컬 클립 PiP·Cut 합성 + 밈 전용 효과음(`what`, `bwek`, `applause`, `vine_boom` 등) 자동 믹싱.
12. **Kinetic Subtitles & CC BY Attribution**: 중앙 정렬 70~72px Gmarket Sans Bold 키워드 강조 자막 + 좌상단 CC BY 4.0 위성 출처.

---

## 3. 하드 가드레일 (30~60초 / ≤60MB / 수익화 안전)

- **길이 30~60초 (하드 상한 `60.0s`)**: 60초를 초과하면 외부 음원 클레임 시 전 세계 차단 리스크가 생기므로 `render.py`가 `DURATION > 60.0`을 하드 차단합니다.
- **용량 ≤ 60.0MB**: `render.py`가 목표 용량(`55 MB` 마진) 기준으로 `-maxrate` / `-bufsize`를 자동 계산합니다.
- **저작권·크레딧 안전**:
  - 위성 타일: EOxCloudless Sentinel-2 2016 (`CC BY 4.0`, `ATTRIBUTION = True` 강제)
  - 폰트: `assets/fonts/GmarketSansTTF*.ttf` (Gmarket Inc., 상업/영상/재배포 무료) + Noto CJK KR (SIL OFL)
  - BGM: YouTube Audio Library (로열티 프리, 0% Content ID 클레임)
  - 밈 크레딧: `projects/<name>/assets/memes/*.meme.json` 자동 수집 → `out/<project>_credits.txt`.
