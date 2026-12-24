# 시각 연출 레시피 사전 v2 (Visual Recipes)

내레이션 비트와 감정 곡선에 맞춰 바로 조합해 쓰는 Atlas Shorts v2 모션·밈·브랜드 연출 사전입니다.

---

## 1. 0~2.5초 3중 일치 오프닝 훅 (`hook_banner` + `punch` + `boom`)
- **내레이션**: *"호주 땅의 3분의 1이 진짜로 독립에 찬성했는데, 딱 한 장의 서류 때문에 무산됐습니다."*
- **연출**:
  - `cam.punch(0.10, dur=0.50, zoom=1.12)` + `cam.shake(0.12, dur=0.28, px=12)` + `SFX: (0.05, "boom")`
  - 주인공 지역 즉시 스포트라이트 + `brand.hook_banner(c, "호주 1/3이 독립했다?!", "서류 한 장에 무산", kicker="역사 충격 실화", t=t)`
  - 중앙 Gmarket Sans Bold 대형 훅 텍스트 + 스쿼시 팝인 물음표/충격 캐릭터.

## 2. 국기 폴리곤 마스킹 + 구면 실크기 착지 (`moved_to` + `shake`)
- **내레이션**: *"그것도 텍사스 3.6배 크기 땅이었는데요..."*
- **연출**:
  - `fr.fill_flag(wa_sr, "au-wa", wipe=p)` 원형 와이프.
  - `TX.moved_to(...)` 공중 리프트 착지 + 착지 순간 `cam.shake(t_land, 0.30, px=16)` + `thump` SFX + `IG.multiplier_badge(c, ..., "× 3.6배")` + `TY.kinetic_callout(...)`.

## 3. 살아 움직이는 2D 캐릭터 행진 & 시위 (`marching_crowd` & `person`)
- **내레이션**: *"광부들은 금광에서 부를 쌓았지만, 동부 공장만 보호하는 관세에 분노해 투표소로 몰려갔습니다."*
- **연출**:
  - 금광 위 `SP.mine_tower(..., t=t)` + `SP.person(..., role="miner", action="cheer", mood="happy", t=t)`
  - 동부→서부 갈등: `SP.factory(..., t=t)` + `SP.border_barrier(..., t=t, alarm=True)` + `SP.person(..., action="angry", mood="angry", prop="sign", sign_text="반대!", t=t)`
  - 유권자 행렬: `SP.marching_crowd(fr, PERTH, POLL_PT, progress=p, count=4, role="voter", prop="ballot")` — 실제 지도 좌표를 걸어가는 보행 사이클 + 먼지 구름!

## 4. 중반 마이크로 훅 + 밈 컷어웨이 (`MEMES` + `record_scratch`)
- **내레이션**: *"근데 진짜 문제는 여기서부터입니다. 돈은 서쪽이 다 벌고 세금 혜택은 동쪽만 가져갔죠."*
- **연출**:
  - `SFX: (t_meme - 0.15, "record_scratch")`
  - `scene.py`의 `MEMES` 리스트에 선언:
    ```python
    MEMES = [
        dict(
            at=T_MEME,
            duration=2.2,
            src="comic:shocked",  # 또는 agent-memes로 받은 "assets/memes/vlipsy_xxx.mp4"
            mode="pip",           # "pip" | "cut" | "overlay"
            top_text="돈은 내가 다 벌었는데",
            bottom_text="세금은 2배라고?!",
            role="citizen",
            y=830,
        )
    ]
    ```
  - Vlipsy 실제 클립으로 교체 시: `python3 make.py meme fetch <project> vlipsy:<ID>` 후 `src="assets/memes/<file>.mp4"`로 한 줄만 변경하면 영상·오디오·`.meme.json` 크레딧이 자동 통합됩니다.

## 5. 카운트업 크림 카드 + 투표용지 + 사람 픽토그램
- **내레이션**: *"결국 1933년 주민투표에서 43만 8천 명 중 66.2%, 무려 3명 중 2명이 탈퇴에 찬성했습니다."*
- **연출**:
  - `pct_txt = IG.animated_counter(66.2, p, prefix="찬성 ", suffix="%", decimals=1)`
  - `cnt_txt = IG.animated_counter(438000, p, prefix="유권자 ", suffix="명 참여")`
  - `IG.cream_card(c, W*0.5, 565, headline=pct_txt, subline=cnt_txt, kicker="1933 주민투표", check_progress=chk_p)`
  - 바로 아래 `IG.ballot_ratio_diagram(...)` + `IG.people_pictogram_grid(...)` + `ding`/`click` SFX.

## 6. 런던행 대권 경로 + 의사봉 타격 + `기각` 스탬프 + 논쟁 CTA
- **내레이션**: *"하지만 영국 의회는 단칼에 기각했고... 여러분이라면 지금 독립 찬성 vs 반대?"*
- **연출**:
  - `fr.arc(PERTH, LONDON_DIR, progress=p, dash=[14, 10], arrow=True)` + `SP.gavel_slam(c, ..., progress=gp)` + `SFX: "gavel"` + `cam.shake(...)`
  - `IG.editorial_stamp(c, ..., "전면 기각", progress=sp)` + 놀란 시민 캐릭터 `SP.person(..., action="shock")`
  - 엔딩 4~5초: `brand.cta_question_card(c, "지금이라면 서호주 독립,", option_a="찬성", option_b="반대", kicker="댓글로 투표하세요!", t=t)` + `ding` SFX.
