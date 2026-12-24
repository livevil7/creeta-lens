# 브랜치 생명주기를 작업 생명주기에 붙이기 — 완료

**완료 처리일**: 2026-12-24
**배포**: v3.30.0 (2026-08-08), PR #2, 병합 커밋 f706e7e8
**원본 계획서**: `docs/tasks/2026-07-25-branch-lifecycle-in-task-lifecycle.md` (커밋 20b8cc2 에서 볼 수 있음)

## 요약
1 작업 = 1 문서 = 1 브랜치 = 1 PR. `/cp` 가 브랜치 이름을 정하고, `/cc` 가 만들어 그 위에서 커밋하고, 완료 처리(지금의 `/cd`)가 병합 확인 뒤 지운다. 2분 진행보고 강제도 같이 들어갔다.

## 주요 결정 사항
- staging 을 새로 만들지 않는다. 실제 staging 배포 환경이 있는 레포가 하나뿐이었다.
- 병합 판정은 앞선 커밋 수가 아니라 조상 관계와 patch-id 로 한다.
- 작업자 결과는 merge 가 아니라 패치 전송으로 합친다. 커밋 0개인 워크트리를 merge 하면 아무것도 안 가져오면서 성공으로 나온다.

## 변경 파일
- PR #2, 23개 파일: `lib/git-branch.js`, `scripts/prune_branches.py`, `hooks/post-tool-progress.js`, `docs/rules/branch-lifecycle.md`, `skills/{cp,cc,cs}/SKILL.md` 등

## 테스트 & 검증
- 교차 검토 12회에서 P1 26건, P2 30건 수정(CHANGELOG 3.30.0).

## 추가 사항 (남은 일)
- `backup/macmini-*` 2건 태그 보관 여부 — 기록 없음.
- `requireTaskBranch` 를 `true` 로 올릴지 — 계획서에 미결로 남아 있었다.
- 원격이 빈 `docs` 레포를 판정 대상에서 뺄지 — 계획서에 미결로 남아 있었다.
