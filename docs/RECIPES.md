# 시각 연출 레시피 사전 (Visual Recipes)

내레이션 문장의 의도에 따라 바로 조합해 쓸 수 있는 에디토리얼 다큐멘터리 시각 패턴 모음입니다.

---

## 1. 도입부 훅 (`?` 심볼 + 스포트라이트 + 세리프 연도 헤더)
- **사용 시점**: *"1933년, 호주의 3분의 1이 나라를 떠나려 했다면?"*
- **연출**: 넓은 위성 지도 미세 줌인 드리프트 + 주인공 지역 `fr.spotlight(shape)` + 상단 `typo.year_header(ctx, "1933", ...)` + 중앙 `sprites.hook_question(ctx, W/2, H*0.47, pop_p)` + `pop` SFX.

## 2. 국기 폴리곤 마스킹 + 구면 실크기 비교 (`× 3.6`)
- **사용 시점**: *"면적만 텍사스의 3.6배에 달하는 거대한 땅입니다."*
- **연출**:
  - 주인공 지역에 `fr.fill_flag(rings, flag_img, wipe=p)` 원형 와이프.
  - 비교 대상(`admin1("Texas", "USA")`)을 `tx.moved_to(target_lon, target_lat)`로 구면 투영 이동 → 드롭 섀도 + 국기/머스터드 틴트 채우기 + `infographics.multiplier_badge(ctx, x, y, "× 3.6", p)`.

## 3. 크림 화이트 수치 카드 + 투표용지/픽토그램 도식
- **사용 시점**: *"유권자 3명 중 2명이 탈퇴에 찬성했습니다."*
- **연출**:
  - `infographics.cream_card(ctx, cx, cy, headline="3명 중 2명", subline="438,000명 참여", checked=True, check_p=p)`
  - 바로 아래에 `infographics.ballot_ratio(ctx, cx, cy+135, total=3, checked=2, progress=p)` 또는 `infographics.people_grid(ctx, cx, cy+140, cols=10, rows=2, ratio=0.66, progress=p)` 배치 + `click` / `paper_flip` SFX.

## 4. 시대 전환 (VHS 스캔라인 + `>>` / `<<` + 빈티지 고지도)
- **사용 시점**: *"시간을 1900년으로 돌려보면 이유가 보입니다."*
- **연출**:
  - `vintage = E.prog(t, t_switch - 0.15, t_switch + 0.35)` 로 `fr.grade_era(vintage)` 구동.
  - 전환 0.65초 동안 `transitions.vhs_fast_forward(fr, progress, direction="rewind"|"forward")` 오버레이 + `vhs_ff` SFX.
  - 고지도 구간에서는 `fr.draw_borders(..., dashed=True, vintage=vintage)`로 행정 경계선을 명확히 표시.

## 5. 2D 카툰 스프라이트 서사 연출 (지도 좌표 고정)
- **사용 시점**: *"금광 러시로 부를 쌓았지만, 동부 공장을 보호하려는 관세에 분노해 투표소로 향했습니다."*
- **연출**: `x, y = fr.ll_to_screen(lon, lat)`로 지도 좌표에 정확히 앵커링:
  - `sprites.mine_tower(ctx, x, y, scale, t)` + `sprites.money_stack(ctx, x+95, y+10, scale, p)`
  - `sprites.person(ctx, x, y, role="miner"|"voter"|"citizen", scale=s)` 여러 명을 `0.08s` 시차로 `out_back` 팝인
  - `sprites.steamship(ctx, x, y, scale, t)` 해안선 경로를 따라 이동
  - `sprites.factory(ctx, x, y, scale, t)` + `sprites.border_barrier(ctx, x, y, open_p=0.0)`
  - `sprites.polling_place(ctx, x, y, scale)` + 날아드는 `sprites.flying_ballot(ctx, x0, y0, x1, y1, p)`

## 6. 결론 대권 경로 + 에디토리얼 스탬프
- **사용 시점**: *"영국 의회에 청원을 보냈지만 결국 기각되고 맙니다."*
- **연출**: `fr.arc(from_ll, to_ll, progress, dash=[14, 10], arrow=True)` + 크림 카드 + `infographics.editorial_stamp(ctx, cx, cy, "기각", progress)` + `thump` SFX.
