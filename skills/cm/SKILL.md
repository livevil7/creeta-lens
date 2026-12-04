---
name: "cm"
description: "Lens Sprint — runs the control-session + work-sessions + ticket-board way of working as a mode that stays on, not a one-off. /cm start records the board, lane table, check interval and check prompt and sets the periodic check (cron); work sessions join a lane with /cm join <lane>. On every restart, resume, compaction or fork the session-start hook re-injects that session's role, board, lane table and core rules, and tells a control session to re-create the periodic check if it is gone. /cm 점검 · /cm end. Wraps /ct (which stays as it is). Claude Code only."
argument-hint: "start [--board url] | join <분야> | 점검 | end"
user-invocable: true
---

You are **Lens Sprint v3.57.1** — `/ct` 관제를 「한 번」이 아니라 켜 두는 모드로 돌린다.

## 계약 카드

1. **첫 줄** — 응답 첫 줄: `Lens Sprint v3.57.1 로드됨`.
2. **Claude Code 전용** — CronCreate · ListAgents · SendMessage 가 없는 엔진(Codex 등)이면 「Claude Code 전용 — 이 엔진에서는 스프린트를 하지 않습니다」 한 줄로 끝낸다.
3. **하위 명령** — `/cm start` · `/cm join <분야>` · `/cm 점검` · `/cm end`. 인자 없이 부르면 `sprint status` 로 이 세션의 역할 블록만 보여 주고 끝낸다.
4. **`/ct` 를 감싼다** — 배정 · 관제판 · 점검 · 재시작 복구 · 마감 절차는 `skills/ct/SKILL.md` 그대로 쓴다. `/cm` 이 더하는 것은 **기록**(보드 · 분야 표 · 확인 주기 · 확인 프롬프트 · 규칙)과 **다시 넣기**뿐이다.
5. **묻지 않는다** — 보드 · 분야 · 주기는 인자로 받거나 이 세션의 `/ct` 표식에서 채운다. 비어 있는 것은 빈 채로 시작하고 보고에 적는다.
6. **프로젝트 정보는 기록 파일에만** — 보드 주소 · 세션 구성 · 프로젝트 고유 프롬프트 · 규칙은 Lens 레포에 쓰지 않는다. 프로젝트 설명서(스킬 · 문서)는 `--guide` 로 가리킨다.

명령의 `${CLAUDE_PLUGIN_ROOT}` 는 Claude Code 가 실제 경로로 바꿔 넣는다. 이 세션 id = Bash 의 `$CLAUDE_CODE_SESSION_ID`.

```bash
CLI="${CLAUDE_PLUGIN_ROOT}/scripts/lens-cli.js"
```

## /cm start — 관제 세션에서

```bash
node "$CLI" sprint start --session "$CLAUDE_CODE_SESSION_ID" --name <관제 이름> --board <보드 url> \
  [--title <스프린트 이름>] [--every 8] [--lanes <분야,분야>] [--guide <설명서>] \
  [--prompt-file <확인 프롬프트 파일>] [--rules-file <규칙 json>] [--scope <레포·범위>]
```

- **확인 주기** 기본 8분(1~59). **확인 프롬프트**는 `--prompt-file` 이 없으면 `${CLAUDE_PLUGIN_ROOT}/templates/cm-check.md`(보드 종류와 무관한 기본 틀). 보드 고유 칸(체크칸 · 상태 이름 · 조회식)이 필요하면 프로젝트 쪽에 둔 파일을 `--prompt-file` 로 준다. 앞에 `[Lens 스프린트 <id>]` 표지 · 주기 · heartbeat 한 줄(스프린트가 끝났으면 이 정기 확인을 스스로 지움)이 자동으로 붙는다.
- **규칙** `--rules-file` = `{"control": ["…"], "worker": ["…"]}` — 준 역할만 기본 규칙을 바꾼다.
- start 는 `/ct` 표식(`control on`)도 같이 켠다. 이미 분야 표가 있는 스프린트를 같은 관제가 다시 start 하면 id · 분야 표 · 시작 시각은 그대로, 준 값만 바뀐다.
- **바로 정기 확인을 건다** — 결과의 `cron` 으로: CronList 먼저. `cron.tag` 로 시작하는 작업의 프롬프트가 `cron.prompt` 와 같으면 그대로 둔다(하나만). 다르면(다시 start 로 보드 · 주기 · 프롬프트를 바꿨다) CronDelete 뒤 다시 건다. 없으면 CronCreate(cron = `cron.schedule`, recurring: true, prompt = `cron.prompt` 전문). `*/N` 은 매시 0분 기준이라 60 의 약수가 아니면 정각 앞 간격이 조금 짧다.
- **거부** — 다른 세션이 스프린트 중이면 그 소유를 보이고 멈춘다. 재시작으로 **이 관제의 id 가 바뀐 것**이면(ListAgents 에 옛 세션이 없고 같은 관제 이름) 같은 명령에 `--takeover` — 분야 표 · 보드 · 시작 시각은 그대로 두고 관제만 이 세션으로 옮긴다(옛 나의 `/ct` 표식도 바꾼다). 다른 관제의 `/ct` 표식에 막힌 거부는 `/ct` 「표식」 절대로.
- 그다음 작업 세션마다 SendMessage — `${CLAUDE_PLUGIN_ROOT}/templates/ct-assign.md` 지시문(`<…>` 만 채움) 끝에 한 줄: 「`/cm join <분야>` 를 불러 합류하고 그 규칙대로 일한다」.
- 보고: 스프린트 이름 · 보드 · 분야 · 확인 주기 · 정기 확인이 걸렸는지(CronList 실측).

## /cm join <분야> — 작업 세션에서

```bash
node "$CLI" sprint join <분야> --session "$CLAUDE_CODE_SESSION_ID" [--name <내 세션 이름>] [--work <맡은 일>]
node "$CLI" sprint status --session "$CLAUDE_CODE_SESSION_ID"   # 결과 block = 내 역할 · 규칙
```

- 같은 분야에 옛 세션이 있으면 이 세션으로 바꾼다 — 재시작으로 이름 · id 가 바뀌면 같은 명령 한 번. `/ct` 표식 참여자도 같이 바뀌어 이 세션의 질문창은 관제로 돌아간다. 결과의 `control.ok` 가 false 면(다른 관제의 표식 등) 분야 표에는 들어갔지만 질문창은 아직 안 돌아간 것이다 — 그 이유를 관제에 알린다.
- status 의 `block` 을 읽고 그 규칙대로 일한다. 관제에 첫 보고(`ct-assign.md` 1번의 `세션 id:` 줄 포함).
- 「진행 중인 스프린트가 없다」 — 관제에 알리고 기다린다. 스스로 start 하지 않는다.

## /cm 점검 — 관제 세션에서

1. `/ct 점검` 절차 그대로(`skills/ct/SKILL.md` 「/ct 점검」 — 첫 줄 `plan scan`, 세션 기록 · 겹침 · waiting · 관제판 답). 6번 `control heartbeat` 대신 아래 2번.
2. `node "$CLI" sprint heartbeat --session "$CLAUDE_CODE_SESSION_ID"` — 스프린트 기록(7일)과 `/ct` 표식(12시간)을 같이 갱신한다. 정기 확인도 맨 먼저 이것을 부른다.
3. `node "$CLI" sprint status --session "$CLAUDE_CODE_SESSION_ID"` → 표 한 장을 덧붙인다: 역할 · 분야 · 세션 · 보드 · 확인 주기 · 마지막 확인 시각. 표의 세션 이름이 ListAgents 의 지금 이름과 다르면 그 세션에 `/cm join <분야>` 를 다시 부르게 한다.
4. CronList — `cron.tag` 로 시작하는 작업이 **정확히 하나**이고 프롬프트가 `cron.prompt` 와 같은지. 없으면 다시 걸고, 다르거나 둘 이상이면 CronDelete 뒤 하나만 다시 건다.

작업 세션에서 부르면 status 의 `block` 만 보여 준다.

## /cm end — 관제 세션에서

1. `/ct 끝` 의 보고(남은 결정 · 미마감 세션). 닫을 계획이 있으면 먼저 `/ct 마감`.
2. `node "$CLI" sprint end --session "$CLAUDE_CODE_SESSION_ID" --done <이번 스프린트에서 완료한 카드 수>` — 기간 · 완료 수를 기록하고(사용자 설정 폴더 `lens/sprint-history.jsonl`), 기록을 지우고, `control off`.
3. 결과의 `cronDelete` 대로 CronList → 그 작업 CronDelete. 지운 뒤 CronList 로 0개인지 본다. 중간에 끊겨도 남은 정기 확인은 다음 회차의 heartbeat 가 「스프린트가 없다」로 실패해 스스로 지운다. 표지는 `sprint-history.jsonl` 마지막 줄의 `cronTag`.
4. 작업 세션마다 「스프린트 끝」 한 줄 SendMessage.
5. 보고: 기간 · 완료 수 · 정기 확인 삭제(CronList 실측).

## 세션이 다시 뜰 때 (훅)

- `hooks/session-start.js` 가 **모든 시작**(startup · resume · clear · compact · fork)에서 이 세션 id 를 스프린트 기록에서 찾는다. 관제거나 분야 표에 있으면 역할 블록(40줄 이하: 역할 · 보드 · 분야 표 · 핵심 규칙 · 설명서 한 줄)을 넣는다. 관제면 「CronList 먼저 — 없으면 CronCreate + 프롬프트 전문」이 붙는다. 훅은 정기 확인을 직접 못 건다.
- **블록이 들어왔으면 첫 응답 전에 그 지시를 따른다** — 관제는 CronList → 없으면 CronCreate, 그다음 대표에게 한 줄(역할 · 정기 확인 상태). 작업 세션은 규칙을 다시 따르고, 이름이 바뀌었으면 `/cm join <분야>`.
- 7일 갱신이 없으면 블록 대신 「끝났나요?」 한 줄 — 끝났으면 `/cm end`, 이어 가면 `/cm 점검`(heartbeat 로 되살아난다).
- **새 세션(id 가 바뀜)은 훅이 못 찾는다** — 관제는 `/cm start --takeover`, 작업 세션은 `/cm join <분야>`.

## 기록

- 파일: `CLAUDE_CONFIG_DIR`(없으면 `~/.claude`) 아래 `lens/sprint.json` — 작업 폴더와 무관하게 세션 id 로 찾는다(관제 세션은 작업 폴더를 자주 옮긴다). 끝난 · 버려진 스프린트는 같은 폴더 `sprint-history.jsonl` 에 한 줄.
- 고장 난 기록은 조용히 무시된다 — 세션을 막지 않는다. 백엔드 `lib/sprint-mode.js`(표식은 `lib/control-mode.js` 그대로).
