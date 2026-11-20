# 계획·개발 때 기존 라이브러리를 먼저 찾아 쓰게 하기 — 완료

**완료일**: 2026-11-20 (작업 · 릴리즈 2026-11-17 19:34 KST, v3.56.0)

## 요약

`/cp` 에 「가져다 쓸 것 찾기」 조사(P0.7)와 「📦 쓸 라이브러리·모듈」 표를 넣고, `/cc` 가 그 표를 LIBRARIES 넘김 블록으로 작업자에게 배정하고 작업자 보고 📦 줄 · 검토자 reuse_audit 로 확인하게 했다. 계획 게이트가 신규 · 개선 계획서에 표를 요구한다(조사보고 제외, 도입일 전 문서는 경고).

배포: master 08a71a2 · 태그 v3.56.0(원격 확인) · SJ-ROG lens-upgrade 3.56.0 · 작업 가지 `feat/library-reuse-step` 삭제(병합됨 — 판정 merged-deleted, last_tip 08a71a2 가 origin/master 조상).

## 주요 결정 사항

- 찾는 순서: 레포 안 → 표준 → 설치된 의존성 → 새 패키지(Codex 독립 조사와 합의).
- 조사 절 위치는 Phase 0 의 조사 3축 바로 뒤(Phase 0.5 바깥) — 방법을 쓰기 전에 정해야 단계가 「직접 구현」으로 쓰이지 않음.
- 「🧰 쓸 스킬」 표에 합치지 않음 · 작업자 지시문만 고치기 기각 · ponytail 스킬 할당 기각(세션 훅 모드라 서브에이전트에 안 실림).
- 블록 이름은 대표 말에 맞춰 LIBRARIES. Codex 교차 리뷰에 표 전달(#28)은 제외 — 감사는 한 레인이 정본.
- 대표 결정 d1: 검증 통과하면 master 푸시와 태그까지 바로(2026-11-17 페이지 답).
- 편차 5건: 회귀 기준을 「통과하던 문서가 떨어지면 실패」로 · 시험 계획 통과 기준 수정 · P0.7 새 패키지 줄에 들이는 방법 문장 추가 · 빈 섹션 판정 재작업 2회(테스트 105 → 110) · 당시 /cd 는 생략(계획서는 로컬 git 제외로 둠).

## 변경 파일

master e040eb1 → 08a71a2 (caccc7e · 08a71a2)

- lib/plan-manager.js · lib/plan-coverage.test.js
- skills/cp/SKILL.md · skills/cc/SKILL.md (+ skills/ci · cs · ct 버전 문자열)
- hooks/session-start.js · hooks/hooks.json
- CHANGELOG.md · CLAUDE.md · README.md · .claude-plugin/plugin.json · .claude-plugin/marketplace.json · .codex-plugin/plugin.json

## 테스트 & 검증

확인 조건 8/8 · Goal 3/3 · 게이트 통과(진입 게이트 · 원장 8/8 · 검토자 92 · Codex pass)

1. 📦 섹션이 없거나 비면 게이트가 막는다 — plan-coverage.test.js 전부 통과
2. 진행 중인 옛 계획서는 새로 막히지 않는다 — 워크스페이스 전후 비교
3. 새 /cp 지시만으로 계획을 쓰면 표가 나온다 — 서브에이전트 시험
4. 대표 화면에 📦 줄 — 결정 블록 · 5.1 서식 두 곳
5. /cp 넘김 블록과 /cc 배정 이름 일치
6. 작업자가 레포 함수를 쓰고 📦 보고 줄을 남긴다 — 서브에이전트 시험
7. 검토자가 이유 없는 직접 작성 · 근거 없는 「썼다」 주장을 잡는다 — 가짜 결과 2개 모두 불합격
8. 새 판이 이 PC 에 적용 — 플러그인 캐시 3.56.0

## 추가 사항

- 남은 일(당시 기록): 다른 PC(OMEN · 맥북에어) fleet-sync 수신 확인 · 새 세션부터 적용(Claude Code 재시작). 2026-11-20 마감 때 fleet-sync 로 함께 확인.
- 계획서 원문(md · html)은 레포 밖 규칙에 따라 커밋하지 않았고, 계획 화면은 https://claude.ai/artifact/F449jGWjwz6jk7uV81K3VV 에 남아 있다.
