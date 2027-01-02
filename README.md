# Atlas Shorts v2.1 — 한국어 에디토리얼 지도 다큐멘터리 쇼츠 엔진

위성·지형·야간 불빛 지도 위에 **깨끗한 상단 화면 + 3중 일치 훅 배너·논쟁 CTA, 박스 없는 `Gmarket Sans Bold` 키네틱 자막(`style="kinetic"`) & 말풍선 콜아웃, 실사 건물 누끼·SVG 브랜드 로고 위경도 고정(`engine/buildings.py`, `WorldLayer`), 2.5D 원근 틸트 카메라·네이티브 3D 지구본(`engine/globe3d.py`)·구름 와이프·영역 확산/스파크/해칭/12해리 영해 버퍼, 선언형 `storyboard.yaml` & A/B 훅 스위칭, GIPHY·Vlipsy 실제 리액션 밈 + 밈 효과음, Gemini 3.8 TTS & 2-Pass 선형 `-14 LUFS` 오디오 마스터링, 9:16 맞춤 썸네일 자동 생성(`engine/thumbnail.py`), P2 MapLibre GL JS + Remotion 하이브리드 렌더러, 무의존성 YouTube Data API v3 자동 업로더(`thumbnails.set` 포함) 및 GitHub Actions 무인 출고 파이프라인**을 통합한 9:16 세로 쇼츠(`1080×1920`, **30–60초**, **60MB 이하**) 완전 자율 운영 파이프라인입니다.

> **공통 스타일 기준 문서 (SSOT)**: 모든 시각·레이아웃·밈 규칙은 [`docs/STYLE_GUIDE.md`](docs/STYLE_GUIDE.md)를 단일 기준으로 따르며, 에피소드별 테마 차이는 프로젝트별 `style_overrides`로 분리 관리합니다.
>
> **채널 목표 (North Star)**: [`@jigoojelly-shorts`](https://youtube.com/@jigoojelly-shorts) **폭발적 성장 & 유튜브 수익창출(YPP)** — 하루 3편(주 21편) 고밀도 루프로 1K–2.6K 시드 풀 돌파 → 10K+ 바이럴 확장 풀 진입 및 구독 전환율 극대화.

---

## 빠른 시작

```bash
# 1) 의존성 설치 (Ubuntu/Debian 기준)
sudo apt-get install -y ffmpeg libcairo2-dev pkg-config fonts-noto-cjk
pip install -r requirements.txt

# 2) (선택) Gemini 3.8 Flash TTS 커스텀 보이스 디자인 (.env에 GEMINI_API_KEY 설정, 커밋 금지)
python3 make.py voice list
python3 make.py voice design my_host --prompt "A young Korean man in his mid-20s..." --preview preview.wav

# 3) 새 프로젝트 생성 및 30–60초 TTS + 단어 타임스탬프 추출
python3 make.py new my_story --text-str "아니, 호주 땅의 3분의 1이 진짜 독립에 찬성했는데..."
python3 make.py tts my_story --engine gemini

# 4) 실사 누끼·SVG 로고 스티커 수집 (Wikimedia Commons / URL / 로컬)
python3 make.py asset search "AEG logo svg" --limit 5
python3 make.py asset fetch my_story "File:AEG Logo Red CMYK.svg" --name aeg_logo --sticker

# 5) 실제 리액션 밈 검색 · 3컷 시각 프리뷰 · 다운로드 (GIPHY_API_KEY 또는 VLIPSY_API_KEY를 .env에 설정)
python3 make.py meme doctor --online
python3 make.py meme search "mind blown reaction" --limit 6
python3 make.py meme preview giphy:<ID>
python3 make.py meme fetch my_story giphy:<ID> --name mind_blown

# 6) 렌더링 전 컨택트 시트 시각 검수 & 9항목 출고 게이트 검증 (필수)
python3 make.py sheet korea_japan_grdp --every 2.0
python3 make.py check korea_japan_grdp

# 7) 9:16 맞춤 썸네일 생성 + 최종 1080x1920 30fps MP4 + SFX + 사이드체인 덕킹 BGM + credits.txt
python3 make.py thumbnail korea_japan_grdp
python3 make.py final korea_japan_grdp

# 8) 채널 성과·VPH·훅 가중치 분석 및 YouTube 자동 업로드 (thumbnail.jpg 자동 첨부, .env OAuth 필요)
python3 make.py metrics status
python3 make.py upload korea_japan_grdp --check-auth
python3 make.py upload korea_japan_grdp --publish-at "2027-01-03T20:30:00+09:00"

# 9) (P2 선택) 선언형 storyboard.yaml & MapLibre GL JS + Remotion WebGL 하이브리드 렌더
python3 make.py storyboard korea_japan_grdp --variant A --action check
python3 make.py export-timeline korea_japan_grdp
python3 make.py render-hybrid korea_japan_grdp
```

---

## 자율 멀티에이전트 자동화 흐름도 & 피드백 루프

`@jigoojelly-shorts`는 **메인 에이전트(총괄 프로듀서·최종 의사결정자)** 를 중심으로 `channel-analyst` · `script-writer` · `critic` 3개 서브에이전트가 **GitHub(`origin/main`)** · **GitHub Actions(`.github/workflows/publish_short.yml`)** · **YouTube Data API v3** 를 통해 매일 데이터를 주고받으며 스스로 진화하는 **하루 3편(주 21편) 완전 무인 제작·썸네일·업로드·개선 시스템**으로 운영됩니다.

> **핵심 권한 구조**: 폭발적 성장과 수익창출(YPP)에 대한 최종 책임은 **메인 에이전트**에게 있으며, `critic` 서브에이전트가 제기한 모든 지적 사항(TTS 전 대본 검수 + 격일 코드·규칙 감사 및 진보적 제안)의 **채택·보류·기각 여부 판단과 즉시 반영까지 메인 에이전트가 자율적으로 결정**합니다.

### 전체 자동화 흐름도 (Mermaid)

```mermaid
flowchart TD
    YT["YouTube @jigoojelly-shorts (실측 조회수, VPH, 좋아요, 댓글)"] --> CA["channel-analyst (격일 09:00 KST)"]
    CA -->|"data/channel_insights.md, hook_weights, data/channel_feedback_log.json"| GH["GitHub origin/main (단일 진실 공급원 SSOT)"]

    GH --> CR["critic 감사 에이전트 (격일 10:00 KST, 읽기 전용)"]
    CR -->|"data/reports/critic_YYYY-MM-DD.md (상/중/하 + 진보적 제안)"| MA_TR["Main Agent 크리틱 판정 (격일 10:30 KST)"]
    MA_TR -->|"채택 건 코드/지침 직접 반영 + unittest/typecheck + data/critic_triage_log.json"| GH

    GH --> MA_P["Main Agent 일일 3슬롯 제작 (07:00 Slot 1 / 12:00 Slot 2 / 19:00 Slot 3)"]
    YT -->|"기업로드 25편 중복 체크"| MA_P
    MA_P -->|"채널 분석 피드백 주입 및 백로그 확정"| CA2["channel-analyst 피드백 루프 동기화"]
    CA2 --> SW["script-writer (구어체 대본, 0-1.8초 훅, 무한루프·2지선다 댓글 CTA)"]
    SW -->|"초안 대본"| CR_S["critic 사전 대본 검수 (TTS 전)"]
    CR_S -->|"이탈/어색함/채널피드백 미준수 지적"| MA_DEC["Main Agent 채택/보류/기각 자율 판정"]
    MA_DEC --> PROD["에셋·TTS·렌더링 + make.py thumbnail (직접 모드 또는 GitHub Actions 무인 핸드오프)"]
    PROD --> QA["시각 QA (sheet/stills) + make.py check 9항목 게이트"]
    QA -->|"미통과 시 즉시 수정 후 재검수"| PROD
    QA -->|"100% 통과"| UP["make.py upload (08:30 / 13:30 / 20:30 KST 전체공개 예약 + 9:16 맞춤 썸네일)"]
    UP --> YT
    UP -->|"data/upload_schedule.json history 기록"| GH
```

### 일일·격일 자동화 타임라인 (KST)

| 시각 (KST) | 주기 | 담당 주체 | 수행 내용 | 핵심 산출물 / 다음 연결 |
| :---: | :---: | :--- | :--- | :--- |
| **`07:00 → 08:30`** | 매일 | **Main Agent** + 3 서브에이전트 | **Slot 1 (아침 출근)** 제작·9:16 썸네일·검수·예약 공개 (`직관 비주얼·원리·스토리형`, 32–42초, `TOP N` 제외) | YouTube `08:30 KST` 전체공개 예약 + 맞춤 썸네일 + `data/upload_schedule.json` |
| **`09:00`** | **격일** | **`channel-analyst`** | 최근 업로드·VPH·훅 성과·경쟁 트렌드 정량 분석 및 폐쇄형 피드백 루프 가동 | `data/channel_insights.md`, `data/channel_metrics.json`, `data/channel_feedback_log.json`, `data/reports/channel_YYYY-MM-DD.md` |
| **`09:45`** | **격일** | **GitHub Actions** (`competitor_benchmark.yml`) | 추적 경쟁 채널(`data/competitor_channels.json`) 인기 쇼츠 **Gemini 멀티모달(영상+음성+자막+BGM/SFX)** 자동 분석 | `data/reports/competitor_video_analysis.json`, `data/reports/competitor_video_analysis.md` |
| **`10:00`** | 격일 | **`critic`** | 엔진·지침·대본 전수 감사 + **`competitor_video_analysis.md` 기반 경쟁 지도 쇼츠 벤치마킹** (브라우징 보강) + 진보적 제안 (읽기 전용) | `data/reports/critic_YYYY-MM-DD.md` |
| **`10:30`** | 격일 | **Main Agent** | `critic` 리포트 전 항목 **자율 판정(채택/보류/기각)** → 채택 건 즉시 구현·테스트·푸시 | `engine/`·`docs/`·`AGENTS.md` 업그레이드 + `data/critic_triage_log.json` |
| **`12:00 → 13:30`** | 매일 | **Main Agent** + 3 서브에이전트 | **Slot 2 (점심·오후 휴식)** 제작·9:16 썸네일·검수·예약 공개 (`친숙한 브랜드·대학·도시 1:1 / TOP 5 대결형`, 38–48초, `1.54x–1.78x` 검증 포맷) | YouTube `13:30 KST` 전체공개 예약 + 맞춤 썸네일 + `data/upload_schedule.json` |
| **`19:00 → 20:30`** | 매일 | **Main Agent** + 3 서브에이전트 | **Slot 3 (저녁 프라임)** 제작·9:16 썸네일·검수·예약 공개 (`고관여 서열·카토그램·군사·경제 논쟁형`, 45–56초, 5–8개 압축) | YouTube `20:30 KST` 전체공개 예약 + 맞춤 썸네일 + `data/upload_schedule.json` |

> **최소 5시간+ 간격 & 자기잠식 차단**: Slot 1(`08:30 KST`, 아침 출근), Slot 2(`13:30 KST`, 점심·오후 휴식), Slot 3(`20:30 KST`, 저녁 프라임)은 **5–7.5시간 간격**과 서로 다른 포맷으로 배치되며, 동일 테마(밀리터리·한일 경제·대학 등)는 최소 **3일 간격**을 강제합니다. 상세 스케줄, 1만 뷰 돌파 전술(`weekly_10k_playbook`), 트리거 ID는 [`data/upload_schedule.json`](data/upload_schedule.json)에 저장됩니다.

### 에이전트 간 산출물 교환 매트릭스

| 발신 | 전달 산출물 | 수신 | 피드백 작용 |
| :--- | :--- | :--- | :--- |
| **`channel-analyst`** | `data/channel_metrics.json` (훅 가중치), `data/channel_insights.md`, `data/channel_feedback_log.json` | Main Agent · `script-writer` · `critic` | 성과 상위 훅 공식(`1.54x–1.78x`) 강제 주입, 3슬롯 토픽 백로그 자동 갱신, 3대 개선점(무한 루프, 결말 댓글 유도, 시리즈 배지) 제작 게이트화 |
| **`script-writer`** | 자연 구어체 대본 초안 (`script.txt` 후보) | `critic` · Main Agent | 0–1.8초 대비 훅·중반 마이크로 훅·수미상관 루프·2지선다 댓글 트리거·지리/수치 팩트 검증 대상으로 전달 |
| **`critic`** | 사전 대본 지적안 + 격일 `data/reports/critic_YYYY-MM-DD.md` (경쟁 지도 쇼츠 브라우징 벤치마킹 포함) | **Main Agent** | 경쟁 채널 연출/썸네일/훅 격차 피드백, 코드·지침·대본 결함 및 엔진·효과·파이프라인 도약안 제시 (직접 수정 금지) |
| **Main Agent** | `data/critic_triage_log.json` (판정 기록), 코드/지침 커밋, `publish_request.json` / `data/upload_schedule.json` | 전 에이전트 (`git pull`) · GitHub Actions | 채택 건을 차기 제작에 즉시 적용하고, 무인 핸드오프 출고 및 업로드 이력으로 중복·자기잠식을 차단 |

### 3중 폐쇄형 피드백 루프 & 크리틱 자율 판정 기준

1. **루프 1 — 데이터·분석 → 기획·대본 폐쇄형 피드백 루프 (격일)**
   - YouTube 실측 조회수·VPH·좋아요·댓글 → `channel-analyst`가 `hook_weights`와 정량 리포트 갱신.
   - **백로그 자동 동기화**: 추천 주제를 **Slot 1 / Slot 2 / Slot 3** 우선순위로 `data/upload_schedule.json`의 `topic_backlog`에 자동 주입 (3일 테마 간격 강제).
   - **대본 규칙 및 훅 가중치 강제 주입**: `hook_weights` 비권장(`0.20x`) 하드 블록 + `1.54x–1.78x` 검증 훅 오프닝 최우선 채택.
   - **10K 돌파 품질 게이트 승격**: ① Frame 0(`0.00초`) 즉시 100% 포스터 훅 + 9:16 맞춤 썸네일, ② 수미상관 무한 루프(`APVD ≥ 100%`), ③ 결말 2지선다 댓글 논쟁 CTA를 `script-writer` 작성 규약 및 `critic` 사전 검수 필수 항목으로 강제 검증.
   - **피드백 추적 로그 누적**: 조치 결과를 `data/channel_feedback_log.json`에 기록해 다음 제작 사이클에 연속성 보장.
2. **루프 2 — 비판 → 엔진·규칙 (격일 + 매 제작 시)**
   - `critic`이 대본 초안과 전체 코드베이스를 비판·제안 → **메인 에이전트**가 아래 기준으로 승인 대기 없이 자율 판정해 즉시 코드·규칙을 진화시킵니다.
   - **채택·즉시 반영(`accepted`)**: 리텐션·시각 완성도·안정성·수익창출(YPP) 기여 ROI가 높고 가드레일과 충돌하지 않는 항목 → 즉시 수정 후 `unittest`(+ `web-renderer/` 변경 시 `npm run typecheck`) 100% 통과 시에만 푸시.
   - **보류(`deferred`)**: 방향성은 타당하나 당일 범위·리스크가 크거나 선행 데이터/인프라가 필요한 항목 → 다음 마일스톤과 재검토 조건을 로그에 기록.
   - **기각(`rejected`)**: 불가침 가드레일 위반, 기존 구현 중복, 시청자 UX 저해 또는 ROI 미흡 항목 → 기각 사유를 로그에 기록.
3. **루프 3 — 검증 → 무인 출고 (매 편)**
   - `make.py sheet`·`make.py stills` 시각 검수(`view_file`) + `make.py thumbnail` 9:16 맞춤 썸네일 생성 + `make.py check` **9항목 게이트**(길이·용량·훅·CTA·밈·로열티프리 BGM·메타데이터/AI표시·세이프존 프레이밍·실제 MP4 AAC 오디오 및 음량) **전원 통과 시에만** 자동 전체공개 예약 업로드(`thumbnails.set` 포함)가 실행됩니다.
   - **GitHub Actions 무인 핸드오프**: 크론 실행 시 외부 API 네트워크가 제한된 환경에서도 `projects/<slug>/publish_request.json` 커밋·푸시만으로 [`.github/workflows/publish_short.yml`](.github/workflows/publish_short.yml)이 에셋 수집 → Gemini TTS → 정렬 → 9:16 썸네일 → 1080×1920 최종 렌더 → 9항목 QA → YouTube 업로드·썸네일 적용 → `data/upload_schedule.json` 갱신까지 사람 개입 없이 완주합니다.
   - **불가침 하드 가드레일**: `engine/assets.py:collect_asset_credits` 무변경 유지, 박스 없는 `Gmarket Sans Bold` 키네틱 자막, `cx = 540` 정중앙 정렬, 그래프 상단 잔배너·지역명 하단 세부 문구 금지, 실사 누끼 네온 후광 금지, `.env` 비밀키 커밋 금지.

---

## 프로젝트 구조

```text
Shorts-geo/
├── README.md                    # 프로젝트 안내 및 3슬롯 자율 자동화 흐름도
├── AGENTS.md                    # AI 에이전트 작업 규약 & 크리틱 자율 판정 권한
├── SKILL.md                     # 엔드-투-엔드 쇼츠 제작 스킬 지침
├── make.py                      # 통합 CLI (new, voice, tts, align, words, find, asset, meme, check, sheet, stills, thumbnail, render, final, credits, storyboard, metrics, benchmark, upload, export-timeline, render-hybrid)
├── .github/workflows/
│   ├── ci.yml                   # 단위 테스트(27+) 및 web-renderer TypeScript 타입체크 CI
│   ├── competitor_benchmark.yml # 격일 09:45 KST 경쟁 지도 쇼츠 Gemini 멀티모달 분석 워크플로
│   └── publish_short.yml        # publish_request.json 기반 완전 무인 TTS·렌더·썸네일·QA·유튜브 업로드 워크플로
├── .agents/agents/
│   ├── channel-analyst.md       # 격일 채널 성과·VPH·훅 가중치 분석 및 피드백 루프 서브에이전트
│   ├── critic.md                # 격일 감사 + 경쟁 쇼츠 멀티모달/브라우징 벤치마킹 + 진보적 제안 서브에이전트
│   └── script-writer.md         # 자연 구어체·고리텐션 쇼츠 대본 작성 서브에이전트
├── docs/
│   ├── STYLE_GUIDE.md           # 공통 스타일 단일 기준 문서 (SSOT) + 프로젝트별 오버라이드 규약
│   ├── ROADMAP.md               # Mapledge 벤치마크 P0·P1·P2 고도화 로드맵 & 구현 현황
│   ├── HYBRID_RENDERER.md       # P2 Python Timeline → MapLibre GL JS + Remotion 가이드
│   ├── HOOKS_RETENTION.md       # 조회수 중심 3중 훅, 6대 템플릿, 30–60초 구조, 수익화·정책 가이드
│   ├── METHODOLOGY.md           # 6개 레포 통합 방법론 & 7단계 워크플로
│   ├── ARCHITECTURE.md          # 레이어 합성 아키텍처 & 30–60초/60MB/9항목 가드레일
│   └── RECIPES.md               # 내레이션 비트 → 시각/밈/애니메이션 레시피 사전
├── engine/
│   ├── assets.py                # 실사 배경제거(rembg/OpenCV), 다이컷 스티커, SVG 로더, WorldLayer/WorldPin, Wikimedia 수집
│   ├── audio.py                 # 벡터화 SFX, 사이드체인 덕킹 BGM, 2-Pass 선형 loudnorm(-14 LUFS) 마스터링
│   ├── buildings.py             # 2.8D 실사 건물 누끼, LRU 캐시 뎁스 패럴랙스, 5종 상승 연출, (lon, lat) 앵커
│   ├── camera.py                # 2.5D pitch/bearing 카메라, 날짜변경선 최단 비행, View.fit_points 자동 프레이밍
│   ├── canvas.py                # 스포트라이트, 국기 마스킹(월드 고정), 해칭, 확산, 스파크, 2.5D 원근 투영
│   ├── globe3d.py / globe.py    # 네이티브 OpenCV+NumPy 3D 구체 지구본 및 보조 지구본
│   ├── storyboard.py            # 선언형 storyboard.yaml 로더 + A/B 훅 스위칭 + 108 BPM BeatGrid
│   ├── surfaces.py              # 단일 패스 프리멀티플라이 NumPy/PIL → PyCairo 서피스 공용 변환기
│   ├── thumbnail.py             # 자막 제외 고대비 9:16 (1080×1920) YouTube Shorts 맞춤 썸네일 렌더러
│   ├── tiles.py                 # Sentinel-2 (s2), NASA Blue Marble (nasa), NASA VIIRS (viirs)
│   ├── transitions.py           # 구름 와이프 시대 전환 & VHS 스캔라인 전환
│   ├── typography.py            # Gmarket Sans Bold 박스 없는 키네틱 자막, 이진 탐색 폰트 피팅, 지명 라벨
│   ├── timeline_export.py       # scene.py → atlas-shorts/timeline/v1 JSON 익스포터
│   └── brand.py / cartogram.py / ease.py / gemini_tts.py / geo.py / infographics.py / memes.py / render.py / sprites.py / timing.py
├── tools/
│   ├── align_vo.py              # 보이스오버 단어 타임스탬프 정렬
│   ├── channel_metrics.py       # 채널 VPH & 훅 가중치 분석기
│   ├── ci_publish_short.py      # GitHub Actions 무인 출고 오케스트레이터
│   ├── competitor_benchmark.py  # Gemini 멀티모달 경쟁 지도 쇼츠 영상·오디오 분석기
│   ├── generate_signature_bgm.py # 시그니처 BGM 생성 도구
│   └── youtube_upload.py        # 무의존성 YouTube Data API v3 재개형 업로더 + 처리 대기 & thumbnails.set 9:16 썸네일 설정
├── data/
│   ├── channel_insights.md      # 격일 채널 분석 핵심 요약 (자동 갱신)
│   ├── channel_metrics.json     # 채널 VPH·훅 가중치 정량 스냅샷 (자동 갱신)
│   ├── channel_feedback_log.json # 채널 분석 피드백 루프 액션 추적 로그
│   ├── competitor_channels.json # 추적 경쟁 지도 쇼츠 채널 목록 및 모델 폴백 설정
│   ├── upload_schedule.json     # 일일 3슬롯 스케줄, 1만 뷰 돌파 전술, 로테이션 규칙, 트리거 ID, 업로드 이력
│   ├── critic_triage_log.json   # 메인 에이전트 크리틱 자율 판정 감사 로그
│   ├── geo/                     # 오프라인 Natural Earth 경계·지명 DB
│   └── reports/                 # channel_YYYY-MM-DD.md, critic_YYYY-MM-DD.md, competitor_video_analysis.{json,md}
├── web-renderer/                # MapLibre GL JS + Remotion 4 WebGL 하이브리드 렌더러 (TypeScript/React)
├── assets/                      # GmarketSansTTF, 밈 효과음, 시그니처 로열티 프리 BGM
├── projects/                    # 에피소드별 scene.py, script.txt, metadata.json, assets/
└── tests/                       # 엔진·빌딩·지구본·스토리보드·썸네일·경쟁분석·업로더·정책 QA 단위 테스트 (27+)
```

---

## 문서 바로가기

- [스타일 가이드 v2.1 (docs/STYLE_GUIDE.md)](docs/STYLE_GUIDE.md)
- [조회수 훅 · 리텐션 · 정책 가이드 (docs/HOOKS_RETENTION.md)](docs/HOOKS_RETENTION.md)
- [아키텍처 v2.1 (docs/ARCHITECTURE.md)](docs/ARCHITECTURE.md)
- [P2 WebGL 하이브리드 렌더러 가이드 (docs/HYBRID_RENDERER.md)](docs/HYBRID_RENDERER.md)
- [Mapledge 고도화 로드맵 P0·P1·P2 (docs/ROADMAP.md)](docs/ROADMAP.md)
- [방법론 v2 (docs/METHODOLOGY.md)](docs/METHODOLOGY.md)
- [시각 연출 레시피 v2 (docs/RECIPES.md)](docs/RECIPES.md)
- [AI 에이전트 작업 규약 (AGENTS.md)](AGENTS.md)
- [AI 에이전트 제작 스킬 (SKILL.md)](SKILL.md)
