# /cs 미러 개편 — 런이 끝나면 클라우드가 곧 최신 — 완료

**완료 처리일**: 2026-12-24
**배포**: v3.31.0 (2026-08-15), PR #3, 병합 커밋 722321f0
**원본 계획서**: `docs/tasks/2026-08-14-cs-mirror-invariant.md` (커밋 20b8cc2 에서 볼 수 있음)

## 요약
`/cs` 가 PR 을 거치지 않고 base 에 바로 올리는 미러가 됐다. 자기가 남긴 `sync/` PR 과 브랜치를 다음 실행이 회수하고, 성공은 「로컬 = 원격, 미커밋 0, 열린 sync PR 0」일 때만 센다.

## 주요 결정 사항
- push 는 fast-forward 만, force 는 쓰지 않는다.
- 배포가 걸린 레포(`syncPolicy: pr-manual`)는 PR 까지만 만든다.
- gh 가 없거나 조회에 실패하면 삭제를 보류한다.

## 변경 파일
- PR #3, 18개 파일: `scripts/git-sync-all.sh`, `tests/test_git_sync.sh`, `lens.config.json`, `skills/cs/SKILL.md`, `docs/rules/branch-lifecycle.md` 등

## 테스트 & 검증
- 시험 10계열 88단언. 실제 32개 레포 실행에서 29개 성공, 21일 방치된 PR 자동 회수.

## 추가 사항 (남은 일)
- ERP sync PR #1·#2 병합 여부, agent/ PR 3건, 장기 방치 브랜치 정리 — 계획서에 대표 결정으로 남아 있었고 그 뒤 처리 기록 없음.
