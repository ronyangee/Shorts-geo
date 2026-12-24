# Atlas Shorts — WebGL Hybrid Renderer (`MapLibre GL JS` + `Remotion 4`)

P2 하이브리드 렌더링 계층입니다. Python 파이프라인이 내보낸 `atlas-shorts/timeline/v1` JSON(`out/<project>_timeline.json`)을 읽어 1080×1920 30fps 세로 쇼츠를 렌더링합니다.

## 주요 구성
- `src/types.ts`: `atlas-shorts/timeline/v1` TypeScript 타입 정의
- `src/AtlasShortComposition.tsx`: MapLibre GL JS 2.5D/3D 카메라 동기화(`delayRender`/`continueRender`), `map.project()` 기반 위경도 고정 스프링 스티커 & 말풍선 콜아웃, 하단 바/키네틱 자막, 훅 배너, 구름 와이프 트랜지션
- `src/Root.tsx`: Remotion Composition 등록 (`AtlasShort`, 기본 props 포함)

## 명령어
```bash
npm install          # 의존성 설치
npm run typecheck    # TypeScript 무결성 검증 (tsc --noEmit)
npm run studio       # Remotion 프리뷰 스튜디오 실행
```

상세 워크플로는 [`../docs/HYBRID_RENDERER.md`](../docs/HYBRID_RENDERER.md)를 참조하세요.
