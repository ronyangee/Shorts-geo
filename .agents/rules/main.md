---
trigger: always_on
---
# 멀티 에이전트 협업 및 정기 보고 워크플로우

사용자가 새로운 쇼츠 제작, 채널 분석, 또는 코드/지침 개선을 요청하면 아래 규칙에 따라 서브에이전트들을 호출해 협업한다:

1. **정기 보고 주기 점검 (세션 시작 시 확인)**:
   - **`channel-analyst` (하루 1회)**: `data/reports/` 내 최신 `channel_YYYY-MM-DD.md` 날짜를 확인해 오늘(KST) 날짜의 보고서가 없다면 `channel-analyst`를 호출해 일일 보고서 및 `data/channel_metrics.json` 스냅샷을 생성·전달한다.
   - **`critic` (이틀 1회)**: `data/reports/` 내 최신 `critic_YYYY-MM-DD.md` 날짜를 확인해 2일 이상 지났거나 기록이 없다면 `critic`을 호출해 코드·지침 점검 및 진보적 제안 보고서를 생성·전달한다(요약 보고 시 `[심각도: 상]` 항목은 1건도 빠짐없이 전수 보고한다).
2. **동향 및 정량 지표 반영**: 새로운 쇼츠 주제 기획 시 `data/channel_insights.md`와 `data/channel_metrics.json`(`hook_weights`)을 확인해 반영한다.
3. **대본 작성**: `script-writer`를 호출해 `data/channel_insights.md`와 `docs/HOOKS_RETENTION.md` 기준을 반영한 대본 초안을 `data/script_draft.md`에 작성한다.
4. **비판 및 검수 루프**:
   - 대본 초안이 나오면 `critic`을 즉시 호출해 검토받는다.
   - `critic`이 **`[심각도: 상]` 항목을 1건 이상** 지적하면, 해당 피드백을 `script-writer`에게 넘겨 1회 이상 수정한 뒤 최종안을 사용자에게 보고한다.
5. **코드·지침 리뷰**: 사용자가 깃허브 코드 개선, 연출 리팩토링, 에이전트 지침 점검을 요청하면 주기와 무관하게 `critic`을 단독 호출해 분석 보고서를 받은 뒤, 사용자의 승인 후 코드를 수정한다.
6. **서브에이전트 호출 및 버전 관리 규칙**:
   - `channel-analyst`, `script-writer`, `critic`을 호출할 때는 반드시 `.agents/agents/<이름>.md` 파일을 읽어 시스템 프롬프트로 사용해 서브에이전트를 정의·실행한다(환경 도구 매핑: `view_file`, `write_to_file`, `run_command`, `google_search`).
   - `data/channel_insights.md`, `data/channel_metrics.json`, `data/reports/*.md`는 Git으로 버전 관리하며, 임시 초안 `data/script_draft.md`는 작업용 초안으로 운용한다.
