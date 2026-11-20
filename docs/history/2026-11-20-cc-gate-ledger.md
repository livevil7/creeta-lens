# 게이트 원장 — 「완료했다는 주장」을 「증명된 완료」로 바꾼다 — 완료

**완료일**: 2026-11-20 (작업 · 릴리즈 2026-08-23, v3.35.0)

## 요약

`/cc` 의 「미달이면 done 보고 금지」가 모델이 스스로 채점하는 산문이던 것을, Stop 훅이 실제로 막는 벽으로 바꿨다. unlazy(Leonxlnx/unlazy) 메커니즘 5개 중 3개만 이식했다.

- `lib/gate-ledger.js` — 결의된 게이트 원장(`.lens/gates/*.json`, gitignore). 증거 없는 `met` 는 `unmet-no-evidence`, 사유 없는 `abandoned` 는 오류, stale 24시간 · closed 원장은 차단 안 함.
- `hooks/stop.js` — 미충족 게이트가 있으면 `{"decision":"block", reason}`. 같은 원장 3회 연속 차단 뒤 자동 해제, 어떤 오류든 fail-open.
- `/cc` Phase 0.5(원장 생성) · 6.0(QA 증거 기록) · 7.2.5(종료) 배선, 핵심원칙 9번.
- `lens.config.json` `gateEnforcement`(기본 true) + `LENS_GATE_ENFORCEMENT=0` 킬스위치.

릴리즈: PR #5 병합 391b62b (2026-08-23 18:23 KST) · 태그 v3.35.0 · CHANGELOG `[3.35.0] - 2026-08-23`. 이후 판(v3.39 · v3.48 등)에서 원장 색인 · lens-gate.js 등으로 이어 발전했고 지금 판은 v3.56.0.

## 주요 결정 사항

- Depth Tree · 4-pass 폴리싱은 제외 — `/cc` 병렬 팬아웃 · Supervisor+Codex 와 중복, 난이도 기반 모델 배분(v3.24)과 충돌.
- 작성 정본은 계획서 `✅ Review` 표(md), 훅이 읽는 것은 JSON 으로 분리 — 매 턴 마크다운 재파싱 안 함.
- Plan B 미사용 — `decision: block` 이 당시 빌드에서 실제로 동작함을 실측.
- 편차: `sanitizeScope` 선행 점 제거 한 줄 추가(보안 결함 아님 · 가독성) · `skills/cc/SKILL.md` 는 내용 변경과 버전 문자열이 겹쳐 코드 커밋에 함께 들어감.

## 변경 파일

PR #5 (시작 SHA cbe217d → 병합 391b62b)

- lib/gate-ledger.js(신규) · lib/gate-ledger.test.js(신규)
- hooks/stop.js · hooks/session-start.js · hooks/hooks.json
- skills/cc/SKILL.md (+ skills/ci · cp · cs 버전 문자열)
- lens.config.json
- CHANGELOG.md · CLAUDE.md · README.md · .claude-plugin/plugin.json · .claude-plugin/marketplace.json

## 테스트 & 검증

- G1 원장 없으면 종전 동작 — 빈 프로젝트에 Stop 페이로드 주입 → `{}` · exit 0
- G2 미충족이면 차단 — `{"decision":"block",...(1/3)}`
- G3 증거 없는 met = 미충족 — 6케이스 전부 `unmet-no-evidence`
- G4 사유 없는 abandoned = 오류 — `invalid` · `ok:false`
- G5 3회 후 자동 해제 — 4회째 `systemMessage: 자동 해제`
- G6 fail-open — 깨진 JSON 원장 · 깨진 state 6종에서 exit 0
- `node lib/gate-ledger.test.js` passed 34, failed 0 · 기존 4개 스위트 PASS · 킬스위치 `{}`

## 추가 사항

- 계획서 성공 기준 체크박스는 체크되지 않은 채 남아 있었음 — 완료 근거는 진행상황의 검증 증거 표 · PR #5 병합 · 태그 v3.35.0.
