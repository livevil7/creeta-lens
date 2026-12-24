# /cp 양식 강제 해제 + 계획서를 각 플랫폼 화면으로 — 완료

**완료 처리일**: 2026-12-24
**배포**: v3.39.0 (2026-09-14), PR #10, 병합 커밋 8d320ac8
**원본 계획서**: `docs/tasks/2026-09-14-cp-native-artifacts.md` (커밋 20b8cc2 에서 볼 수 있음)

## 요약
고정 골격과 슬라이드 덱·보드 생성을 없애고, 계획서를 엔진의 화면(Claude Artifact, Codex visualize)으로 띄운다. 신규 / 개선(AS-IS → TO-BE) / 조사보고 세 종류, 네이티브 Todo, 보고 뒤 질문 한 번.

## 주요 결정 사항
- 계약 섹션 6개만 제목으로 요구하고 나머지 모양은 주제가 정한다.
- 플러그인 경로는 `${CLAUDE_PLUGIN_ROOT}` 를 유지한다. Claude Code 가 불러올 때 실제 경로로 바꾼다.
- 띄운 뒤 문서가 바뀌면 다시 띄워야 승인할 수 있다.

## 변경 파일
- PR #10, 47개 파일: `skills/cp/SKILL.md`(1,041 → 471줄), `lib/plan-manager.js`, `lib/report-viewer.js`, `hooks/pre-tool-ask.js`, `lib/hook-utils.js` 등. `lib/board-builder.js` 삭제

## 테스트 & 검증
- 시험 묶음 16개 통과, 기존 계획서 105건 회귀 0.

## 추가 사항 (남은 일)
- 사람 화면 실측(Claude 재시작 뒤, Codex 앱) — 완료 기록 없음. Grok 실측은 2026-09-15 Grok 레인 제거로 필요 없어졌다.
- 계획서 2(실행·완료 화면, 인벤토리 80~87) — 이 계획서에는 완료 기록 없음.
