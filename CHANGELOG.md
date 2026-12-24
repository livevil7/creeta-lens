## [3.60.0] - 2026-12-24

**`/cp` 의 외부 의견도 구독이 더 많이 남은 Codex 또는 AGY 가 낸다.** 대표 지시(2026-12-24): *"응 /cp도 잔량 보고 고르게 바꿔"*

### Changed (v3.60.0)

- `cross-verify.sh` 는 자유 질문(`--mode prompt`)도 기본이 `--lanes auto` — 독립 조사(Phase 0.5) · 사전 점검(Phase 3) · deep 교차 협의(D2)에 적용. D2 는 둘 다 안 될 때만 멈춘다.
- `codex-review.sh --engine agy` 가 자유 질문에도 답한다. 거부 규칙은 리뷰와 같다.
- `/cp` 의 조사 에이전트에서 「읽기는 Codex 먼저」를 뺐다 — `/cc` 와 같이 Claude 가 한다.
- 사전 점검의 제한 시간 240초 → 기본 420초(AGY 가 짧은 질문에 102초 걸린 실측).

## [3.59.0] - 2026-12-24

**`/cc` 의 일은 Claude 가 하고, 교차 검토만 구독이 더 많이 남은 Codex 또는 AGY 가 한다.** 대표 지시(2026-12-24): *"렌즈 /cc는 이제 어떻게 바꿀꺼냐면 codex나 agy로 교차 검토를 시키는걸로 할껀데, 구독하고 있는 토큰 사용잔량을 보고서 여유가 있는 계정으로 진행하게 바꿔놔."*

### Added (v3.59.0)

- **`scripts/pick-reviewer.js`** — 부를 때마다 Codex 와 AGY(Gemini 구독)의 남은 양(주간·5시간 중 적은 쪽)을 직접 읽어 순위를 낸다. 못 읽은 쪽은 뒤, 0% 는 뺀다(Codex 는 한도를 넘기면 유료 크레딧을 쓴다).
- **AGY 검토 레인** — `codex-review.sh --engine agy`. 거부 규칙으로 읽기만 하게 막음(쓰기 · 명령 · 주소 열기), 같은 diff·프롬프트·판정 형식.
- `cross-verify.sh --lanes auto`(리뷰 기본값) — `PICK` 줄을 내고, 고른 쪽이 실행되지 않으면 남은 시간 안에서 다른 쪽으로 넘긴다(`SWITCH` 줄).

### Removed (v3.59.0)

- **`/cc` 의 읽기 위임**(v3.38) — 조사·정찰도 Claude 가 한다(정찰은 경량 티어). `scripts/delegate.sh` 와 그 시험 삭제.

`/cp` 의 외부 조사와 사전 점검(`--mode prompt`)은 그대로 Codex 다.

### Verification (v3.59.0)

- `scripts/pick-reviewer.test.js` 13/13 · `tests/test_cross_verify.sh` 29/29 · `tests/test_codex_review.sh` 21/21.
- 실제 실행(ROG): 남은 양 AGY 32% · Codex 4% → AGY 선택, 238초에 지적 4건. 2회째 다시 4건. 그중 진짜 결함(잔량 조회 프로세스가 남는 것 · 넘길 때 제한 시간 초과 · AGY 읽기 전용이 강제되지 않던 것)을 고쳤다.

### Fixed (v3.59.0)

- 관제판 `templates/ct-board.html` 의 질문 블록이 v3.57.2 이전 것이던 것 — `cp-questions.html` 원문으로 다시 붙임.

## [3.58.1] - 2026-12-05

**`/cu` 3.58.0 을 다른 PC 에서 처음 돌리자 나온 것 넷.** 대표 지시(2026-12-05): *"다른 PC들도 lens 업그레이드하고 /cu 돌려줘"* — sj-rog · macmini · mac-001 · win002 스캔 실측.

### Fixed (v3.58.1)

- **따라갈 수 없는 스킬 링크 하나가 스캔 전체를 죽였다** — win002(관리자 ssh) 에서 `~/.claude/skills/ego-browser` 의 `realpath` 가 WinError 448(신뢰 안 되는 탑재 지점)을 내며 `scan` 이 종료 코드 1. 이제 그 항목만 건너뛴다.
- **옛 Claude Code(2.1.280)엔 `marketplace update --json` 이 없다** — Mac 두 대에서 마켓 25곳 갱신이 전부 실패로 잡혀 플러그인 비교가 전부 「확인 못 함」. `unknown option '--json'` 이면 한 번만 확인하고 그 뒤로는 옵션 없이 종료 코드로 판정.
- **brew 런타임이 auto 였다** — brew 는 `node` · `ruby` 같은 짧은 이름이라 부분 일치 목록(`nodejs` …)을 빠져나갔다(macmini 운영 서버에서 node 26.9 → 26.14 가 auto). 토큰 일치 `HOLD_TOKENS`(node · ruby · deno · go · perl · php) → hold.
- **낮은 판으로 「올리기」가 auto 였다** — brew 는 설치판보다 낮은 판도 outdated 로 낸다(openssl@3 3.6.4 → 3.5.10). 같은 메이저 안에서 새 판이 낮으면 hold.

### Verification (v3.58.1)

- `python scripts/cu.test.py` 140/140 (새 재현 시험 3건).

## [3.58.0] - 2026-12-05

**`/cu` 가 스킬과 플러그인을 싹 찾아 올린다.** 대표 질문(2026-12-05): *"/cu 를 하면 tools 에 있는 거랑 플러그인이랑 싹 다 찾아서 update 하게끔 설계가 안 되어 있지?"* — 실측: `/cu` 가 「플러그인 30개 최신」이라 했지만 마켓 8곳이 뒤처져 있었고(마켓 사본만 읽음), 개인 스킬 저장소의 스킬 4개가 낡았는데 아예 보지 않았다.

### Added (v3.58.0)

- **마켓 갱신** — 스캔 첫머리에 마켓마다 `claude plugin marketplace update <이름> --json`. 갱신에 실패한 마켓의 플러그인은 옛 목록으로 「최신」이라 하지 않는다(needs_update null + `source_errors`). 여러 범위에 설치된 플러그인은 범위마다(`plugin:<name@mkt>#<scope>[:<projectPath>]`).
- **`skillrepo`** — `~/.claude/skills` · `~/.codex/skills` · `~/.agents/skills` 의 링크가 가리키는 git 저장소와, 그 저장소가 무시하는 바로 아래 독립 저장소(받아 둔 남의 저장소). 검사한 커밋으로 고정해 fast-forward 만. 수정 중 · 앞섬 · 분리 HEAD · 하위 모듈 · 무시된 로컬 파일을 덮을 변경은 보류.
- **`uv`** — git 설치는 설치 기록(direct_url.json)의 커밋 대 원격, PyPI 설치는 PyPI 최신판. 판 · 리비전 고정은 보류.
- **`skillcopy`** — 사본 폴더의 `.upstream.json`(git · path · ref? · synced · pairs?)으로 복사본 스킬을 원본과 비교·갱신. 짝 프로그램을 같은 위험도 규칙으로 먼저 올리고 확인된 뒤에만, 쓰기는 미리 검증해 한꺼번에(실패 · Ctrl-C 면 되돌림 · 임시 파일 바꿔치기로 하드링크 보호). 손으로 고친 사본 · 사본 전용 파일과 겹침 · 사본 안 링크 · 이상한 이름 · 대소문자 겹침은 보류. 원본에서 사라진 파일은 지우지 않는다.
- **`links`** — 플러그인 캐시의 옛 판을 가리키는 스킬 링크를 설치된 판으로 다시 건다(플러그인 올리기 직후에도). 새 판에 없으면 걷고, 실패하면 원래 링크로 되돌린다.
- **`cu.py report <after.json>`** — 실행 전 스냅샷 · 실행 기록(`~/.claude/lens/cu-last-run.json`) · 재스캔을 맞대어 upgraded / failed / held / unchanged.

### Changed (v3.58.0)

- 스캔 출력 순서 고정(cli → plugin → skillrepo → uv → skillcopy → links → winget → npm → vscode → pip → brew). 실행 순간 보류 사유로 거부하면 종료 코드 3(+ 수동 명령), 하위 패키지 관리자의 종료 코드는 0/1 로 정규화.
- npm 전역 설치의 설치 스크립트 차단을 실행 파일(`npm prefix -g` 아래)로 확인 — 실패면 1 + `--allow-scripts` 명령 안내(자동 허용 안 함).
- 캐시 옛 판은 건드리지 않는다 — Claude Code 가 `.orphaned_at` 표시 14일 뒤 스스로 지운다(공식 문서).

### Verification (v3.58.0)

- 시험 `scripts/cu.test.py` 137/137(새 66개) · macmini Python 3.9.6 import · OMEN 실측: 자동 6건(Tools/astryx 당기기 · uv 3 · hypit 사본 · VS Code) 전부 올라감, 재스캔 올릴 것 0 · 옛 판/깨진 링크 0 · 소스 오류 0.
- Supervisor 검토 합격(91~93) · Codex 교차 리뷰 반복 5회 지적 43건 반영.

### Known limits (v3.58.0)

- Codex 마지막 참고 리뷰의 남은 지적 5건은 다음 판 과제: 무시된 파일이 든 폴더가 원격에서 파일로 바뀌는 경우 · 원본 받는 도중 로컬 변경 재검사 · 원본의 심볼릭 링크·하위 모듈 항목을 조용히 빼는 것 · 범위 정리로 플러그인 id 가 바뀌면 report 가 전후를 못 잇는 것 · 무관한 링크 재지정 실패가 다른 플러그인 결과에 섞이는 것.
- 스캔이 마켓 26곳 갱신으로 약 3분 걸린다.

## [3.57.2] - 2026-12-04

### Added (v3.57.2)

### Changed (v3.57.2)

### Fixed (v3.57.2)

## [3.57.2] - 2026-12-04

**Claude Code 2.1.334+ 에서 계획서 페이지 답을 다시 받는다.** 대표 지적(2026-12-04): *"아티팩트에서 답변을 해도 아티팩트가 내가 답변 보낸건 확인을 못하네?"* — 2.1.334 부터 이 로그인에서는 내장 `Artifact` · `ArtifactComments` 가 막히고 `claude-artifacts` MCP 로 바뀌었다(실행 파일의 `isBuiltInArtifactBarredForThisLogin`). 같은 PC · 계정에서 2.1.332 로 띄운 세션에는 내장 도구가 그대로 있다 — 버전 + 계정별 서버 판정이 원인이고 검수함 등 로컬 설정과는 무관.

### Fixed (v3.57.2)

- **`/cp` MCP 레인** (`skills/cp/SKILL.md`) — 내장 `Artifact` 없이 `claude-artifacts` 로 발행하면: 발행 뒤 `declare_capabilities` 로 `{comments: {}}`(선언이 빠져 질문 블록이 복사 칸으로 빠지던 것), 답을 기다리는 동안 **1분 주기 확인**(`CronCreate`)으로 `read_all_comments` 를 읽어 대표 답(첫 줄 표지 · `author_access: owner` · `source: page`)이면 이어서 진행하고 cron 을 지운다. 채팅 「보냈어」로도 바로 읽는다.
- 실측: 페이지 [답변 보내기] 답 4건 모두 로컬 세션을 깨우지 못함(`wake not_armed · no_address`) · 페이지가 올린 답은 `read_comments` 0건 / `read_all_comments` 4건.
- **질문 블록** (`templates/cp-questions.html`) — 세션으로 바로 못 보내면 일반 댓글로 남긴다(`lensCpDeliver`) · 안내 문구에 「로컬 세션이면 1~2분 안에 읽습니다」. 시험 14/14.
- **`/ct` 관제판** (`skills/ct/SKILL.md`) — 같은 레인.

### Known limits (v3.57.2)

- 보내자마자가 아니라 1~2분 늦게 받는다(로컬 세션을 즉시 깨울 길이 2.1.334+ 에 없음).
- `read_all_comments` 는 읽을 때마다 허락을 묻는다 — 권한 확인 생략 모드가 아니면 주기 확인마다 허락 창이 뜰 수 있다.

## [3.57.1] - 2026-12-04

### Added (v3.57.1)

### Changed (v3.57.1)

### Fixed (v3.57.1)

## [3.57.1] - 2026-12-04

**`/cs` 가 묶음 폴더 안 레포까지 동기화한다.** 대표 질문(2026-12-04): *"lens의 cs가 지금 git에서 폴더를 그룹한 것의 하위 폴더는 못본다고 하는데. 맞아?"* — 맞았다. 레포 찾기가 루트 바로 아래 1단계만 봐서, Git 폴더를 묶음(snapholo · Game · Returns …)으로 정리한 ROG 에서 작업 폴더 레포 46개 중 3개만 동기화하고 나머지는 오류 없이 건너뛰었다.

### Fixed (v3.57.1)

- **묶음 폴더 탐색** (`scripts/git-sync-all.sh`) — 작업 폴더 루트(기본 루트 · `GIT_ROOTS` 각 항목)는 최대 3단계까지 내려간다. 레포를 만나면 담고 그 안으로는 내려가지 않는다(레포 안에 받아 둔 남의 레포 제외). `node_modules` · 숨김 폴더 · 묶음 폴더 안의 링크 · `.git` 이 파일인 폴더(연결 워크트리 · 서브모듈)는 담지도 따라가지도 않는다. 홈 · 플러그인 마켓 폴더 · 워크트리 루트는 1단계 그대로이고, 상위 폴더를 루트로 줘도 재귀가 홈 · 마켓 폴더에 닿으면 거기서부터 1단계만. 중복 제거는 링크를 따라간 실제 폴더로(`stat -L`).
- **홈 판정은 폴더 정체(device:inode)로** — 실측(ROG): `GIT_ROOTS` 에 홈이 `C:/Users/user`, `$HOME` 은 `/c/Users/user` 로 들어 있어 글자 비교가 빗나가면 홈을 3단계까지 훑는다(백업 폴더 레포 12개가 대상에 들어간 것을 배포 전 실측에서 잡음). 대소문자만 다른 경로 · 링크 경로도 같은 폴더로 본다.
- ROG 실측: 대상 71개(작업 폴더 46 + 마켓 25) 받기 전용 71/71 성공, 홈 깊은 경로 0건.
- 테스트 `tests/test_git_sync.sh` S15(묶음 폴더) · S16(다른 표기의 홈 루트) · S17(워크트리 루트) · S18(링크, 링크를 못 만드는 환경은 SKIP) · S19(홈의 상위 폴더를 루트로) 추가 — 122/122.

### Known limits (v3.57.1)

- 루트 바로 아래에 **다른 이름의 레포 링크**가 있으면 동기화 정책(`lens.config.json` 의 레포별 base 등)은 링크 이름으로 조회된다 — 원래 코드에도 있던 경우(Codex 교차 리뷰 지적, 대표 판단으로 범위 밖).

### Changed (v3.57.1)

- `skills/cs/SKILL.md` — Workspace roots 절에 묶음 폴더 규칙.

## [3.57.0] - 2026-11-30

**스프린트 모드 `/cm` — 관제 · 작업 세션 방식이 재시작 · 요약 뒤에도 이어진다.** 대표 지시(2026-11-29): *"lens에다가 이 개발 프로세스를 로드할 수 있게끔, 한 번이 아니고 이건 스프린트 같은 모드잖아? 어떻게 설정을 하는 게 좋을지 고민해 봐"* → *"lens 스프린트 모드 /cm으로 계획서 만들어"*. 결정 d1: `/cm` 이 `/ct` 를 감싸는 상위 명령, `/ct` 는 그대로. 발단(IRYS 관제 11-29): 정기 확인(cron)은 세션 전용이라 재시작하면 사라져 손으로 세 번 다시 걸었고, 대화 요약 뒤 규칙이 흐려져 보드 댓글을 놓쳤다. 설명서는 한 번 읽고 끝나고, 누가 관제 · 어느 보드 · 어떤 분야 · 몇 분마다를 붙잡아 두는 장치가 없었다.

### Added (v3.57.0)

- **`lib/sprint-mode.js`** — 스프린트 기록(사용자 설정 폴더 `lens/sprint.json`, 세션 id 로 찾음 — 관제 세션은 작업 폴더를 자주 옮긴다). 모양: id · 이름 · 시작/갱신/마지막 확인 시각 · 관제(세션 id · 이름) · 보드(주소 · 종류) · 분야 표(분야 · 세션 id · 세션 이름 · 맡은 일) · 확인 주기(분, 기본 8) · 확인 프롬프트 · 설명서 · 핵심 규칙(관제용 · 작업용). `/ct` 표식(`lib/control-mode.js`)은 고치지 않고 다시 쓴다 — start · join · heartbeat 가 표식 참여자를 분야 표와 맞춰 두어 참여 세션 질문창은 그대로 관제로 간다. 같은 분야 재합류는 옛 세션 줄을 바꾼다(줄 수 그대로). 7일 갱신 없으면 블록 대신 「끝났나요?」 한 줄. 끝난 · 버려진 스프린트는 `sprint-history.jsonl` 에 한 줄(기간 · 완료 수 · cron 표지 — 기록 줄을 못 쓰면 스프린트를 지우지 않는다). 동시 합류는 파일 잠금. 고장 난 파일은 조용히 무시. 테스트 `lib/sprint-mode.test.js` 19/19.
- **정기 확인 프롬프트** — `[Lens 스프린트 <id>] (N분마다)` 로 시작하고, 맨 먼저 `sprint heartbeat --session … --sprint <id>` 를 부른다. 스프린트가 끝났거나 관제가 바뀌어 「스프린트가 없다」로 실패하면 그 cron 은 보드를 건드리기 전에 스스로 CronDelete — `/cm end` 가 CronDelete 를 놓쳐도 남지 않는다. 다시 start 로 보드 · 주기 · 프롬프트가 바뀌면 프롬프트가 달라져 세션 시작 지시가 옛 cron 을 바꾼다.
- **`lens-cli sprint start|join|heartbeat|end|status`** — start 는 `control on` 을, end 는 `control off` 를 같이 부른다. 확인 프롬프트 · 규칙은 파일로(`--prompt-file` · `--rules-file`, 셸 인용 사고 방지). 재시작으로 관제 id 가 바뀌면 `--takeover`(같은 관제 이름일 때만 — 분야 표 · 보드 · 시작 시각 유지, 옛 나의 표식도 옮김). 테스트 `scripts/lens-cli.test.js` 9/9.
- **세션 시작 주입** — `hooks/session-start.js` 가 startup · resume · clear · compact · fork 모두에서 이 세션이 스프린트 관제거나 분야 표에 있으면 역할 블록(40줄 이하 — 넘으면 분야 표를 한 줄로, 그래도 넘으면 프롬프트를 `sprint status` 안내로)을 넣는다. 관제면 「CronList 먼저 — `[Lens 스프린트 <id>]` 로 시작하는 작업이 있으면 걸지 마라, 없으면 CronCreate + 프롬프트 전문」(훅은 도구를 못 부른다). 새 대화면 대표 화면에 한 줄. 스프린트 밖 세션에는 아무것도 안 들어간다. 테스트 `hooks/session-start.test.js` 27/27.
- **`/cm` 스킬** (`skills/cm/SKILL.md`) — start · join · 점검(= `/ct 점검` + heartbeat + 상태 표 + cron 하나인지) · end(기록 · control off · CronDelete). 기본 확인 프롬프트 `templates/cm-check.md` — 실제 관제 루프를 보드 종류와 무관하게 일반화. 프로젝트 정보(보드 주소 · 세션 구성 · 고유 프롬프트)는 Lens 레포에 두지 않는다.

### Changed (v3.57.0)

- `skills/ct/SKILL.md` — 「켜 두는 모드로 쓰려면 `/cm`」 한 줄. 절차는 그대로.
- `scripts/bump-version.sh` — `Lens Sprint` 배너(8c)와 확인 목록(14개).

## [3.56.0] - 2026-11-17

**`/cp`·`/cc` 가 처음부터 짜기 전에 있는 라이브러리·모듈을 먼저 찾아 쓴다.** 대표 지시(2026-11-17): *"지금 이제 무슨 스킬을 업무를 수행하기 위해서 써야하는지는 선택을 하는데, 실제로 개발을 할때 어떤 기존에 라이브러리를 활용할수 있는지 조사하고 그걸 쓰는 단계가 없어서 굳이 처음부터 개발하지 않아도 되는걸 다 처음부터 짜고 앉아 있어."* 종전 /cp·/cc 에 「기존 라이브러리를 찾아 써라」는 0줄이었고, 작업자 지시문에는 「최소 코드」 규칙만 있었다.

### Added (v3.56.0)

- `/cp` **P0.7 「가져다 쓸 것 찾기」** — 조사 3축 바로 뒤, 🛠 어떻게를 쓰기 전(방법을 쓴 뒤 찾으면 단계가 이미 「직접 구현」으로 적힌다). 할 일마다 레포 안 모듈 → 표준 기능 → 이미 설치된 의존성 → 새 패키지 → 직접 작성(사유) 순서로 첫 번째로 되는 것을 쓴다. 외부 패키지 사용법은 context7(없으면 웹 검색), 새 패키지는 관리 상태 · 라이선스 · 이름 확인 근거. 몇 줄짜리 일에는 새 패키지를 넣지 않는다. Codex 가 읽는 앞 200줄 안(164~175행).
- 계약 섹션 **`## 📦 쓸 라이브러리·모듈`** — `| 단계 | 할 일 | 쓸 것 | 종류 | 왜 | 확인 근거 |`, 코드 작업이 없으면 `없음 — {사유}`. 페이지 결정 블록 한 줄 · 승인 보고 `📦` 줄(새로 추가는 이름까지) · 핸드오프 `[LIBRARIES]`.
- `/cc` **1.3b 가져다 쓸 것 배정** · 1.35 정찰 질문 ④(그대로 쓸 레포 모듈 · 설치된 의존성) · Worker 템플릿 `## 📦 가져다 쓸 것 (처음부터 짜기 전에 — MUST)` 칸과 보고 줄 `📦 쓴 것: … · 직접 짠 것: … — 이유` · Supervisor **`## 재사용 감사`**(보고를 실제 변경 코드의 import·호출과 대조 — 이유 없는 직접 작성 · 근거 없는 「썼다」 주장은 점수와 무관하게 불합격, 결과 `reuse_audit`) · 최종 보고 `📦` 줄.
- `validatePlanStructure` — 2026-11-18 이후 신규·개선 계획서에 `Libraries` 필수. 제목만 있고 표 데이터 행도 `없음`도 없으면 빠진 것으로 친다(빈 섹션 차단 — Libraries 에만, `sliceSection` 재사용). 그 전 계획서는 경고만, 조사보고 제외. 테스트 `lib/plan-coverage.test.js` 5건 추가 → 105/105.

### 확인 (v3.56.0)

- 워크스페이스 계획서 92건 전/후 비교: 통과하던 문서가 새로 떨어진 것 **0건**. 원래도 떨어지던 17건(frontmatter 에 날짜가 없는 문서)에 빠진 항목이 1개 더 붙는다 — `/cc` 진입 게이트는 v3.39 부터 거부하지 않고 채워 넣는다.
- 레퍼런스: GitHub Spec Kit(설계 전 의존성 조사 · 결정/이유/대안) · obra Superpowers writing-plans(Tech Stack 한 줄) · ponytail(찾는 순서). 셋 다 실행 단계에서 재사용을 검사하지 않는다 — Lens 는 Supervisor 감사를 더했다.


## [3.55.1] - 2026-11-08

**Lens 가 user · local 두 곳에 중복 등록되던 근본 원인 수정.** 대표 지시(2026-11-08): *"왜 맨날 두번씩 설치되는지 명확하기 근본적인 원인 찾아서 안그러게해."*

### Fixed (v3.55.1)

- `scripts/upgrade.py` — 중복 등록을 정리할 때 레지스트리만 지우고 `<projectPath>/.claude/settings.local.json` 의 `enabledPlugins["lens@CreetaCorp"]` 는 남겼다. Claude Code 는 그 폴더에서 세션이 뜰 때마다 이 줄을 보고 `local` 등록을 다시 만든다 — SJ-OMEN 에서 업그레이드 5분 뒤 재발, 워크스페이스 폴더(GIT)에서 headless 세션 하나로 재현, 줄을 지운 뒤 같은 시험에서 재발 없음. 이제 `local` 항목의 그 줄을 백업(`.bak-lens-upgrade`) 후 지운다. user 범위 설치가 이미 모든 폴더에서 켜 주므로 잃는 것이 없다. `project` 범위(커밋되는 `.claude/settings.json`)는 건드리지 않는다. 시험 `scripts/upgrade.test.py` 6/6.


## [3.55.0] - 2026-11-08

**`/cd` 가 언제나 정리한다.** 대표 지시(2026-11-08): *"고쳐, lens에서 cd를 하면 확실하게 정리를 하게 만들어. 폴더들 다 너무 쓰레기들이 많이 쌓이잖아."* 발단: snapholo-news 표 수정(PR #69·#70·#71)이 병합·운영 반영까지 하고 가지 3개 · 빈 작업 폴더 2개를 남겼고, 그 뒤 부른 `/cd` 는 「닫을 계획서 없음」으로 끝나 정리를 돌리지 않았다. 정리를 돌렸어도 `live-theme` 로 병합된 가지는 base(`main`) 기준 판정에 걸려 지워지지 않았다.

### Added (v3.55.0)

- `prune_branches.py` **`merged_elsewhere` 판정** — 작업 모양 가지(feat/fix/ops/docs …)의 내용이 base 가 아닌 원격 통합 가지(작업 모양이 아닌 가지 — `live-theme` · `staging` · `release` …)에 다 들어 있으면 삭제. 증명은 기존 `_classify_one`(조상 · patch-id · merge-tree), 삭제 lease 의 base 자리에 **그 통합 가지와 판정 시점 tip** 을 싣는다(원격 atomic push · 로컬 `update-ref -z --stdin` verify). 판정 뒤 그 가지가 움직이면 삭제 전체 거부. 통합 가지 자체는 이 증명으로 지우지 않는다. `/cs` 의 병합 가지 회수도 같은 판정을 탄다.
- `--finish` **빈 작업 폴더 정리** — 등록이 풀린 `<레포>-*` 빈 폴더를 지운다(`removed_dirs`). 내용이 남은 고아 워크트리 폴더는 지우지 않고 `orphan_dirs` 로 보고.
- `--finish --repo-root <루트>` — 워크스페이스 전체를 한 번에. 묶음 폴더 한 단계(`GIT/snapholo/*`)까지 보고, 추가 워크트리 · 작업 모양 가지 · 남은 폴더가 있는 레포만 돈다. 출력 `{"repos": [...]}`.

### Changed (v3.55.0)

- `/cd` — **닫을 계획서가 0건이어도 · Skip All 이어도 마지막 정리(Phase 4 의 4번)는 반드시 돈다.** 레포 안이면 그 레포, 워크스페이스 루트면 `--finish --repo-root`. 승인 질문 없이 — 지우는 것은 병합이 증명된 가지 · 그 깨끗한 워크트리 · 빈 폴더뿐.
- `--finish --json` 결과에 `removed_dirs` · `orphan_dirs` 키 추가.
- 시험 `scripts/prune_finish.test.py` 21 → 35(live-theme 병합 · 미병합 보존 · 통합 가지 보존 · 빈 폴더 · 고아 보고 · `--repo-root` · 움직인 통합 가지 lease 거부). `tests/test_git_sync.sh` 110/110.

## [3.54.0] - 2026-11-01

**`/cp` 가 쓸 스킬을 계획에서 고르고 계획서에 보인다.** 대표 지시(2026-11-01): *"cp단계에서 스킬도 바로 고르고 계획서에서도 내가 바로 알수 있게"*. 종전에는 스킬 매칭이 `/cc` 1.3(승인 뒤 Worker 분해)에만 있어, 대표는 무엇으로 일할지 모른 채 승인했고 조사 단계에 맞는 스킬도 쓰이지 않았다.

### Added (v3.54.0)

- **`/cp` Phase 2.3 — 🧰 쓸 스킬 고르기** — 호스트가 준 스킬 목록(없으면 `~/.claude/skills`·`plugins/cache` 스캔)에서 🛠 단계마다 맞는 스킬을 고른다. 조사에 맞는 스킬은 계획 단계에서 바로 쓴다. 목록에 없는 스킬은 지어 넣지 않는다.
- 계약 섹션 **`## 🧰 쓸 스킬`**(`| 단계 | 스킬 | 왜 이 스킬 | 언제 |`, 없으면 `없음 — 사유`) — 페이지 결정 블록 한 줄 · 읽는 순서 · 승인 보고 `🧰` 줄 · 핸드오프 `[SKILLS]` 블록.

### Changed (v3.54.0)

- `validatePlanStructure` — 신규·개선 계획서에 `Skills` 섹션 필수(2026-11-02 이후 날짜). 그 전 계획서는 경고만(실행 허용, v3.32 Inventory 와 같은 처리). 조사보고는 대상 아님. 테스트 `lib/plan-coverage.test.js` +3.
- `/cc` 1.3 — 핸드오프 `[SKILLS]` 가 있으면 그것이 출발점. 바꾸거나 더하면 최종 보고에 `🧰 계획과 다름` 한 줄.

## [3.53.0] - 2026-10-24

**관제 모드 · 일괄 마감 · 한 단어·부분 승인 · 멈춘 계획 알림 · 계획서 모델 등급별.** 대표 지시 1,641건(2026-10-12~23, SJ-ROG·SJ-OMEN) 분석: 세션 배정·감독·마감 지시 ≈90회가 Lens 밖(메모리 손 규칙)에서 돌았고, 한 단어 승인 ≈77회·부분 승인 ≈10회를 /cp 가 정식으로 받지 못했으며, SJ-ROG 계획서는 승인 7·실행 중 2 가 멈춘 채 완료 1뿐이었다. 대표 추가 지시(2026-10-23): *"/cp 할때 꼭 fable을 쓰는 규칙도 바꾸긴 해야할듯"* · *"난이도에 따라서 조절을 해야지 무조건은 아닌거 같으ㅁ"*. 계획서 `docs/tasks/2026-10-23-control-mode-approval-loop.md`.

### Added (v3.53.0)

- **`/ct` 관제탑** (`skills/ct/SKILL.md`, Claude Code 전용) — 여러 세션에 역할 이름을 붙여 배정(`templates/ct-assign.md`: [이름] 머리 · 보고 6줄 · 대표에게 직접 묻지 말고 관제로 · 승인 전달 5요소) · 관제판(`templates/ct-board.html` = cp 질문 블록 재사용) · `/ct 점검`(첫 줄 멈춘 계획) · 재시작 복구 · `/ct 마감`(→ /cd 일괄 모드).
- **관제 표식** `lib/control-mode.js` + `lens-cli control on|off|status|heartbeat` — 참여 세션 id·범위·소유 관제, 12시간 만료. `hooks/pre-tool-ask.js` 가 **참여 세션만** 질문창을 관제로 돌린다(무관 세션·관제 자신·만료·표식 없음은 통과, `LENS_ASK_GUARD=0` 탈출구).
- **멈춘 계획 스캔** `lib/plan-scan.js` + `lens-cli plan scan <root> [--git] [--json] [--sessions]` — 첫 줄 「멈춘 계획 N건 — 어디서」(재개 포인트 · 체크 N/M · 원장 미충족), 맡은 세션이 없거나 idle 인 실행 중 계획은 즉시 멈춤, `waiting_on` 은 정당한 대기, 결과를 `.lens/plan-scan.json` 캐시로.
- **계획 상태 쓰기** `lens-cli plan status <doc> <executing|done|blocked|parked|cancelled>` · **/cd 읽기 전용 판정** `lib/cd-manager.js` + `lens-cli cd inspect`.
- `scripts/prune_branches.py --finish --json --only <가지,…>` — 정리 결과 구조화(removed_* · skipped · failed · base_updated), 실패가 있으면 종료 1, `--only` 범위 밖은 지우지 않는다.

### Changed (v3.53.0)

- **계획서 작성 모델 = 등급별** — 기본 등급은 opus 이상 세션이 직접, deep 만 fable(`hooks/pre-tool-plan-doc.js` TIER_ORDER · Edit 뒤 내용의 grade · 위임 티어 이상 인정 · grade 가 deep 이 아니면 기본). /cp 계약 카드 12 · harness-rules 4.1.
- **/cp 승인** — 직전 턴이 승인 질문이면 채팅 한 단어(`a` 지금 실행 · `b` 고칠 곳 · `c 1-5` 일부만 실행 · `d` 보관)를 그 선택지로 · 「일부만 실행」= 행 번호, 나머지 행은 보류 · 단계·목표·검증 행의 `(#n)` 표기로 미승인 작업이 실행 목록·완료 조건에서 빠진다 · 기본 등급·대표 결정 0·Blocker 0·정지 지점 없음이면 승인 질문 생략 · 관제 모드면 질문은 관제판으로 · 「계획만 보관」= `status: parked` · 인자 없는 /cp 는 `plan scan` 결과로 보고.
- **/cc 상태 고리** — `lens-gate create` 가 executing, `close` 는 미충족·포기·무효 전부 0 일 때만 done(아니면 blocked+사유), `--status cancelled`, reopen → executing · 관제 모드면 끝나도 /cd 대신 관제에 완료 보고.
- **/cd 일괄 모드** — 계획별 판정 → 묶음 승인 한 번(정지 지점) → 레포 간 병렬·같은 레포 직렬 → 레포마다 `--finish --json --only` 한 번 → 전→후 표 · pr-manual 은 In Review · 커밋은 그 계획 경로만 · `autoDeleteMergedBranch:false` 존중.
- **세션 시작** — 스캔 캐시만 읽어 멈춘 계획 한 줄(git·스캔 없음), Recent Plans 도 같은 캐시.
- `templates/cp-questions.html` — 「일부만 실행」 선택지, JSON 이 깨져도 「채팅으로 답해 주세요」 안내.
- **모델 배분 기본값을 sonnet 으로** — /cc Worker 기본 = Medium(sonnet), Hard(opus) 는 틀리면 손해가 큰 설계·보안·비가역 판단만, Supervisor·QA 기본 sonnet(고위험이면 opus, TOP 은 대표 지정 때만), /cp 판단 조사도 기본 sonnet. 대표 지시(2026-10-24): *"sonnet도 많이 좋아졌대 어렵지 않은건 sonnet으로 하는게 좋겠는데, 너무 토큰을 빨리써."*

### Fixed (v3.53.0)

- `lib/plan-coverage.test.js` 「in-flight repo plans」 — 커밋된 `.research.md` 를 계획서로 검사하던 기존 실패.

## [3.52.1] - 2026-10-08

### Fixed (v3.52.1)

- **`--finish` 가 쥐인 폴더 하나 때문에 브랜치 삭제를 멈추던 것.** 다른 프로세스가 워크트리 폴더를 쓰고 있으면 git 은 등록만 지우고 빈 폴더 삭제에서 실패한다(snapholo-data-overhaul 실측). 등록이 사라졌으면 브랜치는 그대로 지우고, 빈 폴더만 「손으로 지울 것」으로 보고한다(`scripts/prune_branches.py`).

## [3.52.0] - 2026-10-08

**`/cd` 가 끝까지 닫는다.** 대표 지시(2026-10-08): *"cd로 마무리를 하면 문서화해서 정리를 하고, 커밋하고 푸시하고, 워크트리 브랜치 까지 다 정리하게끔"* · *"cd 개선을 하라고. 내가 불편하니까."* 실측: snapholo-data 에 병합 끝난 워크트리 21개·원격 브랜치 21개가 남고 원래 체크아웃 main 이 42커밋 뒤처졌다. web 계획서 15개는 브랜치 없이 main 에서 작업해 영원히 닫히지 않았다.

### Added (v3.52.0)

- `scripts/prune_branches.py --finish` — fetch → 원래 체크아웃의 base fast-forward → 원격·로컬 병합 브랜치 삭제 → 그 워크트리 제거를 한 번에. 판정·lease·열린 PR 보호는 기존 경로 그대로.
- `scripts/prune_finish.test.py` — 임시 레포 실측: base 최신화 · 병합 워크트리 제거 · 미커밋 워크트리 유지 · push 안 된 워크트리 유지. 7/7.
- `never-branched` 판정(`lens-cli branch merged … --no-pr`) — ref 도 PR 도 없는 계획서는 지킬 것이 없으니 아카이브한다(`lib/git-branch.js`).

### Changed (v3.52.0)

- `skills/cd/SKILL.md` — Phase 1.6 병합 신설(`syncPolicy: pr-manual` 레포는 PR 까지만) · Phase 2 질문 5개 삭제, 계획서·git 에서 채움 · Phase 4 에 커밋·푸시와 `--finish` 일괄 정리 · 1.5.3 의 Returns_ERP 고정 예외를 설정 규칙으로(snapholo 가 staging 을 두면 config 한 줄).
- `prune_branches.py` 로컬 삭제 — 다른 워크트리에 체크아웃된 브랜치를 그대로 지워 그 워크트리 HEAD 를 깨뜨리던 것을, 깨끗하면 워크트리부터 지우고 아니면 건너뛰게.

## [3.51.0] - 2026-09-25

**`/cp`·`/cc` 에 Jev 레인.** 대표 지시(2026-09-25): *"lens에서 cp를 하건 cc를 하건 할때 쓸수 있는 모델에 jev를 추가"* · *"snapholo 세션에서 … jev가 어떤 경우에 유용한지 이미 데이터로 검증"*. Jev 는 글을 쓰지 않는 판별 전용 모델이라 `Agent` 모델이 아니라 Codex 와 같은 외부 레인으로 붙였다. 쓰는 자리는 SnapHolo 실측(`snapholo/docs/tasks/2026-09-24-jev-ai-evaluation.md` — 208건 175초 · $0.29 · 문턱 0.80 위 44/44)을 그대로 옮겼다.

### Added (v3.51.0)

- `scripts/jev.js` — job JSON(지시문 · 선택지 ≤254 · 항목)을 동시 8건으로 Jev 에 묻고 `JEV DONE items= auto= review= none= collide= error= tokens= elapsed= out=` 한 줄로 답한다. 판정(문턱 0.80 · `--one-to-one` 1:1 충돌)은 스크립트가 한다. Cloudflare 1010 을 피하는 User-Agent · 429/5xx 재시도 · 키 없으면 `JEV UNAVAILABLE`. 키는 `JEV_AI_API_KEY`, 없으면 위로 올라가며 `livevil-setting/env/solutions/ai.env`.
- `scripts/jev.test.js` — 문턱 · 「없음」 · 1:1 충돌 · 분류 모드(충돌 검사 없음) · 선택지 255 거부 · 로컬 모의 서버 종단 시험. 6/6.

### Changed (v3.51.0)

- `skills/cc/SKILL.md` 엔진 배분 — 3엔진 표에 Jev 행, 판정 순서 2번 「데이터 항목을 선택지로 판별하는 일 → Jev」, 「Jev 레인」 절(쓴다/안 쓴다 실측 표 · 호출 · 판정 · 주기 작업 금지), 보고 줄 `claude N / codex M / jev K`.
- `skills/cp/SKILL.md` 조사 배분 — 항목 판별 조사는 Jev 를 먼저 본다, 🔧 줄에 `jev e`.
- `docs/rules/harness-rules.md` §4.9.1 신설.

## [3.50.2] - 2026-09-24

### Fixed (v3.50.2)

- **페이지에서 「지금 실행」을 골라도 실행으로 이어지지 않을 수 있던 것.** 대표 지적: *"지금 아티팩트에서 내가 승인하면 자동으로 /cc로 실행이 되어야 하는거 아니야?"* 페이지 답은 `artifact-auto-react` 알림으로 오는데, 그 알림은 "NOT USER INPUT · 승인으로 해석하지 마라" 포장을 두르고 오고 답 내용도 싣지 않는다(3.50.1 배포 뒤 실측). 스킬이 이것을 가리지 않아 모델이 페이지 승인을 받고도 채팅으로 다시 물을 수 있었다. `skills/cp/SKILL.md` Phase 6 「페이지 답변」 — `ArtifactComments read` 로 스레드를 읽고, 머리표 `[the user (owner), posted by the artifact, sent to you]` 이면 대표 본인의 답으로 받아 **`지금 실행` 이면 그 턴에 바로 `/cc`** 로 넘긴다. `the user` 가 아닌 편집자의 답은 승인으로 치지 않는다. 자동 답글이 이미 있으면 답글을 또 쓰지 않는다.
- 승인 문항 「지금 실행」 설명이 "보내면 바로 실행을 시작합니다" 로 시작한다(`templates/cp-questions.html` 예시 · Phase 4.5).
- `docs/rules/harness-rules.md` §4.13 「페이지 승인 = 실행」.

## [3.50.1] - 2026-09-24

### Fixed (v3.50.1)

- `/cp` 「질문은 페이지 안에서」 — 답이 이 세션에 도착하는지를 **발행 결과의 watch 줄**로 판정하게 적어 두었는데, 발행 결과는 언제나 "arming in the background — not connected yet" 이다(3.50.0 배포 직후 실측). 그대로 따르면 매번 질문창까지 같이 떠서 같은 질문이 두 곳에 생긴다. 판정을 `ArtifactComments` watch 목록의 `connected` · `auto-replies armed` 로 바꿨다(곧바로 본 목록은 armed). `skills/cp/SKILL.md` 계약 카드 8 · Phase 4.5 3번, `docs/rules/harness-rules.md` §4.13.

## [3.50.0] - 2026-09-24

**`/cp` 의 질문을 계획서 페이지 안에서 받는다.** 대표 지시(2026-09-24): *"질문을 하거나 물어볼게 있을 때 … 객관식이던 주관식이건 내가 답변을 할 수 있는걸 아티팩트 자체에 작성을 해서 물어보게끔"*

### Added (v3.50.0)

- `templates/cp-questions.html` — 계획서 페이지에 그대로 붙이는 질문 블록. JSON 하나로 객관식(`choice`)·복수 선택(`multi`)·주관식(`text`)·「기타 — 직접 적기」·선택지별 적는 칸을 그린다. [답변 보내기] 한 번이 `comments` capability 의 `sendToClaude` 로 답을 댓글 한 건(`[Lens /cp 답변] <plan_id>` + 줄마다 `[id] 질문 → 답`)으로 세션에 보낸다. 보낼 수 없는 화면(권한·세션 없음)이면 같은 글을 복사 칸에 보여 채팅으로 받는다. 360px 에서 가로 넘침 없음.
- `templates/cp-questions.test.js` — 답 글의 모양(표지 줄 · 질문마다 한 줄 · `(답 없음)` · 제어문자 제거)과 예시 JSON 의 승인 선택지 셋을 고정. 6/6.

### Changed (v3.50.0)

- `skills/cp/SKILL.md` 계약 카드 8 — artifact 레인이면 승인 · 🙋 대표 결정 · 모호성 질문 · deep D2 질문을 페이지 질문 블록으로 묻고 질문창은 띄우지 않는다(같은 질문이 두 곳이면 답의 정본이 갈린다). 발행 결과에 watch 가 없을 때만 질문창을 같이 띄운다. Codex·sendfile 레인은 종전대로.
- Phase 4.5 — 「질문은 페이지 안에서」 절 신설(블록은 붙이기만 · 싣는 것 · 발행마다 `capabilities: {comments: {}}` · 답한 질문은 다음 판에서 빼고 `🧭 결정` 으로).
- Phase 5.1 — 보고에 `🗳 답하는 곳` 줄. Phase 6 — 「페이지 답변」 처리(`approved_via: artifact`, `(답 없음)` 은 추천안으로 가정하지 않는다, 스레드에 반영 내용 reply → resolve).
- `docs/rules/harness-rules.md` §4.13 신설.

## [3.49.0] - 2026-09-23

**계획서를 다시 읽히는 페이지로 띄운다.** 대표 지적(2026-09-23): *"기획안 정리하는 모듈을 뭐 어떻게 건드렸길래 저렇게 갑자기 그냥 md파일 쓰레기처럼 만드는걸로 변경이 되었어? 개 쓰레긴데? 하나도 알아볼수가 없는데?"* · *"html을 만들지 말라고 한게 개 쓰레기 규칙인데?"*

2026-09-16 대표 지시 *"보드나 html 이건 안 해도 돼, 쓸데없는 짓"* 은 **슬라이드 덱·flow 보드**를 가리킨 것이었는데, 두 릴리스에 걸쳐 계획서 표시 자체로 번졌다:

- v3.42(`d413fc7`) — 표시 레인에서 HTML 을 통째로 금지하고 `lib/md-render.js`(md→페이지 렌더러 278줄)를 삭제, report-viewer 의 브라우저 레인·OS opener 제거.
- v3.48(`939a674`) — artifact 레인을 `artifact-design` 로드 → 읽히는 페이지 발행에서 **"md 파일을 그대로 Artifact 로 발행한다"** 로 바꾸고, 페이지 구성 규칙(결정 블록 · 읽는 순서 · frontmatter 배지)을 삭제. 그 결과 대표 화면에 frontmatter 덤프가 붙은 md 원문이 떴다.

### Changed (v3.49.0)

- `skills/cp/SKILL.md` Phase 4.5 artifact 레인 — **`artifact-design` 스킬 로드 후 읽히는 HTML 페이지로 발행**. `.md` 원문을 그대로 Artifact 로 발행하지 않는다.
- `skills/cp/SKILL.md` — **페이지에 담는 것** 블록 복원(① 맨 위 결정 블록 ② 목표→왜→AS-IS/TO-BE→인벤토리 전량→어떻게→검증→리스크 ③ frontmatter 는 배지 한 줄, 원문 덤프 금지).
- 계약 카드 6 — "HTML 을 만들지 않는다" → **"md 는 저장, 화면은 읽히는 페이지"**. 금지 범위를 원래 지시대로 **덱·보드·`flow.html`** 로 좁혔다.
- 재발행 대상 경로를 `<id>.html` 로 명시 — 같은 링크 유지 규칙은 그대로.
- 스킬 frontmatter `description` 의 *"Lens itself renders no HTML"* → *"Lens builds no slide decks or boards"*.

### 그대로 두는 것 (v3.49.0)

- 슬라이드 덱·보드(v3.39 폐지)와 `/cps` 의 `docs/rules/flow.html`(v3.42) — 이쪽이 원래 지시가 가리킨 대상이다.
- `lib/report-viewer.js` 는 기록 전용 그대로(sendfile 레인은 원격·헤드리스용으로 md 를 그대로 보낸다).

## [3.48.0] - 2026-09-22

**Lens 가 기다리는 턴을 붙잡고, 질문창을 막고, 동시에 도는 세션끼리 상태를 섞고 있었다.** 대표 지적: *"Lens로 cc 또는 cp를 하면 … 완료 조건 17건이 아직 확인되지 않아 이어서 작업합니다 … 이런게 계속 떠"* · *"설문창을 제대로 못띄워서 그냥 계속 텍스트로 질문을 하네?"* · 9/21 *"아니 왜 자꾸 나오는데? 나한테 보이게 하지를 말아"*. 옆 세션 17개와 자동 실행 3,557건의 대화 기록, Codex 독립 감사, Claude Code 공식 훅 문서를 대조해 74건을 찾았고 그중 Lens 레포 몫을 이 릴리스에서 고쳤다. 계획서: `docs/tasks/2026-09-22-lens-runtime-fixes.md`.

### Fixed (v3.48.0)

- **Stop 게이트가 대기 중인 턴을 막던 것** — 오늘 스냅홀로 작업의 차단 6회가 전부 워커 대기 중이었다. 공식 Stop 입력 `background_tasks` 에 subagent·workflow·teammate·cloud session 이 있으면 판정 없이 통과한다(shell·monitor 는 제외 — 상시 개발 서버가 게이트를 영영 끄지 않게). 필드가 없는 구버전은 무장된 진행보고 시계·이 세션의 launched 에이전트로 폴백.
- **manual(사람 확인) 조건 때문에 막던 것** — 턴 안에서 채울 수 없는 조건이다. `awaitingUser` 로 분리, 차단 사유 아님.
- **차단·해제 문구가 사용자 화면에 뜨던 것** — `systemMessage` 삭제. 2회 차단 뒤 해제는 조용히(Stop 의 `additionalContext` 는 턴을 한 번 더 잇는다).
- **차단 상한이 계속 초기화되던 것** — 카운터 해시가 원장 원문(시각 포함)이고 cwd 레포별 파일이라, 원장이 바뀌거나 cwd 를 옮기면 0부터 다시 셌다(09-18 5시간 무변화에 "막기→해제" 8회+). 이제 미충족 게이트 id 목록 해시 · 세션 저장소.
- **Stop 이 차단 판정 전에 세션을 완료로 기록하던 것** — 판정 먼저, 통과일 때만 `endSession`·접점 시각.
- **질문창 거짓 거부** — 공식 계약상 대화 기록은 비동기로 써진다. 같은 메시지의 보고 글이 훅 시점에 없어 9/16 이후 31회 중 30회를 거부했다(거부 34회 중 26회는 보고가 있었다). 현재 `tool_use_id` 가 기록에 없으면 판단 보류 = 통과.
- **계획서 작성자 검사가 fable 서브에이전트를 거부하던 것** — 서브에이전트 훅도 메인 `transcript_path` 를 받는다. `agent_id` 가 있으면 `subagents/agent-<id>.jsonl` 의 모델로 판정. 위임 기록은 이 세션 현황판에서만 본다(다른 세션·레포·error 위임 제외 — 09-21 위임 기록 위조의 재발 방지).
- **진행보고 시계를 세션·워커가 공유하던 것** — "19914초 경과"(실제 985초), 워커 기록 22개에 29회. 세션 저장소 + `agent_id` 호출 무시 + 사용자 메시지에도 갱신(`lastContactAt`).
- **다른 세션 시작이 현황판을 초기화하던 것 / 다른 세션 spawn 을 TOP 상한에 세던 것** — 세션 저장소.
- **Workflow 백그라운드 실행을 "done (102ms). All 1 agents complete" 로 기록하던 것** — 24/24. 공용 판별 `lib/spawn-envelope.js`. 이름도 meta.name. 진행보고 훅의 Workflow 분기가 도달 불가였던 것도 함께.
- **launched 가 영구히 쌓이던 것** — `SubagentStop` 배선(`hooks/subagent-stop.js`), `PostToolUseFailure` → error, `tool_use_id` 로 연결. 안내문은 한 줄, 개수가 바뀔 때만.
- **커밋 직후 Codex 리뷰가 빈 diff 에 PASS 하던 것** — 34파일 +4,681줄 커밋 직후 37바이트 "pass"(09-18), 수동 재실행이 보안 결함을 찾았다. 이제 base 와의 merge-base 이후 전체 diff, 빈 diff 는 `unverified`, 타임아웃은 stderr 로그 + `unverified`.
- **훅 timeout 단위** — 3000·5000·90000 을 밀리초로 적었는데 단위는 초(50분·83분·25시간). 3·5·90 으로.
- **user-prompt-handler 가 한 번도 작동하지 않던 것** — 입력 필드는 `prompt`. 고치면 "AskUserQuestion 을 부르지 마라" 를 주입하게 되므로 OVERRIDE 는 삭제하고 진행보고 시계 갱신 용도로.
- **`.lens/` 가 git 변경으로 잡히던 것** — 만들 때 그 레포 `.git/info/exclude` 에 `.lens/` 자동 등록(로컬 전용).
- **브랜치 진입 판정이 늘 "물어봄"** — 실행할 계획서 파일·`.lens/` 는 dirty 에서 제외, 사유 중복 제거.
- **/cd 가 브랜치 삭제 뒤 병합 판정을 못 하던 것** — PR 없이 `merge --no-ff` 하는 레포. 병합 커밋 메시지·계획서 `last_tip` 으로 `merged-deleted`.
- **gate-ledger.js 의 NUL 바이트** — grep 이 "Binary file matches" 로 내용을 숨겼다.

### Added (v3.48.0)

- `lib/session-store.js` — 훅 런타임 상태를 `~/.claude/lens/sessions/<session_id>/`(`CLAUDE_CONFIG_DIR` 존중, 7일 정리).
- `scripts/lens-gate.js` — 원장 조작의 유일한 경로(status·create·run·evidence·abandon·reopen·close). `create` 는 auto 검사를 한 번 실행해 실행 불가(126·127)를 거부, `run` 이 검사를 직접 돌린다. 원장 schema 2 는 `run` 출처 증거만 met.
- `scripts/lens-cli.js` — 스킬의 `node -e` 한 줄(git-branch·plan-manager) 대체 래퍼. 판정 로직 없음.
- `hooks/subagent-stop.js` · `lib/spawn-envelope.js`.
- `lens.config.json` `nonStopActions` — 레포별 "멈추지 않아도 되는 행동". Returns_ERP_v20: staging 배포·staging DB 변경(대표 09-01·09-10·09-18 발언).
- Workflow 스크립트 모델 검사 — `agent(` 호출에 `model` 이 없으면 거부, 60개 초과는 경고(09-02 질문 하나에 opus 136개).

### Changed (v3.48.0)

- `/cp` — md 를 그대로 Artifact 로 발행(모델이 매번 HTML 변환기를 손으로 짜던 것 제거 — Lens 는 3.42 에 HTML 을 없앴지만 문구 모순이 남아 있었다). 첫 링크는 조사 전에, 조사 상한 15분, TOP 위임은 백그라운드로 '작성만', 보고 첫 줄은 링크, 할 일은 뼈대 먼저·10~15개 묶음.
- `/cc` — auto 증거는 `lens-gate run` 만, manual 은 비차단·보고 한 줄, 사용자 화면에 내부 용어 금지, 워커가 도는 동안 커밋 보류, 끝나면 계획서 체크·`status`·`last_tip` 갱신.
- 컴팩션 뒤 "사용자 언어로 답한다" 재주입(영어 답변 49건 실측).
- `scripts/upgrade.py` — 직전 설치 버전 폴더 1개 보존(실행 중 세션의 훅 경로 보호 · 롤백 수단).

### Known (v3.48.0)

- "보고 먼저" 규칙은 대화 기록이 늦게 써지는 탓에 이제 대부분 훅이 아니라 `/cp` 계약 카드가 지킨다.
- Workflow 완료는 관측하는 훅이 없어 launched 로 남는다(안내문은 개수가 바뀔 때만).
- Windows 에서 `lens-gate run` 의 검사가 백그라운드 자식을 남기고 먼저 끝나면, 시간 초과 때 결과는 제때 내지만 그 고아 프로세스는 스스로 끝날 때까지 남는다(부모가 사라지면 `taskkill /T` 가 닿지 않는다). 검사 명령은 백그라운드 프로세스를 띄우지 않는다 — `/cc` 0.5 규칙.

## [3.47.0] - 2026-09-20

**`/cs` 가 레포만 맞추고 있었다 — 이제 머신 자체를 맞춘다.** 대표 질문: *"내가 /cs 를 하면 지금 이런 리포 뿐만 아니고 모든 게 다 동기화되게 하는 거지?"* 그래야 맞다.

레포만 같고 플러그인·스킬·도구가 머신마다 다르면 **같은 명령이 머신마다 다르게 동작한다.** 2026-09-20 5대 실측이 그 증거다: Lens 가 `3.37.1 / 3.38.0 / 3.40.0 / 없음 / 3.45.0` 으로 다섯 대가 전부 달랐고, macOS 두 대에서는 `/cs` 자신이 레포를 **0개**로 세면서 성공을 보고했다.

### Added (v3.47.0)

- **T9 함대 동기화** — `/cs` 가 레포 동기화 끝에 `livevil-setting/scripts/fleet-sync.sh` 를 같은 런에서 돌린다. 플러그인(설치·갱신·제외목록 제거) · 개인 스킬 · 필수 CLI 점검이 한 번에 끝난다. 결과는 `🧩 함대 동기화` 버킷으로 요약만 싣는다 — 전체를 쏟으면 레포 리포트가 묻힌다.
- 끄기: `LENS_SYNC_FLEET=0`. `pull` 액션에서는 돌지 않는다.

### Changed (v3.47.0)

- **SoT 는 Lens 가 아니라 사용자의 `livevil-setting/claude-code/skills.json`** 이다. 플러그인 목록은 사용자 자산이지 이 플러그인의 것이 아니다 — Lens 는 그 선언을 실행할 뿐이고, 파일이 없으면 조용히 건너뛴다.
- 구조는 **pull 형**이다. 중앙 머신이 밀지 않는다: 꺼진 머신은 건너뛰어져 조용히 뒤처지고(실측: mac-001 이 242커밋 뒤처졌는데 fetch 전에는 `0/0` 으로 "최신"이었다), macmini 는 crontab 이 TCC 로 원격 편집이 막히며, Windows 는 SSH 세션에서 reparse point 통과가 막힌다(`os error 448`). 각자 당기면 이 셋이 전부 사라지고 허브에 자격증명이 모이지도 않는다.

## [3.46.2] - 2026-09-20

**`/cu` 가 매 실행마다 오류처럼 보이는 경고를 냈고, 동시에 검사하지 않은 소스를 조용히 감췄다.** 대표 지적: *"매번 컴퓨터마다 돌릴 때마다 뭐가 오류로 맨날 안 한대"* → *"스킵하는 게 오류지. 왜 스킵하는 건데?"*

### Fixed (v3.46.2)

- **winget 요약줄 스킵 경고 (한글 로케일)** — 요약줄 판정이 `\d+ upgrades? available\.?` 영어 정규식 하나뿐이라, 한글 Windows 의 `25 업그레이드를 사용할 수 있습니다.` 가 그 가드를 빠져나가 패키지 행 파서까지 흘러갔다. Id 셀이 비어 매 실행 `cu: winget 행 파싱 건너뜀: ...` 를 stderr 로 뱉었다. **실제 누락은 0** 이었지만(25건 표시에 25건 파싱) 사용자에게는 고장으로 읽혔다. 이제 **표의 Id 컬럼에 닿지 않는 줄은 로케일과 무관하게 조용히 거른다** — 폭으로 판정하므로 어떤 언어의 요약문에도 걸린다. 실측: sj-omen·sj-x1 둘 다 경고 소멸, 항목 수 불변(35건).
- **도구가 PATH 에 없으면 소스가 통째로 사라지던 것** — 각 스캐너는 실행 파일을 못 찾으면 `([], None)` 을 돌려준다. 오류도 아니고 항목도 없으니 리포트에서 그 소스가 **아예 없던 것처럼** 빠지고, 사용자는 "검사했는데 올릴 게 없다" 로 읽는다. 실측(2026-09-20): 두 macOS 머신의 비로그인 셸에서 brew·npm·pip·code 가 전부 PATH 밖이라 **13건(플러그인만)** 을 내면서 `source_errors` 는 0 이었다 — brew 패키지 수십 개가 검사조차 되지 않았다. 이제 `sources_skipped[]` 로 **검사하지 않았다는 사실을 밝힌다**. 플랫폼상 없는 게 당연한 조합(macOS 의 winget, Windows 의 brew)은 말하지 않는다.

### Added (v3.46.2)

- `scan` 출력에 **`sources_skipped[]`** 필드 (additive — 기존 키·순서 불변). `{source, reason}` 형태.
- `_source_tool()` · `_source_applies_here()` — 소스별 실행 파일과 플랫폼 적용 여부 판정.

### Changed (v3.46.2)

- 검사하지 않은 것과 검사해서 깨끗한 것을 리포트에서 구분한다. 71/71 테스트 통과.

## [3.46.1] - 2026-09-20

**같은 bash 3.2 결함이 `cross-verify.sh` 에도 있었다 — v3.46.0 은 한 파일만 고쳤다.** `git-sync-all.sh` 만 보고 "고쳤다" 고 판단했고, 전수 검사를 하지 않았다. mac-001 검증 에이전트가 짚었다: *"scripts/cross-verify.sh:70 은 설치된 캐시에서도, 고쳐진 상위 코드에서도 여전히 미수정."*

`bash -n` 문법 검사로는 안 잡힌다 — `declare -A` 는 bash 3.2 에서 **문법은 유효하고 실행할 때 실패한다.** 두 macOS 머신에서 설치본 문법 검사를 돌려 전부 통과를 확인했는데도 버그는 그대로 있었다. 문법 통과는 동작의 증거가 아니다.

### Fixed (v3.46.1)

- `scripts/cross-verify.sh:70` — `declare -A PID RCF OUTF START` 를 인덱스 배열(`LANE_PID`·`LANE_RCF`·`LANE_OUTF`·`LANE_START`)로 교체. 레인 목록은 순서가 고정이고 세 루프가 같은 순서로 돌므로 인덱스만 태우면 연상배열이 필요 없다. bash 3.2 에서 `PID[$lane]` 의 문자열 첨자는 산술식으로 평가돼 `expression recursion level exceeded` 로 터지고 레인 관리가 통째로 무너진다 — 2중 레인 교차검증이 macOS 에서 조용히 못 돌던 이유다.
- 전 스크립트 전수 검사 완료: `declare -A` · `mapfile` · `readarray` · `${v,,}` · `${v^^}` 잔존 0건(주석 제외).

## [3.46.0] - 2026-09-20

**v3.45.0 은 고쳤다고 말한 것을 담고 있지 않았다.** bash 3.2 수정과 시크릿 게이트는 v3.45.0 태그(`1930b43`) **다음** 커밋(`33e64c5`)에 들어갔는데 버전을 올리지도 태그를 달지도 않았다. 그래서 5대에 배포된 3.45.0 캐시에는 `declare -A` 가 그대로 있고 `_secret_hits` 는 없었다 — 함대 전체가 "고쳐진 버전" 이라는 이름의 안 고쳐진 코드를 받았다. 이 릴리스는 그 두 수정을 실제로 실어 나른다.

배포 대상 머신에서 sj-omen 적용 에이전트가 이 불일치를 잡아냈다: *"Lens 3.45.0 does NOT contain the bash 3.2 fix."* 설치 성공을 버전 문자열로 판정하면 이런 것이 통과한다 — 버전은 내용의 증거가 아니다.

### Fixed (v3.46.0)

- **macOS 기본 bash 3.2 에서 `/cs` 가 레포를 0개로 세던 결함** (내용은 v3.45.0 이후 커밋에 있었으나 릴리스되지 않았다). `declare -A` 가 3.2 에서 실패하고, 이어지는 문자열 첨자가 산술식으로 평가돼 `expression recursion level exceeded` 로 항목마다 터진다. 결과는 **REPOS 0개** — 아무것도 동기화하지 않고 종료코드 0 으로 "성공" 을 보고한다. 실측: macmini·mac-001 둘 다 `/bin/bash` 3.2.57 이고 **mac-001 에는 새 bash 가 아예 없다**. 개행 구분 문자열 + `case` 로 교체했고 macmini 의 실제 3.2 에서 직접 통과를 확인했다.
- **커밋 전 시크릿 게이트** (같은 사유로 미릴리스였다). `git add -A` 직전에 `git status` 를 훑어 `.env`·`*.bak*`·`*.pem`·`*.key`·`*.mirror`·`secret`·`credential` 후보가 있으면 **커밋하지 않고 보고만** 한다. 원격 머신을 대신 커밋해 줄 때 그 머신의 `.gitignore` 상태를 알 수 없고, 잘못 올라간 시크릿은 되돌릴 수 없다. 실측 4대에서 `.env.mirror` · `.env.bak-YYYYMMDD` 같은 변형 이름이 기존 패턴을 빠져나가 있었다. 끄기: `LENS_SYNC_SECRET_GUARD=0`, 패턴 교체: `LENS_SYNC_SECRET_RE`.

### Changed (v3.46.0)

- 릴리스 절차 교훈을 `CLAUDE.md` 가 아니라 여기 남긴다: **수정 커밋 뒤에 버전 범프가 따라오지 않으면 그 수정은 존재하지 않는 것과 같다.** 설치본 검증은 버전 문자열이 아니라 내용으로 해야 한다(`grep -c 'declare -A'` 같은 식으로).

## [3.45.0] - 2026-09-20

**`/cs` 가 매 런 같은 질문을 하게 만든 것은 판단력이 아니라 계약이었다.** 대표 지적: *"스크립트가 애매하게 짜져 있어서, 어떻게 처리할지 방향을 제대로 제시를 안 해주니 에이전트가 헷갈리니까 물어보겠지."* 정확했다.

v3.44 까지 `/cs` 는 매 런 `🌿 base 밖 원격 브랜치 (N)` 을 찍고, 스킬에는 **"report only — `/cs` 는 아무것도 지우지 않는다, 그건 `prune_branches.py` 와 사람의 몫이고 그 도구는 지우기 전에 묻는다"** 라고만 적혀 있었다. 문제를 보여주고, 손대는 것을 금지하고, 물어보는 도구를 가리킨 것이다. **에이전트에게 남은 합법 수단은 사용자에게 묻는 것 하나뿐이었다.** 질문은 설계였지 실수가 아니었다.

`sj-omen` 실측(2026-09-20): 19개 레포에 base 밖 브랜치 16개. 그중 **6개는 병합 증명됨**(모든 패치가 base 에 있음 — 잃을 것이 없다), **1개는 base 대비 0커밋**(`Returns_ERP_v20` 의 `origin/main`, base 는 `staging`). 16줄 중 7줄이 물어볼 이유가 없는 노이즈였고, 매 런 다시 물어봤다.

`lens.config.json` 에는 이미 `autoDeleteMergedBranch: true` 가 있었다. **`/cd` 만 그 키를 읽었고 `/cs` 는 읽지 않았다.** 이제 두 스킬에서 같은 뜻이다.

### Added (v3.45.0)

- **`/cs` 자동 정리(T7)** — 레포마다 push·회수 뒤, base 밖 목록을 모으기 **전에** `prune_branches.py --repo <repo> --remote <remote> --apply` 를 호출한다. 병합 증명은 재구현하지 않는다(patch-id + merge-tree 2단 — 두 벌로 갈라지면 한쪽이 반드시 틀린다). 순서가 중요하다: `push --delete` 가 트래킹 ref 까지 지우므로 방금 정리한 브랜치가 같은 런의 목록에 "방치" 로 다시 나타나지 않는다.
- **`LENS_SYNC_PRUNE_MERGED`** 환경변수 — `0` 이면 정리를 끈다. 우선순위: 환경변수 > `lens.config.json` 의 `autoDeleteMergedBranch` > 기본 on.
- `--json` 에 **`pruned[]`** 필드 (additive — 기존 키·순서 불변).
- 테스트 **S13·S14** — 병합 증명 브랜치는 삭제되고 미머지 브랜치는 보존되는지, 스위치를 끄면 둘 다 남는지. 110/110 PASS.

### Changed (v3.45.0)

- `skills/cs/SKILL.md` **「Branches outside base」절 전면 개정** — 비-base 브랜치를 4개 부류(병합 증명 / 0커밋 / 미머지 / 판정 불가)로 나누고 **부류마다 이미 취해진 행동**을 명시했다. 맨 앞 줄이 계약이다: *"Nothing in this section is a question for the user."* 미머지 목록은 상태 표시이며, 거기서 "이 브랜치들 어떻게 할까요?" 를 묻는 것이 v3.45 가 없애는 바로 그 회귀다.
- 리포트 버킷 이름 — `🌿 base 밖 원격 브랜치 … 다른 머신에 도달하지 않습니다` → **`🌿 아직 base 에 없는 작업 … 정보 표시. 이번 런이 처리할 것은 없습니다`** + `🧹 병합 완료 브랜치 정리 (N)`. 정리가 꺼져 있거나 python 이 없으면 **조용히 넘어가지 않고** 그 사실을 한 줄로 밝힌다.
- 회수(T4) 표의 `Scope` 행 — "sync/ 밖은 prune_branches.py 와 사람 몫" 은 더 이상 사실이 아니다. 회수는 여전히 `sync/` 전용이고, 그 밖은 T7 이 **병합 증명된 것만** 지운다(머지는 어디서도 하지 않는다).

### Fixed (v3.45.0)

- **0커밋 ref 가 영구 노이즈로 남던 것** — base 대비 고유 커밋이 없는 원격 ref 는 목록에서 제외한다. 보호돼 삭제되지 않는 레포 기본 브랜치(`Returns_ERP_v20` 의 `origin/main`)가 0커밋·0파일인데도 매 런 "base 밖" 으로 찍혔다.
- **`prune_branches.py` 가 Windows 에서 PATH 의 `gh` shim 을 건너뛰던 것** — `subprocess` 의 CreateProcess 는 PATHEXT 를 보지 않고 확장자 없는 이름에 `.exe` 만 붙인다. 그래서 PATH 앞의 `gh.cmd`(scoop·npm shim, 테스트 스텁)를 지나쳐 뒤쪽 `gh.exe` 를 집었다 — "PATH 로 gh 를 갈아끼웠다" 는 전제가 조용히 깨지고 열린 PR 보호 검사가 의도하지 않은 대상으로 나간다. `shutil.which` 로 해석한다(못 찾으면 종전처럼 실패 → fail-closed).
- 테스트 gh 스텁이 **회수와 prune 에 서로 다른 PR 집합**을 보여주던 것 — `--jq` 호출에는 canned 목록을, `--json` 호출에는 빈 배열을 돌려줘서 열린 PR head 보호가 테스트 안에서만 무력해졌다(S9·S10). 이제 같은 목록에서 JSON 을 만들고 실패 종료코드도 함께 흉내 낸다.

## [3.44.1] - 2026-09-17

**`/cc` QA 의 브라우저 검증 기본 도구를 Aside 로 바꿨다.** 대표 지시: *"앞으로 브라우저 작업을 할 때 aside를 쓰라는 거야. playwright 너무 느리고 토큰을 많이 먹는다고."*

### Changed (v3.44.1)

- `skills/cc/SKILL.md` Phase 6 QA — 「UI 관련 && Playwright 사용 가능 → 반드시 사용」을 「브라우저로 실제 확인 필수, 도구는 Aside 기본」으로. 확인은 `mcp__aside__exec` 에 맡기고 DOM·스크린샷을 볼 때만 `mcp__aside__repl`. **Playwright 는 Aside 로 안 되는 화면 폭 변경·콘솔 에러·네트워크 요청·alert 처리에만** (2026-09-17 SJ-ROG 실측: Aside repl 에 `setViewportSize`·`waitForResponse`·`route` 가 없고 console/request/dialog 이벤트가 0건).
- `README.md` 검증 도구 예시.

## [3.44.0] - 2026-09-16

**`/cp` 조사 에이전트에 난이도 배분을 넣었다 — fable 은 관제만.** 대표 지시: *"fable 이 토큰을 사악하게 먹어서 그래. opus 정도까진 써도 돼."*

빠져 있던 것이 드러났다. `/cp` 에는 조사 에이전트 모델 규칙이 **`deep` D1 의 "중간 티어 명시" 한 줄뿐**이었다. 그래서 ① 판단이 섞인 어려운 축(아키텍처 추적·비가역 영향·보안)도 sonnet 한 칸이었고 ② **기본 등급에는 규칙이 아예 없어** 조사가 커지면 아무 기준 없이 떴다(2026-09-15 에 모델 없이 2개가 떠서 훅 경고가 두 번 무시된 지점). 난이도 사다리는 `/cc` 에만 있었고 그 사다리는 "적용 범위: `/cc` claude 레인" 으로 못 박혀 있어 `/cp` 를 덮지 않았다.

### Added (v3.44.0)

- `/cp` **「조사 에이전트는 난이도로 배분한다 — fable 은 관제만」** 절 — 나열·수집 = `haiku` / 일반 조사 = `sonnet` / **판단이 섞인 축(아키텍처 추적 · 비가역 영향 · 보안·권한 경로 · 엣지·실패) = `opus`** / 조사에 `fable` 금지. 읽기 전용은 Codex 우선(정액 0원). **등급 무관** — 기본 등급에서 조사가 커질 때도 같은 표.
- 승인 화면 `🔧` 줄에 `조사 {haiku a/sonnet b/opus c · codex d}` — 배분이 눈에 보여야 지켜진다.

### Changed (v3.44.0)

- `/cp deep` D1 — "중간 티어 명시" → **축마다 모델을 따로 명시**(⑤ 엣지·실패, ⑥ 통합·파급은 opus).
- 계약 카드 12 — 계획은 TOP 이 쓰되 **조사는 fable 로 하지 않는다**는 한 줄 추가.
- `docs/rules/harness-rules.md` §4.1 — 위 규칙을 SoT 로 기록(TOP 은 관제 1 spawn 에만).

## [3.43.0] - 2026-09-16

**에이전트 파일에 남아 있던 HTML·보드 지시 일소.** 대표 지적: *"html 로 작성을 하라는 규칙들이나 지시사항들이 agent 파일들에 있을 텐데, 그거 다 점검하고 수정한 거 맞아?"* — v3.42 는 `/cp` 의 표시 경로만 고쳤고, **다른 스킬과 다른 레포의 지시는 그대로 살아 있었다.** 전수 검사로 찾은 것을 전부 고쳤다.

### Removed (v3.43.0)

- `/cps flow` 의 **HTML 뷰어 생성(F4)** — `docs/rules/flow.html` 을 더 이상 만들지 않는다. md 하나가 산출물이고, 그림은 Artifact 가 mermaid 를 그대로 렌더한다. `templates/flow-viewer.example.html` 삭제.
- `docs/board_creeta-lens.html` — v3.39 에 생성기가 사라진 뒤 갱신되지 않던 옛 보드.

### Changed (v3.43.0)

- `/crv` Phase 4 — 리포트 띄우기에서 `show-report.js` 브라우저 렌더 참조 제거(그 기능은 v3.42 에 삭제돼 **깨진 지시**였다). artifact → inline → sendfile → 보고 본문.
- `templates/flow.template.md` — "md 먼저 → HTML 재생성" 순서 규칙을 걷어내고 md 가 유일한 산출물임을 명시.
- `docs/START_HERE.md` — 죽은 `/cp flow`·`flow.html` 안내를 `/cps flow`(md) 로 교정.
- `/cc` 최종 보고 예시의 bare 파일명 `board.html` → `report.md`.

### 레포 밖에서 고친 것 (Lens 가 박아 둔 죽은 규칙)

- `livevil-contents/CLAUDE.md` — task/history 문서를 `.html` 로 쓰고 `board-builder.js` 로 보드를 재생성하라는 `/cp` override 를 md 기준으로 교체.
- `namane-mkt/CLAUDE.md` — 작업 보드 `board_namane-mkt.html` 링크를 폐지 표기로 교체.
- `Returns_ERP_v20/docs/rules/flow.md` — `/cp html` 뷰어 재생성 규칙을 `/cps flow`(md) 로 교정. **미커밋** — staging 브랜치가 배포와 연결돼 있어 대표 확인 대기.
- 메모리 3건 — "띄울 땐 HTML 로 감싸라"(trap-windows-md-no-association) · Lens 필수 단계 · MEMORY.md 색인.

## [3.42.0] - 2026-09-16

**계획서는 최상위 티어가 쓴다 — 이제 훅이 막는다. 그리고 Lens 는 HTML 을 만들지 않는다.** 대표 지적(2026-09-16): *"보드나 html 이건 안 해도 돼. 그건 쓸데없는 짓인 거 같아."* · *"존나 어려운 건데 왜 fable 5.1 은 하나도 안 쓰지? … 제대로 cp 를 못 만든 거 같은데? 무시하고 실행하는 거 보니까."*

실측이 근거다. 같은 세션에서 Opus 가 443,680장 전량 재분류(비가역 · 운영 DB 쓰기 · 4개 시스템) 계획서를 직접 쓰고, frontmatter 에 `planner_model: opus-5 (세션 자체)` 라고 **위반을 기록만** 했다. 같은 턴에 `pre-tool-task.js` 의 "model 이 지정되지 않았다" 경고는 **두 번 떴고 두 번 다 무시**됐다. v3.37 부터 산문이던 규칙이 진 것이고, 이 레포가 v3.32·v3.37·v3.40 에서 세 번 배운 것과 같은 결론이다 — **모델이 잊을 수 있는 것은 훅이 막는다.**

### Added (v3.42.0)

- **`hooks/pre-tool-plan-doc.js`** — `docs/tasks/*.md` 쓰기를 가로채 **대화 기록의 실제 모델**을 읽는다(하네스가 쓰는 값이라 모델이 못 고친다). 최상위(`fable`)가 아니고 이 세션에 최상위 위임 기록(`.lens/agent-dashboard.json`)도 없으면 **쓰기를 거부**하고, 무엇을 실어 위임해야 하는지(원본 요청·목표/왜·조사·인벤토리 전량) 문구로 돌려준다. 통과시키는 경우: 승인된 계획서의 진행 갱신 · `kind: 조사보고` · 대화 기록을 못 읽을 때(fail-open). 끄기 `LENS_PLANNER_GATE=0`. 테스트 10건.
- `/cp` Phase 5.0 「작성 모델」 게이트가 `planner_model:` 줄의 **존재**가 아니라 **실제 작성 모델**을 본다.

### Changed (v3.42.0)

- **`hooks/pre-tool-task.js`: model 없는 spawn 은 경고가 아니라 거부.** 고치는 비용이 인자 하나라 거부가 실행을 망치지 않는다. TOP 상한 초과는 **계속 경고** — 거기서 막으면 승인된 실행이 멈춘다. 끄기 `LENS_MODEL_GATE=0`.
- **표시 레인에서 HTML 을 걷어냈다**: `lib/md-render.js`(+테스트) 삭제, `lib/report-viewer.js` 의 브라우저 레인(`showReport`·`renderPreview`·OS opener·Windows 연결 확인) 삭제, `scripts/show-report.js` 는 `--shown`·`--check` 전용. 남은 레인은 **artifact → inline(Codex visualize) → sendfile(md 파일 그대로) → 없으면 승인 보고 본문**.
- 문서: `/cp` 계약 카드 6·12, 「계획은 TOP 티어가 쓴다」 강제 절, `/cc` 모델 명시 의무, `docs/rules/harness-rules.md` §4.1, `CLAUDE.md`, `README.md`.

## [3.41.0] - 2026-09-15

**Grok 레인 제거.** 대표 지시(2026-09-15): *"lens 스킬에 Grok 들어가 있는거 제거해. 그거 구독 취소했어."* 구독이 끝난 CLI 를 기본 레인으로 두면 `/cc` 정찰·위임은 매번 `unavailable` 로 떨어져 Claude 로 되돌아가고, Phase 4.5 는 죽은 레인을 매 반복 띄운다.

### Removed (v3.41.0)

- `scripts/grok-review.sh`.
- `/cc`: 엔진 배분의 Grok 행과 "모호하면 Grok 부터" 규칙, Phase 1.35 정찰의 Grok 기본값, Phase 4.5 의 세 번째 레인, 보고 서식의 `grok` 칸.
- `/cp`: Phase 0.5 외부 조사의 Grok 레인, 엔진 목록·Todo 도구·질문 도구·`planner_model` 의 Grok 항목. `/cd`: Todo 도구 목록의 Grok.

### Changed (v3.41.0)

- `/cc` 엔진 배분 = Claude(쓰기·Skill·MCP) + Codex(읽기 전부). Codex 가 `empty`·`timeout`·`unavailable` 이면 그 서브태스크만 Claude 로 되돌린다. Phase 1.35 정찰은 Codex 에 background 로 위임한다.
- Phase 4.5 = **Supervisor + Codex 2중 검증**. Codex 가 다운이면 `VERDICT UNVERIFIED` — pass 가 아니고 Supervisor 단독 진행임을 보고한다(종전 규칙 그대로).
- `scripts/cross-verify.sh` 기본 레인 `codex`, `scripts/delegate.sh` 엔진 `codex`. 둘 다 `grok` 을 받으면 usage 오류(exit 1)로 거부한다 — 남은 호출이 반쯤 돈 게이트를 판정으로 보고하지 않게.
- 문서: `docs/rules/codex-integration.md` §8.6 을 제거 기록으로, `docs/rules/harness-rules.md` §4.9, `CLAUDE.md`, `README.md`, `lib/md-render.js`·`lib/report-viewer.js`·`scripts/show-report.js` 주석.
- 테스트: `tests/test_cross_verify.sh` 13/13 (제거 레인 거부 · 기본 레인 1개 추가), `tests/test_delegate.sh` 22/22 (Grok 거부 추가 · 두 엔진이 필요하던 케이스는 프롬프트별로 다르게 동작하는 스텁으로 재작성).
- 이력(과거 버전 노트·CHANGELOG·계획서·"Grok 리뷰 레인이 잡은 버그" 주석)은 사실 기록이라 그대로 둔다.

## [3.40.0] - 2026-09-14

**승인 한 번이면 끝까지 — `/cc` 무정지 실행.** 대표 지시(2026-09-14): *"맞아 그건 필요해. 진행해."* 근거가 된 말 — *"1,2,3 다 해. 싹다 해 멀 자꾸 하나하나 할라그래 싹 다 하라고."*(2026-09-04) · *"이제 그만 물어보고 구현하지?"*(2026-08-14). v3.39 가 `/cp`→`/cc` 사이의 두 번째 승인은 없앴지만, 실행 도중 멈추는 곳이 남아 있었다. 계획서: `docs/tasks/2026-09-14-cc-nonstop-execution.md` (kind 개선, 인벤토리 12 → 포함 10 / 보류 2).

### Added (v3.40.0)

- **`/cc` 「무정지 실행」 절** — 승인 한 번 = 마지막 검증과 최종 보고까지 묻지 않고 진행. 진행은 2분 보고로 알린다(알림 ≠ 질문). **정지 3종**만 멈춘다: ① 되돌리기 어려운 행동 ② 돈·외부 발송 ③ 승인 범위를 넘어야 하는 경우. ①② 중 **「항상 멈추는 행동」**(운영·staging 배포, 머지=배포 레포의 머지, DB 변경·삭제, 대량 삭제, force push, 발송·외부 게시·유료 대량 호출)은 계획에 적혀 있어도 멈추고 — 대표가 승인하며 "배포까지 해" 처럼 묻지 말고 하라고 한 것만 예외 — 그 밖의 행동은 계획에 없을 때만 멈춘다. `/cp` 는 이 계획에서 멈출 단계를 승인 보고 "멈추는 곳" 과 핸드오프 `정지 지점` 에 미리 적는다. 멈추는 동안 무관한 서브태스크는 계속 돈다. 헤드리스에서 정지에 닿으면 묻지 않고 보고 후 종료.
- **`hooks/pre-tool-ask.js` 실행 중 가드** — 이 세션이 연 게이트 원장(미종료·24시간 이내, 원장 색인 포함)이 있는 동안 header 가 `실행 승인` · `정지:비가역` · `정지:외부영향` · `정지:범위변경` · `검증 확인` · `실행 종료` 가 아닌 `AskUserQuestion` 을 거부하고, 어떤 header 로 다시 부를지 · 해당 없으면 판단해 진행 · 취소된 실행이면 닫는 명령(`closeLedger` 정확한 호출)과 `LENS_ASK_GUARD=0` 을 알려 준다. 다른 세션·닫힌 원장·세션 id 없음은 통과(fail-open). 이름표만 보는 검사라는 한계를 주석·규칙에 명시. 테스트 8 → 22.
- **적대적 검토(3 렌즈 · 에이전트 3개) 반영** — 안전 high: 초안의 "계획에 적힌 비가역 단계는 멈추지 않는다" 가 계획서에 '배포' 한 단어만 있어도 운영 배포를 무확인으로 내보냈다 → 「항상 멈추는 행동」 목록. 커버리지 high: manual 검증 확인 질문이 허용 header 에 없어 Phase 6 이 두 훅 사이에 갇혔다 → `검증 확인`. 훅 medium: 직접 호출 `/cc` 가 승인 전에 원장을 만들어 취소 후에도 24시간 질문이 막혔다 → 직접 호출은 1.5 승인 뒤 원장 생성, 취소 시 `closeLedger`. 그 밖에 1.5 분해 차이·TOP 상한 초과·우회로의 위험 단계·헤드리스·핵심원칙 1·7 문구.
- `docs/rules/harness-rules.md` §4.11.

### Changed (v3.40.0)

- **`/cc` 5.0 경로 전환을 묻지 않는다** — 계획서 트리거와 맞으면 자동으로 우회로 전환 + 한 줄 보고, 예상 못한 막힘은 범위 안에서 Leader 가 판단하고 범위를 넘어야만 풀릴 때 `정지:범위변경`. 3회 재시도 후에도 자동 전환, 우회로도 실패하면 `실행 종료`.
- `/cc` 핵심원칙 3 "승인은 실행 전에 한 번 · 승인 뒤에는 정지 3종만" · 기본값 4(UI 변경은 보고 후 묻지 않고 진행) · 0.4 브랜치 질문 header `정지:비가역` · 1.5 승인 header `실행 승인` · 6.2 는 최종 보고 먼저 + `실행 종료` · Worker 계약에 정지 3종 · 핸드오프 `다시 물을 단계` → `정지 지점`.
- `/cp` 계약 카드 11 · 승인 보고 "다음" 줄 · "지금 실행" 선택지 설명 · 핸드오프 `정지 지점` · 승인 질문 header `실행 승인`.

### Deferred (v3.40.0)

- 승인 선택지 "자동 / 단계마다 확인", 인벤토리 항목 골라 실행(`--only`) — 근거가 외부 도구 사례뿐이라 대표가 필요하다고 할 때.

## [3.39.0] - 2026-09-14

**`/cp` 가 세 엔진의 네이티브 화면으로 계획서를 보여준다 · 양식 강제 해제 · UX 소음 제거.** 대표 지적(2026-09-14): *"cp 로 작성하는 양식이 너무 템플렛화 되어 있고, grok·codex 다 공통으로 쓰는데 md·html 로 만드는 걸 너무 강제해 놔서 각 플랫폼의 기획문서 아티팩트를 하나도 못 쓰고 보기 어려운 md 로만 기획서를 만들고 있어."* · *"기존 것을 개선할 때는 반드시 AS-IS → TO-BE"* · *"update todo 를 하면 뭐가 계속 없다고만 찡찡거리던데?"* · *"승인 받기 전에 계획서를 보고도 하지 않고 그냥 질문부터 띄우는거야?"* 이어서 UX 전수 조사(Claude 전사 65 · Codex 799 · Grok 1,020 세션 · 메모리 · 계획서 14건 정독 → 발굴 145건 → 101후보)를 반영했다. 계획서: `docs/tasks/2026-09-14-cp-native-artifacts.md` (인벤토리 88 → 포함 75).

### Added (v3.39.0)

- **엔진 네이티브 표시 레인** — `artifact`(Claude Artifact) → `inline`(Codex `visualize`) → `sendfile` → `browser`. `scripts/show-report.js --shown <method> <ref> <id>` 로 기록, `--check` 가 **띄운 뒤 문서가 바뀌었으면 `stale`** (기록에 md sha256) — Modify 후 다시 띄우지 않으면 승인 게이트가 막는다.
- **`lib/md-render.js`** — 의존성 없는 md → HTML. 브라우저 레인이 `<pre>` 원문 대신 제목(앵커)·표(코드 스팬 안 파이프 보존)·중첩/체크 목록·코드·인용·frontmatter 배지로 렌더한다. 모든 문자 이스케이프, 스크립트 가능한 링크 스킴은 텍스트로.
- **계획 종류(kind)** — `신규` · `개선`(**`AS-IS → TO-BE` 섹션 필수**) · `조사보고`(질문·근거·결론만, 실행 원장 대상 아님). `validatePlanStructure(content, grade, kind)`, frontmatter `kind:`.
- **`hooks/pre-tool-ask.js`** — 마지막 도구 결과 이후 사용자에게 보인 글이 40자 미만이면 `AskUserQuestion` 을 거부하고 무엇을 쓸지 알려 준다. fail-open, `LENS_ASK_GUARD=0`.
- **`lib/hook-utils.resolveProjectRoot({filePath, cwd})`** — 훅이 대상으로 삼는 레포: `docs/tasks·history·rules` 경로 → git toplevel → `CLAUDE_PROJECT_DIR` → cwd(홈은 레포로 치지 않음).
- **게이트 원장 사용자 색인** `~/.claude/lens/active-ledgers.json` — `/cc` 가 레포에 만든 원장을 워크스페이스 세션의 Stop 훅이 찾는다. 원장 `sessionId` 기본값 = `CLAUDE_CODE_SESSION_ID`, 다른 세션의 원장은 이 턴을 막지 않는다.
- 상태 칸 **`보류: 사유`** — 실행 목록에서 빠지고 사유가 필수.
- 테스트 신설: `lib/md-render.test.js`(12) · `lib/hook-utils.test.js`(6) · `hooks/pre-tool-ask.test.js`(8) · `hooks/post-tool-plan-doc.test.js`(7) · `scripts/user-prompt-handler.test.js`(7). `plan-coverage` 74 → 96, `report-viewer` 20 → 24.

### Changed (v3.39.0)

- **`skills/cp/SKILL.md` 1,041 → 471줄.** 앞 60줄 = **계약 카드**(Codex 가 스킬 앞 180~210줄만 읽는 것을 세션 로그로 실측). 166줄 리터럴 골격 삭제 — 계약 섹션 6(+deep 3, +개선 1)만 제목으로 요구하고 순서·나머지는 주제가 정한다. 제목 아래 `문제 / 해야 할 것 / 대표 결정` 3줄, Phase 0 직후 질문 아닌 조기 보고 4줄, 조사 3축 정의(과거·현재·규칙 + 로컬 뒤처짐 확인 + `<id>.research.md` 재사용), 리스크 표 하나(출처 열), Blocker = 영향 높음 + 되돌리기 불가 행, deep 검증은 한국어 3열(EARS 폐기), 박스 문자·이 컴퓨터 전용 절대경로 금지.
- **승인** — 보고 텍스트(링크 · 목표 · 🙋 대표 결정 · 대표가 직접 할 일 · 리스크 상위 5 · 외부 레인 상태 · 다음 행동 · `🔧 검사` 한 줄) 다음에 질문 한 번. 선택지는 결과 문장 **지금 실행 / 고칠 곳 있음 / 계획만 보관**. 승인 전 질문 1개 상한(등급·base·모드는 묻지 않음), 타이핑 문구 요구 삭제. 승인 기록 `status: approved` · `approved_at` · `approved_via` · `approval_note` · `## 🧭 결정`. 인자 없는 `/cp` 가 "이어갈 계획 N건" 을 보여준다. 긴 계획 후 `PushNotification`.
- **Modify** — `🔁 이번 판에서 바뀐 것` 블록, 바뀐 섹션만 Edit, 스킬 재독 금지, **같은 링크로 재발행**, 요청마다 받아들임/반대/확인 질문 먼저, 아티팩트 댓글 = 인벤토리 행 + reply·resolve, "직접 고침" 경로, 실행 지시가 섞인 Modify 는 재승인 없이 `/cc`.
- **Todo = 엔진 네이티브 도구** — Claude `TodoWrite` · Codex `update_plan` · Grok `todo_write`, 없으면 계획서 `📌 진행 체크리스트`. `[목표]`/`[실행]` 두 층. Claude 5 세션의 TodoWrite 부재 원인(`CLAUDE_CODE_ENABLE_TODO_TOOLS` 미설정)을 스킬에 명시.
- **`deriveTodoItems`** — 단계 0건은 `warnings`(목표 + 인벤토리로 진행), `Plan A` 제목이 없으면 `🛠 어떻게` 블록에서 읽고 Plan B 는 자름, 인벤토리와 같은 단계는 한 번만, 목표는 최상위 불릿·번호 목록·목표 표에서 읽고 `🚧 비목표` 는 건너뜀. `problems`(사람 말) / `hints`(Phase) 두 층.
- **`/cc`** — `[APPROVED]` 핸드오프(또는 `status: approved` 계획)는 승인표를 다시 띄우지 않고, 분해가 계획과 다를 때만 그 차이를 묻는다. 진입 게이트는 **거부 대신 보완 후 진행**(워크스페이스 진행 중 계획 41건 중 39건이 구조, 41건이 Todo 검사에서 떨어지고 있었다). 승인표는 마크다운 표 + 결과 문장 선택지. Goal 달성 시 `/cd` 로 이어서 마감.
- **`post-tool-plan-doc` 훅** — 루트는 파일 경로에서, `status: approved|executing|…` 이면 승인 힌트 생략(문제만 말함), 같은 메시지 연속 주입 억제(`.lens/plan-doc-hook.json`), 조사보고는 인벤토리 요구 안 함, 절대경로 경고, 안내 명령에 런타임 절대경로.
- **Stop 게이트** — 차단 시 사용자에게 보이는 `systemMessage`, 상한 3 → 2.
- **진행보고 훅** — 두 번째 숫자를 "첫 무장 이후" 에서 "마지막 백그라운드 신호 N초 전" 으로. `SendMessage` 는 폴링이 아님, `KillShell`·`KillTask`·`TaskStop` 은 해제.
- **SessionStart** — compact·fork 에서 활성화 배너·세션 카운트 증가 금지.
- **`/cp …?` 처럼 질문·불만으로 끝나는 슬래시 메시지**는 Skill 강제 실행 OVERRIDE 를 붙이지 않는다.
- `scripts/bump-version.sh` 에 `.codex-plugin/plugin.json` 추가(10곳) — 빠져 있어서 Codex 가 v3.24 부터 14릴리즈 동안 3.24.0 을 설치하고 있었다.
- 문서: `docs/rules/harness-rules.md` §4.8 v3.39 · §4.10 신설, `branch-lifecycle.md`·`capability-assumptions.json`·README·CLAUDE.md 에서 덱·보드·`/cp done` 정리.

### Removed (v3.39.0)

- **HTML 슬라이드 덱 · 보드 파이프라인** — `lib/board-builder.js`, `templates/board.template.html`, `templates/report-conversion-spec.md`, `templates/report-plan.example.html`, `templates/report-history.example.html`, `templates/report-shared.css`, `/cp html` 모드, `/cd` Phase 3.5, `/cps` F5 보드 재빌드, `lens.config.json` 의 `reportFormat`·`buildBoard`. 각 레포에 이미 있는 `board_*.html`·`docs/**/*.html` 은 지우지 않았다(갱신만 멈춤).
- `/cp` 의 "Goal-enforced 실행(`/goal` 한 줄을 복사해 입력)" 안내.

### Fixed (v3.39.0)

- **게이트 오탐 4종**: 문장·코드 안 `{id}` 를 미해결 템플릿으로 거부(줄 전체가 `{…}` 일 때만 거부, 나머지는 경고) · 표 셀의 코드 스팬 안 `|` 가 열을 밀어 "상태를 해석할 수 없다" · 상태 칸 부분 문자열 판정(`보류 (pending)` 이 `in` 으로 포함, `포함 안 함` 이 포함) · 목표 하위 불릿을 목표로 셈. 워크스페이스 계획서 105건 기준 **회귀 0**, 구조+Todo 완전 통과 19 → 33, 자리표시자 오탐 11 → 0, 목표를 못 읽던 문서 47 → 36.
- **워크스페이스 세션에서 훅이 엉뚱한 `.lens/` 를 봄** — 계획서 훅이 띄운 기록을 못 찾고 "띄워라" 를 편집마다 반복(한 턴 10회), Stop 게이트가 빈 `.lens/gates` 를 읽고 거짓 통과.
- `safeWriteJson` 이 rename 실패 시 `.tmp` 를 남기던 것.

## [3.38.0] - 2026-09-05

**엔진 배분 + 실행 Todo 파생.** 사용자 지시 두 건(2026-09-05): *"fable 5.1 을 아무 데나 쓰면 너무 토큰 소모량이 크고, codex 도 astra 가 나와서 똑똑하거든, grok 은 빠르고 효율적으로 하니 — `/cc` 로 작업할 때 이걸 병렬로 효율적으로 배분하는 규칙을 넣어라."* / *"`/cp` 를 할 때 todo list 는 제대로 안 만드는 거 같은데 그것도 제대로 만들게 하고."*

### Added (v3.38.0)

- **`scripts/delegate.sh` — 외부 정액 엔진 병렬 디스패처.** `cross-verify.sh` 의 형제. `--task ID:ENGINE:PROMPT_FILE` 를 붙인 만큼 Codex·Grok 이 **동시에** 돌고 벽시계는 합이 아니라 max(엔진). 출력은 `TASK`/`DISPATCH` 두 줄 종류뿐. 기존 `codex-review.sh`·`grok-review.sh` 의 `--mode prompt` 를 그대로 태워서 stdin-EOF·argv 상한 등 v3.34~3.36 이 산 교훈을 재사용한다. **rc 0 인데 산출물이 비면 `empty`** 로 따로 세고 ok 로 치지 않는다 — 아무 말도 안 한 위임을 "완료"로 닫으면 브리핑을 받기로 했던 Worker 가 빈손으로 출발한다. **`elapsed` 는 레인별로 찍는다** — 완료 시각을 서브셸 안에서 스탬프한다. 보고 루프에서 시계를 읽으면 `wait` 전체 이후라 빠른 엔진이 느린 엔진의 벽시계를 뒤집어쓴다(실측: 수정 전 둘 다 35초 → 후 grok 11초 / codex 13초). **같은 `id:engine` 중복은 파싱 시점에 거부**한다(같은 경로에 동시 기록 → 둘 다 ok 로 보고되며 한 답이 두 요청에 배달된다 — 교차검증 Codex 레인이 잡은 결함). 중복 검사는 **소문자로 접어서** 한다 — 충돌하는 것은 문자열이 아니라 출력 경로이고, Windows 에서 `A-grok.out` 과 `a-grok.out` 은 한 파일이다(교차검증 3차 Codex 지적). 테스트 `tests/test_delegate.sh` **22/22** (스텁 레인, 실엔진 호출 0).
- **`/cc` 「엔진 배분」 절 (3엔진).** 난이도로 모델을 고르기 전에 **엔진부터** 고른다. `claude` 레인 = 쓰기·Skill·MCP·세션 컨텍스트가 필요한 것만. 그 외 읽고 답하는 일은 Codex(깊은 추론)·Grok(넓고 빠른 조회)로. 판정 한 줄: **"Claude 도 할 수 있다"는 Claude 레인에 남길 이유가 아니다 — 같은 품질이면 정액이 이긴다.** 모호하면 Grok 부터(십수 초, 틀려도 손해 0).
- **`/cc` Phase 1.35 정찰 위임.** fan-out 전 정찰을 기본적으로 Grok 에 맡긴다. Leader 는 세션 모델(대개 최상위)이라 **레포를 읽는 가장 비싼 방법**이다. 산출물은 승인표의 `건드릴 파일`·`읽은 근거 문서` 칸과 Worker 프롬프트의 `관련 파일` 슬롯을 채운다 — v3.34 가 *"그 슬롯을 무엇으로 채울지 정의한 문장이 어디에도 없다"* 고 지적한 배관이 여기서 이어진다. **경로 존재는 Leader 가 직접 확인**한다(외부 산출물은 근거지 판정이 아니다).
- **`lib/plan-manager.js` `deriveTodoItems()`** — 실행 Todo 를 계획서에서 **결정론으로 파생**한다. 성공기준(최상위, QA 만 닫는다) + 📋 인벤토리 `포함` 행 **전건** + 🛠 Plan A `#### 단계`. Plan B 의 `#### 단계` 를 Plan A 로 착각하지 않고, 해설 불릿·미치환 `{placeholder}` 는 세지 않는다. `valid:false` 면 `problems` 가 회귀할 Phase(0/1/2.45)를 이름으로 지목한다. **헤딩 깊이에 의존하지 않는다** — `/cp` 마크다운 템플릿은 `### Plan A` + `#### 단계`, `generatePlanContent()` 는 `## Plan A` + `### Steps` 를 만든다. 상대 레벨로 자르고(`sliceByHeading`), 회귀 테스트는 **생성기를 직접 돌려** 파싱한다(ko/en/de). **`{자리표시자}` 는 세 원천 모두에서 버린다**(`isTemplateLeftover` 공유) — 종전엔 단계만 걸러서 템플릿뿐인 계획서가 건강한 숫자로 게이트를 통과했다. 표 파서 `readInventoryTable()` 은 커버리지 게이트와 공유(중복 파서 금지). **형제 단계 제목을 전부 모은다** — Plan A 가 `### Step 1`/`### Step 2` 로 나뉘어도 누락이 없다(첫 블록만 읽으면 목록이 조용히 짧아지는데 `valid:true` 였다). **체크박스 우선 규칙은 목록 덩어리 단위**로만 적용한다 — 블록 전체에 걸면 `#### Step 1`(체크박스) 옆의 `#### Step 2`(번호 목록)가 통째로 사라진다. **단계 추출 규칙은 들여쓰기 하나로 줄였다** — 체크박스보다 깊은 불릿만 설명으로 배제하고, 같은 깊이면 표기·빈 줄과 무관하게 전부 단계다(교차검증 6·7·8차가 같은 뿌리의 변형 3개를 연속으로 잡았다). 단계는 **제목 아래에만 있다고 가정하지 않는다** — 첫 하위 제목 앞 머리말의 체크박스도 걷는다(일반 불릿은 전제 문장이라 제외). 교차검증 6~9차가 이 계열 변형 4개를 연속으로 잡았고, 매번 **조용히 짧아진 목록이 `valid:true` 로 게이트를 통과**했다. 변형 6가지를 테스트로 고정. 최종적으로 규칙 하나로 일반화했다(`stepsInPlanA`) — **체크박스는 어디에 있든 단계 · 일반 불릿은 단계 제목 아래에서만 · 체크박스보다 깊은 불릿은 그 단계의 설명**. 헬퍼 3개를 지워 코드가 줄었고 기존 테스트는 하나도 안 고치고 통과했다. 교차검증 6~10차가 이 계열 변형 5개를 연속으로 잡았으며, 매번 **조용히 짧아진 목록이 `valid:true` 로 게이트를 통과**했다. 단계 섹션 범위는 **깊이로 추적**해 하위 제목에서 벗어나지 않고, **관대한 폴백은 제거**했다 — Codex·Grok 두 레인이 독립적으로 같은 지점을 짚었다: 폴백이 Plan B 트리거를 실행 단계로 승격하고 `valid:true` 를 냈다. 단계를 산문과 구별할 수 없는 계획서엔 기계가 읽을 단계가 없는 것이고, 그렇게 말하는 것이 이 게이트의 존재 이유다. 제목·단계 스캔은 **코드 펜스를 인식한다** — 계획서의 ```bash 예시 안 `# 주석` 이 h1 으로 읽혀 Plan A 를 조기에 자르고 이후 단계를 전부 삼켰다(예시 안 체크박스도 이제 단계로 세지 않는다). 펜스 판정은 **CommonMark 규칙**(닫는 펜스는 같은 문자·여는 길이 이상)이라, 네 겹 펜스 안의 세 겹 예시를 종료로 오인하지 않는다. 닫는 펜스는 **info string 을 가질 수 없다**는 규칙까지 넣었고, 목록 마커 `-`·`*`·`+` 셋을 모두 읽는다(`extractGoal`·`extractPlanBTriggers` 도 같이 맞춤 — 단계만 셋을 받으면 `+` 로 쓴 계획서가 "성공 기준 없음"으로 엉뚱하게 회귀한다). 제목은 **선행 공백 3칸까지** 허용한다(CommonMark) — 컬럼 0 하드 앵커는 들여쓴 ` ## Plan B` 에서 Plan A 범위를 못 닫아 **Plan B 의 조건부 작업이 기본 실행 목록에 섞였다**. 번호 태스크 리스트(`1. [ ] …`, 유효한 GFM)도 체크박스로 읽는다 — 못 읽으면 일반 불릿으로 떨어져 단계 제목 밖에서 버려졌다. 여러 줄 HTML 주석은 **줄 수를 보존한 채 통째로 걷어내고**(`/cp` 템플릿의 안내 주석이 여러 줄이라, 줄 단위 제거는 속살을 문서에 남긴다), 백틱 펜스의 info string 에 백틱이 있으면 코드블록으로 보지 않는다. 테스트 **74/74**.
- **`/cp` Phase 5.0 게이트 9 (실행 Todo 게이트)** + 승인 화면 `📝 실행 Todo: N개 (성공기준 g + 인벤토리 i + 단계 s)`. 커버리지 게이트가 *계획서 안*의 누락을 잡는다면 이 게이트는 **계획서와 실행 목록 사이**의 누락을 잡는다 — 인벤토리 14행이 Todo 3개로 줄던 지점이 정확히 거기였다.
- **`docs/rules/harness-rules.md` §4.9 — 엔진 배분 SoT.**
- **`hooks/pre-tool-task.test.js`** — 훅이 강제하는 `TOP_CAP` 을 harness-rules §4.1 과 `/cc` SKILL.md 표기에 핀으로 묶는다. 상한을 문서에서만 3→2 로 바꾸고 상수를 3 으로 둔 실수를 교차검증 4차가 잡았다 — *상한이 산문에만 있으면 지켜지지 않는다*는 이 훅의 존재 이유를 한 층 위에서 반복한 셈이라 테스트로 못 박았다.

### Changed (v3.38.0)

- **`/cp` Phase 4 를 산문에서 명령으로 바꿨다.** 종전 15줄은 *"성공 기준과 Plan A 체크리스트로 항목을 생성한다"* 였고 아무도 세지 않았다. 이제 `deriveTodoItems` 를 돌리고 그 출력이 그대로 TodoWrite 입력이다. **손으로 짜지 마라.**
- **`/cc` TOP(`fable`) 상한 3 → 2** (harness-rules §4.1 동시 개정). 근거는 예산이 아니라 **구성**이다: 읽기가 정액 엔진으로 빠지면 Claude 레인에는 쓰기와 판단만 남는다 — 한 실행에 TOP 이 세 자리나 필요하면 분해가 잘못된 것이다. TOP 을 쓴 역할은 **승인표에 사유 한 줄**.
- **`/cc` 승인표에 `엔진` 칼럼 + `엔진 배분`·`TOP n/2`·`정찰` 줄**, 최종 보고에 `엔진 배분: claude N / codex M / grok K — 위임 실패 J건` 한 줄. 눈에 보이는 산출물이 되어야 산문 지시가 이행된다(§6 판정 규칙).
- **`/cc` Phase 2**: 핸드오프면 인벤토리 `포함` 항목을 실행 레벨 Todo 로 **전건** 등록. 실행 Todo 가 커버리지 원장보다 짧으면 그 원장이 실행 단계에서 다시 새는 것이다.
- **`/cp` 계획서 🧰 실행 전략에 `엔진 배분` 항목 추가** — 계획서가 이미 어느 작업을 어느 엔진으로 보낼지 적는다.

### 감수한 trade-off (v3.38.0)

- **외부 레인은 읽기 전용이다. 쓰기 위임은 넣지 않았다.** Codex 가 코드를 쓰면 Codex 는 Phase 4.5 에서 **자기가 쓴 코드의 독립 리뷰어일 수 없고**, 3중 게이트가 조용히 2중이 된다 — 소유자가 *"그 규칙으로 클로드 못 잡은 버그를 아주 많이 잡았어"*(2026-08-22) 라고 한 그 게이트다. 게다가 외부 쓰기는 PreToolUse 게이트·agent tracker·게이트 원장 **어느 것도 관측하지 못한다**. 절감폭은 줄지만 절감은 읽기에서만 취한다.
- **모델 슬러그는 하드코딩하지 않는다.** Codex 레인은 `~/.codex/models_cache.json` priority 1 을 자동 선택한다 — 이 기계 실측으로 현재 `gpt-6-astra`. 이름을 박으면 리더보드가 움직일 때 조용히 강등된다.

## [3.37.1] - 2026-09-04

v3.37.0 을 릴리즈한 직후의 실화면 확인에서, **표시 기능 자신이 §4.8 이 금지하는 조용한 거짓 성공을 저지르고 있었다.** 같은 날 잡아 고쳤다.

### Fixed (v3.37.1)

- **`.md` 를 OS 에 그대로 넘기면 "띄웠다"가 거짓이 될 수 있었다.** 실측(소유자 Windows 11): `.md` 에 연결 프로그램이 없고(`assoc .md` → exit 1, `FileExts\.md\UserChoice` 키 부재), 그 상태에서 `cmd /c start "" file.md` 는 **exit 0 을 내면서 창도 다운로드도 만들지 않는다.** `file://` URL 로 바꿔도 같았다(창 제목 무변화, `~/Downloads` 무변화). 종료 코드만 본 v3.37.0 은 그것을 `browser` 로 기록했고, **표시 게이트는 통과하는데 화면에는 아무것도 없는** 상태가 가능했다 — 이 기능이 없애려던 실패 모드 그 자체다.
  - **`hasWindowsAssociation(ext)`** — win32 는 열기 전에 확장자 연결을 확인한다. 클래식 `assoc` 과 사용자별 `FileExts\<ext>\UserChoice` 를 모두 본다(현대 Windows 의 "Open with" 는 후자에 쓴다). 연결이 없으면 **시끄럽게 실패**한다. macOS·Linux 는 `open`/`xdg-open` 이 스스로 non-zero 를 내므로 불필요.
  - **`renderPreview()`** — 덱(`docs/tasks/{id}.html`)이 없는 계획은 `.lens/preview/{id}.html` 로 **원문을 그대로 감싼 페이지**를 만들어 그것을 연다. 마크다운 렌더러를 쓰지 않는다 — 반만 맞는 렌더러는 **승인 직전 문서를 조용히 왜곡**한다. HTML 이스케이프는 적용(문서 안의 `<script>` 는 텍스트로 보인다).
  - 이로써 v3.34 의 "HTML 이 승인 게이트를 인질로 잡지 않는다" 도 유지된다 — 덱이 없어도 계획서는 뜬다.
  - 재확인: 프리뷰 도입 **전** `chrome` 창 제목 무변화 → 도입 **후** 창 제목이 계획 id 로 바뀜.
- 표시 기록에 `viewer` 필드 추가 — 실제로 연 파일(덱 또는 프리뷰). `file` 은 md 원본(SoT) 그대로 남는다.

### Changed (v3.37.1)

- `lib/report-viewer.test.js` 17 → **20단언** (연결 프로그램 부재 시 실패 · 프리뷰 생성과 이스케이프 · 덱이 있으면 프리뷰를 만들지 않음).
- `harness-rules.md` §4.8 에 이 실측 함정을 기록.

## [3.37.0] - 2026-09-04

계획서를 **저장**하는 데서 멈추던 `/cp` 가 이제 **띄운다**. 그리고 계획서 자체를 최상위 모델이 쓴다. 소유자 지적: *"저장했으니, 승인해라 이렇게만 보고를 해. 나한테 명시적으로 보고서를 띄워서 내가 볼 수 있게까지 처리를 해야지 … 맨날 계획서 찾는다고 탐색기 찾고 뭐하고 아주 지겨워 죽겠어."* / *"기획을 할 때는 왠만하면 fable 5.1 을 쓰게 해. 계획서를 쓸 때는 특히."*

**안 본 문서에 대한 승인은 승인이 아니다.** `/cp` 는 v3.20 대부터 `{md, html, board}` 3종을 정확히 만들어 왔고 "산출물 링크는 풀 경로" 라는 산문 규칙도 v3.25 부터 있었다. 그런데도 같은 불만이 나온 이유는 산문의 **강도**가 아니라 **성질**이다 — 파일을 만드는 일은 모델 자신의 출력에 흔적이 남아 누락이 드러나지만(그래서 산문만으로 18개 레포에서 이행됐다, `harness-rules.md` §6), **브라우저를 여는 일은 아무 흔적도 남기지 않는다.** 안 해도 티가 안 나고, 비용은 전부 사용자가 탐색기를 뒤지는 시간으로 청구됐다. 그래서 이번 처방은 규칙을 더 세게 쓰는 것이 아니라 **행위를 기록으로 바꿔 검사 가능하게** 만드는 것이다.

### Added (v3.37.0)

- **`lib/report-viewer.js` + `scripts/show-report.js` — 계획서를 실제로 띄우고, 띄웠다는 사실을 남긴다.** `docs/tasks/{id}.html`(없으면 `.md`)을 OS 기본 프로그램으로 열고 `.lens/report-shown.json` 에 `{method, file|url, shownAt}` 을 기록한다. CLI 는 세 모드 — 띄우기 / `--check <id>`(게이트가 읽는다) / `--artifact <url> <id>`(폴백 되먹임). 출력은 JSON 한 줄, exit 0 = 사용자가 지금 볼 수 있다.
  - **`browser`·`artifact` 만 "봤다"로 친다.** SSH·헤드리스 세션은 `remote` 로 정직하게 기록하고 **게이트를 통과시키지 않는다** — 원격 기계의 브라우저를 여는 것은 아무도 안 보는 창을 띄우는 것이고, 그걸 성공으로 세면 이 기능이 없애려는 실패 모드가 이름만 바꿔 돌아온다.
  - opener 는 `spawnSync` 로 부른다. 비동기였다면 `xdg-open` 부재(ENOENT)가 프로세스 종료 뒤에 도착해 **실패가 성공으로 기록**된다.
- **`/cp` Phase 4.5 (신설, 생략 불가) — 승인 요청 직전에 띄운다.** 위치가 핵심이다: Phase 2.6(HTML 생성)이 아니라 **Pre-mortem(P3) 이후**다. P3 이 `## ⚠️ 사전 리스크` 를 md 에 추가하므로 2.6 산출물을 그대로 띄우면 **사용자가 보는 화면과 승인 대상 문서가 다르다.** 4.5 는 HTML·board 를 최종 md 로 갱신한 뒤 띄우고, 실패하면 Artifact 로 발행하거나 **승인 화면 첫 줄에 실패를 적는다.**
- **`/cp` Phase 5.0 §7 표시 게이트 · §8 작성모델 게이트.** §7 은 `show-report.js --check {id}` 가 exit 0 이어야 승인 화면 진입을 허용한다(`unshown`·`remote`·`failed` → Phase 4.5 회귀). §8 은 frontmatter `planner_model:` 공란을 잡는다.
- **`lib/report-viewer.test.js` (17단언).** 표시 판정(browser/artifact만 통과)·SSH 거부(브라우저를 아예 띄우지 않는다)·HTML 우선·타임아웃은 성공·아티팩트 폴백·문서 부재.
- **`docs/rules/harness-rules.md` §4.8 — "계획서 표시는 산출물이 아니라 행위다".** §6 의 판정 규칙(*"눈에 보이는 산출물은 산문으로도 이행된다"*)을 이 건에 적용해 **왜 산문이 졌는지**를 SoT 로 남겼다. 행위는 모델의 출력에 흔적을 남기지 않으므로 기록으로 바꿔야 검사할 수 있다.

### Changed (v3.37.0)

- **계획은 TOP 티어(현재 `fable` = Fable 5.1)가 쓴다** (`skills/cp/SKILL.md` 신설 절, `harness-rules.md` §4.1 보강). 사다리가 거꾸로 서 있었다 — `/cc` 는 비가역·보안·아키텍처 작업에 TOP 을 배정하면서 **그 워커들이 따를 계획서는 세션 기본 모델로** 쓰고 있었다. 계획이 틀리면 실행 전체가 틀린 것을 정확하게 만든다.
  - 세션이 **이미 TOP 이면 세션 안에서 쓴다 — spawn 금지.** 부모가 대화·조사 컨텍스트를 갖고 있어 위임이 순손실인 것은 Pre-mortem 3.1 이 이미 내린 판정이다.
  - 세션이 **TOP 미만이면 Phase 1~2.5 를 `Agent(model: "fable")` 에 위임**하되 **컨텍스트 전량**(원본 요청·What/Why·조사 산출·인벤토리)을 실어 보낸다. 컨텍스트 없는 위임은 상위 모델이 아니라 **무지한 모델**을 쓰는 것이다.
  - TOP 상한(`/cc` 3 · `/cp deep` 2)은 **늘리지 않는다.** 계획 위임은 그 안에서 1 spawn 을 쓴다.
- **계획서 frontmatter 에 `planner_model:` 추가** — 어느 모델이 썼는지, 세션 자체인지 위임인지. 상속 폐기(v3.25)가 spawn 축에서 없앤 계측 구멍이 계획 축에는 그대로 남아 있었다. 승인 화면에도 한 줄로 표시한다.
- **`/cp` Phase 5.1 승인 화면에 고정 블록.** 첫 줄이 `📄 계획서 — 방금 띄웠습니다: <경로|URL>`, 이어서 브랜치/base, 작성 모델, 커버리지 카운트, 한 줄 요약. **"저장했습니다, 승인해주세요"만 적는 보고는 위반**으로 못 박았다.
- **`/cp` Phase 6 Modify 는 다시 띄운다.** 사용자가 열어 둔 탭은 수정 **전** 문서다 — 안 띄우면 옛 버전을 승인하게 된다.
- **`hooks/post-tool-plan-doc.js` 가 두 지시를 문서 작성 시점에 주입한다** — "띄워라(Phase 4.5)" + "`planner_model` 을 적어라". 이미 띄웠거나 이미 적혀 있으면 **조용하다.** 70KB 앞쪽의 규칙은 컨텍스트가 길어지면 건너뛰어지므로(이 훅이 존재하는 원래 이유와 같다), 문서를 쓰는 그 순간에 다시 말한다.
- **`/cp` Phase 순서** — … → TodoWrite(P4) → **띄우기(P4.5)** → 게이트+승인(P5) → 응답(P6).

### 검증 (v3.37.0)

| # | 검증 | 결과 |
|---|---|---|
| V1 | `node lib/report-viewer.test.js` | 17/17 PASS |
| V2 | Windows 로컬 실화면 — `show-report.js` 실행 후 창 목록 실측 | Chrome 창 제목 `/cs 미러 개편 · 계획 - Chrome` 확인 |
| V3 | `show-report.js --check <id>` | exit 0 · `표시 게이트 통과` |
| V4/V5 | 훅이 미표시·`planner_model` 부재를 잡고, 충족되면 조용한가 | 두 지시 주입 → 충족 후 소멸 확인 |
| V6 | 기존 테스트 회귀 (plan-coverage 37 · gate-ledger 34 · git-branch-entry 15 · install-sync 8 · session-start 11) | 105/105 PASS |

## [3.36.0] - 2026-09-01

교차검증이 90% 이상 타임아웃으로 죽던 문제를 배관 층에서 고치고, 검증 레인을 3중으로 늘렸다. 소유자 보고: *"codex를 병렬로 검증하거나 개발할 때 거의 90% 이상으로 타임아웃이 걸리고 있어."*

### Fixed (v3.36.0)

- **`codex exec` 가 stdin 에서 영구 대기하던 것 — 타임아웃의 실제 원인(≈83%).** `codex exec` 와 `grok -p` 는 파이프된 stdin 을 프롬프트에 덧붙이는데(`"stdin is appended as a <stdin> block"`), Claude Code Bash 도구의 stdin 은 EOF 가 오지 않는 열린 파이프다. 그래서 codex 는 **첫 토큰을 내기 전에**, 세션 배너조차 찍기 전에 멈춰 있었다. 실측(동일 프롬프트·동일 모델·순차): stdin 미차단 **3/3 상한까지 행·산출 0바이트** vs `</dev/null` **3/3 성공·6–8초**. 세션 누적 12회 중 미차단 성공은 2회. 최초 재현 사례는 100단어·파일탐색 금지 프롬프트가 **240초 타임아웃 후 0바이트**였던 것 — 같은 호출이 수정 후 **19초·323바이트**. 이것이 v3.25 에서 「입력이 크면 느리다」로 오독돼 상한을 180→600 으로 올리는 처방을 낳았고, 상한을 올려도 `-o` 산출이 0바이트였던 이유가 바로 이것이다.
- **프롬프트를 argv 로 넘겨 OS 인자 한도에서 죽던 것.** 실측: 214KB 를 argv 로 = `rc 126 Argument list too long` 이 **0초에**, 같은 바이트를 stdin 으로 = `rc 0` 6초. diff 주입 리뷰는 수백 KB 로 쉽게 커진다. `- < FILE` 로 전환 — 파일은 EOF 를 주므로 위 stdin 결함을 되살리지 않는다.
- **`--output-schema` 스키마가 서버에서 거부되던 것.** `additionalProperties: false` 가 없으면 400 (`Invalid schema for response_format 'codex_output_schema'`). v3.35 까지의 스키마에 이게 빠져 있었으나, `exec review` 가 애초에 최종 메시지에 도달하지 못해 드러나지 않았다.
- **`/cc` P4.5 가 실제로는 상한을 못 지키던 것.** 스킬의 한 줄 레시피는 Bash 도구 `timeout` 을 언급하지 않았다. 하네스 기본 상한은 **120초**라, 스크립트가 `--timeout 300` 을 걸어도 도구가 먼저 죽여 **종료 코드 3 도 부분 출력도 남지 않는다** — 호출자는 degrade 판단조차 못 했다. 두 스킬에 background 또는 명시 `timeout` 을 의무로 박았다.
- **`OUT="$(mktemp)"` 한 줄 레시피는 background 에서 수거가 불가능했다.** 경로가 background 셸 안에서만 존재해 Leader 가 결과 파일을 알 길이 없었는데, 정작 두 스킬이 지시한 실행 방식이 background 였다. `.lens/verify/<tag>-<lane>.out` 결정 경로로 교체.
- **미추적 파일의 심볼릭 링크를 역참조하던 것 (보안).** 레포 밖을 가리키는 링크 하나면 그 대상 파일이 통째로 외부 모델 프롬프트에 실렸다. 두 레인 모두 `[ -L "$f" ] && continue`.
- **60KB 초과 파일이 표시 없이 잘리던 것.** 반만 읽은 파일을 pass 시킬 수 있었다 — 잘림 표기 추가.

### Changed (v3.36.0)

- **`codex exec review --uncommitted` 폐기 (v3.13 권장 철회).** git 을 직접 읽어 diff 주입이 필요 없다는 장점은 실재했지만, CLI 가 `--uncommitted` 와 `[PROMPT]` 의 **병용을 거부**한다 — 즉 **탐색 범위를 지시할 자리가 없다.** 실측(이 레포): 300초 동안 레포 전역 `rg`·PowerShell 을 **22회** 돌리고 644KB JSONL 만 남긴 채 **판정을 못 냈다.** §7 의 "초과가 반복되면 상한보다 프롬프트를 먼저 의심하라"가 정확히 적용되는데, 이 레시피에는 의심할 프롬프트가 없었다. 대신 **diff 주입 + 평범한 `codex exec` + `--output-schema`** — 구조화 판정은 유지하고 탐색 상한("파일 최대 5개, 레포 전역 grep 금지")을 걸 수 있다. 전환 후 동일 대상 **256–329초·정상 verdict**.
- **`-s read-only` 로 codex 샌드박스를 좁혔다.** 리뷰 대상 diff 는 원리적으로 신뢰할 수 없는 입력인데, 소유자 `config.toml` 기본값은 `danger-full-access` 였다.
- **리뷰 상한 기본 180 → 300초** (`cross-verify.sh` 는 420). 도구 상한 600초 아래를 유지해 하네스 충돌을 피한다.

### Added (v3.36.0)

- **세 번째 검증 레인 — Grok (`scripts/grok-review.sh`).** 종전 게이트는 Supervisor + Codex 두 레인이었는데, **둘 다 프론티어 추론 모델이라 학습 분포가 겹친다** — 겹치는 블라인드 스팟에서는 둘이 나란히 통과시킨다. Grok 은 벤더·학습셋·툴 루프가 모두 달라 그가 반대하는 지점이 앞의 둘이 볼 수 없던 지점이다. Grok Build CLI 는 구독이라 호출당 추가 비용 0. 플래그·종료 코드가 `codex-review.sh` 와 동일해서, 네 번째 레인은 이 파일 복사가 절차의 전부다.
  - 읽기 전용 자세: `--tools read_file,grep,list_dir --disable-web-search`. 허용목록이라 오타가 **시끄럽게** 실패한다(거부목록은 조용히 위험한 툴을 남긴다).
  - **`--sandbox strict` 는 쓰지 않는다** — 그 아래서 `read_file` 이 `tool_output_error` 를 내고 에이전트가 실패한 호출을 상한까지 재시도했다. 300초·0바이트 대 **14초·정상 판정**.
- **오케스트레이터 `scripts/cross-verify.sh`.** 레인 2개를 동시에 띄우고 판정을 합쳐 `LANE`/`FINDING`/`VERDICT` 세 줄로 보고한다. 호출자는 한 줄만 쓴다 — v3.34 의 교훈(코덱스 한 번 부르는 40줄 인라인 레시피는 트랜스크립트 3,065개에서 **7회**, `/cc` 안에서는 **0회** 쓰였다)이 레인 2개에서는 두 배로 아프기 때문이다.
  - **죽은 레인은 투표하지 않는다** — `timeout`·`unavailable`·`unparsable` 은 `lanes_down` 으로 세고 게이트는 나머지로 계속한다. 침묵을 pass 로 세면 도구가 깨지는 바로 그 순간 게이트가 약해진다.
  - **종료 코드에 판정을 싣지 않는다** — 0 이 아닌 종료는 「스크립트가 깨졌다」와 구분되지 않고, 그 둘을 못 가리는 리뷰 게이트는 인프라 오류에서 fail-open 한다.
  - 레인 출력을 실행 **전에** 비운다 — 감지·인증에서 죽은 헬퍼는 자기 truncate 에 도달하지 못해 지난 판정이 남고, 낡은 FAIL 이 새 FAIL 로 읽히는 것은 게이트가 작동하는 것처럼 보여서 가장 나쁘다.
- **`/cc` Phase 4.5 = 3중 게이트**, `/cp` Phase 0.5·2.4·3.2 = 3중 트랙(Claude ‖ Codex ‖ Grok). 문서 템플릿의 `🔀 듀얼 합성` → `🔀 3자 합성`.
- **회귀 테스트 `tests/test_cross_verify.sh` (13단언).** 위 결함 하나하나에 대응한다 — stdin 차단·argv 금지·스키마·read-only·strict 금지·허용목록·종료코드 계약, 그리고 스텁 레인으로 검증한 병합 판정 4종(두 레인 pass→PASS / 한 레인 fail→FAIL / 판정불가+다운→UNVERIFIED / 낡은 출력 비움).
- **`docs/rules/codex-integration.md` §1.5 호출 불변식 · §8.6 세 번째 레인** — 실측 수치와 함께 SoT 화. 잔여 리스크(읽기 노출)는 막은 것·남긴 것·전제를 명시해 수용 기록.

### 검증

- `tests/test_cross_verify.sh` **13/13 PASS**
- 라이브 3중 실행: `LANE codex status=ok verdict=fail findings=4 elapsed=329s` · `LANE grok status=ok verdict=pass findings=0` · `lanes_down=0`
- 이 릴리즈의 코드 자체가 새 게이트를 통과하며 **자기 결함 9건을 잡았다** — argv 한도, 무표시 절단, 프롬프트 인젝션, 심볼릭 링크 역참조, `unknown` 판정이 pass 로 세지던 것, 낡은 레인 출력 잔존 등. 소유자 지시(2026-08-22) *"그 규칙으로 클로드 못 잡은 버그를 아주 많이 잡았어"* 가 이번에도 그대로 재현됐다.

## [3.35.0] - 2026-08-23

**게이트 원장 — 「done 보고 금지」가 산문에서 벽이 됐다.**

사용자 보고(2026-08-23): *"목표를 줘도 딴 데로 새고, 지시한 목표를 완수 안 하고 중간에 멈춘다."*

`/cc` 는 이미 필요한 규칙을 **전부** 갖고 있었다 — 핵심원칙 1(미달이면 done 보고 금지), Phase 6(텍스트
검토 금지·실제 증명), Phase 2(QA 전엔 최상위 Todo 미완). 전부 **모델이 스스로 채점하는 산문**이었다.

그리고 `hooks/stop.js` 는 Stop 이벤트에 등록된 채 **매 턴 끝마다 실행되면서 성공·실패 경로 양쪽에서
`{}` 만 냈다** — 차단할 수 있는 자리에 앉아 한 번도 차단한 적이 없었다. 벽이 될 자리에 계측기가 있었다.

이 릴리즈는 그 훅에 판단 근거를 준다. 메커니즘은 unlazy(Leonxlnx/unlazy)에서 가져오되 **5개 중 3개만**
이식했다 — Depth Tree 와 4-pass 폴리싱은 `/cc` 의 병렬 팬아웃·Supervisor+Codex 와 중복이고 난이도 기반
모델 배분(v3.24)과 충돌해서 명시적으로 제외했다.

### Added (v3.35.0)

- **`lib/gate-ledger.js`** — 결의된 게이트 원장. `.lens/gates/*.json` (gitignore, 런타임 상태).
  작성 SoT 는 계획서 `✅ Review` 표(md)로 두고 훅이 읽는 것은 JSON 으로 분리 — `plan-manager`(md) ↔
  `agent-dashboard.json`(런타임) 과 같은 기존 분리다. 훅에서 매 턴 마크다운을 재파싱하지 않는다.
  - `gateState()` — **증거 없는 `met` 는 `unmet-no-evidence`.** 빈 게이트보다 나쁘게 친다(자기채점이라서).
    auto 는 exit 0 **그리고** EXPECT 패턴 매칭, manual 은 `note` + `confirmedBy` 둘 다.
  - `recordEvidence()` — EXPECT 매칭을 **코드가 판정한다.** 실패한 실행은 met 로 기록되지 않는다.
  - `abandonGate()` — 사유 없는 이탈은 거부. 조용히 게이트를 떨구는 경로를 닫는다.
  - stale 24시간 · closed 원장은 차단하지 않는다(죽은 실행 잔해가 레포를 인질로 잡지 않게).
- **`lib/gate-ledger.test.js`** — 34개 단위 테스트. 계획서 성공기준 G1~G6 을 그대로 옮겼다.
- **`/cc` Phase 0.5 / 6.0 / 7.2.5** — 원장 생성 → QA 증거 기록 → 종료. 핵심원칙 9번 신설.
- **`lens.config.json` `gateEnforcement`** (기본 `true`) + `LENS_GATE_ENFORCEMENT=0` 킬스위치.

### Changed (v3.35.0)

- **`hooks/stop.js` 가 이제 실제로 차단한다** — 미충족 게이트가 있으면 `{"decision":"block", reason}`.
  기존 동작(대시보드 기록·2분 시계 스탬프)은 그대로 두고 **뒤에 덧붙였다.**
  - **연속 차단 상한 3회** (unlazy 기본값은 6). 차단된 턴은 사용자에게 메시지가 가지 않으므로 침묵이
    되고, 그것 자체가 2분 보고 규칙(harness-rules §4.4) 위반이다. 3턴이 지불할 수 있는 최대치다.
  - 카운터는 원장 **내용 해시**로 키를 잡는다 — 진전이 있으면 리셋되고, 상한은 아무것도 안 움직일 때만 문다.
  - 차단 사유는 순서를 지정한다: ① 진행보고 한 줄 ② 남은 게이트 실행·증거 ③ 정말 불가능하면 ABANDON.

### Fixed (v3.35.0)

- **원장이 없으면 종전과 동일하게 동작한다** (fast path). 회귀 0 이 설계 조건이고 테스트로 고정돼 있다.
- **fail-open 3중** — `installFailSoftHandlers` 유지 · `gateVerdict()` 전 경로 try/catch → null(통과) ·
  상한 자동 해제. 게이트 로직 버그는 턴 하나를 헐겁게 만들 뿐, 세션을 가두지 않는다.

## [3.34.0] - 2026-08-22

### Added (v3.34.0)

### Changed (v3.34.0)

### Fixed (v3.34.0)

## [3.34.0] - 2026-08-22

**하네스 감사 — `/cc` 가 자기 존재 이유에 5.3% 만 쓰고 있었다.**

22개 에이전트로 `/cp`·`/cc` 를 전수 감사(5렌즈 병렬 조사 → 적대적 검증 → 완결성 비평)했다. 조사 108건 중 **39건(36%)이 검증에서 뒤집혔다** — 대부분 "삭제" 가 "유지·축소" 로 후퇴했다. 이 릴리즈는 그중 위험 0 항목(0단계)과 검증을 통과한 삭제(1단계)만 담는다.

줄수 배분 실측(1,142줄 기준):

| 구간 | 줄수 | 비중 |
| --- | --- | --- |
| **분해→스킬매칭→모델배정 + 병렬 dispatch** (존재 이유) | **61** | **5.3%** |
| dispatch 페이로드 | 273 | 23.9% |
| 출력 양식·예시·다이어그램 | 251 | 22.0% |
| 게이트 판정 로직 | 236 | 20.7% |
| git·브랜치·worktree 배관 | 155 | 13.6% |
| 네이티브 중복 재서술 | 134 | 11.7% |

그리고 파이프라인 뒤쪽 절반은 돌지 않았다. 트랜스크립트 3,024개 전수 파싱 — 실제 Worker dispatch 36건/6세션 중 **Supervisor·QA spawn 각 3건(8.3%)**, **Phase 3.5 worktree 통합 0건**(Bash 5,387회 중 `git apply --3way` 0). 문서상 필수인 단계가 실행되지 않는데 **어떤 실행도 "게이트를 건너뛰었다" 고 보고하지 않았다.**

판정 규칙은 감사가 스스로 낳았다: **눈에 보이는 산출물은 산문 지시로도 이행되고(board 18개 생성), 눈에 안 보이는 자기절제만 코드 게이트가 필요하다(인벤토리 채택 25%).** *"Prose lost, twice"* 를 무차별 적용하지 않는다.

### Fixed (v3.34.0)

- **거짓 완료 보고 238:1.** `hooks/post-tool-task.js` 는 `summary.launched > 0` 일 때만 "All N agents complete" 를 보류한다. 그런데 `hooks/session-start.js` 가 `initSession()` 을 무조건 호출했고, `hooks.json` 의 `once: true` 는 무시된다(하네스가 `once` 를 매처 그룹이 아니라 훅 엔트리에서 읽는다 — 같은 파일이 주석으로 적어두고도 정작 `initSession()` 은 게이트하지 않았다). auto-compact·fork 마다 대시보드가 새로 쓰이며 `launched` 가 0 으로 초기화됐고, **compact 는 하필 긴 멀티에이전트 대기 중에 떨어진다.** 트랜스크립트 약 3,000개 실측: "All N agents complete" **238회** vs 가드 발화 **1회**. → SessionStart `source` 를 `0a` 와 같은 allowlist(`startup`/`resume`/`clear`)로 게이트. 그 외(compact/fork/미상/부재)는 살아있는 대시보드를 보존한다.
- **stdin 이중 읽기.** `readJsonInput()` 은 일회성 스트림을 읽으므로 두 번째 호출이 `{}` 를 받아 `source` 검사가 조용히 통과했다. `main()` 에서 한 번 읽어 내려보낸다.
- **이어가기 분기의 미저장.** `loadDashboard()` 는 null 을 반환하지 않는다(없거나 깨졌으면 기본값). 명시 저장을 넣지 않으면 훅이 대시보드 없이 끝날 수 있었다.
- **`initSession()` docstring 이 3개 릴리즈 동안 거짓이었다** — "완료된 에이전트를 이력으로 보존한다" 고 적혀 있었으나 본문은 언제나 기본 대시보드를 썼다.
- **Phase 7.4 중복 헤딩 — 번호가 아니라 순서가 문제였다.** `#### 7.4` 가 둘(자동 커밋 / plan 진행상황 갱신)이고 커밋이 앞서 있었다. 정상 성공 경로에서 **편차 기록과 실행 지표가 항상 미커밋**으로 남고, 다음 실행의 dirty 자기산출물 예외가 그걸 조용히 통과시켜 되먹임 고리가 열린 채 유지됐다(워크스페이스 82건 중 보유 7~8건). → `7.4=진행상황 갱신` / `7.5=커밋` 으로 순서와 번호를 함께 교정. 커밋을 가리키던 참조 15곳 + `skills/cps/SKILL.md` 의 SoT 참조 1곳 갱신.
- **`/cc` 가 자기 실행 환경을 잘못 기술했다** — 12곳이 `Task 도구` 를 지시하지만 실제 도구명은 `Agent` 다(`Task` 는 별칭으로 매칭되며 훅 봉투가 `PostToolUse:Agent` 로 찍힌다). 사실대로 정정.

### Changed (v3.34.0)

- **훅 matcher `"Task"` → `"Task|Agent|Workflow"`.** Workflow 는 async 로 런치하고 즉시 반환하므로 엔트리가 없으면 진행 중인 워크플로가 launched 가드에 보이지 않는다 — **22개 에이전트를 돌린 세션의 대시보드가 "0 agents" 였다.** `post-tool-progress.js` 의 `SPAWN_TOOLS` 에도 `Workflow` 추가.
- **「핵심 원칙」이 파일 유일의 요약이 됐다.** 같은 조항이 「핵심 원칙」·「규칙」·「절대 규칙」 세 곳에 재서술돼 있었다(승인 11회·Monitor 7회·병렬 20회 등장). 뒤쪽 두 블록을 삭제하고 고유 조항만 흡수해 8항목으로 통합.
- **「예시: 웹사이트 빌드」(46줄) → 「최종 보고 서식」(16줄).** 예시 전체 삭제는 검증에서 기각됐다 — 최종 보고 박스는 실측 채택률이 10세션 중 7~9 로 높은 소수 블록이다. 서식만 남기고 워크스루는 걷었다.

### Removed (v3.34.0)

검증을 통과한 삭제만. `skills/cc/SKILL.md` **1,140 → 867줄(-24%)**, 87,076 → 66,586바이트. 헤딩 113 → 87.

- **Phase 3.5 worktree 산출물 통합 (82줄)** — 3개월간 실행 0건. 트리거 조건(같은 파일을 건드리는 Worker 2개 이상)은 애초에 분해 실패의 징후이므로, 82줄의 통합 절차 대신 Phase 3.2 를 "하나로 합치거나 순차 실행한다" 한 줄로 바꿨다.
- **Phase 3.1 전담 Monitor 절 + 관련 재서술 (파일 내 `Monitor` 7 → 0)** — `ScheduleWakeup`·`Monitor` 도구 설명이 같은 규칙을 자체 강제한다.
- **Phase 3.4 「모든 Worker 완료 대기」** — `Agent` 도구 설명의 *"do NOT sleep, poll, or proactively check on its progress"* 와 완전 중복.
- **Worker 프롬프트의 Karpathy Rule 1 (Think Before Coding)** — *"불확실하면 묻고 멈춘다"* 가 같은 프롬프트의 *"멈추면 병렬 파이프라인 전체가 블로킹된다"* 와 정면 충돌했다. Rule 2~4 는 존치(서브에이전트가 `~/.claude/CLAUDE.md` 를 받는지 트랜스크립트로 확증할 수 없어 보수적으로 유지).
- **Ponytail 사다리 (7칸)** — 실제 dispatch 36건 중 2건(5.6%)만 전달됐다. `MEMORY.md` 는 ponytail 을 이미 "제거된 도구" 로 올려 두었는데 그 도구의 사다리만 화석으로 남아 있었다. 축소 불가 항목(입력검증·에러핸들링·보안·접근성)은 존치.
- **Worker 프롬프트의 「사용 가능한 도구」·「실행 규칙」** — 도구 목록과 "실제 작업을 수행합니다" 는 하네스가 강제한다.
- **「규칙」 절 전체**(실행규칙·응답규칙·TodoWrite규칙·인자없이실행), **「절대 규칙」 절**, **「다른 Skills와의 관계」** — 앞의 둘은 본문 재서술, 마지막은 `README.md` 가 더 정확하게 보유.
- **Phase 1.1 요청 분석 (10 → 4줄)** — 질문 4개가 전부 자기 괄호 안에서 무용을 자백하고 있었다("최종 목표는 무엇인가? **(Goal 섹션이 이미 정의해줌)**").
- **Phase 5.3** — 본문이 한 줄인데 헤딩+구분선으로 5줄을 썼다. 5.2 조건절로 흡수.
- **다국어 트리거 키워드 8줄 → 1줄** — 네이티브 Skills semantic auto-discovery + frontmatter description 이 라우팅한다.
- **ASCII 아키텍처 다이어그램 (34줄)** — `phase()` 진행 트리와 `/workflows` 라이브 진행창이 대체.
- **죽은 참조**: Worker 프롬프트의 `docs/rules/coding-principles.md` 2곳(이 레포에 없는 파일 — 4규칙 전문이 바로 위에 인라인돼 있다) · `plugin.json`·`marketplace.json` 이 v3.29 에 폐지된 `/c` 를 계속 광고.

### Added (v3.34.0)

- **`hooks/session-start.test.js` (11건)** — `lib/` 9개 중 테스트 보유가 2개뿐이었고 agent-tracker 계열은 0이었다. 위 238:1 결함이 정확히 **테스트가 없어서 세 릴리즈를 살아남았다.** source 게이트가 stdin 을 읽으므로 훅을 **서브프로세스로** 띄워 검증한다 — 인프로세스 호출로는 이번 이중 읽기를 재현할 수 없다.

### Split (v3.34.0)

- **`/cd` 신설** — `/cp` DONE 모드 294줄(전체의 19%)을 옮겼다. 완료 확인·git 판정·브랜치 정리·History 이관. 계획을 세우는 일과 끝난 일을 닫는 일은 다른 활동인데 한 스킬에 있으면 계획하려고 부를 때마다 완료 절차가 통째로 실린다.
- **FLOW·ORGANIZE → `/cps`** — 148줄. 개념선은 **`/cp` = 이번 작업, `/cps` = 레포 전체의 지도**. `/cp flow` 는 이제 `/cps flow` 다.
- **`scripts/codex-review.sh` 신설** — 감지 3단 fallback·모델 resolver·스키마·구버전 폴백·타임아웃을 전부 스크립트로. 스킬에는 한 줄 계약만 남는다. 종료 코드가 인터페이스다(0=완료 / 2=미설치 / 3=타임아웃) — degrade 여부는 스크립트가 정하지 않는다. `/cp` 기본과 `/cc` 는 2에서 degrade 하지만 deep 은 정지·보고해야 하므로, 정책을 스크립트에 넣으면 그 둘이 뭉개진다.

### Code gates (v3.34.0)

산문이던 판정 다섯을 실행되는 코드로 옮겼다.

- **`hooks/post-tool-plan-doc.js` 신설** — 계획서를 쓰는 순간 구조·커버리지를 검사하고 결과를 주입한다. 두 검사는 테스트까지 갖춘 코드였지만 *호출*이 SKILL.md 산문의 `node -e` 한 줄이라 건너뛰면 그만이었다. **차단이 아니라 주입**인 이유: in-flight 82건 중 78건(95.1%)이 커버리지 실패라 차단하면 워크스페이스가 멈추고, `/cp` 는 2.5 에서 쓰고 5.0 에서 검사하므로 `PreToolUse(Write)` 차단은 시간순으로 불가능하다.
- **`entryDecision()` / `verifyOwnership()` 신설** — 브랜치 진입 판정과 소유 증명. 종전엔 SKILL.md 57줄에 **구현 0줄**이었고(`require(.*git-branch)` 가 JS 전체에서 0 hits), 조사 렌즈 넷이 "이미 코드에 있다"고 반대로 가정했다. 증명 못 하는 상태는 `ask`, 절대 `proceed` 가 아니다. 실제 git 레포를 임시 디렉토리에 만들어 검증한다(15건) — 이름 수준 추론이 틀렸다는 게 존재 이유인데 가짜 git 으로 검증하면 그 가정을 다시 시험하는 셈이다.
- **모델 사다리 게이트** — 상한은 산문에만 있었고 실측은 정반대였다: 사다리가 싼 쪽이 아니라 **비싼 쪽으로** 무너졌다(162 spawn 중 opus 55.6% · haiku 0.6%). 트래커는 매 spawn 의 모델을 이미 기록하고 있었다 — 아무도 되읽지 않았을 뿐이다.
- **`Skill invoked:` 감사** — dispatch 프롬프트가 스킬을 요구했으면 보고에 그 줄이 있어야 한다. 기계적으로 대조한다.

### Added — 사전조사 담보 (v3.34.0)

이번 개편의 **유일한 순증**이다. 나머지는 전부 걷어내는 작업이었다.

- **`findRelatedDocs()`** — `docs/history/` + `docs/tasks/` 를 파일명으로 스캔해 같은 주제의 기존 문서를 찾아 계획서 저장 시 주입한다. 읽었는지는 검사할 수 없지만 **목록이 컨텍스트에 없으면 건너뛸 문서가 있다는 것조차 모른다.**
- **`/cc` 승인표에 `건드릴 파일`·`읽은 근거 문서` 칼럼** — 조사 흔적을 승인 화면에 보이는 산출물로 만든다. 코드 게이트가 아닌 이유는 위 판정 규칙 그대로다.
- **테스트 +38건** — `hooks/session-start.test.js`(11) · `lib/git-branch-entry.test.js`(15) · 커버리지 테스트 확장(12). 총 **240건**.

### 감축 결과 (v3.34.0)

| 파일 | 감사 시점 | v3.34 | 변화 |
| --- | --- | --- | --- |
| `skills/cc/SKILL.md` | 1,142줄 | 824줄 | **-28%** |
| `skills/cp/SKILL.md` | 1,526줄 | 933줄 | **-39%** |
| 합계 | 2,668줄 | 1,757줄 | **-34%** |

분리된 442줄은 `/cd`·`/cps` 에 살아 있다 — 사라진 것이 아니라 **부를 때만 실리게** 됐다. 감사 추적 전문: `docs/rules/harness-rules.md` §6.
### 유지 판정 (검증이 삭제를 기각한 것)

- **Codex 교차검수(Phase 4.5)** — 소유자 지시(2026-08-22): *"반드시 유지해야 하는 것 중 하나는 codex 로 검수를 한번 더 돌리는 것"*, 그리고 *"그 규칙으로 클로드가 못 잡은 버그를 아주 많이 잡았다"*. 감사의 "실행 0건" 은 **Phase 4.5 의 특정 레시피(`codex exec review --output-schema`)** 한정이었고, 실제 codex 호출은 트랜스크립트 3,065개에서 **661건**이다. 작동한 형태는 `/cp` 방식(백그라운드 + `-o` 출력파일 + 폴링 수거)이고, 안 쓰인 형태는 Leader 가 40줄을 손으로 재현해야 하는 동기 호출이었다. 강등이 아니라 **승격 대상**으로 재분류.
- **Phase 1.5 승인 게이트** — `ExitPlanMode` 는 전 트랜스크립트 3,038개에서 0회 호출이고 plan mode 는 사용자가 진입하는 permission mode 라 실행 엔진이 대신 열 수 없다. 대체 수단이 없다.
- **헤드리스 폴백 5곳** — 중복이 아니다. 각 게이트마다 공통 규칙이 공급할 수 없는 정보를 담는다.
- **`Skill invoked:` 감사** — transcript 전수 590회로 가장 많이 쓰이는 살아있는 계약이고, 소유자의 UI 하드룰(`ui-ux-pro-max` 필수)을 강제하는 유일한 수단이다.
- **Phase 7.3 「`/cp done` 제안」(2줄)** — `/cc` → `/cp done` 라이프사이클을 잇는 유일한 문장. 없으면 task 문서가 영구 잔류한다.

---
## [3.33.0] - 2026-08-18

**`/cs` 가 체크아웃된 브랜치 하나만 따라잡고 있었다.** 나머지 로컬 브랜치는 몇 번을 돌려도 뒤처진 채였고, 리포트는 그걸 `변경 없음` 으로 적었다.

소유자 지적(2026-08-18): *"로컬 커밋 따라잡는게 기본적으로 CS에 있어야 하는거 아니야?"* — 맞다. 발단은 `snapholo` 가 `/cs` 를 정상 완주하고도 아무것도 못 받은 것이었다.

진단은 둘이고, 서로를 가리고 있었다:

① **pull 이 `@{u}` 만 봤다** — `@{u}` 는 HEAD 의 upstream이다. 체크아웃 안 된 브랜치는 애초에 후보에 없었다. 실측 2건:

| repo | 체크아웃 | 방치된 로컬 브랜치 |
| --- | --- | --- |
| `Returns_ERP_v20` | `staging` | `main` **194커밋** 뒤 |
| `snapholo` | `docs/` task 브랜치 | `main` **226커밋** 뒤 |

ERP 쪽이 위험한 모양이다 — `staging → main` 승격은 배포 절차인데, 194커밋 낡은 로컬 `main` 위에서 승격하면 사고다.

② **`fetch` 에 `--prune` 이 없었다** — 원격에서 지워진 브랜치의 트래킹 ref 가 영구히 남는다. 그걸 upstream 으로 삼은 로컬 브랜치는 `0/0`, 즉 "최신"으로 보인다. **①의 뒤처짐을 가리는 기전이 정확히 이것이다.** 실측: 8개 repo 39개 누적. 회수 경로는 이미 같은 이유로 자체 `--prune` 을 하고 있었다 — 그 호출은 이제 no-op 이 된다.

### Added (v3.33.0)

- **체크아웃 안 된 로컬 브랜치 따라잡기.** `git fetch <remote> <br>:<br>` — 워킹트리를 건드리지 않고, ff 가 아니면 git 이 거부한다. 조건 3개를 **모두** 만족할 때만 동작한다: ① 같은 **이름**의 원격 브랜치를 추적 ② 고유커밋 0 ③ 실제로 뒤처짐. ①이 없으면 `feat/x → origin/main` 같은 배선(snapholo 에서 실측된 실제 형태)이 base 복제본이 되어버린다. 다른 워크트리가 점유한 브랜치는 git 이 거부하므로 조용히 건너뛴다.
- 테스트 **S11**(다중 브랜치 따라잡기 7단언) · **S12**(prune 3단언). 88 → **98/98 PASS**. 단언은 리포트 문구가 아니라 구조적 사실(ref SHA·체크아웃 브랜치·워킹트리 상태·JSON 버킷)만 본다.

### Changed (v3.33.0)

- `fetch` → `fetch --prune` (PULL 단계).
- HEAD 는 최신인데 다른 로컬 브랜치만 전진한 repo 는 `변경 없음` 이 아니라 **`📥 Pulled`** 로 집계된다. 리포트 항목은 `repo (main +194)` 형태로 어느 브랜치가 몇 커밋 따라잡았는지 적는다.

### Fixed (v3.33.0)

- 위 ①②로 인해 **`/cs` 가 "성공"으로 끝나면서 실제로는 로컬을 낡은 채로 남기던 결함**. `snapholo` 는 `/cs` 완주 후에도 226커밋 뒤처진 `main` 을 그대로 들고 있었고, 매 런 `변경 없음` 으로 보고됐다.

## [3.32.0] - 2026-08-17

### Added (v3.32.0)

### Changed (v3.32.0)

### Fixed (v3.32.0)

## [3.32.0] - 2026-08-17

**`/cp` 가 양식에 맞춰 내용을 버리는 것을 멈춘다.** 계획서의 크기를 결정하는 것은 템플릿이 아니라 조사 결과다.

소유자 진술: *"양식에 너무 얽매여서 해야 할 것들을 너무 줄여서 너무 빼먹는다"*(2026-08-17). 같은 지적이 2026-07-15 에도 있었다(*"조사분 전량 기술, 요약 금지"*).
그때 처방은 산문이었다 — 원칙 0("압축 금지, 완전성이 항상 이긴다", v3.21). **산문은 두 번 졌다.** 진단은 셋이다:
① SKILL.md 에 박힌 리터럴 템플릿이 섹션마다 **불릿 2개·표 1행·대안 1개**를 보여줬다 — 모델은 산문 규칙보다 예시의 *모양*을 따른다.
② 같은 문서에 `Pre-mortem 최대 12건`·`분량은 합격 기준이 아니다` 같은 **셀 수 있는 캡**이 살아 있었다. 캡과 원칙이 붙어 있으면 캡이 이긴다.
③ 결정적으로 — **누락을 잡는 검사가 없었다.** `validatePlanStructure` 는 섹션의 *존재*만 보고, 조사 단계에서 나온 항목이 문서에 실렸는지 대조하는 단계가 어디에도 없었다. 누락의 비용이 0 이라 압축이 무료였다.

### Added (v3.32.0)

- **📋 작업 인벤토리 = 커버리지 원장 (Phase 2.45 신설, 등급 무관 필수).** 문서를 쓰기 **전에** 사용자 요청 원문·Codex 조사(P0.5)·듀얼 합성(P2.4)·암묵적 요구사항·**대화에서 지나가듯 언급된 것**(가장 잘 빠지는 출처)을 전수 수집해 `| # | 작업 항목 | 출처 | 반영 위치 | 상태 |` 표로 남긴다. 각 항목은 **포함(+반영 위치)** 또는 **제외(+사유)** 로 확정된다. 미정 상태로 남길 수 없다.
- **`validatePlanCoverage()` — `/cp` 에서 유일하게 "빠뜨린 것"을 기계가 잡는 검사** (`lib/plan-manager.js`). reject 조건: 인벤토리 부재 / 항목 0건 / 상태 미기재 / **포함인데 반영 위치 공란** / **제외인데 사유 없음**("제외" 한 단어는 사유가 아니다). 칼럼 순서·언어 무관(ko/en 별칭), 이스케이프된 파이프·템플릿 placeholder 행 처리. Phase 5.0 게이트 4.6 과 Deep S7 에 배선.
- **승인 화면에 커버리지 카운트 표시** — `커버리지: 인벤토리 14건 → 포함 11 / 제외 3`. 사용자가 무엇이 빠졌는지 눈으로 보는 유일한 지점이다.
- **레거시 grandfathering** — v3.32 이전 문서(frontmatter `created`/`date`/`plan_id` 날짜 < 2026-08-17)에 인벤토리가 없으면 `missing` 이 아니라 **`warnings`** 로 보고한다. 없으면 `/cc` 실행 진입 게이트가 **진행 중인 계획을 실행 거부**한다 — 그 문서들의 조사는 이미 끝나서 원장을 소급 작성할 수 없다. v3.4·v3.25 골격 변경 때와 같은 판단(레거시=advisory, 신규=하드). **날짜를 못 읽으면 현행 취급** — 출처 불명이 면제를 사지 않는다. 반환값에 `warnings` 추가(additive, 기존 `valid`/`missing` 소비자 불변).
- **테스트 신설** (`lib/plan-coverage.test.js`) — 25단언. 침묵 누락 케이스(포함인데 위치 공란), 사유 없는 제외, 칼럼 재배열, 영문 원장, placeholder 행 스킵, 실패해도 카운트가 살아남는지, grandfathering 경계(cutoff 당일=현행·날짜 없음=현행·다른 섹션엔 미적용), **리포의 실제 진행 중 계획 문서가 게이트에 막히지 않는지**까지.

### Changed (v3.32.0)

- **원칙 0-A 신설 — "템플릿은 크기 예시가 아니라 섹션 계약이다."** 예시의 항목 수를 따라하지 마라(리스크 9개면 9행, 대안 4개면 4개, 단계 23개면 23개). **섹션 목록은 최소집합이지 상한이 아니다** — 작업이 요구하는 주제가 템플릿·부록표에 없으면 **새 `##` 섹션을 만들어 쓴다.** 자리가 없다는 이유로 내용을 버리는 것이 바로 그 실패 모드다.
- **템플릿 반복 섹션마다 anti-exemplar 앵커 주입** — 🎯 What·🚫 DO NOT CHANGE·Plan A 단계·🔀 검토된 대안·⚠️ 리스크 레지스터·✅ 검증 표 6곳에 "행 수는 조사 결과가 정한다, 예시 개수를 따라하지 마라" 주석.
- **필수 본문 7 → 8** (📋 작업 인벤토리 추가) + **부록표에 열린 행 추가** — "표에 없는 주제 → 이 작업이 요구하면 새 섹션을 만든다". 부록표는 닫힌 목록이 아니라 자주 나오는 주제의 체크리스트다.
- **Deep Constitution 4조(Body-Adaptive) 확장** — 섹션을 *빼는* 권한만이 아니라 *더하는* 권한임을 명시.
- `REQUIRED_SECTIONS` 에 `Inventory` 추가 — **어떤 등급도 면제하지 않는다.** 누락은 fast 계획에서 deep 계획만큼 일어나고, 오히려 압축 압력은 fast 가 가장 세다.

### Fixed (v3.32.0)

- **`Pre-mortem 최대 12건` 캡 제거 — 13번째 리스크를 조용히 버리던 조항.** 캡은 **항목당 표현 길이**에 걸리는 것이지 항목 수가 아니다. 20건 나왔으면 20줄이고, 12건을 넘으면 자르지 말고 위험도 순 정렬로 적는다.
- **"분량은 합격 기준이 아니다" 를 양방향으로 명시.** 이 문장은 *길다고 통과시키지 마라*는 뜻인데 *짧게 쓰라*로 읽혀 내용을 쳐내는 근거가 됐다 — v3.21~v3.31 의 실제 실패 모드다. 판정은 분량이 아니라 인벤토리 커버리지가 한다.
- **HTML 슬라이드 6장 캡이 md 본문을 자르는 근거로 쓰이던 것 차단.** 캡은 파생 뷰(HTML)에만 걸린다. md 가 6슬라이드에 안 들어가면 슬라이드를 늘리지 md 를 자르지 않는다 — **md 가 SoT, HTML 은 파생.**
- **CRLF 문서에서 frontmatter 파싱이 실패하던 것** (grandfathering 검증 중 발견) — `^---\n` 은 Windows 체크아웃(CRLF)의 `---\r\n` 에 안 맞아 **모든 레거시 문서를 "현행" 으로 오판**했다. 실측: 리포의 진행 중 계획 3건 전부 오판 → 실행 차단될 뻔했다. `\r?\n` 으로 교정 + 커버리지 파서는 입력을 LF 로 정규화. CRLF 회귀 테스트 추가.
- **레거시 날짜를 `date:` 에서도 읽는다** — deep 등급 계획서는 `created:`/`plan_id:` 대신 `date:` 를 쓴다(실측: `2026-08-08-multimachine-identity-architecture.md`). 두 필드만 보면 deep 계획서가 통째로 grandfathering 밖으로 떨어진다.

### 알려진 잔여 (v3.32.0)

- `generatePlanContent()` / `templates/plan.template.md` 는 **런타임 호출자 0** 인 deprecated 경로이고(`CLAUDE.md` 가 "AI reference only" 로 명시), v3.25 필수 섹션 6개(비목표·Why·대안·DO NOT CHANGE·미해결 질문 등)가 아직 빠져 있는 **기존 드리프트**다. 이번엔 참조 템플릿이 새 게이트와 모순되지 않도록 인벤토리 섹션만 반영했다. 나머지 드리프트 해소는 별도 작업 — 이번 범위 밖.

## [3.31.0] - 2026-08-15

**`/cs` 가 미러가 된다 — 런이 끝나면 클라우드가 곧 최신이다.** PR 은 기록도 게이트도 아니고, 이제 배포 게이트 레포에서만 쓰는 예외 경로다.
계획: `docs/tasks/2026-08-14-cs-mirror-invariant.md`.

근거는 소유자의 목적 진술이다 — *"병합을 하던 뭘 하던 그건 모르겠고, 깔끔하게 클라우드에 올려놓고 다른 컴에서 그대로 받아 작업"*(2026-08-14).
그 목적에 비추면 PR 의식(儀式)은 **실패 지점마다 잔여물을 만드는 구조**였고, 그 잔여물을 회수하는 런은 없었다. 실측: 열린 자동 PR 6건(auto-sync 3 + agent 3, 13~28일 방치) + 병합이 끝났는데 남은 브랜치 14개(당일 수동 정리).
base 밖에 있는 커밋은 다른 머신에 **도달하지 않으므로**, 잔여물 방치는 그 자체가 동기화 실패다.

### Breaking (v3.31.0)

- **기본 경로가 PR-and-merge → 미러(base 직push)로 바뀌었다.** dirty·ahead 는 base 브랜치에 커밋되어 그대로 push 된다. `sync/` 브랜치도 PR 도 만들지 않고 `gh` 도 필요 없다. push 는 **ff 전제이고 force 계열을 쓰지 않는다** — 다른 머신이 먼저 올렸으면 거부되고, 로컬 커밋은 그대로 남아 다음 런이 재시도한다(자기치유).
- **`LENS_SYNC_PR` 의 의미가 반전됐다.** 기본값 `1`(PR 모드) + `0`(탈출구) → **기본값 `0`(미러)** 이고 **`LENS_SYNC_PR=1` 이 레거시 PR-and-merge opt-in** 이다. 옛 설정을 export 해 둔 환경은 조용히 옛 동작을 유지한다(의도된 존중) — `sync/` 브랜치가 계속 생기면 이 변수를 먼저 확인한다. `LENS_SYNC_AUTO_MERGE` 는 **레거시 경로에만** 유효하다(미러에는 열어 둘 PR 이 없다).
- **성공(✅)의 정의가 바뀌었다.** "명령이 돌았다" 가 아니라 **불변식**이다 — `로컬 base == origin/base` ∧ `dirty 0` ∧ `열린 sync PR 0`. 미충족은 성공으로 세지 않고 사유 버킷(`❌ 실패` / `🔒 정책 보류` / `⏸️ task 브랜치`)으로 간다. 보고 숫자가 작아 보일 수 있는데, 그것이 실제 상태다.

### Added (v3.31.0)

- **reconcile — 자기 잔여물 회수 단계.** 매 실행에서 ① 열린 `sync/` PR 을 병합 + head 삭제(`gh pr list/merge --repo` 로 레포 고정 — 고정하지 않으면 gh 가 제 기본 레포를 골라 **남의 PR 을 "성공" 으로 돌려준다**) ② PR 이 없는 원격 `sync/*` 는 `merge-base --is-ancestor` → `git cherry` **2단 병합 증명을 통과한 것만** `--force-with-lease` 이중(브랜치+base) atomic push 로 삭제한다. **미증명·미머지는 절대 삭제하지 않고**(`docs/rules/branch-lifecycle.md` §3.2), lease 거부는 보류로 남겨 다음 런이 재판정한다. 회수 범위는 `sync/` 뿐 — 다른 접두사는 계속 `prune_branches.py` 와 사람의 몫이다.
- **`syncPolicy` 설정 키** (`lens.config.json`). `"pr-manual"` 인 레포는 **미러 금지** — PR 생성까지만 하고 머지는 사람이 한다. 초기값은 `Returns_ERP_v20` 하나이고, 이유는 `staging` 머지가 곧 배포이기 때문이다(§1.2). **하드가드 이중화**: config 파일이 없거나 파싱에 실패해도 브랜치·upstream 이름이 `staging` 이면 `pr-manual` 로 강제된다. 설정 파일 하나가 배포 사고와 도구 사이의 유일한 방벽이 되지 않게 한다.
- **task 브랜치 가드가 스크립트로 들어왔다.** `feat/ fix/ ops/ docs/ agent/ claude/ codex/ task/ feature/ backup/` 체크아웃이면 commit·push·회수를 전부 건너뛰고 `⏸️ task 브랜치` 로 보고한다(ff pull 은 수행). 지금까지 이 가드는 SKILL.md 산문(에이전트 지시)에만 있어서 **스크립트를 직접 돌리거나 cron 에 걸면 사라졌다.**
- **base 밖 원격 브랜치를 나이와 함께 보고.** 레포별로 base 가 아닌 원격 브랜치를 마지막 커밋 나이와 함께 나열하고 7일 초과는 `⚠️ N일째 base 밖` 을 붙인다. 기존 "원격 브랜치 5개 초과" 카운트 경고(에이전트가 `ls-remote` 로 수동 수행)를 대체한다 — 개수는 방치를 못 가리키지만 나이는 가리킨다. fetch 된 ref 만 읽으므로 네트워크 왕복이 늘지 않는다.
- **`--json` 에 `reclaimed`·`task_branch`·`policy_hold` 추가** — additive 로만. 기존 키와 순서는 불변이다.
- **시나리오 테스트 신설** (`tests/test_git_sync.sh`) — 이 영역의 테스트는 0개였다. 로컬 bare 원격 fixture + `gh` 스텁으로 10계열 88단언: 미러 push / task 브랜치 skip / `pr-manual` 정책 / reconcile 회수·미증명 보존 / 머지 실패 시 로컬 보존 / `--json` 유효성 + 리뷰 보강분(gh 조회실패 fail-closed / split remote / PR base 자격 / merge queue). 변이 테스트로 각 단언의 회귀 탐지력을 실증.

### Fixed (v3.31.0)

- **머지 실패가 `pushed` 로 집계되고 있었다.** 레거시 PR 경로에서 `gh pr merge` 가 실패해도 `else` 가 없어 오류가 세팅되지 않았고, 그 레포는 `📤 Pushed` 에 그대로 들어갔다. **겉보기 "성공 32/32" 뒤에 미병합이 숨는 경로**였다. 이제 `PR #N 병합 실패 — 수동 확인 필요` 로 실패 처리한다(변경은 sync 브랜치와 원격 PR 에 보존).
- **미병합인데 `reset --hard` 가 돌던 유실 기전 제거.** 커밋은 `sync/` 브랜치에 있으므로 `checkout <base>` 만으로 워킹트리에서 빠지는데, 그 뒤 무조건 `reset --hard origin/<base>` 가 실행돼 **로컬에서 변경이 사라진 것처럼 보였다**(2026-08-02 라이브 메모리 17개 소실과 같은 기전). 이제 `reset` 은 **머지가 확인됐을 때만** 실행된다. 미러 경로에는 `reset` 자체가 없다.
- **`--json` 이 무효 JSON 2줄을 뱉었다.** `printf` 포맷의 `%s` 개수보다 인자가 하나 많아(stray `\n`) 포맷이 재사용되면서 출력이 두 줄로 갈라졌다 — 마지막 줄을 파싱하는 소비자가 깨진다. 인자 수를 맞춰 **마지막 stdout 한 줄이 항상 유효 JSON** 임을 보장한다(`python -m json.tool` 로 검증).
- **`for-each-ref` 의 `*` 가 슬래시를 넘지 않는다.** 비-base 브랜치 나열에서 glob 패턴을 쓰면 `sync/x` 같은 중첩 이름이 통째로 빠진다(실측). 패턴 대신 **prefix** 로 조회해 하위 전부를 잡는다.

### Changed (v3.31.0)

- **`skills/cs/SKILL.md` 전면 개정** — 목적 서술을 "PR 은 기록" 에서 "미러가 목적" 으로 바꾸고, 미러·reconcile·불변식·`syncPolicy`·나이 보고 절을 신설했다. `fail-closed — 직접 push 로 우회하지 않음` 류 조항은 **레거시 opt-in 절 안으로 이동**했다(그 경로에서는 여전히 유효하다 — `pr-manual` 레포에서 우회는 곧 배포다).
- **`docs/rules/branch-lifecycle.md`** — §2 스윕 행과 §3.2(`sync/` 예외)를 실동작에 맞췄고(예외가 남은 이유는 이제 **배포 게이트 하나뿐**이다), reconcile 이 §5 병합 증명·§7.1 atomic lease 계약을 그대로 따른다는 것을 명시했다. **§8 신설 — "PR 보장" 전제가 v3.25 도입 → v3.27 자동머지 복원 → v3.31 철회로 세 번 뒤집힌 경위를 근거와 함께 규칙 옆에 남겼다.** 같은 반전을 네 번째로 반복하지 않기 위한 기록이다. §7.1 계약 본문은 무수정.

## [3.30.0] - 2026-08-08

**미릴리즈 18커밋 정리 릴리즈.** 2주간 `feat/branch-lifecycle` 에 갇혀 있던 브랜치 생명주기 작업(Codex 12차 리뷰)을 v3.29.0 위로 병합하고, 한국어 Windows 에서 `/cu` 의 winget 소스가 통째로 누락되던 조용한 실패를 고쳤다.

### Added (v3.30.0)

- **브랜치 생명주기를 작업 생명주기에 붙였다** (`bbbb5c8` 외 12커밋). task 브랜치의 생성·base 자격 판정·병합·삭제를 작업 상태와 연동한다. Codex 교차 리뷰 12회를 거치며 P1 26건·P2 30건을 수정했다 — base lease 경쟁, `gh` 무한 정지, 봉투 판별 무효, split remote 삭제, 금지 접두사 브랜치가 base 로 판정되던 구멍 등.
- **`tests/fixtures/winget-ko-header.txt`** — 한국어 로케일 `winget upgrade` 실제 캡처. 손으로 친 픽스처는 통과하는데 실제 출력에서 깨지는 사고를 막기 위해 실캡처만 쓴다.
- **로케일 회귀 테스트 3건** (`scripts/cu.test.py`) — 한국어 헤더 파싱 / CJK 컬럼 경계 미시프트 / Id 별칭 부분매치 금지. 스위트 71/71.

### Changed (v3.30.0)

- **진행보고 주기 5분 → 2분 복원.** v3.29.0 이 5분으로 완화했으나 사용자 전역 지침(`~/.claude/CLAUDE.md`)이 "2분 주기로 보고한다" 이므로 그 지시에 대한 회귀였다. **수행 주체는 v3.29.0 그대로 Leader 본체** — Monitor 에이전트는 폐지 상태를 유지한다. 두 축(누가 / 얼마나 자주)은 독립이다.
- **`harness-rules.md` 절 번호 재배치** — 병합 과정에서 양쪽 브랜치가 서로 다른 `§4.5` 를 신설한 충돌을 해소했다. §4.5(Rule 1 ↔ 되묻기)·§4.6(Monitor 폐지)은 유지, 백그라운드 spawn 계측 규약을 **§4.7** 로 옮기고 상호참조 5곳을 갱신했다.

### Fixed (v3.30.0)

- **`/cu` 의 winget 소스가 한국어 Windows 에서 통째로 빠졌다** — 21건 대기 중인데 0건으로 보고하고 사용자에게는 "다 최신" 으로 보였다. 원인이 둘이다.
  1. `_winget_header_cols` 가 영문 라벨(`Id`/`Version`/`Available`/`Source`)만 정규식으로 찾았다. 한국어 헤더는 `이름 / 장치 ID / 버전 / 사용 가능 / 원본`. 헤더 감지 게이트(`if "Id" in line and ...`)도 같은 영문 전용 조건이었다.
  2. **같이 고쳐야 했던 것** — 컬럼 위치를 *문자 인덱스* 로 반환했는데 소비자 `_cell_to_index()` 는 *표시 폭* 을 받는다. ASCII 헤더는 둘이 같아 우연히 맞았지만 CJK 헤더에서는 경계가 왼쪽으로 밀린다. 1번만 고쳤으면 헤더는 인식하되 값이 어긋난다.
  - 수정: `WINGET_HEADER_ALIASES`(⚠️ **별칭은 구체적인 것부터** — `장치 ID` 를 `ID` 보다 먼저 두지 않으면 컬럼 시작이 `장치` 가 아니라 `ID` 로 잡힌다) + `_find_header_label()` 이 표시 폭 오프셋 반환 + `_looks_like_winget_header()` 게이트.
  - 무회귀 확인: 기존 픽스처 `winget-upgrade` 19행 · `winget-cjk-rows` 4행 그대로.

## [3.29.0] - 2026-08-07

**하네스 감축 — 네이티브가 흡수한 규율을 걷어낸다.** LLM 세대가 올라가면서 Lens 가 대신 강제하던 규율이 Claude Code 하네스 안으로 들어왔다. 흡수된 규칙을 스킬 본문에 그대로 두면 토큰만 쓰는 게 아니라 **호스트가 한 번 말하는 것을 Lens 가 열두 번 반복해 가중치를 왜곡**한다. 라이브 세션(2.1.222)의 시스템 프롬프트·도구 설명과 문장 단위로 대조해 중복분을 제거했다. 판정 근거·걷어낸 것 전량: `docs/rules/harness-rules.md` §5, 감사 리포트: `docs/history/2026-08-07-harness-thinning-audit.md`.

### Removed (v3.29.0) — BREAKING

- **`/c` 스킬 폐지** (777줄). 순차 단일 워커 + 승인 + Supervisor + QA 는 지금 하네스 본체가 TodoWrite 로 기본 수행한다. 본문의 상당량이 `/cc` 와 동일 텍스트였다. 병렬 실행은 `/cc`, 계획은 `/cp`.
- **`/ccp` 스킬 폐지** (228줄). 적대적 다중검증·완결성 비평·판정 게이트는 네이티브 Workflow 도구의 Quality patterns 과 **항목명까지 1:1** 이고, `claude ultrareview`(클라우드 멀티에이전트 리뷰)·`/code-review`·`/security-review` 가 리뷰 축을 덮는다. "실제 실행으로 작동 증명"은 `/cc` Phase 6 QA 가 계속 수행한다.
- **전담 Monitor 에이전트 폐지.** `/c`·`/cc` 가 매 실행마다 강제 배포하던 haiku 폴링 서브에이전트를 없앴다. 하네스가 백그라운드 작업 완료 시 본체를 자동 재호출하므로 폴링은 낭비이고, `ScheduleWakeup` 도구 설명이 이 패턴을 명시적으로 금지한다(*"polling is wasted"*). **진행보고 의무(§4.4)는 그대로** — 수행 주체만 서브에이전트에서 Leader 본체로 옮겼다. 외부 프로세스 감시가 필요하면 네이티브 `Monitor` 도구를 쓴다.
- **SessionStart 컨텍스트 주입 축소** — 스킬 인벤토리 표·Auto-Recommendation 규칙·Quick Commands·Lens Suggestion Line 제거. 호스트가 이미 전체 스킬 목록을 더 나은 설명으로 제공한다. 훅 출력 **4,804B → 603B**(주입 컨텍스트 147자). 남는 것은 호스트가 알 수 없는 것뿐 — 세션 메모리·플랜 히스토리·`/crv` staleness 알림.
- **키워드 추천기 제거** — `lib/keyword-matcher.js`·`lib/plugin-registry.js`·`.lens-cache.json` 삭제. 네이티브 Skills auto-discovery 가 의미 기반으로 라우팅하고, `KNOWN_PLUGINS` 는 v3.13 부터 빈 배열이었다.
- **죽은 설정 키 4개 제거** — `autoRecommend`·`showReport`·`minMatchScore`·`customKeywords`. 전부 위 추천기 전용이었다.

### Changed (v3.29.0)

- **오케스트레이션 규율 6항목 삭제** (`/cc` Phase 3.0) — pipeline 기본/barrier 예외·위임 후 중복 금지·결과 릴레이·SendMessage 재사용·하이브리드 스카우팅·규모 스케일링. 전부 Agent·Workflow 도구 설명에 문장 단위로 존재한다. `/cc` 고유분(Leader 의 결과 재서술 의무, fan-out 전 인라인 정찰)만 남겼다.
- **"침묵은 성공이 아니다" 프롬프트 삭제** — 네이티브 `Monitor` 도구 설명의 `Coverage — silence is not success` 절이 자문 문장까지 동일하게 강제한다.
- **워커 "작업 규율" 8줄 → Leader 향 보고 계약 2줄.** 정직 보고·완료 판정·되돌리기 확인은 시스템 프롬프트가 강제한다. 남긴 둘은 하네스가 알 수 없는 것 — "당신의 최종 메시지는 Leader 만 읽는다"(파이프라인 구조)와 "멈추면 병렬 전체가 블로킹된다"(비용 구조).
- **Karpathy 4규칙 전문 복붙 12곳 → 1곳.** `~/.claude/CLAUDE.md` 가 매 세션 자동 로드되므로 스킬 본문 복제는 순수 중복이었다. 유일하게 남긴 사본은 `/cc` **워커 dispatch 프롬프트** — 서브에이전트는 사용자 전역 지침을 읽지 않는다.
- **`harness-rules.md` 전면 개정** — §2 인벤토리에 `[네이티브]`/`[Lens]` 표시 도입, §C·§D 를 "네이티브 위치 색인"으로 전환, **§4.5**(Karpathy Rule 1 ↔ 하네스 되묻기 정책 충돌 심사) · **§4.6**(Monitor 폐지 근거) · **§5**(걷어낸 것 전량 추적표) 신설.
- **§1 additive-only 예외 3개 → 2개.** 폐지한 예외 3("자주 위반되는 규칙의 3중 반복")은 판정 기준이 없어 어떤 규칙이든 3번 복붙할 명분으로 쓰이던 만능 우회로였다. 남은 예외 1(워커 디스패치)도 **전제가 실측된 적 없음**을 명시했다 — "서브에이전트에서 하네스 준수가 약해진다"는 근거가 저장소 어디에도 없다.
- **`capability-assumptions.json`** — `native-work-discipline`·`native-code-review` 행 신설(13행), `acted_v3.29` 필드 도입, `last_full_audit` 2026-06-05 → 2026-08-07. **`native-todowrite-background` 행은 2026-06-06 에 이미 "Monitor 에이전트는 순수 오버헤드"로 판정해 두었으나 조치가 v3.29 까지 밀려 있었다** — 판정과 코드 사이의 지연이 이 레지스트리의 최대 실패 모드임을 행에 기록했다.
- **`/cc` Phase 1.3** 스킬 매칭 SoT 를 Lens 훅 주입 표 → 호스트 시스템 프롬프트의 스킬 목록으로 변경.
- **`scripts/bump-version.sh`** 12파일 → 9파일. 삭제된 `skills/c`·`skills/ccp` 제거, 그리고 **v3.25 에 삭제된 `skills/cpp/` 가 검증 목록에만 유령으로 남아 있던 것** 정리.
- 문서 동기화: `CLAUDE.md`(스킬표·훅표·lib표·폴더구조·설정표) · `README.md` · `docs/START_HERE.md` · `docs/rules/release-guide.md`(13→11파일) · `documentation-guide.md` · `publishing-guide.md`.

### Fixed (v3.29.0)

- **슬래시 명령 OVERRIDE 가 v3.13 이후 한 번도 실행되지 않았다.** `scripts/user-prompt-handler.js` 는 `autoRecommend === false` 일 때 **1번째 분기에서 즉시 반환**했는데, 그 아래에 사용자가 `/cp` 라고 쳤을 때 되묻지 않고 즉시 Skill 도구를 호출하게 하는 OVERRIDE 가 있었다. `autoRecommend` 는 v3.13 부터 기본 `false`. 핸들러를 OVERRIDE 전용으로 재작성하며 복구했고 `/cp deep …`·`/cc`·일반 문장 3케이스로 실측 확인했다.


## [3.28.0] - 2026-08-05

`/cs` 가 "워크스페이스 전체"라고 말하면서 실제로는 일부만 돌고 있었다. 세 구멍을 막는다.

근거: v3.27.0 검증 중 Mac Mini 를 훑다가 드러났다. 셋 다 **도구가 조용히 덜 하고 있던** 종류다 —
에러가 아니라 침묵이라 눈치채기 어려웠다.

### Fixed (v3.28.0)

- **스캔 루트가 홈 직하 repo 를 통째로 놓쳤다.** 루트 후보가 `Documents/Git`·`projects`·`git` 뿐이라
  홈 바로 밑에 둔 repo 는 어느 루트에도 안 걸렸다. 실측: Mac Mini 의 `livevil-setting`·`livevil-research`·
  `namane-mkt`·`creeta-homepage` 4개가 여기 해당해 **36개 중 32개만 동기화**되고 있었다. 하필 그중
  `livevil-setting` 이 **Claude 파일 메모리가 사는 repo** 라, `/cs` 만 쳐서는 메모리가 영원히 안 올라갔다.
  → `$HOME` 을 루트에 추가. 수집 루프가 `.git` 있는 1레벨만 담고 device:inode 로 dedup 하므로
  기존 루트와 겹쳐도 중복되지 않는다.
- **없어진 원격을 매번 "실패"로 쌓았다.** GitHub 에서 삭제·이름변경된 repo 는 `Repository not found` 로
  fetch 가 죽는데 이것이 진짜 실패와 같은 칸에 들어갔다. 실측: Mac Mini 36개 중 **13개**가 이 상태여서
  정작 봐야 할 diverged 1건이 노이즈에 묻혔고, 매 실행마다 13번을 헛되이 재시도했다.
  → `⚠️ 원격 없음` 으로 분리 보고 + 해당 repo 는 이후 단계 건너뜀. `--json` 에 `missing_remote` 추가.

### Changed (v3.28.0)

- **SessionStart 자동 pull 에 최소 간격 가드.** 이 훅은 대화형 세션만이 아니라 **헤드리스 `claude -p`
  에도 붙는다** — 실측으로 호출 1회에 `sessionCount` 가 +1 되고 Mac Mini 누적이 **20,027회**였다.
  자동화가 도는 서버에서 켜면 파이프라인 실행마다 repo 수십 개를 fetch 하게 되어 사실상 켤 수 없는
  기능이었다. 세션 종류를 환경 스니핑으로 추측하는 대신(하네스 버전에 쉽게 깨진다) **마지막 pull 이후
  경과 시간**으로 자른다 — 대화형에서 창을 여러 개 열 때의 중복 fetch 도 함께 사라진다.
  기본 30분, `LENS_SYNC_PULL_INTERVAL_MIN` 으로 조정(`0` 이면 가드 해제). 스탬프는
  `~/.claude/lens/.last-auto-pull`.
  ⚠️ 무인 서버는 여전히 스케줄러가 답이다 — 대화형 세션이 없으면 이 훅은 트리거 자체가 안 걸린다.
- v3.25 시절 주석("병합은 사람이 한다") 잔재를 v3.27 현행(같은 실행에서 병합)으로 정정.

## [3.27.0] - 2026-08-05

`/cs` 가 다시 "동기화 도구"가 된다 — PR 은 기록이지 통과해야 하는 게이트가 아니다.

근거: v3.25.0 이 도입한 PR-only 흐름이 **1순위 목적(전 레포 GitHub 동기화)을 막고 있었다.** 병합 전까지 변경은
로컬 워킹트리에도, 다른 머신에도 없다 — 실측으로 라이브 메모리가 두 번 사라졌고(2026-08-02 17개 · 2026-08-04),
7월부터 PR 3건이 열린 채 방치돼 Mac Mini 가 **26커밋 뒤처졌다.**

원인은 목적의 전도였다. v3.25.0 계획 당시 **사용자 선택은 "PR + 자동 머지"**(= PR 을 기록으로 쓰기)였는데,
Codex 협의에서 *"auto-merge 가 즉시 실행되면 PR 은 검토 단계가 아니라 기록용 포장"* 이라는 반박이 채택돼
자동 머지가 비목표로 잘려나갔다. 그러나 **"기록용 포장"은 결함이 아니라 이 도구가 원한 것 그 자체였다** —
`/cs` 는 코드 리뷰 도구가 아니라 여러 머신을 맞추는 동기화 도구다.

### Changed (v3.27.0)

- **`/cs` PR-only → PR-and-merge.** PR 을 만든 뒤 같은 실행 안에서 `gh pr merge --merge --delete-branch` 로
  병합한다. 병합이 거부되면(브랜치 보호·필수 체크·충돌) PR 을 열어둔 채 `미병합` 으로 보고한다 — 기존 동작.
- **되감기 해소.** 커밋은 sync 브랜치에 있으므로 `checkout <base>` 만으로 변경이 워킹트리에서 빠진다.
  되감기의 원인은 `reset --hard` 가 아니라 **base 가 커밋을 못 받는 것**이었다. 병합 후 `fetch` 를 거쳐
  base 를 원격 기준으로 맞추면 방금 올린 변경이 로컬에 그대로 남는다.
- SKILL.md 의 "Merging is left to a human" 조항 폐기. 대신 실패 시 사람이 마무리하는 경로를 명시.

### Added (v3.27.0)

- **`LENS_SYNC_AUTO_MERGE=0`** — PR 을 검토 게이트로 쓰고 싶을 때 한 번만 열어두는 탈출구.
  기존 `LENS_SYNC_PR=0`(PR 자체를 건너뛰고 base 직push)은 그대로 유지.

## [3.26.0] - 2026-07-30

`/cu` 고도화 — 아는 도구 3개 확인기에서 이 머신의 업데이트 관제로. 무확인 자동 실행 + 3단 위험도.
계획: `docs/tasks/2026-07-30-cu-multi-source-autoupdate.md`.

근거: 실측으로 `/cu` 가 **업데이트 대기 25건 중 0건을 보고**하고 있었다 — winget 설치 143개 중 19개, npm 글로벌 8개 중 6개가 낡은 채였고 VS Code 확장 40여 개는 존재조차 목록에 없었다. 못 찾은 게 아니라 **찾지 않았다**: `cu.py` 가 도구 이름을 손으로 적어둔 함수 3개(claude·codex·gh)를 부르는 구조라 목록에 없는 도구는 영원히 안 보였다. 여기에 플러그인 버전 표시 **오탐 2건**(agentmemory·insane-search — 최신인데 "업데이트 있음")까지 겹쳐 표 전체가 신뢰를 잃은 상태였다.

### Breaking (v3.26.0)

- **`/cu` 가 더 이상 묻지 않는다.** 매 실행마다 뜨던 `AskUserQuestion` multi-select 게이트를 제거하고, `auto` 등급 항목을 **확인 없이 즉시 실행**한다. 업데이트가 있다는 걸 알고 `/cu` 를 친 사용자에게 다시 목록을 띄워 클릭을 요구하는 것은 절차만 늘리는 일이었다. 보기만 하려면 `/cu scan`.
- **3모드**: `/cu`(auto 전량) / `/cu all`(auto+hold) / `/cu scan`(스캔만).
- **`cli:codex`·`cli:gh` 전용 스캐너 제거** — codex 는 `npm-global` 이, gh 는 `winget` 이 자동으로 잡는다. `cli-special` 에 남는 것은 `cli:claude`(전용 `claude update` 경로)와 `plugin:lens@CreetaCorp`(`/lens-upgrade` 위임) 2개뿐.
- **스캔 출력이 배열 → 객체**: `{"items": [...], "source_errors": [...]}`. 항목에 `source`·`risk`·`hold_reason` 추가.

### Added (v3.26.0)

- **소스 단위 스캐너 7종** — winget / npm-global / vscode-ext / claude-plugin / cli-special / pip-global / brew(macOS). 패키지 매니저가 자기 목록을 열거하므로 **새 도구를 깔면 코드 수정 없이 목록에 들어온다**. 없는 소스는 조용히 빠진다(per-machine 원칙 유지).
- **3단 위험도** — `auto`(무확인 실행) / `hold`(`/cu all` 로만) / `never`(`/cu all` 로도 안 됨). `never` 는 데이터 디렉터리 보유 SW(PostgreSQL·MySQL·MongoDB·Redis)·드라이버·winget 자신·pip 글로벌. **`/cu all` 오타 한 번으로 DB 마이그레이션이 일어나면 되돌릴 수 없다** — 그래서 `all` 아래 층을 뒀다(Pre-mortem P1).
- **`never` 를 실행 경계에서 코드로 강제** — `never_reason()` + `cmd_upgrade` 진입부 게이트. `cu.sh upgrade winget:PostgreSQL.PostgreSQL.18` 을 직접 호출해도 실행 없이 exit 3 으로 거부한다. 분류기와 같은 정책 상수를 쓰는지 검사하는 단정까지 둬서 두 정책이 갈라지면 테스트가 잡는다.
- **사전 스냅샷** — `scan --snapshot` 이 `~/.claude/lens/cu-last-scan.json` 에 실행 전 상태를 남긴다. 무확인 실행에서 "무엇이 어떤 버전에서 갔는지"를 사후에 재구성할 유일한 근거. 쓰기 실패는 경고가 아니라 **실패(exit 1)** — 감사 기록 없이 업그레이드가 진행되면 안 된다.
- **승격 필요 항목 일괄 명령** — 비승격 셸에서는 위험해서가 아니라 *권한 때문에* 막히는 항목이 다수다(이 머신 실측 6건). winget 은 `--id` 중복을 거부하므로(exit 2) PowerShell `foreach` 루프 한 줄로 제시한다.
- **테스트 68개** (`scripts/cu.test.py`, 신규) — 레포 관행(`lib/install-sync.test.js`)대로 의존성 없는 단독 실행. fixture 는 **실제 출력 캡처만** 사용한다(손으로 쓰면 컬럼 폭이 실물과 어긋나 "테스트는 통과하는데 파서는 깨지는" 최악의 조합이 된다).

### Fixed (v3.26.0)

- **플러그인 버전 오탐 2건** — 대부분의 마켓플레이스 manifest 에 `version` 필드가 없어 fallback 으로 저장소 HEAD SHA 를 "최신"으로 잡고, 이를 설치된 semver 와 비교했다. **성질이 다른 두 값이라 항상 불일치 = 무조건 "업데이트 있음"**. 해석 순서에 **마켓 클론의 `<source>/.claude-plugin/plugin.json`** 을 추가하고(핵심 수정), `compare_versions` 한 곳에 **형태 불일치 → `None`** 가드를 뒀다. agentmemory `0.9.28→0.9.28 False`, insane-search `0.13.0→0.13.0 False`.
- **"버전 모름" 플러그인 2건** — 레지스트리 `version` 이 `'unknown'` 이면 `gitCommitSha` 로 대체. context7·playwright 가 SHA 대 SHA 비교로 정상 판정된다.
- **winget 실패가 소스를 조용히 삭제** — `if rc != 0 and not out:` 이라 winget 이 비정상 종료하면서 stdout 에 진단문을 쓰면 성공으로 통과하고, 파싱할 표가 없어 결과가 빈 목록이 됐다 → 사용자에게는 "winget 최신". 판정 기준을 "stdout 유무"에서 **"행을 실제로 파싱했는가"** 로 교체.
- **winget "올릴 것 없음"을 실패로 오분류** — winget 은 정상 상태에서도 0 이 아닌 코드로 끝낸다. **HRESULT 함정**: Python `subprocess` 는 32비트 원값(`0x8A15002B`=2316632107)을 받지만 셸은 하위 1바이트(43)만 보여준다 — 셸에서 잰 값을 상수로 쓰면 Python 경로에서 하나도 안 맞는다. 양쪽 표현을 모두 인정하고, winget 원시 코드를 **종료코드 규약(0/1/2/3)으로 사상**해 해석 불가한 값(43·59·2316632107)이 새어 나가지 않게 했다.
- **소스 일시 장애로 그날 갱신이 통째로 날아감** — msstore REST API 오류(`0x8A15003B`)로 winget 5건이 전부 실패했고, 같은 명령 재시도로 통과했다. 재시도 1회 추가.
- **비영어 로케일에서 0건이 조용히 나옴** — 헤더/요약줄 탐지가 영어 컬럼명 전용. 헤더 미발견을 `source_errors` 로 승격.
- **CJK 패키지명 파싱** — winget 은 표시 폭으로 컬럼을 정렬하므로 한글 이름 행은 문자 인덱스가 어긋난다. 이 머신 출력에 실제로 한글 패키지명이 있어(`AVC 인코더 비디오 확장`) 실캡처로 표시폭 보정을 검증했다.
- **`upgrade_targets` fail-open** — `mode != "default"` 였으므로 오타·빈 문자열 등 미지의 값이 전부 `hold`(런타임·시스템 구성요소)를 해제했다. 화이트리스트로 반전 — 판단 불가는 보수적으로.
- **최신 항목까지 매번 재설치** — 스캔은 최신 여부와 무관하게 설치된 플러그인·CLI 를 전부 내보내므로, `risk` 만 보고 실행하면 무관한 항목 하나가 낡을 때 최신 플러그인 6건 + `cli:claude` 가 no-op 재설치됐다. `needs_update is False` 제외(단 `aggregate` 항목은 예외 — VS Code 일괄 갱신은 최신 조회 수단이 없어 항상 `null` 이지만 실행이 의도된 동작).
- **`/cu scan` 이 실제로 업그레이드를 실행** — 절차가 3모드 공용인데 scan 에서 멈추는 분기가 없었다.
- **소스 실패 시 "모두 최신"으로 종료** — 소스가 타임아웃했는데 나머지가 최신이면 `source_errors` 보고 전에 끝났다. 진실의 정반대를 보고하는 경로.
- **사후 재스캔이 사전 스냅샷을 파괴** — 매 스캔이 같은 경로에 썼으므로, 필수 재스캔이 비교 대상 자체를 덮어썼다. `--snapshot` 명시 플래그로 분리.
- **`/cu all` UAC 무한 대기** — `--disable-interactivity` 는 winget 내부 프롬프트만 막고 OS 의 권한 상승 대화상자는 못 막는다. 600초 상한 추가(R2 잔여 경로).
- **드라이버가 `auto` 로 흐름** — `driver` 가 토큰 정확 일치라 `Intel.WirelessDriver`(토큰 `wirelessdriver`)를 놓쳤다. 접미사 일치로 변경. 단 `redis` ⊂ `vcredist` 오매칭 때문에 나머지 NEVER 키워드는 토큰 일치 유지.
- **README 계약 불일치** — 공개 문서가 여전히 multi-select 를 약속하고 있었다. 3모드·3단 위험도·파괴적 변경 고지로 갱신.
- **stderr 한글 mojibake** — `sys.stdout` 만 UTF-8 재설정하고 stderr 는 빠져 있었다.

## [3.25.0] - 2026-07-20

계획 엔진 개편 — 기획서 품질 게이트 · 모델 배분 통제 · /cs PR 전환 · /cpp 정리.
계획: `docs/tasks/2026-07-20-lens-plan-engine-overhaul.md`.

근거: 계획서 80건 전수조사(NFR·인수기준·미결질문·테스트케이스가 0/80, 필수라던 섹션도 28%) + 업계 표준 리서치(PRD·Google DD·RFC·KEP·ADR·PR/FAQ·Spec Kit·Kiro·EARS·ISO 25010) + Codex 교차 협의 + 적대적 검증 2건. **세 문제의 뿌리가 하나였다 — 정책은 산문으로 선언되고 강제하는 코드가 없었다.**

### Breaking (v3.25.0)

- **`/cpp` 폐지 → `/cp deep` 등급으로 흡수.** 계획 스킬이 `/cp` 하나 · 3등급(fast/standard/deep). 다국어 트리거 22개는 `/cp` 로 이관되어 deep 자동 판정 — 습관 단절 0. 레거시 `planner: cpp` 문서 17건은 task-deep 양식 하위호환 유지(빼면 6슬라이드로 조용히 강등). 파일: cp 1042 + cpp 305 = 1347 → cp 1193 (-154, "나는 /cp 와 무엇이 다른가" 비교표가 존재 이유를 잃음).
- **`/cs` PR-only.** 기본 브랜치 직접 push 폐지. 변경은 `sync/<date>-<time>` 브랜치로 옮겨 PR 로 제안. **커밋 전에 브랜치를 만드는 순서가 핵심** — 기본 브랜치에 먼저 커밋하면 비교할 변경이 없어 PR 자체가 불가능하다. fail-closed(gh 부재·PR 실패 시 직접 push 우회 금지), base=브랜치 자신의 upstream(Returns_ERP_v20 은 staging — main 을 잡으면 운영 사고), 중복 PR 재사용, `.github/workflows` 사전 감지, 미병합은 "동기화 완료"로 보고 금지. opt-out: `LENS_SYNC_PR=0`. auto-merge 는 범위 밖(즉시 자동 병합은 PR 을 검토 게이트가 아니라 기록용 포장으로 만든다).
- **모델 상속 폐기.** v3.24 의 "세션이 enum 최상위 이상이면 지정 생략(상속)" 조항 폐지 → **모든 spawn 이 모델 명시**.

### Added (v3.25.0)

- **계획서 신규 필수 섹션**: 🚧 비목표 · 🔀 **검토된 대안**(최고 신호 섹션 — 저자가 해법 공간을 실제로 탐색했는지가 여기서만 드러난다. Plan B=우회로와 성격이 다르다) · 🚫 DO NOT CHANGE · ⚠️ 리스크 레지스터(트리거·영향·대응·중단조건) · ❓ 미해결 질문.
- **등급 명시 지정 + 양방향 불일치 가드**: `/cp fast|standard|deep <요청>`. 지정해도 위험도 판정은 그대로 돌고 어긋나면 제안(강제 전환 없음). 강도 비대칭 — 낮춰 지정=강한 경고, 높여 지정=가벼운 안내.
- **실행 진입 게이트**(`/cc` 신설, `/c` 범위한정): 필수 섹션(코드 실행)·차단 질문 0·단계↔검증 연결 및 모순·라벨↔내용 일치. 미달 시 **실행 거부**. 작성 시점 검사는 우회 경로가 많아(다른 쓰기 경로·파일 없는 계획·외부 수정·과거 버전) 실행 시점으로 옮겼다 — 레거시 문서까지 자동 커버되고 소급 정리가 불필요해진다.
- **되먹임 고리**: 핸드오프에 NON_GOALS·DO_NOT_CHANGE·REJECTED_ALTERNATIVES·BLOCKING_QUESTIONS·GRADE 추가 + **worker 프롬프트에 실제 주입** + 편차 기록(계획↔실제) + 실행 지표(추가 질문 수·편차 건수).
- **모델 계측**: `pre-tool-task` 훅이 `model`·`subagent_type` 을 `agent-tracker` 에 기록.
- **TOP 상한**: `/cc` 3 · `/ccp` 1 · `/cp deep` 2.
- **진행보고 규약 SoT** (`harness-rules.md` §4.4) + 6개 스킬 인라인.

### Changed (v3.25.0)

- **등급 기준 = 분량이 아니라 위험도**. 되돌리기 쉬움 / 사용자 영향 / 되돌리기 어려움(배포·데이터·다중 시스템). 줄 수는 경고 지표로만 — 길이로 통과시키면 각 섹션을 한 줄로 때운 문서가 통과한다(실측된 실패 모드).
- **필수 7항목 + 조건부 부록**(감지 신호별). 전 계획서에 API 계약·NFR·와이어프레임을 강제하면 빈칸이 쌓여 문서가 의식이 된다.
- **미결 질문은 차단만 0**. 전량 0 강제는 불확실성을 드러내는 대신 임의 가정을 확정처럼 적게 만든다(질문 은폐).
- **`/ccp` TOP 6 → 1**. 적대적 반증은 깊이보다 **렌즈 다양성**에서 나온다 — 서로 다른 렌즈의 중간 티어 4명이 같은 렌즈의 최상위 1명보다 많이 깬다. Repairer 만 조건부 TOP(유일한 비가역 단계).
- **`/cp deep` fan-out 조사 6축 = 중간 티어 명시**. 종전엔 모델 지시가 아예 없어 전량 상속됐다.
- **`/cc` Supervisor·QA 연쇄 승격 폐지 → 위험도 기반**. 리뷰 깊이가 필요한 것은 worker 가 똑똑했을 때가 아니라 **틀렸을 때 손해가 클 때**다.
- **codex 타임아웃 규모 분기** 180 → 180/300/600s + 대규모 background 필수. 대규모 협의가 반복적으로 상한에 걸려 죽었다(실측 2회) — 작업이 클수록 교차검증이 사라지는, 하드게이트가 가장 필요한 순간에 무력화되는 방향이었다. `-o` 부분 수거는 실제로 거의 안 된다(exit 124 시 0바이트)는 사실도 명기.
- **진행보고**: 생존 확인 의무(추측 금지)·끝난 것/남은 것·부분 산출물 선공개 3항 필수. "아직입니다"만 적는 보고는 위반. v3.16 규칙이 Workflow 도구를 누락하고 생존 확인을 요구하지 않아 실패했다(실측: Workflow 가 조용히 사망했는데 "진행 중" 2회 오보).

### Fixed (v3.25.0)

- **`validatePlanStructure` 부활.** `REQUIRED_SECTIONS` 가 v3.4 골격에 멈춰 3세대 드리프트했고 런타임 호출자가 0이었다 — 검증기가 존재하지 않는 형태를 검사하며, 그마저 아무도 부르지 않았다. 현행 템플릿으로 갱신 + 등급별 면제 + `/cp` Phase 5.0·`/cc`·`/c` 게이트에 실제 배선. 단 **구조 검사일 뿐** — 통과를 "계획이 좋다"로 보고하지 않는다(의미 품질은 사람 승인과 적대적 검증 담당).

## [3.24.0] - 2026-07-15

### Added (v3.24.0)

### Changed (v3.24.0)

### Fixed (v3.24.0)

## [3.24.0] - 2026-07-15

모델 정책 전환 — 고정 모델명 폐지, "난이도 사다리 + 그 시점의 최고 모델 자동 추종". 계획: `docs/tasks/2026-07-15-dynamic-top-model-policy.md`.

### Changed (v3.24.0)

- **난이도 사다리 (Claude 축)**: 모델 배정 원칙을 "품질 우선 — 전 역할 `opus` 고정"(v3.11)에서 **업무 난이도 기반 배분**으로 전환 (사용자 지시 — 최고 모델 무차별 배정 금지). Easy=경량 티어(현재 haiku) / Medium=중간 티어(현재 sonnet) / Hard=**최상위 티어(TOP)**. 각 칸은 이름이 아니라 **상대 위치** — 모델 세대가 바뀌면 자동 상승. `/c`(기존 티어제)와 `/cc`(기존 전부-opus)가 동일 사다리로 통일, `/ccp` substantive 역할은 성격상 Hard→TOP, Supervisor/QA는 최고 사용 Worker 티어와 동급(역전 방지), Monitor=haiku 유지.
- **TOP 판정 절차**: 세션 모델이 Task tool enum 최상위와 같거나 상위(예: Fable)면 **모델 지정 생략(상속)**, 미만이면 enum 최상위 명시(현재 fable, 없으면 opus). 미래 새 모델명의 우열 판별 불확실 시 상속이 안전 기본값. `harness-rules.md` §4.1 재심사·개정.
- **codex 모델 resolver (OpenAI 축)**: `-m gpt-5.5` 하드코딩 폐지 → 매 호출 직전 `~/.codex/models_cache.json` 순위표에서 1등(visibility=list + supported_in_api + priority 최소, 2026-07 현재 `gpt-5.6-sol`)을 node 한 줄로 동적 선택. **`MODEL_ARG` 배열 분기**로 resolver 실패 시 빈 `-m ""` 전달 원천 차단 + ⚠️ 강등 플래그 의무(조용한 강등 금지). 3단 fallback: resolver 실패→`-m` 생략+플래그 / 400→`-m` 생략 재시도 / tier 거부→tier 생략. 실측: 성공·실패 경로 + gpt-5.6-sol EXIT 0 + Mac Mini(순위표 부재) 플래그 경로 정상. 깊이 분기(소규모 xhigh/대규모 high)·timeout 180s는 불변 — gpt-5.6-sol도 xhigh/high 동일 지원 실측.
- **`/cp` Pre-mortem 명칭·규칙**: "Opus Pre-mortem" → "Claude Pre-mortem (TOP)" — 세션이 enum 최상위 이상이면 내부 수행, 미만이면 TOP agent spawn.
- **capability-assumptions.json 감시 확장**: Task enum 사실 갱신([sonnet,opus,haiku,fable]) + 모델 드리프트 감지 채널 신설(순위표 스키마·1등 slug 변동, 문서 예시 표기 낡음 → /crv 개정 제안).

### Process (v3.24.0)

- 듀얼트랙: Codex(gpt-5.6-sol) 독립 조사 합의 3·분기 4 전부 해소. Pre-mortem: ultracode 4-skeptic 27건 → 12건 채택 반영(blocker 2건 — resolver 빈 값 강등 — 설계로 사전 해소). Supervisor(fable) 82점 pass. Codex 리뷰는 대형 diff로 180s 초과 → §7 degrade(Supervisor 단독 게이트) — timeout 가드 라이브 실증.

## [3.23.1] - 2026-07-04

FLOW 모드 스펙 강화 — dogfood(livevil-boost) 사용자 피드백 반영.

### Fixed (v3.23.1)

- **F2(a) 단계 층 = 화면(스크린) 단위 강제**: 단계 subgraph 의 노드는 이용자가 실제로 보는 화면/뷰(페이지·대시보드 뷰·보드·콘솔·모달)만 — 스크립트·설정 파일·잡·CLI·배포 절차는 전부 엔진 층으로 강등. 화면 인벤토리는 라우트/템플릿/페이지 파일에서 도출. (초판 스펙이 "화면/명령의 사용 순서"로 느슨해 단계가 모듈/작업 단위로 묶이던 결함 — 사용자 반려로 발견.)
- **click 줄 소속 명시**: md(SoT) mermaid 는 구조만, click 줄은 HTML 전용. 화면 노드 click 은 그 화면 실물(목업·라우트 템플릿·페이지 파일)로.
- **mermaid 점선 라벨 가드**: `-.->|"라벨"|` 형식만 — `-.라벨.->` 은 라벨 안 `.`·`-` 문자(파일명)에서 lexical error (dogfood 실측).
- **F1 단수 `docs/rule/` 프로젝트 처리**: 그쪽도 스캔하되 산출물은 board-builder 가 스캔하는 `docs/rules/` 에 두고 보고에 명시.
- **근거 범위 기준**: 레포 밖 인프라(터널·외부 서버)는 레포 내 rule/문서 근거로 인정(경로 명기), 문서조차 없으면 `(추정)`.

## [3.23.0] - 2026-07-04

`/cp flow` 신설(프로젝트 플로우차트 = Rule) + Fable 하네스 규칙 이식(6개 스킬 역할별 인라인). 계획: `docs/tasks/2026-07-04-cp-flow-mode.md`.

### Added (v3.23.0)

- **`/cp flow [scope]` — FLOW 모드 신설**: 어떤 프로젝트든 "이용자 관점 단계별 화면/구성 ↔ 받치는 엔진/모듈 ↔ 종속·재사용 관계"를 한 장의 인터랙티브 플로우차트로 그려 `docs/rules/flow.md`(SoT) + `flow.html`(뷰)로 저장 — 프로젝트 전체 그림의 Rule. F1 실파일 근거 스캔(근거 없는 노드 `(추정)` 표기 의무) → F2 2층 추출·관계 매핑(단계<2 시 인터뷰 fallback) → F3 md(기존 파일 diff 승인) → F4 HTML(노드 50+ 시 복수 블록 분할 fallback) → F5 board 재빌드. `flow` 는 라우팅 예약어(뒤에 자연어가 붙으면 PLAN 모드). `skills/cp/SKILL.md`.
- **flow 템플릿 쌍**: `templates/flow.template.md`(단계 정의 표 + 모듈 인벤토리 표(재사용 가시화) + mermaid 원본 + 근거 규칙) + `templates/flow-viewer.example.html`(livevil-boost flow.html 일반화 — zoom/pan/클릭/Mermaid 11 ESM 계승, **05-dark-developer 디자인 토큰 임베드**(livevil-setting/design SoT — 색·헤어라인 보더·radius·모션, 폰트만 한국어 커버리지로 Pretendard 유지 편차 명기), `lens:source*` 메타로 board stale 감지 호환).
- **`docs/rules/harness-rules.md` 신설 — Fable 하네스 규칙 SoT**: 공개 추출본(asgeirtj/system_prompts_leaks, Claude Code 2.1.172 Fable — 비공식·재서술) 기반 규칙 인벤토리 A~G(자율 실행·정직 보고·오케스트레이션·QA 패턴·계획·리서치·공통 보고) + **additive-only 판정 기준**(하네스가 이미 강제하면 재복붙 금지 — 워커 프롬프트/Lens 특화 지점/3중 반복만 예외) + 스킬 매핑 표 + 충돌 심사 3건(모델 할당·승인 게이트·5분 보고 — 전부 Lens 설계 유지). `/crv` 재대조 채널 명시.
- **6개 스킬 하네스 규칙 인라인 (역할별 분할)**: `/c`·`/cc` 워커 디스패치 프롬프트에 "작업 규율"(끝까지 실행·결과 충실 보고·완료 마킹 엄격·상태 변경 전 증거 검사) + Monitor 프롬프트에 "침묵은 성공이 아니다"(모든 종결 상태 매치) + `/cc` Leader 오케스트레이션 규율(릴레이 의무·중복 금지·SendMessage 재사용·하이브리드 스카우팅·규모 스케일링·pipeline 기본) / `/ccp` QA 적용분(refuted 기본값·완결성 비평가·침묵 캡 금지·self-check) / `/cp`·`/cpp` 계획 적용분(elicitation gate·승인 전용 게이트·충분하면 행동) / `/cr` 리서치 적용분(Unrecognized Entity Rule·effort scaling·snippet 불신·출처 위계·"없음" 과신 금지). 스킬당 ~40줄 이내, 삭제 0줄(순수 삽입).

### Changed (v3.23.0)

- **CONVERT 모드 가드**: `/cp html <md>` 양식 판별이 frontmatter `doc_kind: flow` 를 최우선 확인(`planner: cpp` 보다 먼저) — flow 뷰어가 task 6-slide 덱으로 덮이는 사고 차단.
- **모델 할당 절 보강** (`/c`·`/cc`): "불확실하면 세션 모델을 상속한다 — 세션이 opus 이상 티어(예: Fable)면 상속이 곧 최고 품질" (harness-rules §4.1 해소 반영).

### Fixed (v3.23.0)

## [3.22.0] - 2026-07-01

### Added (v3.22.0)

### Changed (v3.22.0)

### Fixed (v3.22.0)

## [3.22.0] - 2026-07-01

라이브 리서치 기반 확장 — `/ci`(설치목록 동기화)·`/cr`(creeta research) 신설, `/cpp` 라이브화, 기존 Lens Review → `/crv` 개명. agent-reach + insane-search 를 Lens 조사에 편입.

### Added (v3.22.0)

- **신규 skill `/ci` (Creeta Install) — per-user 플러그인 설치목록 동기화** — `~/.claude/lens/manifest.json`(사용자별 "원하는 플러그인 목록")과 이 머신의 실제 설치현황을 대조해 4분류(설치할 것/제거할 것/목록밖 그대로둠/이미맞음) 프리뷰 → 승인 → 설치(marketplace add + `install --scope user`, fail-soft) / 제거(**manifest.excluded 명시 항목만**, 백업 `~/.claude/lens/removed-backup-<ts>/` + 항목별 재확인 후 uninstall) 동기화. **안전모델**: manifest 미등재 "foreign" 플러그인은 절대 자동제거 안 함(보고만), `lens@CreetaCorp`는 하드가드로 제거후보 원천배제(self-uninstall 차단). 목록관리 `/ci add`·`/ci remove`·`/ci edit`. 결정론 백엔드 `lib/install-sync.js`(무의존, `claude plugin list --json` 1차 + `installed_plugins.json` 폴백, cu.py 패턴 재사용) + 단위테스트 `lib/install-sync.test.js`(foreign 불가침·lens 자기보호·excluded∩installed). `skills/ci/SKILL.md`.
- **신규 skill `/cr` (Creeta Research) — 라이브 다각도 딥리서치** — agent-reach(Exa·GitHub·YouTube·V2EX·RSS 무키)+insane-search(차단 URL 우회)로 임의 주제를 다각도 병렬 조사 → 교차·상충 정리 → **대화로 인용 보고**(파일 저장 안 함). 안전: 로컬/비공개 코드·시크릿 외부쿼리 금지, 출처 URL+발행일 의무, 도구 미설치 시 deep-research/web 폴백, 스코프가드 없음(아무 레포서나). 기존 `deep-research` 와 차별=무키 라이브채널+WAF우회. `docs/rules/live-research.md` 소비. `skills/cr/SKILL.md`.
- **`docs/rules/live-research.md` 신설 — /cpp·/cr 공유 라이브리서치 규칙** — Lens 스킬(`/cpp` S2, `/cr`)이 "현재 라이브 정보"(최신 릴리즈·트렌드·이슈·커뮤니티 반응)를 가져오는 표준 경로를 단일 SoT 문서로 정의. agent-reach(무키 라이브 채널)·insane-search(WAF 우회 fetch) 감지·호출법 + 미설치 시 폴백 규칙(deep-research→WebSearch/WebFetch) + 신선도 규율(출처 URL·발행일 병기) + insane-search 안전 한계(페이월·robots·비공개 금지, terminal 실패 인정). `CLAUDE.md`·`docs/START_HERE.md` 에 참조 등록. `docs/rules/live-research.md`.

### Changed (v3.22.0)

- **`/cpp` S2 전방위 조사에 라이브 리서치 조건부 주입** — 축③(도메인 정석)에 agent-reach+insane-search 추가. 주제가 최신성/트렌드/저장소현황/커뮤니티반응에 민감할 때만 발동(강제 아님), 미설치 graceful degrade. S0 실행전략·S7 self-check 정합. S4 Codex 하드게이트 무변경. `skills/cpp/SKILL.md`.
- **기존 `/cr` (Lens Review) → `/crv` 개명** — creeta research 가 `/cr` 을 쓰도록 자가 현대화 감사를 `/crv` 로 이전. `skills/cr`→`skills/crv`, `lib/capability-audit.js`(nudge 3문자열·주석), `hooks/session-start.js`, `docs/rules/capability-assumptions.json`(affects_lens 에 crv 등록), `docs/rules/codex-integration.md`, `CLAUDE.md`·`README.md`. 기능·알림·stamp·scope guard 무손실.

## [3.21.2] - 2026-06-27

`/cc` 워커가 AI 특유의 코드 과생산을 줄이도록 **Ponytail 결정 사다리**를 Simplicity 규칙에 임베드.

### Added (v3.21.2)

- **`/cc` 워커 디스패치에 Ponytail 7단 사다리 임베드 (Rule 2 Simplicity First 실행 반사)** — 각 병렬 워커가 코드 작성 전 위에서부터 첫 작동 칸에서 멈추도록 강제: ①YAGNI(필요한가) →②기존 코드베이스 재사용 →③표준 라이브러리 →④네이티브 플랫폼 기능(`<input type="date">`·CSS·DB 제약) →⑤이미 깔린 의존성 →⑥한 줄 →⑦최소 구현. 입력검증·에러핸들링·보안·접근성·명시 요청 기능은 예외(절대 안 줄임). "문제를 먼저 이해한 뒤 climb"(증상 패치보다 근본 수정). 출처 [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) (MIT) — 실측 벤치 코드 -54%/토큰 -22%/비용 -20%/시간 -27%, 보안 100% 유지. `skills/cc/SKILL.md`. SoT 동기화: `livevil-setting/docs/rules/coding-principles.md` Rule 2.

## [3.21.1] - 2026-06-25

`/cc` 가 **병렬 에이전트를 안 띄우고 스킬을 안 쓰는** 회귀 수정. 13에이전트 조사 + 적대적 검증으로 근본원인 3건 확정.

### Fixed (v3.21.1)

- **🔴 Worker 가 Task 도구에 바인딩돼 있지 않음 (병렬 미실행 회귀)** — v2.0 재작성 이후 cc/SKILL.md 어느 버전에도 "Task 도구를 호출해 Worker 를 spawn 하라"는 명시 지시가 없었다(`Task 도구`/`spawn`/`subagent_type` 멘션 0건). Phase 3.2 가 "모든 Worker 를 시작합니다"라는 추상 표현뿐이라, Leader 가 이를 병렬 Task 호출로 해석 못 하면 혼자 순차 처리하거나 텍스트 나열만 하고 멈췄다. **Phase 3.2 에 "각 서브태스크마다 Task 도구를 1회씩, 한 어시스턴트 턴에서 N번 병렬 호출(순차 await 금지)" 구체 directive 복원** + Monitor(3.1)·Supervisor(4.0)·절대규칙에 "Task 도구로 spawn" 명시. `skills/cc/SKILL.md`
- **🔴 Supervisor 스킬 감사 슬래시 불일치 (스킬 무시 회귀, v3.20.0 도입)** — Worker 는 `Skill invoked: ui-ux-pro-max`(슬래시 없음)로 보고하는데 Supervisor 감사는 `Skill invoked: /{skill_name}`(앞 슬래시)을 찾아, 스킬을 **정상 호출한 Worker 도 0점 → 재할당 루프 → 5회 소진**. 감사 매칭 문자열(라인 506·508)의 앞 슬래시 제거로 Worker 출력과 byte 단위 통일. `skills/cc/SKILL.md`
- **🟡 Phase 1.3 스킬 매칭 절차 명시 (graceful-degrade 편향 차단)** — "설치된 skills 를 확인하여"라는 추상 지시를, 세션 주입 `## Installed Skills (Auto-Scanned)` 표를 SoT 로 참조하고 **표에 명시적으로 부재할 때만** general-purpose 강등하도록 구체화. `skills/cc/SKILL.md`

## [3.21.0] - 2026-06-25

계획서가 **실행 TodoWrite 보다 짧게 요약**되던 문제 해결 — `/cp`·`/cpp` 의 "간결/한 줄/캡" brevity 조항이 "전량 적되 누락 금지"와 모순돼 모델이 brevity 쪽을 따르며 필수 내용을 빼던 근본 원인을, **"간결=군더더기 제거이지 누락이 아니다"** 최상위 override 로 차단. 더불어 계획서가 담아야 할 **필수 섹션을 확장**(6하원칙 Why · 실행전략&자원 · 시사점/주의점/Side Effect · 검증 수단 명시).

### Added (v3.21.0)

- **🧰 실행 전략 & 자원 섹션 (필수)** — 모든 계획서(`/cp` Standard·`/cpp`)에 **난이도 평가 → 권장 모델(haiku/sonnet/opus) → 병렬 실행 전략(단일/N에이전트/ultracode·workflow) → 활용할 설치 스킬 자동 감지(UI→디자인 스킬, 브라우저 검증→playwright, 라이브러리→context7 등, 사용자가 말 안 해도) → 기존 자원·시스템 활용법**을 명시. `/cp` 문서 템플릿 + `/cpp` spine·S0·S7 자가검증.
- **💡 시사점 · ⚠️ 주의점 · 🔀 Side Effect 섹션 (필수)** — 변경의 의미·후속 가능성 / 조심할 점 / 파급(blast radius) 분석을 계획서에 명시. `/cp` 템플릿 + `/cpp` S3·spine.
- **✅ 검증 전략(수단·범위·보고) 명시 (필수)** — 각 목표를 **무슨 수단으로**(Playwright 로 staging 화면 띄움 / DB 데이터만 조회 / staging 배포 후 curl·E2E / tsc·build·test), **어디까지(범위)**, **검증 후 어떻게 보고**할지까지 적는다. 비면 게이트 reject. `/cp` ✅ Review + Phase 5.0 게이트, `/cpp` S6·S7.
- **❓ Why = 6하원칙** — Why 를 왜·무엇을·누구를 위해·어디서·언제·어떻게로 일반인도 알아듣게. `/cp` Phase 0 + `/cpp` S0.

### Changed (v3.21.0)

- **🛡 원칙 0 (최상위 override) — "간결 = 군더더기 제거이지 누락이 아니다"** — `/cp` 핵심 원칙 최상단 + `/cpp` Constitution·절대규칙에 명문화. brevity vs 완전성 충돌 시 **완전성 승.** "한 줄/간결 캡"은 🎯What·❓Why 사람 언어 서술에만, 🛠How·✅Review·💡시사점·🧰실행전략은 압축·생략 금지. **계획 md 는 `/cc` 실행 TodoWrite 보다 같거나 더 자세해야 한다(계획=원본, 실행=파생).**
- **`/cpp` "항목당 한 줄" → "필요한 만큼(보통 1~3줄, 더 필요하면 늘림)"** — 6곳에 반복되던 "한 줄"을 코딩 주저리 차단용 *하한*으로 재정의(천장 오해 제거). spine 6→8섹션, 절대규칙 골격 갱신.
- **`/cp` 속도 등급 우선순위 카브아웃** — 등급표의 "Phase 우선" 규칙이 *Phase 생략*에만 적용됨을 명시 — 내용 완전성(How·Review·시사점·실행전략)은 우선순위 밖. Phase 5.0 에 **내용 완전성 게이트** 추가.

## [3.20.0] - 2026-06-18

### Added (v3.20.0)
- **/cc — 화면·UI 구현 시 `ui-ux-pro-max` 스킬 의무 할당**: Leader 의 Skill 매칭(Phase 1.3)에서, 사용자 인터페이스를 만들거나 바꾸는 서브태스크(웹페이지·랜딩·대시보드·컴포넌트, `.html`/`.tsx`/`.jsx`/`.vue`/`.svelte`, 레이아웃·색상·타이포·스타일·반응형)는 해당 Worker 에 `ui-ux-pro-max` 를 강제 할당한다. 기존 "필수 실행 스킬(SKIP 금지)" 메커니즘을 그대로 타며, 미설치 머신에서는 네이티브 UI/UX 베스트프랙티스로 graceful degrade(하드 실패 금지, Supervisor 스킬 감사 면제).

### Changed (v3.20.0)

### Fixed (v3.20.0)
- **/cu (cu.py) — local/project scope 플러그인 업데이트 실패 수정**: `_upgrade_plugin_generic` 이 `claude plugin update` 를 scope 미지정(기본 user)으로 호출해, local scope 로 설치된 플러그인(예: context7·playwright)이 `not installed at scope user` 로 실패하던 문제. 이제 `installed_plugins.json` 에서 실제 scope 를 읽어 `--scope <scope>` 를 붙이고, local/project scope 는 해당 `projectPath` 를 cwd 로 실행한다.
- **/cu (cu.py) — Windows cp949 디코드 크래시로 인한 gh winget 오탐 수정**: `run()` 이 기본 로케일(cp949)로 서브프로세스 출력을 디코드하다 winget 의 UTF-8 박스문자(0xe2…)에서 reader 스레드가 `UnicodeDecodeError` 로 죽어, `winget list` 출력이 비어 gh 가 "winget 미감지 — 수동 안내"로 잘못 분류되던 문제. `encoding="utf-8", errors="replace"` 강제로 winget 소스 감지(can_auto)와 scan stderr 노이즈를 함께 해결.

## [3.19.0] - 2026-06-15

Codex 리뷰·협의가 `xhigh` 로 무한정 걸리던 문제 해결 — 모든 codex 호출에 **`timeout 180s` 상한**을 걸고, 깊이를 **입력 규모로 분기**(대규모 리뷰·협의는 `xhigh`→`high`)했다. 소규모 pre-mortem 의 `xhigh` 는 유지(메모리 룰 보존). speed 다이얼(`service_tier=fast`)은 compute-bound 인 `xhigh` 폭증을 못 깎으므로 **깊이·상한**으로 해결.

### Added (v3.19.0)

- **codex 호출 180초 상한 (`timeout 180`)** — 모든 codex 호출(`/cp` P0.5·P3, `/cc` P4.5, `/cpp` S4)을 coreutils `timeout` 으로 감싼다. 초과(exit 124) 시: `-o $OUT` 자유형은 부분 본문 있으면 "⚠️ 미완"으로 수거·없으면 degrade, `--json` 구조화 리뷰는 degrade. **하드게이트(`/cpp` S4·`/cc` 더블게이트)의 무한 동기 대기 차단.** `docs/rules/codex-integration.md` §4·§7, `skills/{cp,cc,cpp}/SKILL.md`
- **깊이 입력규모 분기 (`model_reasoning_effort`)** — 소규모(pre-mortem 200단어·`/cp` P0.5 조사)=`xhigh` 유지 / 대규모(`/cc` P4.5 전체 diff 리뷰·`/cpp` S4 딥스펙 전량 협의)=`high`. `xhigh` 는 입력이 크면 추론 시간이 비선형 폭증하는데 `service_tier=fast` 는 큐 우선권일 뿐 이를 못 깎기 때문. `docs/rules/codex-integration.md` §"깊이 분기"

### Changed (v3.19.0)

- **§7 에러처리 "숫자 timeout 없음" → "180초 상한 + 부분 수집/degrade"** — 기존 "background 라 안 기다린다" 전제가 하드게이트(`/cpp` S4·`/cc` 더블게이트) 지점에서 깨지던 것을, 180초 상한 + 부분 수집으로 명시 차단. `docs/rules/codex-integration.md`
- **`§4 왜 xhigh+fast` → `§깊이 분기` 재작성** — "항상 xhigh"를 "소규모 xhigh / 대규모 high + timeout 공통"으로. 호출 지점별 DEPTH 표 추가. `docs/rules/codex-integration.md`
- **capability-assumptions `codex-model-tier-drift` purpose 갱신** — 감시 대상 파라미터를 `service_tier=fast` + depth 분기 + timeout 으로 정확화. `docs/rules/capability-assumptions.json`

### Fixed (v3.19.0)

- **`/cp` Phase 3.2 Codex pre-mortem `service_tier=priority` 잔여 드리프트** — v3.18.1 에서 `/cpp` S4 만 `fast` 로 통일하고 놓쳤던 `/cp` pre-mortem 호출을 `fast` 로 통일. `skills/cp/SKILL.md`

## [3.18.1] - 2026-06-14

v3.18.0 후속 — Codex 교차검증이 짚은 기존 드리프트 6건 정합성 수정(분량-캡 변경과 무관한 청소).

### Changed (v3.18.1)

- **`/cpp` S4 Codex 표준 호출 `service_tier=priority` → `fast`** — codex-integration.md §4 표준과 통일(priority는 fast의 레거시 별칭). `skills/cpp/SKILL.md`
- **release-guide 버전 파일 9곳 → 13곳** — 실제 `bump-version.sh` 대상(cpp·ccp·cs·README 포함)과 일치 + 자동 사용 권장. `docs/rules/release-guide.md`
- **`/cpp` done-sweep 호환 설명 갱신** — `## Plan A` 만 찾는다는 옛 설명을 현행 `## 🛠 How 또는 ## Plan A + ## 진행상황`(v3.17 골격)으로. `skills/cpp/SKILL.md`

### Fixed (v3.18.1)

- **`codex-integration.md` graceful-degrade ↔ `/cpp` 하드게이트 모순** — "Codex 부재 시 항상 degrade"가 `/cpp` Constitution 2조와 충돌하던 것을 "`/cpp` S4는 예외(정지·보고)"로 해소. `docs/rules/codex-integration.md`
- **`bump-version.sh` 진행 출력 라벨** — `[5/11]`·`[8/13]` 등 분모 혼재를 `[1/13]`~`[13/13]`로 통일. `scripts/bump-version.sh`
- **`upgrade.py` dry-run이 marketplace behind를 "up to date"로 오표시** — fetch 후 behind 커밋 수(read-only)를 세어 `(dry-run) would fast-forward N commit(s)`로 정확히 보고, 실제 실행도 `fast-forwarded N`. `scripts/upgrade.py`

## [3.18.0] - 2026-06-14

`/cpp` 를 **대형 기획안 전담**으로 재포지셔닝 — Codex 협의·HTML 슬라이드 등 모든 글자수/분량 캡을 해제하고, 큰 작업이면 항목 전량을 빠짐없이 싣게 한다. `/cp` 는 기존처럼 **간결한 기획안**(캡 유지). 분량 제한의 원래 목적("코딩 용어 주저리 차단")은 총량 캡이 아니라 **"항목당 사용자 언어로 한 줄 + 전량 + 체크리스트"** 규칙으로 달성.

### Added (v3.18.0)

- **task-deep HTML 양식** — `/cpp` 전용, **슬라이드 무제한**. Plan 을 6장 캡 없이 태스크 그룹/wave 별 N장(`#plan-1`, `#plan-2`, …)으로 분할해 태스크 전량 수록. page-no 총개수 동적. 기존 task(6장)·history(8장) 양식은 불변. `templates/report-conversion-spec.md`
- **`/cp` CONVERT 모드 `planner: cpp` 감지** — `/cp html` 재생성·board "Convert to HTML" 시 cpp 문서를 task-deep 으로 위임. cpp 문서가 task 6장으로 회귀하는 것을 차단(Codex 교차검증 지적 반영). `skills/cp/SKILL.md`

### Changed (v3.18.0)

- **`/cpp` 분량 캡 전면 해제** — S4 Codex 협의 "400단어 이내" 캡 제거(→ "단어 제한 없음, 항목당 한 줄"), Constitution 4조를 "분량 줄이기가 목표 아님 / 항목당 한 줄+전량+체크리스트 / 줄일 것(주저리·중복) vs 줄이면 안 될 것(항목 전량·파일별 변경·검증)"으로 재정의, S2 조사 "응축 ≠ 누락" 가드, 산출물 절차를 task-deep 참조로 변경. `skills/cpp/SKILL.md`
- **분량 포지셔닝 명문화** — `/cp`=간결(캡 유지) / `/cpp`=대형(캡 없음). 정체성·절대규칙에 박음. `skills/cpp/SKILL.md`

### Fixed (v3.18.0)

- **Constitution 4조 ↔ S5 내적 모순 해소** — "항목당 한 줄"이 빌드레디 태스크의 4종(경로+변경+검증)을 부정하는 것처럼 보이던 충돌을, "한 줄=의사결정 항목 / 태스크 상세는 유지"로 층위 구분(Codex 지적). `skills/cpp/SKILL.md`

## [3.17.0] - 2026-06-13

계획 스킬(`/cp`·`/cpp`)을 **What / Why / How / Review** 4대 골격으로 통일하고 **Why(왜)를 신규 필수 섹션**으로 도입. 지금까지 강제되던 What(목표)·How(방법)·Review(검증)에 더해 "왜 하는가"(문제·동기·안 하면 생기는 비용)를 1급 게이트로 박아 잘못된 문제를 정밀하게 푸는 계획을 차단. 더불어 `/cc`·`/ccp` 역할 경계 재조준 — `/cc`=개발(빌드), `/ccp`=개발됐거나 가동 중인 것을 전체 리뷰→QA→수정.

### Added (v3.17.0)

- **❓ Why — 계획서 신규 필수 섹션** (`skills/cp`·`cpp`). 모든 계획에 "왜 하는가"(푸는 문제·동기 + 안 하면 생기는 비용)를 명시. Karpathy Rule 1(Think Before Coding)의 문서화. 비면 게이트 reject (Fast 등급도 한 줄 필수).
- **`[WHY]` 핸드오프 페이로드 블록** (`skills/cc` Phase 0, `skills/cp` 핸드오프 프로토콜). `/cp`·`/cpp` → `/cc` 인계 시 Why 를 전달 — 실행자가 Plan B 전환·트레이드오프를 동기 기반으로 판단.

### Changed (v3.17.0)

- **What / Why / How / Review 4대 골격으로 계획 문서 재구조화** (`skills/cp` Phase 2.5 템플릿). 최상위 H2 를 `## 🎯 What — 목표` → `## ❓ Why — 왜` → `## 🛠 How — 어떻게(Plan A/B)` → `## ✅ Review — 검증` 순으로 정렬. 기존 Plan A/B·듀얼합성·Pre-mortem 은 How 하위 H3 로 이동(내용 보존). What=기존 🎯목표, Review=기존 ✅검증 그대로 매핑, Why·골격만 신규.
- **`/cp` Goal 품질 게이트 4→5조건** — "❓ Why 명시" 추가. Phase 5.0 Goal 게이트·문서 품질 규칙·Fast 등급 표·절대 규칙·Phase 순서 모두 What/Why/How/Review 로 동기화.
- **`/cpp` Spine 5→6섹션** — Why 를 필수 spine 으로 추가, 골격을 What→Why→How→Review 순으로. S0 에 Why 정의, S7 Self-Check 에 "Why 명시" 체크, 절대 규칙·Stage 순서 동기화.
- **`/cc` ↔ `/ccp` 역할 경계 재조준** (`skills/ccp` 정체성·표·관계 + frontmatter description). `/cc`=**개발(빌드)**, `/ccp`=**개발됐거나 가동 중인 것을 전체 리뷰→QA→수정**(적대적 독립 감사). 핵심 페어를 `/cpp`↔`/ccp` 에서 **`/cc`→`/ccp`** 로 명시. 파이프라인·4렌즈·만장일치·안전장치 **메커니즘은 불변**(포지셔닝/문구만). 라이브 수정은 Constitution 1(승인 게이트) 유지.

### Fixed (v3.17.0)

- (없음 — 계획 골격 보강 + 역할 경계 재조준 릴리스)

## [3.16.0] - 2026-06-11

`/cc`(실행)의 검증·완결 측 형제 **`/ccp`** 신설로 2×2 매트릭스(plan/execute × 표준/딥) 완성. 사용자 요청: "구현된 게 무엇이든 무슨 수를 써서라도(Playwright 등) 진짜 작동하는지 자가 검증하고, 안 되면 고쳐서 확실히 마무리." Codex 교차 협의(`/cpp` S4 하드게이트)로 안전장치 보강. 더불어 4개 오케스트레이션 스킬에 5분 진행보고 공통 규칙.

### Added (v3.16.0)

- **신규 skill `/ccp` (Lens Power Verify) — 적대적 검증·수복 엔진** (`skills/ccp/SKILL.md`). 이미 만들어진 것(출처 불문 — 다른 세션·수동·PR·방금 빌드)을 받아: P0 입력+"작동"의 정의 → P1 **실제 실행 베이스라인**(Playwright/앱/curl, read-only) → P2 **4 렌즈 적대적 다중검증**(Task 병렬 Skeptic; 기능·엣지오류·회귀통합·UX운영, UI면 +접근성/반응형, API면 +보안/권한, 각자 refute 기본) → P3 **만장일치 게이트**(blocking refute 1+면 fail, warning은 수용/보류 기록) → P4 **최소 수복**(실패 축만, pass 축 freeze) → P5 재검증 루프 → P6 **증거 리포트**(verified true/false). 경계(Codex 합의): `/cc`=만들면서 검증 vs `/ccp`=이미 만들어진 것 독립 감사. 다운그레이드 가드(미구현이면 `/cc` 권유).
- **Codex 교차 협의 반영 안전장치**: read-only 검증 우선, **파괴적 변경(배포·DB migration·대량삭제·외부 결제/메일·프로덕션 쓰기)은 dry-run 또는 승인 없이 금지**. 무한루프 방지 — 최대 5회 + 시간/토큰 예산 + 동일실패 2회 전략전환 + 3회 도달 시 승인. 못 끝내면 done 금지 → verified=false + blocking + 다음 액션(정직한 종료).

### Changed (v3.16.0)

- **5분 진행보고 공통 규칙** (`skills/cc`·`cp`·`cpp`·`ccp`). 장시간 작업 시 5분 주기 진행 한 줄을 4개 오케스트레이션 스킬의 기본 규칙으로 통일. `/cc` 사용자 향 기본값 #2 를 "2분"→"5분"으로 정렬(Monitor Agent 는 이미 5분 주기였음 — 일관성 확보). `/cp`·`/cpp` 절대규칙에 5분 규칙 1줄 추가, `/ccp` 는 native.
- **인벤토리 동기화**: `CLAUDE.md` Skills 표(+`/ccp` 행) + v3.16.0 feat 노트, `README.md`(`/ccp` 섹션 + 페어 안내), `scripts/bump-version.sh`(skills/ccp/SKILL.md 배너 동기화 추가, 12→13 파일). `/cpp` 절대규칙에 "검증·수복은 `/ccp`" 포인터 추가.

### Fixed (v3.16.0)

- (없음 — 신규 기능 + 공통 규칙 릴리스)

## [3.15.0] - 2026-06-11

`/cp` 와 `/cpp` 를 **fast/deep 페어**로 분리. 사용자 피드백: "빠르게 수정하고 빠른 계획 세우는 용도 vs 깊은 계획 세우는 용도, 용도에 맞게 유용하게." `/cp` 는 small 작업에도 Codex·Pre-mortem·HTML 을 강제해 "빠르지" 않았다 — 속도 등급으로 슬림화. `/cpp` 는 "실행만 하면 완성본" 수준의 빌드레디 계획 엔진으로 신설. 인기 spec-driven 프레임워크(GitHub Spec Kit, AWS Kiro, obra Superpowers, BMAD) 벤치마크 반영.

### Added (v3.15.0)

- **신규 skill `/cpp` (Lens Power Plan) — 빌드레디 심층 계획 엔진** (`skills/cpp/SKILL.md`). `/cp` 의 무거운 형제. 9-스테이지 파이프라인: S0 🎯Goal(사용자 언어)+🎬사용장면+📜Constitution(LOCKED) → S1 Clarify-to-Zero(사전 모호성 전량 제거) → S2 전방위 fan-out 조사(Task 도구 6축 병렬 서브에이전트) → S3 Body-Adaptive 딥스펙(도메인 라우터; UI→ASCII 와이어프레임+요소별 상태/문구/데이터바인딩/반응형) → **S4 Codex 교차 협의·합성(양보불가 하드게이트 — 미감지 시 graceful degrade 금지, 정지·보고)** → S5 빌드레디 태스크(정확한 경로+변경+검증+`[P]`/의존, 10–20분 단위) → S6 ✅EARS 검증(WHEN/THEN/SHALL) → S7 Self-Check("되묻기 0?" 체크리스트) → S8 Approve → `/cc` 핸드오프. spine 5개(목표·Constitution·EARS검증·빌드레디실행·진행상황)만 고정, 나머지 본문은 주제 적응형. 다운그레이드 가드(trivial 은 `/cp` 권유). 기존 라이프사이클(docs/tasks·board·/cc 핸드오프) 재사용, lib·`/cp` 무수정.
- **벤치마크 채택**: Constitution(Spec Kit `constitution.md`), Clarify-to-Zero(Spec Kit `/clarify`), 교차일관성 게이트(Spec Kit `/analyze` → Codex 격상), EARS 검증(AWS Kiro), 의존성 wave+10–20분 사이징(Kiro), 빌드레디 태스크 포맷=경로+변경+검증(obra Superpowers writing-plans). 미채택: BMAD 다중 페르소나(과함), 별도 CLI, 7-커맨드 분리.

### Changed (v3.15.0)

- **`/cp` 슬림화 — 속도 등급(Fast/Standard) 도입** (`skills/cp/SKILL.md`). `/cp` 를 **빠른 수정·표준 계획 lane** 으로 재포지셔닝. **Fast 등급**(오타·변수명·한두 파일·빠른 스케치): Codex(P0.5/P2.4)·Plan B·Pre-mortem(P3)·HTML 슬라이드 모두 skip → Goal(간결)→Plan A→md+board→승인 직행. **Standard 등급**(medium): 현행 전체 흐름 유지. **Deep 신호**("프로토타입까지", "아주 디테일하게", "전방위 조사", 화면 전체 설계) 감지 시 진행 전 `/cpp` 제안. **Goal 은 등급 무관 항상 필수** (양보 금지는 등급과 독립). 속도 등급 섹션이 per-phase "항상/필수" 규칙보다 우선. P0.5·산출물 게이트·Pre-mortem·절대규칙에 Fast 예외 명시. Standard PLAN={md,html,board}, Fast PLAN={md,board}.
- **인벤토리 동기화**: `CLAUDE.md` Skills 표(+`/cpp` 행, `/cp` fast/standard 표기) + v3.15.0 feat 노트, `README.md`(`/cpp` 섹션 + `/cp` 속도등급 표기), `scripts/bump-version.sh`(skills/cpp/SKILL.md 배너 동기화 추가, 11→12 파일).

### Fixed (v3.15.0)

- (없음 — 신규 기능 + 리포지셔닝 릴리스)

## [3.14.1] - 2026-06-06

### Fixed (v3.14.1)

- **자동 커밋이 시크릿을 제외하던 규칙 제거 — `.gitignore` 만 존중 (`skills/cc`·`skills/c`·`skills/cps`, `CLAUDE.md`)** — v3.14.0 이 auto-commit 안전 레일에 "시크릿 제외(`.env`·쿠키·세션·토큰 스테이징 안 함)"를 박았는데, 이는 사용자 강한 룰(`feedback_sensitive_files_to_livevil_setting`: 민감파일은 숨기지 말고 의도적으로 버전관리 — 예 livevil-setting)을 정면 위반. 이제 **무엇을 숨길지의 SoT 는 오직 레포의 `.gitignore`** 다. `git add -A` 가 이미 그것을 존중하므로 Lens 는 추가 시크릿 필터를 걸지 않는다 — 추적된 파일(의도적으로 버전관리하는 시크릿 포함)은 그대로 커밋, gitignore 된 것만 빠진다. Phase 7.4 rule #1 + 기본값 설명 + `/c`·`/cps` 블록 + CLAUDE.md config 표 + 감사 리포트 #9 동기화.

## [3.14.0] - 2026-06-06

사용자 관점 릴리스. v3.13.0 이 전부 안쪽(코드·토큰·구조) 작업이었다는 지적에 따라, **사용자가 매번 다시 치던 명령을 스킬 기본 동작으로** 박았다. 전역 `~/.claude/CLAUDE.md` 가 없거나 안 읽히는 환경(cron·타 머신)에서도 `/c`·`/cc` 가 이 기본값을 따른다. 또 대화 마이닝 신기능 제안(`/ch`·`/cx`)은 검토 결과 **둘 다 드롭** — 수요 측의 진짜 가치는 새 스킬이 아니라 이 기본값들이었다.

### Changed (v3.14.0)

- **`autoCommitOnComplete` 기본값 `false` → `true` (`lens.config.json`)** — 게이트 통과 시 `/cc`·`/cps` 가 자동 commit+push. 강한 안전 레일(시크릿 제외·기본 브랜치 보호·diverged 보고만·force-push 금지). 반복되던 "커밋하고 푸시해" 제거. 끄려면 `false`. `/cc` Phase 7.4 문구 동기화.
- **`/c`·`/cc` "사용자 향 기본값" 블록 신설 (`skills/c/SKILL.md`, `skills/cc/SKILL.md`)** — 반복 명령을 스킬 레벨 기본 동작으로: 산출물 **풀 경로 자동 보고**("어디 저장했어?" 제거) · 장시간 작업 **자동 진행보고**("N분마다 보고해" 제거) · **즉시·끝까지 실행**, 헤지·떠넘김 금지("지금 해 / 니가 해" 제거) · 단 **위험·시각 변경은 보고-먼저** 예외("보고 먼저 하고 적용" 제거).
- **CLAUDE.md config 표** — `autoCommitOnComplete` 기본값 `true` 반영.

### Removed (v3.14.0)

- **대화 마이닝 신기능 제안 `/ch`·`/cx` 드롭** — `/ch`(운영 헬스체크)는 범용 일반화 불가("정상"의 정의가 레포마다 달라 공통 불변식 0; `make`/`npm run` 이 이미 그 러너). `/cx`(세션 핸드오프)는 전제 약함(`initSession()` wipe 는 의도된 동작일 가능성 — 고칠 건 docstring 한 줄; 핸드오프 가치는 네이티브 `--resume`/`/cp` 재개와 겹침). 계획 문서 제거. 감사 리포트에 두 드롭 + §3.5(수요 가치=반복 명령 기본값화) 기록.

## [3.13.0] - 2026-06-06

Lens 자가 현대화 릴리스. 새 스킬 `/cr` 가 Lens 자신을 주기적으로 감사한다 — Claude Code + Codex 가 네이티브로 가져간 능력(공급)과 사용자의 실제 세션 패턴(수요)을 양면 대조해 각 기능을 KEEP/THIN/OBSOLETE 로 분류하고, 업그레이드·편의 개선·net-new 기능을 제안한다. 첫 실증 감사(멀티에이전트 워크플로, 25+19 agents)에서 나온 14개 우선조치 중 9개를 이번 릴리스에 함께 반영. 핵심 발견: 네이티브 4종(Dynamic Workflows·per-agent 모델 서브에이전트·/goal·plan mode)이 /c·/cc·/cp 의 *엔진*을 흡수했으나 OBSOLETE 는 0 — 디스크 영속·cross-vendor 이종검증·Karpathy 계약 *코어*는 생존. 상세: `docs/history/2026-06-05-lens-modernization-audit.md`.

### Added (v3.13.0)

- **신규 스킬 `/cr` (Lens Review) — `skills/cr/SKILL.md`**: 자가 현대화 감사. 레지스트리의 "가정된 네이티브 공백"을 라이브 probe(로컬 CLI/도구표) + 공식 체인지로그(fallback)로 대조 → 노후도 분류 + 업그레이드/편의 + (deep)대화 마이닝 신기능 제안 → 리포트(md+HTML+board) → 고신뢰 건 `/cp` 핸드오프. **OBSOLETE 는 코드 자동삭제 0, 제안만**. fetch 실패는 UNKNOWN-degrade(false-obsolete 방지).
- **능력 가정 레지스트리 — `docs/rules/capability-assumptions.json`**: 11행(네이티브 능력 단위) × {affects_lens, assumed_native_gap, gap_closed_signal, signal_method(probe/web/both), false_obsolete_risk}. `/cr` 의 SoT 데이터.
- **`lib/capability-audit.js`**: 감사 상태(`.lens/capability-audit-state.json`) read/`stamp` + `isLensRepo()` 이중확인 + 레지스트리 해시 + 알림 포맷. CLI `stamp`/`nudge`.
- **SessionStart staleness 알림 — `hooks/session-start.js`**: Lens 레포에서만, 기간 초과 또는 레지스트리 해시 변경 시 한 줄. **네트워크 호출 0**.
- **Pass-1 감사 리포트 + 신기능 계획**: `docs/history/2026-06-05-lens-modernization-audit.md`, `docs/tasks/`(/cr 계획 + 대화 마이닝 발견 `/ch`·`/cx` 계획).
- **config 키 — `lens.config.json`**: `capabilityAuditNudge`(기본 true), `capabilityAuditIntervalDays`(기본 30), `autoCommitOnComplete`(기본 false).

### Changed (v3.13.0)

- **Codex 코드리뷰 구조화·git-aware (`docs/rules/codex-integration.md`, `skills/cc/SKILL.md`)**: Phase 4.5 를 `codex exec review --uncommitted --output-schema --ephemeral` 로 전환(라이브 0.137 실측 통과). 수동 diff 주입·awk PASS/FAIL 휴리스틱 제거. 구버전은 자유형 fallback.
- **codex `service_tier=fast` 통일 (`docs/rules/codex-integration.md`)**: `priority` 는 레거시 별칭으로 강등. `gpt-5.5`/티어 서버측 검증 폐기 대비 버전무관 fallback 명시.
- **`/cc` Phase 7.4 자동 커밋+동기화 (opt-in) + Phase 1.5 헤드리스 폴백**: 게이트 통과 시 `autoCommitOnComplete` 면 commit+sync(시크릿 제외·기본 브랜치 보호·diverged 보고만). `LENS_NONINTERACTIVE=1`(cron) 이면 AskUserQuestion 게이트가 hang 대신 plan-only/자동승인 폴백.
- **`/cps` 완료 후 자동 커밋 (opt-in) — `skills/cps/SKILL.md`**.
- **PostToolUse 컨텍스트 주입 (`hooks/post-tool-task.js`)**: 직전 Task status/실패사유를 `additionalContext`(모델이 읽는 유일 필드)로 노출 — write→consume 단절 해소.
- **`/cs` `--json` 모드 (`scripts/git-sync-all.sh`, `skills/cs/SKILL.md`)**: `{pulled,pushed,unchanged,diverged,failed}` 구조화 출력(사람 출력은 stderr). set -u 빈배열 안전(bash 3.2 대비).
- **추천기 기본 off — `lens.config.json` `autoRecommend:false`**: 매 메시지 자동제안 nag 제거(추천기가 hollow — triggers 빈약·score 노이즈). 네이티브 Skills 발견에 위임. SessionStart 의 빈 Plugin Discovery 블록 제거(+ 고아 import 정리).

### Fixed (v3.13.0)

- **`/cu` codex 오탐 (`scripts/cu.py`)**: VSCode 번들 codex(alpha 케이던스)를 GitHub stable 과 비교해 "항상 update available" 뜨던 것 → vscode kind 면 `needs_update=null`(❓).
- **`/cs` 미구현 드리프트 (`skills/cs/SKILL.md`)**: "Stop 훅이 결국 auto-commit" 암시 제거(`stop.js` 는 git 동작 0).
- **문서 드리프트 (`CLAUDE.md`)**: "60+ known plugins" → 실제 `KNOWN_PLUGINS` 빈 상태 반영.

### Deprecated (v3.13.0)

- **`lib/plan-manager.js` 생성 절반 `@deprecated`**: `generatePlanContent`(8개국어 dict)·`extractGoal`·`validatePlanStructure`·`updatePlanStatus`·`save/loadPlanState`·`parsePlanFrontmatter` 는 런타임 호출자 0(검증됨) — `/cp` SKILL.md 가 직접 plan 문서를 작성. 백업/참조용으로 유지, 릴리스 동기화 의무 아님. 라이브 절반(`formatPlanSummary`/`ensurePlansDir`)은 유지.

## [3.12.2] - 2026-06-01

`/cu` 의 codex / gh 자동 처리 범위 확장. v3.12.0 의 첫 구현은 "Windows = codex 는 VSCode 번들 가정 + gh 는 winget 명령 안내만" 으로 단정해 둘 다 무조건 수동(`exit 3`) 으로 떨궜는데, 실제로는 `which codex` 경로(`AppData/Roaming/npm/...` → npm 글로벌)와 `winget list --id GitHub.cli` 소스 확인으로 자동 처리 가능했다. 이번 릴리즈에서 양쪽 다 sniff 해서 자동 가능하면 자동 실행, 식별 안 되면 기존처럼 명령만 안내로 떨어지게 보강.

### Changed (v3.12.2)

- **`scan_codex()` install-kind sniffing (`scripts/cu.py`)** — `shutil.which("codex")` 결과 경로로 `npm` / `vscode` / `unknown` 분기. npm 글로벌(`AppData\Roaming\npm`, `node_modules` 등) 이면 `can_auto=True` + `upgrade_cmd="npm install -g @openai/codex@latest"`, VSCode 확장 번들(`.vscode/extensions/openai.chatgpt-...`) 이면 기존 수동 안내, 식별 불가면 안전쪽으로 수동 안내.
- **`scan_gh()` 패키지매니저 소스 검출 (`scripts/cu.py`)** — Windows 에서 `winget list --id GitHub.cli` 출력에 "winget" 소스가 잡히면 `winget upgrade --silent --accept-source-agreements --accept-package-agreements --disable-interactivity` 로 자동 처리. macOS 는 `shutil.which("brew")` 통과 시 `brew upgrade gh` 자동. 그 외(apt/dnf/pacman/scoop/manual) 는 기존 수동 안내 유지.
- **upgrade 디스패처에 `_upgrade_codex_npm` / `_upgrade_gh_winget` / `_upgrade_gh_brew` + `_manual_hint` 분리 (`scripts/cu.py`)** — `cmd_upgrade()` 의 cli:codex / cli:gh 분기를 install-kind / 패키지매니저 감지로 다시 그어 자동 가능하면 즉시 자동, 아니면 `_manual_hint()` 로 exit 3.
- **`/cu` SKILL.md "What it does NOT do" 갱신** — "system package manager 가 필요한 CLI 는 무조건 수동" 단정 문구를 "per-CLI sniffing" 으로 교체. README 의 Auto-upgrade path 문구도 codex npm / winget gh / brew gh / 식별 불가 분기 명시.

### Fixed (v3.12.2)

- **codex / gh 가 실제로 자동 가능한 환경에서도 항상 exit 3 로 떨어지던 문제** — Windows + codex npm 글로벌 + gh winget 박스에서 `/cu` 가 두 CLI 를 매번 "수동 업데이트 필요" 로 안내해 사용자가 직접 명령을 복붙해야 했음. 이제 같은 박스에서 6/6 모두 자동 처리.

## [3.12.1] - 2026-06-01

Windows Python Store stub(`python3` exit 49) 함정이 `scripts/upgrade.sh` 에 그대로 남아 있어 `/lens-upgrade` 가 박스에 따라 즉시 깨지던 문제 핫픽스. v3.12.0 의 `cu.sh` 에는 이미 들어가 있던 fix(actual `--version` 실행으로 stub 회피)를 `upgrade.sh` 에 backport.

### Fixed (v3.12.1)

- **`/lens-upgrade` Windows Python Store stub 회피 (`scripts/upgrade.sh`)** — `command -v python3` 가 Store stub 을 truthy 로 잡아 `python3 upgrade.py` 호출이 exit 49 로 즉사하던 문제. cu.sh 와 동일한 패턴(python3/python/py 순서로 `--version` 직접 실행) 으로 교체. 실제 Python 이 PATH 에 있는데도 lens 업그레이드가 안 되던 Windows 박스에서 unblock.

## [3.12.0] - 2026-06-01

신규 skill `/cu` (Lens Update) 추가. `/lens-upgrade` 는 lens 한 가지만 다루지만, `/cu` 는 **이 컴퓨터에 실제 설치된 모든 CLI(Claude Code, Codex, gh)와 모든 Claude Code 플러그인**을 스캔해 현재/최신 버전을 비교하고, 사용자가 다중선택으로 고른 항목만 업그레이드한다. 컴퓨터마다 설치 상태가 다르다는 전제 위에 설계 — 검출 못 한 항목은 결과에 아예 나오지 않으므로 "없는 도구를 발견했다" 류의 환각이 구조적으로 차단된다.

### Added (v3.12.0)

- **신규 skill `/cu` (Lens Update)** — 5단계 절차: ① `scripts/cu.sh scan` 으로 설치 항목 JSON 산출(CLI 3종은 `--version` + GitHub releases/tags, 플러그인은 `installed_plugins.json` + 마켓플레이스 clone) → ② 표 렌더 + needs_update 표시 → ③ `AskUserQuestion(multiSelect)` 로 어떤 항목을 업그레이드할지 확인(CLI/Plugin 4-옵션 한도 회피 분리) → ④ 선택 항목마다 `cu.sh upgrade <id>` 실행(자동 가능: `claude update`·`claude plugin update`·lens는 `/lens-upgrade` 위임; 수동 안내: `winget`·`brew`·VSCode 확장은 명령만 출력하고 exit 3) → ⑤ 성공/실패/수동 분류 보고. (`skills/cu/SKILL.md`)
- **`scripts/cu.py` 스캐너 + 업그레이드 디스패처** — stdlib only. `shutil.which` 로 Windows `.cmd` shim 해결, `git ls-remote` 폴백으로 commit-SHA-as-version 마켓플레이스(claude-plugins-official 같은 로컬 경로 source) 의 최신 SHA 비교 지원, Windows Python Store stub(`python3` exit 49) 회피 wrapper, `sys.stdout.reconfigure(utf-8)` 로 콘솔 mojibake 차단.

### Changed (v3.12.0)

### Fixed (v3.12.0)

## [3.11.0] - 2026-05-30

Codex 호출과 Claude 실행을 **깊게+빠르게**로 통일. 토큰 비용은 고려하지 않는다(사용자 방침) — codex 는 항상 최고 추론(`xhigh`) + 큐 우선권(`priority`), Claude 측 워커·슈퍼바이저·QA 는 항상 `opus`. 더불어 background 병렬 모델에 안 맞던 군더더기(blocking timeout, 취약한 stdout awk 파싱)를 제거하고 모델 표기 drift(GPT-5.2 → gpt-5.5)를 정리. 실측 근거(gpt-5.5): `low` 추론은 `xhigh` 보다 토큰 ~6배 + 속도 이득 0 → xhigh 가 소규모에서 오히려 싸고 빠름. (계획: `docs/tasks/2026-05-30-codex-call-deep-fast-upgrade.md`)

### Added (v3.11.0)

- **codex 표준 호출에 깊이·속도 다이얼 명시 (`docs/rules/codex-integration.md` §4)** — `-m gpt-5.5 -c model_reasoning_effort=xhigh -c service_tier=priority -o "$OUT"`. reasoning_effort(품질)와 service_tier(큐 우선권)는 독립 다이얼이라 동시 적용. "왜 xhigh+priority" 근거 단락 + 실측 수치 추가.
- **`-o` 본문 수거 + 고유 파일명 규칙 (§5)** — `-o "$OUT"`(`mktemp /tmp/codex_XXXXXX.txt`)로 최종 답변만 파일 수거. background 병렬 호출(Phase 0.5·2.4·4.5) 간 파일명 충돌 방지.

### Changed (v3.11.0)

- **Claude 모델 배정 Opus 우선 (`skills/cc/SKILL.md`)** — Worker(전 난이도)·Supervisor·QA = `opus` 고정(난이도 무관). Monitor 만 `haiku` 유지(대시보드 상태 폴링 — opus 품질 이득 0인 유일 예외). 모델 할당 테이블·ASCII 다이어그램·난이도 매핑·Supervisor 모델 선택 로직·예시 일괄 갱신. "비용 효율" 문구 → "품질 우선". (`/cp` 는 Phase 3.1 pre-mortem 이 이미 opus — 변경 없음.)
- **codex 호출/수거 참조 통일 (`skills/cp/SKILL.md`, `skills/cc/SKILL.md`)** — Phase 0.5·2.4·3.2(cp)·4.5(cc)의 흩어진 직접 인용(`codex exec "..."`, `^codex$`~`tokens used` awk)을 §4/§5 참조로 통일.

### Fixed (v3.11.0)

- **blocking timeout 제거 (`docs/rules/codex-integration.md` §7)** — 과거 30초 `timeout 30 bash -c` 패턴은 동기 호출 시대의 잔재. 현재는 background 병렬이라 Claude 가 기다리지 않으므로 모순. "gate 에서 ready 면 수거, 아니면 degrade(기다리지 않음)"로 교체 — 숫자 timeout 없음. cp/cc 의 "timeout" 어휘도 "미응답/실패"로 정리.
- **모델 표기 drift (`docs/rules/codex-integration.md`)** — `GPT-5.2-Codex` → `gpt-5.5`(이 codex 확장 빌드가 노출하는 실제 모델). 성능 표의 응답시간·토큰 수치를 실측 기반으로 갱신.

## [3.10.0] - 2026-05-27

문서 라이프사이클 자동화 강화. 신규 skill `/cps` 로 어떤 레포든 "어디부터 읽고 질문을 어느 문서로 보낼지" 안내하는 진입점 문서(`docs/START_HERE.md`)를 실제 docs 스캔 기반으로 만든다. 더불어 `/cp done` 이 새 task 만이 아니라 방치된 기존 task 까지 전수 재평가해 완료분을 일괄 정리 제안한다. (예시 산출물 양식: `livevil-contents/docs/START_HERE.md`)

### Added (v3.10.0)

- **신규 skill `/cps` (Lens Start)** — 어떤 레포든 `docs/START_HERE.md`(레포 first-read 진입점 + 질문 라우팅)를 생성/갱신. 5단계 절차: ① 실제 docs 인벤토리 수집(`docs/**/*.md` 단 START_HERE 자신 제외 + 루트 README/CLAUDE.md, 제목 없으면 파일명 fallback) → ② 4섹션 조립(What This Repo Does / What This Repo Is Not / Current First-Read Path / Fast Answer Rules) → ③ 기존 파일 있으면 diff+승인 게이트(비파괴) → ④ Write(`docs/` 없으면 생성) → ⑤ CLAUDE.md 포인터 조건부 1줄 주입. **허구 경로 0 원칙**: Glob 미확인 경로 나열 금지, 근거 부족은 `(Not documented yet)`. (`skills/cps/SKILL.md`)

### Changed (v3.10.0)

- **`/cp` DONE 모드 Phase 1 강화** — "활성 작업 확인"이 단순 목록 표시 + 사용자 선택에서, **`docs/tasks/` 의 기존 task 전수 재평가**로 격상. Phase 1.1(체크리스트 완료율 + `✅ 검증` 표 + `## 진행상황`·CHANGELOG/CLAUDE.md Version 기반 신호 검토) → Phase 1.2(완료추정 / 진행중 / 수동확인필요 3분류, 신호 상충 시 안전쪽 우선) → Phase 1.3(완료추정 묶음 일괄 아카이브 AskUserQuestion, Approve 문구에 "원본 task 삭제" 명시, Modify 는 multiSelect 재질문) → Phase 1.4(안전 규칙: 분류는 추정일 뿐·자동삭제 금지·수동확인필요는 묶음 제외). **DONE Phase 2~4 흐름 불변**. (`skills/cp/SKILL.md`)
- **CLAUDE.md Skills 표 + README** — `/cps` 행 추가.

### Fixed (v3.10.0)

## [3.9.0] - 2026-05-26

Codex 를 "Claude 결과의 부분 검토자"에서 **공동 조사자·공동 검증자**로 격상. Claude 혼자 계획하고 코딩하면 놓치고 삽질하는 게 많다 — 조사·계획·개발 전 과정을 Claude ‖ Codex 이종 모델로 **더블 검증**한다. trivial 제외 항상 적용, Codex 부재/실패는 graceful degrade.

### Added (v3.9.0)

- **`/cp` Phase 0.5 — Codex 병렬 독립 조사** — Goal 정의 직후 Codex 를 **백그라운드**(Bash `run_in_background`)로 띄워 레포를 스스로 읽고 자기 접근안+리스크+관련 파일을 내게 한다. Claude 는 기다리지 않고 Phase 1(자기 Plan A 설계)을 병렬 진행. Codex 는 더 이상 "Claude 안의 검토자"가 아니라 독립 조사자. (`skills/cp/SKILL.md`)
- **`/cp` Phase 2.4 — 듀얼 합성·교차검증** — Claude 안 vs Codex 안을 **합의/분기**로 분류. 합의는 고신뢰 lock, 분기는 Claude 가 코드를 직접 재확인(Read/Grep/Bash)해 해소 — 객관 판정 불가면 trade-off 근거와 함께 선택하고 문서에 기록(사용자가 승인 게이트에서 확인). plan 문서에 `## 🔀 듀얼 합성` 섹션 신설. (`skills/cp/SKILL.md`, `lib/plan-manager.js`)
- **`/cc` Phase 4.5 — Codex 코드리뷰 게이트** — 매 반복의 코드 변경(diff)을 Codex 가 Supervisor 와 **병렬**로 독립 리뷰(버그·엣지·보안·회귀, 마지막 줄 PASS/FAIL). **Supervisor pass + Codex pass 둘 다**여야 Phase 6 진입 — Codex FAIL/high 지적이면 Supervisor pass 여도 fix_instructions 에 병합해 재할당. (`skills/cc/SKILL.md`)
- **`lib/plan-manager.js` `generatePlanContent()` 듀얼 합성 렌더링** — `planData.dualSynthesis = {agreements, divergences:[{point,claude,codex,chosen,rationale}]}` 제공 시 `## 🔀 듀얼 합성` 섹션 출력(옵션, 다국어 제목). 미제공 시 미출력 — REQUIRED_SECTIONS 불변, validate 영향 없음.

### Changed (v3.9.0)

- **`docs/rules/codex-integration.md` 확장** — 사용 지점을 pre-mortem 1곳 → 4곳(조사/합성/pre-mortem/코드리뷰)으로 갱신. §8.5 "듀얼 검증 호출 패턴" 신설: `run_in_background` 병렬성, 조사·리뷰는 프로젝트 루트에서 실행(파일 접근), 판정 파싱(PASS/FAIL + high), graceful degrade.
- **`/cp` Phase 3 Pre-mortem 중복 호출 회피** — Phase 0.5 에서 Codex 조사가 돌았으면 Codex 의 리스크 시각은 Phase 2.4 합성에서 통합됐으므로 Pre-mortem 의 Codex 호출은 skip(Opus 단독). Phase 0.5 skip 시(부재/handoff)만 Codex 병렬. quota 절약.
- **산출물 파일 링크 풀 경로 강제 (`skills/cp/SKILL.md` + `skills/cc/SKILL.md`)** — 보고·후속 안내에서 deliverable 파일은 bare 이름(`board.html`) 금지, 프로젝트 루트 기준 전체 경로 클릭 링크(`docs/tasks/{id}.md` 등)로 제시. 양 스킬 절대 규칙에 명시.

### Compatibility (v3.9.0)

- 더블 검증은 **trivial(오타·변수명·한 줄 수정)·비-코드 작업 skip**, Codex **부재/실패/timeout 은 graceful degrade**(Claude/Supervisor 단독 + 플래그, 블로킹 금지) — 기존 단일 모델 흐름이 그대로 fallback.
- v3.8.0 의 사람 중심 Goal 2층 구조와 직교 — 듀얼 합성·리뷰는 그 위에 얹힌 검증 레이어. plan 문서 신규 섹션(`🔀 듀얼 합성`)은 옵션이라 기존 문서/`validatePlanStructure()` 에 영향 없음.

## [3.8.0] - 2026-05-26

`/cp` 의 Goal 을 **사람 중심 2층 구조**로 재설계. 기존 Goal 은 "POST /api/users 가 201 반환" 같은 개발자 검증어를 강제해 사용자가 자기 계획서를 읽고도 판단할 수 없었다. 이제 🎯 목표는 "무엇이 가능해지는가"(사람 언어)만, 기술 증거는 ✅검증 표로 완전히 분리한다. 사용자가 읽고 승인하는 층과 기계(/cc·/goal)가 판정하는 층을 나눴다.

### Changed (v3.8.0)

- **Goal = 사람 언어 2층 구조 (`skills/cp/SKILL.md` Phase 0 / 2.5 / 문서 품질 규칙)** — 🎯 목표 문장은 "이 작업이 끝나면 무엇이 가능해지는가" 를 사람 말로(함수명·HTTP 코드·SQL·클래스명·경로 등 기술 토큰 금지). `201`·`user row`·`exit 0` 같은 기술 증거는 전부 ✅검증 표로 격리. 목표 문장은 사용자용, 검증 표는 기계용.
- **Goal 품질 게이트 강화 (Phase 0 / Phase 5.0)** — ① 목표 문장에 기술 토큰이 있으면 reject → 검증 표로 이동, ② 각 목표가 ✅검증 ≥1행으로 매핑 안 되면(=모호) reject. 통과 못하면 Approve 거부, Modify 강제.
- **`lib/plan-manager.js` 전면 동기화** — `generatePlanContent()` 가 새 2층 구조 생성: Goal 은 사람 언어 plain bullet(체크박스 제거), 검증표에 `종류`(auto/manual) 칼럼 추가, 8개 언어 헤더 dict 를 사람 중심 라벨로 교체(goal/deliverables/verification/vCriterion 값 변경 + `vKind` 신설 + 사장된 `criteria` 키 제거). 데이터 필드 `goal.verification = [{signal, method, expected, kind}]`. successCriteria(사람 목표) 미스 시 deliverables 폴백, verification 미제공 시 outcomes 로 manual 행 생성.
- **핸드오프 계약 분리 — 양방향 동기화 (`skills/cp/SKILL.md` + `skills/cc/SKILL.md`)** — `[GOAL]` = 사람 언어, `[SUCCESS_CRITERIA]` = 🎯 사람 목표 그대로, `[VERIFICATION]` 표에 `종류` 칼럼 추가. 수신측 `/cc` 도 4칼럼 페이로드 + Phase 6 QA 를 동기화: `종류=auto` 행은 명령 직접 실행, `종류=manual` 행은 **자동 pass 처리 금지**(사람 확인 대기로 transcript 명시).

### Added (v3.8.0)

- **Goal 인터뷰 (Phase 0.0)** — 요청이 모호하거나 사람 목표가 불명확하면 사람 언어 질문 2개("무엇을 할 수 있게 되나요?" / "무엇으로 확인하나요?")로 목표를 끌어낸다. 기술 검증은 Claude 가 답변에서 역으로 도출 — 사용자에게 묻지 않음.
- **Goal 분해 / 서브골 (Phase 0.2)** — large 작업은 목표를 사람 언어 서브골 리스트로 쪼개고 각 서브골→검증행 매핑 + 선택적 `의존: N` 표기. small/medium 은 단일 목표 리스트.
- **`extractGoal()` 다국어 + 신구조 파싱** — 헤더를 🎯/Goal/목표/目標/目标/Ziel/Objectif/Objetivo/Obiettivo 로 인식(기존엔 영어 "Goal" 만). v3.8 신구조의 plain-bullet 사람 목표를 successCriteria 로 추출하면서, 레거시(체크박스=기준 / plain=deliverables) 구조도 그대로 호환.

### Compatibility (v3.8.0)

- 런타임 경로는 `/cp` 가 SKILL.md 를 따라 md 를 직접 작성하는 것 — `generatePlanContent()` 는 백업 생성기(선례: `docs/tasks/2026-05-16-cp-goal-first-overhaul.md`). 이번 전면 동기화로 백업 생성기도 신구조와 일치.
- 기존 v3.4–3.7 형식 plan 문서(개발 중심 Goal + 체크박스 성공 기준)는 `validatePlanStructure()` 통과 그대로 유지(섹션 alias 가 🎯/✅/목표/검증 모두 인식). `extractGoal()` 도 레거시 체크박스 구조를 계속 파싱.

# Changelog

## [3.7.0] - 2026-05-23

네이티브 Claude Code `/goal` 연동 + plan 문서에 `✅ 검증(Verification)` 섹션 신설(필수). Goal 이 "무엇을(성공 기준)"에 더해 "어떻게 검증하나(방법·기대 결과)"까지 정의하도록 강제 — 이 표가 `/cc` QA 의 실행 절차이자 네이티브 `/goal` 평가자의 증거 소스로 연결된다.

### Added (v3.7.0)

- **`✅ 검증 (Verification)` 섹션 — plan 문서 필수 구조** — 각 성공 기준을 `검증 방법(명령/액션)` + `기대 결과(pass 판정)` 표로 정의. `lib/plan-manager.js` `generatePlanContent()` 가 Goal 직후 표 생성(8개 언어 헤더 `verification`/`vCriterion`/`vMethod`/`vExpected`), `goal.verification = [{criterion, method, expected}]` 데이터 필드 신설. 미제공 시 `successCriteria` 로 폴백 행 생성. (`lib/plan-manager.js`, `skills/cp/SKILL.md`)
- **`REQUIRED_SECTIONS` 에 `Verification` 추가 + 다국어 `SECTION_ALIASES`** — `validatePlanStructure()` 가 검증 섹션 누락을 차단. `/cp` Phase 0 Goal 게이트도 3→4 조건(각 기준에 검증 방법 정의)으로 강화, 핸드오프 페이로드에 `[VERIFICATION]` 블록 추가(cp↔cc 양방향). (`lib/plan-manager.js`, `skills/cp/SKILL.md`, `skills/cc/SKILL.md`)
- **네이티브 `/goal` 연동 (Claude Code v2.1.139+)** — `/cp` Execute 시 SUCCESS_CRITERIA 로 조립한 `/goal … or stop after N turns` 명령 한 줄을 출력해 사용자가 harness-강제 실행을 선택 가능. `/cc` 는 SlashCommand 도구 부재로 자동 실행 불가 → 출력+안내 방식. 기존 Skill-도구 핸드오프는 그대로(추가 옵션, 비대체). (`skills/cp/SKILL.md`)
- **`/cc` 네이티브 `/goal` 호환 — 증거 transcript 명시 의무** — `/goal` 평가자(Haiku)는 도구 없이 대화 내용만 판정하므로, Phase 6 QA 가 각 SUCCESS_CRITERIA 의 증거(명령 출력·exit code·파일 상태)를 transcript 에 남기고 `[VERIFICATION]` 의 검증 방법을 그대로 실행하도록 규정. (`skills/cc/SKILL.md`)

### Fixed (v3.7.0)

- **`validatePlanStructure()` placeholder 오판 (검증 명령 회귀 방지)** — 미완성 템플릿 토큰 탐지 정규식 `/\{[a-z_]+\}/i` 가 검증 방법의 `curl -w %{http_code}`·`${VAR}` 같은 shell/curl 문법을 "미해결 placeholder" 로 오판하던 문제. negative lookbehind `(?<![%$])` 로 제외. 실제 누락 토큰(`{slug}` 등)은 계속 탐지. (`lib/plan-manager.js`)

### Compatibility (v3.7.0)

- 기존 v3.4–3.6 형식 plan 문서(검증 섹션 없음)는 `validatePlanStructure()` 에서 `missing: ['Verification']` 반환 — v3.4.0 전례와 동일한 advisory(하드 블록 아님). 신규 문서 또는 `/cp Modify` 로 검증 섹션 추가 시 통과. 코드 생성기는 `verification` 미제공 시 `successCriteria` 로 폴백 행을 만들어 섹션 자체는 항상 존재.

## [3.6.5] - 2026-05-22

SessionStart auto-pull 을 기본 OFF(opt-in)로 전환 — 느린 멀티레포 fetch 가 세션 시작을 지연/중단시키던 root cause 차단.

### Changed (v3.6.5)

- **SessionStart auto-pull 기본 OFF (opt-in 전환)** — `LENS_SYNC_AUTO_PULL` 의 의미가 opt-out(`=0` 으로 끔, 기본 ON)에서 opt-in(`=1`/`true` 로 켬, 기본 OFF)으로 바뀜. 기본 세션 시작 경로에서 git fetch/pull 네트워크 I/O 를 완전히 제거. 명시적 `/cs pull` 은 이 게이트와 무관하게 동작하므로 on-demand sync 는 그대로 가능. 자동 sync 가 필요하면 env 에 `LENS_SYNC_AUTO_PULL=1` 설정. (`hooks/sync-pull.js`)
- **auto-pull 을 기본 동작처럼 설명하던 문서 정정** — opt-in 으로 표기 통일: `plugin.json`·`marketplace.json` description, `skills/cs/SKILL.md` 3곳(Why /cs · Hook complement · Relationship). (`.claude-plugin/*`, `skills/cs/SKILL.md`)

### Fixed (v3.6.5)

- **세션 시작 지연/중단 root cause** — SessionStart 의 sync-pull hook 이 워크스페이스 전 repo(약 23개)를 동기적으로 pull 하면서 cold start 가 ~59.6s 까지 도달, host(VS Code Claude Code 확장)의 세션 초기화 예산(~60s)을 거의 초과해 시작이 지연/중단되던 문제. hook timeout 은 90s 로 잡혀 있어 init 예산을 넘길 수 있었음. 기본 OFF 전환으로 시작 경로의 무제한 네트워크 I/O 자체를 제거해 해결(timeout 값 자체는 opt-in pull 을 위해 90s 유지). (`hooks/sync-pull.js`, `hooks/hooks.json`)

## [3.6.4] - 2026-05-21

범용 공개 배포 하드닝 — 하드코딩 경로/개인정보 제거 + cross-platform 버그 수정. 5개 스킬 + 스크립트 + manifest/template 전수 코드리뷰(병렬 4-에이전트) 결과 반영. 상세 계획: `docs/tasks/2026-05-21-public-distribution-hardening.md`.

### Fixed (v3.6.4)

- **`/cs` auto-commit author 하드코딩 제거 (B1)** — `git-sync-all.sh` 가 `-c user.name="livevil7" -c user.email="livevil7@gmail.com"` 로 작성자를 강제하던 것 제거. 이제 사용자 본인 git config 사용 (낯선 사용자 커밋이 저자에게 오귀속되던 문제). (`scripts/git-sync-all.sh`)
- **stale repo URL 정정 (B2)** — `CreetaCorp/lens` (renamed, redirect 의존) → 실재 레포 `livevil7/creeta-lens`. plugin.json·marketplace.json·README 9곳. 마켓플레이스 *이름* `CreetaCorp` 와 설치키 `lens@CreetaCorp` 는 유지. (`.claude-plugin/*`, `README.md`)
- **`upgrade.py --dry-run` 거짓 "nothing to do" (M3)** — dry-run 이 `git fetch` 를 건너뛰어 stale marketplace.json 을 읽던 문제. fetch 는 항상 수행(읽기 전용), pull/merge 만 dry-run 에서 skip. (`scripts/upgrade.py`)
- **`upgrade.py` 하드코딩 `master` 브랜치 (M4)** — `git pull --ff-only origin master` → 현재 브랜치 동적 감지(`main` 기본 레포 호환). (`scripts/upgrade.py`)
- **`/cs` push 타겟 하드코딩 (M5)** — pull 은 `@{u}` 에서, push 는 `origin` 고정이라 멀티 remote drift 발생. push 도 upstream 의 remote(`${upstream%%/*}`) 로. (`scripts/git-sync-all.sh`)
- **개인 컨텍스트/끊긴 포인터/하드코딩 경로 제거 (N1~N6)** — 출하 skill·template 에서: `livevil-setting/docs/rules/coding-principles.md` 외부 포인터 → 프로젝트 `docs/rules/`; cs/SKILL.md 개인 레포명·workspace 문구 일반화; 예시 템플릿의 `livevil-contents`·`namane` → generic; codex-integration.md `/c/Users/ADMIN/.vscode` → `$HOME/.vscode`; "Codex GPT-5.2" → "Codex"; cp/SKILL.md `{lens}` placeholder → `${CLAUDE_PLUGIN_ROOT}`. (`skills/*`, `templates/*`, `docs/rules/codex-integration.md`)

### Changed (v3.6.4)

- **`/cs` 가 플러그인 마켓플레이스 clone 도 동기화 (M1)** — `git-sync-all.sh` 기본 ROOTS 에 `~/.claude/plugins/marketplaces` 추가 → 마켓플레이스 clone 이 더 이상 `/cs` 스캔 밖에서 stale 되지 않음. **pull-only 가드**: 마켓플레이스 경로는 fetch+ff-pull 만, auto-commit/push 절대 안 함(플러그인 자기 repo 보호). 개인 스캔루트(`$HOME/livevil-setting`, `$HOME/spotedcrypto-v2`)는 제거(M6). (`scripts/git-sync-all.sh`)
- **`bump-version.sh` macOS(BSD sed) 호환 (M2)** — GNU/BSD `sed -i` 분기 감지(`SEDI` 배열)로 macOS 에서도 동작. (`scripts/bump-version.sh`)
- **`/cp` PLAN 이 md-only 로 끝나는 구조적 결함 차단 (M7)** — Phase 5.0 진입 검사에 **산출물 게이트** 신설: `{id}.md`+`{id}.html`+`board_<repo>.html` 3종이 모두 있어야 Phase 5 진입. 완료된 PLAN = 원자적 3-파일 세트로 재정의. 반복되던 "필수" 경고를 게이트로 대체. (`skills/cp/SKILL.md`)

## [3.6.3] - 2026-05-21

### Fixed (v3.6.3)

- **`/cs` workspace-root 문서가 거짓 절대경로를 안내하던 문제** — `skills/cs/SKILL.md` 의 "Workspace roots" 가 Windows 기본값을 `/c/Users/ADMIN/Documents/GIT` 로 하드코딩 표기했으나, 실제 `git-sync-all.sh` 는 `$HOME` 기반 후보(`$HOME/Documents/Git` 등)를 자동 탐지하며 그런 경로를 쓰지 않음. 잘못된 문서를 믿고 불필요하게 `GIT_ROOTS` 를 넘기게 되는 혼란 유발. 실제 `$HOME` 기반 자동 탐지 동작에 맞게 정정 (코드 변경 없음, 문서 drift 수정). (`skills/cs/SKILL.md`)
- **skill 배너 버전이 여러 릴리스 동안 stale 했던 문제** — `bump-version.sh` 의 치환 정규식이 3-part(`vX.Y.Z`)만 매칭해서, 2-part 배너(`Lens v3.1`, `Lens Multi v3.4`, `Lens Plan v3.5`, `Lens Sync v3.2`)는 매 릴리스마다 조용히 건너뛰어졌음. 4개 skill 배너를 모두 v3.6.3 으로 정렬. (`skills/{c,cc,cp,cs}/SKILL.md`)

### Changed (v3.6.3)

- **`bump-version.sh` 재발 방지 강화** — (1) 치환 정규식의 patch 세그먼트를 optional(`vX.Y(.Z)?`)로 바꿔 2-part 배너도 잡도록 함, (2) 빠져 있던 `skills/cs/SKILL.md` 를 bump 대상(10→11 files)에 추가 (banner + "currently X.Y.Z" prose). (`scripts/bump-version.sh`)

## [3.6.2] - 2026-05-21

### Fixed

- **`/cp` PLAN/DONE 가 md 만 남기고 끝나던 문제** — HTML 보고서+board 생성이 부록 "HTML 보고서 뷰" 섹션에만 있고 PLAN Phase 순서에는 단계로 없어서, Phase 흐름대로 따라가면 HTML 이 생성되지 않았음. **Phase 2.6 (PLAN) / Phase 3.5 (DONE)** 을 필수 단계로 명시하고 "Phase 순서 절대" 규칙에 추가. `reportFormat` opt-in 과 무관하게 PLAN/DONE 은 **md + slide-deck HTML + board 를 한 번에** 산출. (`skills/cp/SKILL.md`)

## [3.6.1] - 2026-05-21

### Fixed

- **Board "convert to html" 버튼 file:// 먹통 수정** — `navigator.clipboard`는 보안 컨텍스트(https/localhost)에서만 동작하는데, 기존 코드가 `window.isSecureContext`를 확인하지 않아 `file://`에서 토스트도 모달도 안 뜨는 문제. `isSecureContext` 게이트 추가 → `file://`에선 곧바로 "수동 복사" 모달로 폴백. (`templates/board.template.html`)

## [3.6.0] - 2026-05-21

### Added (v3.6.0)

- **3-folder board `board_<repo>.html`** — `lib/board-builder.js` (schema v3) 재작성. `docs/tasks/`, `docs/history/`, `docs/rules/` 세 폴더를 단일 뷰로 통합 인덱스. `.md`+`.html` basename 페어링, md 텍스트 인라인(40KB cap), `lens:source-hash` stale 감지. 보드명은 git remote / 디렉토리명에서 자동 추출 (`board_<repo>.html`).
- **`/cp html <md-path>` CONVERT 모드** — md 파일 옆에 슬라이드덱 HTML을 생성(`docs/tasks/` 또는 `docs/history/`), 이후 board 자동 재빌드. 이전에는 md-only 문서였던 것을 HTML 뷰로 변환하는 명시적 진입점.
- **md-only 문서 raw 렌더링** — html 파일이 없는 md 문서는 board에서 raw md를 textContent로 표시(XSS-safe) + "convert to html" 버튼(클립보드에 `/cp html docs/<folder>/<id>.md` 복사)으로 안내.

### Changed (v3.6.0)

- **Board 기본 생성(default-on)** — 이전: `reportFormat: "html"` opt-in 시에만 생성. 이제 `/cp` PLAN/DONE 실행 시 항상 `board_<repo>.html` 재빌드.
- **슬라이드덱 HTML 위치 변경** — `docs/reports/{id}.html` → md 파일과 동일 폴더(`docs/tasks/` 또는 `docs/history/`) 내 생성.
- **`_shared.css` 이동** — `templates/report-shared.css` → `docs/_shared.css`. 보드 및 슬라이드덱이 `../docs/_shared.css` 없이 동일 폴더 기준 참조.

### Removed / Breaking (v3.6.0)

- **`docs/reports/` 중간 폴더 폐지** — 신규 빌더는 `docs/reports/` 를 생성하거나 읽지 않음. **비파괴적 마이그레이션**: 기존 `docs/reports/*.html` 및 `docs/board.html` 은 삭제·수정되지 않음(새 보드 파일명 `board_<repo>.html` 이 달라 공존). 사용자가 직접 html 파일을 해당 폴더로 이동하면 신규 board 에 편입됨.

### Security (v3.6.0)

- **md textContent 렌더링 — XSS-safe** — board 내 md-only 문서는 `innerHTML` 없이 `textContent` 로 삽입. 외부 html 뷰는 `<iframe>` sandbox 격리.

## [3.5.0] - 2026-05-20

### Added (v3.5.0)

- **HTML 보고서 뷰 + Task Board** (`reportFormat: "html"` opt-in) — `/cp` 가 만든 task/history 를 Pretendard 미니멀 슬라이드 보고서(`docs/reports/{id}.html`)로 보고, `docs/board.html` 인덱스에서 카드 클릭 시 오른쪽 panel 에 iframe 으로 즉시 표시.
- `templates/report-shared.css` — 보고서 공통 스타일 (Pretendard / 단일 blue accent / 슬라이드 컴포넌트).
- `templates/report-conversion-spec.md` — 보고서 작성 규칙 + md=SoT 원칙 + `lens:source-hash` 메타.
- `templates/report-history.example.html` (8슬라이드), `templates/report-plan.example.html` (6슬라이드) — 양식 reference.
- `templates/board.template.html` — board UI (Todo/Doing/Done, iframe slide-over panel).
- `lib/board-builder.js` — `docs/reports/*.html` 스캔 → `docs/board.html` 생성. `lens:source-hash` 로 stale 카드 감지, `_shared.css` 최초 1회 배포.

### Changed (v3.5.0)

- **`skills/cp/SKILL.md`** — "HTML 보고서 뷰 + Task Board (reportFormat: html — opt-in)" 섹션 신설. **md = 데이터/상태 SoT, HTML = 파생 뷰** 원칙. PLAN/DONE 모드에서 reportFormat=html 일 때 보고서 HTML 생성 절차 (reference Read → 의미 재구성 → source 메타 기록 → board 갱신).
- **`lens.config.json`** — `reportFormat: "md"` (기본, 하위호환), `buildBoard: false` 추가.

### Fixed (v3.5.0)

(없음)

## [3.4.0] - 2026-05-16

### BREAKING — Goal-first plan document structure (v3.4.0)

`/cp` 가 생성하는 plan 문서의 마크다운 섹션 구조가 완전히 바뀜. 기존 task 파일은 그대로 읽히지만, 새로 생성되는 파일은 새 구조를 따른다.

- **기존 (v3.3.x)**: `Task → Matched Skills → Execution Plan → Expected Outcomes → Risks → Execution Mode → Status`
- **신규 (v3.4+)**: `🎯 Goal (deliverables + success criteria + Done=?) → Plan A (rationale + steps + failure points) → Plan B (trigger + tradeoff + steps) → ⚠️ Risks → Progress → Status`

### Changed (v3.4.0)

- **`skills/cp/SKILL.md` — PLAN 모드 완전 재구성** — Phase 0 (Goal & Deliverable) 신설, Phase 1 (Plan A), Phase 2 (Plan B), Phase 2.5 (문서 작성, 새 템플릿), Phase 3 (Pre-mortem), Phase 4 (TodoWrite), Phase 5 (검토 게이트), Phase 6 (응답). Goal 품질 게이트 + Plan B 의무화 규칙 + `/cp → /cc 핸드오프 프로토콜` 섹션 신설. 핵심 원칙에 "Goal 이 최상위" 추가, 절대 규칙에 "Goal 절대 양보 금지" + "Phase 순서 절대" 추가.
- **`skills/cc/SKILL.md` — Goal-aware 실행 엔진으로 격상** — Phase 0 (/cp 핸드오프 수신) 신설, Phase 1.1 분석에서 Goal/SUCCESS_CRITERIA 우선 정독, Phase 2 TodoWrite 에 SUCCESS_CRITERIA 최상위 등록 명시, Phase 5.0 자동 Plan A↔B 전환 판정 (사용자 confirm 모드, 재시도 한도 3회), Phase 6 QA 에 SUCCESS_CRITERIA 직접 검증 의무, Phase 7 최종 보고에 "Goal 달성: N/N" 형식, Phase 7.4 plan 문서 진행상황 갱신. 절대 규칙에 "Goal 절대 우위" + "핸드오프 페이로드 검증" 추가. v3.1 → v3.4 표기 통일.
- **`lib/plan-manager.js` — `REQUIRED_SECTIONS` 및 `generatePlanContent()` 재작성** — 새 섹션 목록(`Goal / Plan A / Plan B / Risks / Status`), 8개 언어(EN/KO/JA/ZH/ES/FR/DE/IT) 헤더 dict 에 goal/planA/planB/trigger/deliverable/successCriteria 등 키 추가. Plan B 가 없으면 "Plan B 불필요" 자리표시자 자동 삽입. frontmatter `version: 1` → `2` (구조 변경 신호).
- **`templates/plan.template.md` — 새 구조 reference 로 교체** — 런타임 미사용이지만 AI 컨텍스트용. Goal/Plan A/Plan B/Risks/Progress/Status 자리표시자.
- **`CLAUDE.md` Version 섹션** — `Current: v3.4.0` 으로 갱신, `plan-manager.js` exports 목록에 `extractGoal`, `extractPlanBTriggers` 추가.

### Added (v3.4.0)

- **`lib/plan-manager.js` 신규 함수 `extractGoal(content)`** — plan 문서에서 Goal 섹션 파싱 → `{ deliverables, successCriteria, doneDefinition, raw }` 반환. `/cc` 핸드오프 진입 시 SUCCESS_CRITERIA 를 TodoWrite 최상위 항목으로 등록하는 데 사용. best-effort 파서, 인식 못한 형식은 null 반환.
- **`lib/plan-manager.js` 신규 함수 `extractPlanBTriggers(content)`** — Plan A 의 "막힐 수 있는 지점" 블록에서 트리거 추출. `/cc` 가 Supervisor 실패 신호와 매칭해 Plan B 자동 전환 여부를 판정하는 데 사용.
- **`/cp → /cc 핸드오프 프로토콜`** — 양쪽 SKILL.md 본문에 동일 표현으로 박힘. HANDOFF FROM /cp 페이로드 (`plan_doc_path`, `plan_id`, `GOAL`, `SUCCESS_CRITERIA`, `CURRENT_PATH`, `PLAN_A_STEPS`, `PLAN_A_FAILURE_TRIGGERS`, `PLAN_B_TRIGGERS`, `PLAN_B_STEPS`) + 절대 규칙 (Goal 빈 채로 핸드오프 금지 / plan 문서가 SoT / `/cc` 는 Goal 수정 권한 없음 / SUCCESS_CRITERIA 미달 시 done 차단).

### Migration notes

- 기존 `docs/tasks/` 의 v3.3.x 형식 plan 파일은 그대로 읽힘 (frontmatter 구조 동일, `parsePlanFrontmatter` 미수정). 다만 `validatePlanStructure()` 는 새 REQUIRED_SECTIONS 기준이므로 구식 파일은 missing sections 를 반환할 수 있음 — 새 구조로 작성된 파일만 통과.
- `/cc` 의 자동 Plan B 전환은 **사용자 confirm 모드** 로 안전 배포 (Plan A 막힘 신호 감지 시 "Plan B 전환할까요?" AskUserQuestion). 신뢰성 확보 후 향후 자동화 활성화 예정.

## [3.3.3] - 2026-05-16

### Changed (v3.3.3)

- **`lib/plugin-registry.js` — `KNOWN_PLUGINS` 비움** — 외부 플러그인 추천(`superpowers`, `design-council` 패턴 예시) 모두 제거. lens는 lens 자체 기능만 가지도록 정리. `searchRegistry()` / `formatRegistryResults()` API 는 유지(빈 배열일 때 자연스럽게 0건 반환).
- **`lib/skill-scanner.js` — sentry hardcoded 참조 3곳 제거** — Hybrid plugin 감지 주석에서 `e.g. sentry` 제거, 도메인 매칭 정규식에서 `sentry|` 키워드 제거(다른 generic 키워드 유지), `.mcp.json` wrapper unwrap 주석에서 `used by sentry, etc.` 제거. 동작은 generic 하게 유지, brand-specific 참조만 제거.
- **`skills/c/SKILL.md` — gstack priority 섹션 삭제** — 별도 standalone skill 디렉토리(`~/.claude/skills/gstack/`)에 대한 우선순위 매핑 테이블 통째 제거. "Match installed skills" 로 generic화.
- **`skills/cc/SKILL.md` — gstack Priority 섹션 2곳 통째 삭제** — 분해 단계의 매핑 테이블 + 본문의 "스킬 할당" 섹션 모두 제거. "Skill 매칭 확인" 으로 generic화. 외부 MCP 예시 텍스트도 generic 화.
- **`skills/cp/SKILL.md` — Karpathy 4규칙 풀버전 marker 강화** — `(Karpathy — 항상 준수)` → `(Karpathy — MUST FOLLOW · 기본 지침)` 헤더 + 각 규칙의 do/don't 풀버전 인라인. `/c`, `/cc` 와 marker 정합.
- **`.claude/settings.local.json` — 죽은 MCP 권한 정리** — `mcp__plugin_supabase_*`, `mcp__plugin_sentry_*` 등 lens 개발 워크스페이스에서 안 쓰이는 MCP 권한 제거.

### Fixed (v3.3.3)

- **`lib/agent-tracker.js` — 락 fallback 재시도 1회 추가** (린트/QA 발견) — 동시 hook 실행 시 `withFileLock` 첫 시도 실패하면 즉시 무락 fallback 으로 떨어지던 패턴을, 한 번 더 락 시도한 후 fallback 으로 변경. dashboard.json clobber 위험 감소. fail-soft 원칙(사용자 도구 호출 비차단) 유지.

### Note (v3.3.3)

사용자가 다른 모든 플러그인/스킬을 정리하면서 lens 가 외부 의존을 명시적 참조하던 부분을 모두 제거. lens 는 이제 lens 자체만으로 동작하며, 설치된 다른 플러그인이 있으면 generic 스캐닝으로 인식한다.

## [3.3.1] - 2026-05-14

### Added (v3.3.1)

- **`scripts/upgrade.py`** — `upgrade.sh`의 Python 포팅. Windows git-bash의 `sed multi-line` / `grep -P locale` 문제를 회피하기 위한 대안 진입점. `python upgrade.py [--dry-run|--yes|--verbose|--version vX.Y.Z]` 형태로 동일 인터페이스 제공.
- **`lib/hook-utils.js`** — hook 공통 helper 함수 추가 (stdin guard, safe fs wrappers).

### Fixed (v3.3.1)

- **CRITICAL #1 — Hook stdin blocking guard** (`hooks/post-tool-task.js`, `scripts/user-prompt-handler.js`): Claude Code가 stdin 안 보내면 5초 timeout까지 hang하던 패턴 차단. `process.stdin.isTTY` 가드 + fail-soft. lens-qa-review의 CRITICAL #1 해결.
- **CRITICAL #2 — fs.* try/catch graceful degradation** (`lib/agent-tracker.js` 163줄 refactor, `lib/plan-manager.js`, `lib/skill-scanner.js`): 권한/disk full/file corrupt 상황에서 hook 통째로 throw하던 cascade ERROR 차단. 각 fs call을 try/catch로 감싸고 fallback 동작. lens-qa-review의 CRITICAL #2 해결.

### Note (v3.3.1)

v3.3.0이 plugin source format(구조적 fix)을 다뤘다면, v3.3.1은 lens-qa-review에서 미해결로 남았던 CRITICAL 2건(hook stability)을 codex로 fix한 patch release. 이로써 lens-qa-review의 9건 발견사항 중 핵심 4건(CRITICAL 2 + MAJOR 2)이 모두 release에 흡수됨.

## [3.3.0] - 2026-05-14

### Added (v3.3.0)

- **`formatPluginSource(source)` helper export** — `lib/plugin-registry.js`. string과 typed object 양쪽을 안전하게 string으로 렌더링. session-start.js의 Plugin Discovery Registry 표가 이 helper로 source 컬럼을 출력하므로 미래에 다른 source 타입(`marketplace`, `internal-pattern` 등)이 추가돼도 표 형식 안 깨짐.
- **typed source 분기 지원** — `formatPluginSource`가 `type: 'github'` / `'marketplace'` / `'internal-pattern'` / fallback (`source.id || source.repo || source.marketplace`) 4가지 케이스 처리.

### Changed (v3.3.0)

- **`KNOWN_PLUGINS` source 데이터 구조: string → typed object** — 이전 `source: 'ccplugins/awesome-claude-code-plugins'` 형식은 Claude Code 내부 plugin loader가 `'/'` 기준으로 split해서 owner를 marketplace ID로 잘못 해석하던 근본 원인. 새 형식 `source: { type: 'github', repo: '...' }` 는 의미가 명시적이라 같은 오해석이 발생할 수 없음.
- **`searchRegistry()` 견고성** — query가 빈 문자열/null이어도 안전, `keyword`를 `String()`으로 강제 변환.

### Fixed (v3.3.0)

- **`Plugin not available for MCP: X@ccplugins - plugin-not-found` 패턴 영구 차단** — v3.2.2의 KNOWN_PLUGINS 항목 9개 정리는 증상 fix였고, v3.3.0의 source 구조 변경이 근본 fix. 미래에 어떤 plugin이 추가돼도 같은 fake-marketplace lookup이 안 일어남.

### Note (v3.3.0)

backward compat: `formatPluginSource()`가 string도 그대로 통과시키므로 외부 코드가 `source` 필드를 string으로 가정하더라도 안 깨짐. minor bump 기준.



## [3.2.2] - 2026-05-14

### Fixed (v3.2.2)

- **KNOWN_PLUGINS registry 정리** — `lib/plugin-registry.js`에서 사용 빈도 낮은 추천 항목 9개 제거: `brand-guardian`, `content-creator`, `growth-hacker`, `product-sales-specialist`, `pricing-packaging-specialist`, `app-store-optimizer`, `docker-compose`, `playwright-test`, `data-analyst`. 유지: `design-council` (lens 자체 skill), `superpowers` (travisvn 추천).
- **brand-guardian@ccplugins not-found 에러 해소** — `source: 'ccplugins/awesome-claude-code-plugins'` 패턴이 Claude Code plugin loader에서 `ccplugins`를 marketplace ID로 잘못 해석해 `Plugin not available for MCP: brand-guardian@ccplugins - error type: plugin-not-found` 로그가 startup마다 반복되는 문제를 KNOWN_PLUGINS에서 해당 entry 제거로 차단.

## [3.2.1] - 2026-05-14

### Added (v3.2.1)

- **Karpathy 4규칙 헤더 블록** — `/c`, `/cc`, `/cp` 3개 SKILL.md 본문 시작 직후에 4가지 코딩 원칙 (Think Before Coding / Simplicity First / Surgical Changes / Goal-Driven Execution-완화) 박스 삽입. Leader · Worker · Supervisor · QA 모든 phase에서 자동 적용. 출처: <https://github.com/multica-ai/andrej-karpathy-skills>
- **Worker dispatch 프롬프트에도 4규칙 박스** — `/c` Worker prompt template, `/cc` Worker prompt + 재할당 Worker prompt 안에 별도 박스 삽입. SKILL.md 헤더만으로는 spawn된 Worker가 못 읽는 문제 해소. 특히 `/cc`는 N개 Worker 병렬 dispatch라 Rule 3(외과적 변경: 본인 task 외 영역 금지) 명시
- **/cp Pre-mortem과의 관계 명문화** — Phase 2.5 Pre-mortem은 Rule 1("생각 먼저")의 부분 실현. 중복 적용이 아니라 Pre-mortem 단계 자체가 Rule 1의 구체적 실행임을 본문에 명시

### Changed (v3.2.1)

- **Goal-Driven Execution 완화 채택** — 원문은 TDD 강제지만 도메인 분기로 의역. 코드/SDK = TDD, 콘텐츠/문서 = acceptance criteria, 운영 스크립트 = dry-run + 수동 확인, 인프라 = before/after diff. 단순 문서 수정에 과한 검증을 요구하지 않으면서 검증 가능성은 유지

### Note (v3.2.1)

본 patch release는 lens 본체 로직 변경 없음. SKILL.md 본문에 항상 준수해야 하는 코딩 원칙 메타블록을 추가하는 docs/policy 변경. 외부 SoT: `livevil-setting/docs/rules/coding-principles.md` (사용자 환경 종속, 본 plugin과 분리)

## [3.2.0] - 2026-05-04

### Added (v3.2.0)

- **`/cs` Multi-Repo Sync skill** — 워크스페이스 하위 모든 git repo를 일괄 동기화하는 신규 명령어. `pull` (incoming만), `push` (outgoing만), `sync` (둘 다, 기본). Fetch → fast-forward pull → dirty면 auto-commit (`chore: auto-sync YYYY-MM-DD`) → ahead push 4단계 파이프라인. Diverged repo는 손대지 않고 `manual resolve required`로 보고. fail-soft: 한 repo 실패가 나머지를 막지 않음. `skills/cs/SKILL.md`
- **SessionStart auto-pull hook** — 새 세션 시작 시 자동으로 `/cs pull` 실행. 다른 기기에서 push한 변경을 가만히 받음. 끄려면 `LENS_SYNC_AUTO_PULL=0` 환경변수. push는 자동 실행하지 않음 (안전성 우선, 명시적 `/cs` 또는 `/cs push` 필요). `hooks/sync-pull.js`, `hooks/hooks.json`
- **`scripts/git-sync-all.sh` self-contained** — 종속성 없는 POSIX shell 스크립트. workspace 자동 감지 (Windows: `/c/Users/ADMIN/Documents/GIT`, macOS: `~/projects` `~/livevil-setting` `~/spotedcrypto-v2`), `GIT_ROOTS` 환경변수로 override 가능. 모든 git repo를 1-level 스캔, fail-soft 처리, 컬러 박스 리포트 출력
- **Cross-platform Bash resolution** — Windows에서 Git for Windows의 `bash.exe`, msys64, WSL fallback 자동 감지. macOS/Linux에서는 `/bin/bash`. 사용자가 어느 노트북에서 lens를 실행해도 작동

### Changed (v3.2.0)

- **plugin description** — "Skill navigator" 만에서 "Skill navigator + multi-repo git sync"로 확장
- **hooks.json description** — Lens v3.2.0 표기 + sync 기능 언급
- **keywords** — `git-sync`, `multi-repo`, `auto-pull` 추가

## [3.1.0] - 2026-04-23

### Added (v3.1.0)

- **`/cp` PLAN 모드 Phase 2.5 Pre-mortem** — 계획 문서 저장 직후 Opus + Codex GPT-5.2 병렬 pre-mortem 실행. 결과를 계획 문서의 `## ⚠️ 사전 리스크` 섹션에 출처(Claude Opus / Codex GPT-5.2)를 병기해 저장. Codex CLI 미설치 환경에서는 Opus 단독 fallback + 명시 표기. `skills/cp/SKILL.md`
- **Supervisor 조건부 opus 승격** — `/c`, `/cc` Phase 4 Supervisor가 Worker 할당에 `opus`가 포함된 경우 자동으로 `sonnet → opus`로 승격. Worker (Hard) = opus인데 Supervisor = sonnet이었던 역전 구조 해소. 단순 태스크는 비용 절약을 위해 sonnet 유지. Supervisor 프롬프트에 "당신의 모델은 {assigned_model}" 자기인식 명시. `skills/c/SKILL.md`, `skills/cc/SKILL.md`
- **Worker 스킬 강제 할당 (Skill Enforcement)** — Worker 프롬프트의 기존 "할당된 Skill (있는 경우)" 참고 블록을 "필수 실행 스킬 (SKIP 금지)" 명령문으로 교체. 첫 액션 = Skill invoke 강제, 완료 보고 첫 줄에 `Skill invoked: /{skill_name}` 필수. `skills/c/SKILL.md`, `skills/cc/SKILL.md`
- **Supervisor 감사 조항** — Supervisor 프롬프트에 "스킬 호출 감사" 섹션 추가. Worker 완료 보고에서 `Skill invoked:` 라인 존재 여부를 grep으로 검증, 스킬 할당됐는데 누락 시 해당 서브태스크 **점수 0점** + 재작업 지시. `general`로 명시된 일반 태스크는 감사 제외. JSON 출력 스키마에 `skill_audit` 필드 추가. `skills/c/SKILL.md`, `skills/cc/SKILL.md`
- **Codex CLI 통합 규칙** — 신규 `docs/rules/codex-integration.md` 문서. Codex CLI 감지 로직(PATH/VSCode 확장 경로/fallback), 인증 확인, 표준 호출 패턴(`codex exec --skip-git-repo-check`), 응답 파싱 규칙(`codex` ~ `tokens used` 본문 추출), pre-mortem 프롬프트 템플릿, 에러 처리, 비용/성능 가이드

### Changed (v3.1.0)

- **`/cp` 계획 문서 템플릿** — `## 기술적 접근`과 `## 진행상황` 사이에 `## ⚠️ 사전 리스크` 섹션 placeholder 자동 추가. Phase 2.5에서 채움. Phase 2와 2.5를 분리된 Write 작업으로 처리해 원자성 보장 (Phase 2.5 실패해도 계획 문서 이미 저장됨). `skills/cp/SKILL.md`
- **Model Assignment Table** — `/c`, `/cc` 모두 Supervisor 행을 `sonnet` → `sonnet (default) / opus (when any Worker uses opus)`로 갱신
- **버전 동기화** — 9곳 버전 문자열 `v3.0.0` → `v3.1.0`: `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` (2곳), `hooks/hooks.json`, `hooks/session-start.js` (4곳), `skills/c/SKILL.md` (2곳), `skills/cc/SKILL.md` (2곳), `skills/cp/SKILL.md` (2곳), `CLAUDE.md`
- **docs/history/ 정리** — v3.0.0 릴리스 시 완료됐으나 `docs/tasks/`에 남아있던 3개 task 파일을 `docs/history/`로 이관

## [3.0.0] - 2026-04-11

### Added (v3.0.0)

- **`/c` v3.0 — Sequential task execution engine** — Complete rewrite from skill navigator to full execution engine. 6-phase workflow: Leader analyzes → Approval → Worker (sequential) → Supervisor → QA → Report. `skills/c/SKILL.md`
- **`/cc` v3.0 — Parallel task execution engine** — Complete rewrite with unified architecture. Same 6-phase workflow as /c, but Phase 3 deploys N workers in parallel. `skills/cc/SKILL.md`
- **`/cp` v3.0 — Documentation management engine** — Auto-detects mode: plan tasks, record completions, organize project docs. Three modes: Plan (task description given), Done (no args + completed tasks), Organize (no args + messy docs). `skills/cp/SKILL.md`
- **Model assignment system** — Workers assigned haiku/sonnet/opus based on task difficulty. Leader uses current model, Supervisor uses sonnet, QA and Monitor use haiku
- **Monitor agent** — Background haiku agent reports progress every 5 minutes during execution. Auto-terminates when all workers complete
- **Task approval system** — Mandatory AskUserQuestion before any execution showing task table with assigned skills, models, and difficulty levels
- **docs/ document structure** — New project-wide documentation convention: `docs/tasks/` (active work), `docs/history/` (completed records), `docs/rules/` (project rules). Folder location = status
- **TodoWrite integration** — All /c and /cc executions create and update TodoWrite entries for real-time progress tracking
- **Worker skill reporting** — Leader reports which gstack/installed skill is assigned to each worker before execution starts

### Changed (v3.0.0)

- **`/c` completely rewritten** — From 82-line skill navigator to 600-line sequential execution engine with Supervisor/QA pipeline
- **`/cc` completely rewritten** — From 368-line orchestration to 627-line parallel execution engine with unified architecture matching /c
- **`/cp` completely rewritten** — From 208-line planning tool to 378-line documentation management engine with auto mode detection
- **CLAUDE.md slimmed** — Removed Release Checklist (55 lines), Publishing section, Recent Changes. Added fixed pointers to docs/tasks/, docs/history/, docs/rules/. 213 → 128 lines
- **docs/ restructured** — DOCUMENTATION-GUIDE, DOCUMENT-CONVENTIONS, RELEASE-GUIDE, PUBLISHING-GUIDE moved to `docs/rules/`. Analysis reports and work plans moved to `docs/history/`. New `docs/tasks/` for active work
- **Version strings** — All 9 locations bumped from v2.0.0 to v3.0.0

### Removed (v3.0.0)

- **`/c` skill navigator mode** — Replaced by full execution engine (skill inventory still available with `/c` no args)
- **`.lens/results/` save path** — Replaced by `docs/` structure
- **CreetaDocs/ folder** — Replaced by `docs/tasks/` for /cp output
- **CLAUDE.md bloat** — Release checklist, publishing guide, change log sections removed (moved to docs/rules/ or CHANGELOG.md)

## [2.0.0] - 2026-04-06

### Added (v2.0.0)

- **gstack skill priority matching** — `/c` now prioritizes gstack skills over other plugins when matching user requests. 12 common mappings (QA→/qa, debug→/investigate, review→/review, etc.)
- **Agent skill assignment** — `/cc` Leader assigns gstack skills to Workers, Supervisors, and QA agents based on sub-task domain. Mapping table for Worker/Supervisor/QA roles
- **Recommended Skills table in plans** — `/cp` generates a skill-to-step mapping table in every planning document, showing which gstack skill matches each step

### Changed (v2.0.0)

- `/c` Matching Rules section expanded with gstack priority rule
- `/cc` Core Principle section expanded with "Skill Assignment — gstack Priority" subsection
- `/cp` Technical Approach section expanded with "Recommended Skills" subsection
- Version bump: 1.9.0 → 2.0.0 (MAJOR — core matching logic change)

## [1.9.0] - 2026-03-31

### Changed (v1.9.0)

- **`/cc` completely rewritten** — Leader-Worker-Supervisor-QA team orchestration replacing the previous parallel multi-agent approach
- **General-purpose Workers** — Workers are now general-purpose agents, not limited to installed skills
- **Mandatory user approval** — User approval required before execution (Phase 1.3)
- **QA Verification phase** — Phase 5 added with actual testing via Playwright/Bash/curl
- **Supervisor quality review** — Scoring system introduced (80+ = pass)
- **Max 5 iteration feedback loop** — Failed sub-tasks re-dispatched with Supervisor feedback
- **English-only** — All output and documentation switched to English for international distribution
- **Rebranded** — Repository moved from `Creeta-creet/creet` to `CreetaCorp/lens`

## [1.7.1] - 2026-03-02

### Fixed (v1.7.1)

- **Storage path consistency** — Unified all documentation references to `docs/` (was mixed `.lens/plans/` and `docs/`). Code already used `docs/` correctly; docs now match.
- **`cancelled` status support** — Added `cancelled` to `validStatuses` in `updatePlanStatus()` with `cancelledAt` timestamp tracking. Was missing despite being documented in DOCUMENT-CONVENTIONS.md.
- **Regex safety in `updatePlanStatus()`** — Rewrote to extract YAML frontmatter first before replacement, preventing greedy regex from matching body content.
- **8-language plan headers** — Added Spanish, French, German, Italian section headers to `generatePlanContent()` (was only EN/KO/JA/ZH).
- **YAML frontmatter parser** — Added null/boolean/integer type conversion in `parsePlanFrontmatter()`.
- **JSON parse safety** — `savePlanState()` now gracefully resets on corrupted `plan-state.json` instead of crashing.
- **CLAUDE.md exports list** — Updated from 5 to 15 exported functions including `getStatePath()`.

### Changed (v1.7.1)

- All version strings unified to v1.7.1 across plugin.json, marketplace.json, hooks.json, CLAUDE.md
- `skills/cp/SKILL.md` save location simplified to 2-tier priority (planDir → docs/)
- `docs/DOCUMENT-CONVENTIONS.md` updated with correct storage paths, slug rules, folder structure
- `README.md` added `saveSynthesisResults` and `resultsDir` config options

## [1.7.0] - 2026-02-28

### Added (v1.7.0)

- **`/cp` — Lens Plan**: New skill for plan-first execution. Generates a work plan document (작업계획서) before executing, saves it as a markdown file, presents for user approval, then executes. 7-phase workflow: Scan → Analyze → Generate Plan → Approve → Execute → Post-Exec Update. `skills/cp/SKILL.md`
- **Plan Manager module** — Plan document file naming (`YYYY-MM-DD-slug.md`), state tracking (`plan-state.json`), slug generation (Korean/Japanese/Chinese character support), plan listing and summary. `lib/plan-manager.js`
- **`planDir` config option** — Custom plan file directory override (default: project `docs/`). `lens.config.json`
- **`defaultPlanLanguage` config option** — Force plan document language (default: auto-detect from user). `lens.config.json`
- **`recordPlanCreation()`** — New function in memory-store for tracking plan creation in session memory. `lib/memory-store.js`

### Changed (v1.7.0)

- `hooks/session-start.js` — Now initializes plans directory at session start; loads recent plan history into session context; Quick Commands section includes `/cp`
- `skills/c/SKILL.md` — Added `/cp` cross-reference in Rules section; version → v1.7.0
- `skills/cc/SKILL.md` — Version → v1.7.0
- All version strings unified to v1.7.0 across 8 files

## [1.6.0] - 2026-02-28

### Added (v1.6.0)

- **Agent Dashboard** — Real-time sub-agent lifecycle tracking via `.lens/agent-dashboard.json`. Tracks session ID, agent status (pending/running/done/error), duration, error logs. `lib/agent-tracker.js`
- **PreToolUse hook (Task)** — Registers each Task agent as "running" in the dashboard before execution. `hooks/pre-tool-task.js`
- **PostToolUse hook (Task)** — Marks Task agent as "done" or "error" after completion, records duration. `hooks/post-tool-task.js`
- **Stop hook** — Records final session state on exit, marks orphaned agents as error. `hooks/stop.js`
- **Slash command priority override** — When user explicitly types `/skill-name`, UserPromptSubmit injects highest-priority instruction to execute it immediately instead of re-recommending. `scripts/user-prompt-handler.js`
- **design-council registry entry** — Added to plugin-registry as a built-in multi-agent orchestration pattern. `lib/plugin-registry.js`

### Changed (v1.6.0)

- `hooks/hooks.json` — Expanded from 2 hooks (SessionStart, UserPromptSubmit) to 5 hooks (+PreToolUse, +PostToolUse, +Stop)
- `hooks/session-start.js` — Now initializes agent dashboard via `initSession()` at startup; dashboard path included in hook output
- All version strings unified to v1.6.0 across 7 files

### Documentation (v1.6.0)

- Added `docs/DOCUMENTATION-GUIDE.md` — Documentation standards and structure definition
- Rewrote `CLAUDE.md` following documentation guide (200-line limit, table-first)
- Updated `README.md` — Removed internal architecture details, removed hardcoded version numbers
- Added v1.6.0 entry to `CHANGELOG.md` (this entry)

## [1.5.0] - 2026-02-25

### Fixed (v1.5.0)

- **Cross-platform stdin** — `user-prompt-handler.js` was using `fs.readFileSync('/dev/stdin')` which is Unix-only. Replaced with `fs.readFileSync(0, 'utf-8')` (file descriptor 0) which works on Windows, Mac, and Linux. The `UserPromptSubmit` hook was completely non-functional on Windows before this fix.
- **Dynamic plugin cache path** — `skill-scanner.js` PLUGINS_CACHE_DIR was hardcoded. Replaced with 4-level env var resolution: `CLAUDE_PLUGIN_CACHE_DIR` → inferred from `CLAUDE_PLUGIN_ROOT` → `CLAUDE_HOME/plugins/cache` → `~/.claude/plugins/cache`.
- **Stable memory path** — `memory-store.js` was using `process.cwd()` to locate memory file, causing data loss when Claude Code was opened from different directories. Now always writes to `~/.claude/lens/.lens-memory.json` (respects `CLAUDE_HOME` env var).
- **Version string inconsistency** — `hooks.json` and `session-start.js` still showed `v1.3.0` despite v1.4.0 being released. All version strings updated to v1.5.0.

## [1.4.0] - 2026-02-24

### Added (v1.4.0)

- **`/cc` — Lens Multi**: New skill for parallel multi-agent execution. Finds ALL relevant skills for a request, runs them simultaneously as independent Task agents, and synthesizes the results into a unified output. Unlike `/c` which recommends one skill, `/cc` runs the whole team at once.
  - N ≤ 5 matched skills: auto-executes without prompting
  - N > 5 matched skills: confirms via AskUserQuestion before running
  - Locates each skill's SKILL.md via Glob → injects full prompt into a `general-purpose` Task agent
  - Synthesis block highlights agreements, conflicts, and recommended next steps
  - Falls back to `/c` workflow if only 0–1 skills match

### Changed (v1.4.0)

- `session-start.js` Quick Commands section now lists both `/c` and `/cc` with distinct descriptions
- `skills/c/SKILL.md` description updated to v1.4.0; notes `/cc` as the parallel companion

### Removed (v1.4.0)

- `skills/design-council/SKILL.md` — Was incorrectly shipped as an installable skill. Moved to README as a pattern example under "Building Custom Skills with Lens".

## [1.3.0] - 2026-02-22

### Changed (v1.3.0)

- **Zero hardcoded dependencies** — Keyword matcher no longer contains hardcoded skill names. All keyword-to-skill mappings are built dynamically from scanner results at session start.
- **Dynamic keyword map** — `keyword-matcher.js` completely rewritten. Uses each skill's `triggers` field from scanner output instead of a static `DEFAULT_KEYWORD_MAP`.
- **Scan cache** — Session start now saves scan results to `.lens-cache.json` so the `UserPromptSubmit` hook can match keywords without re-scanning.
- **README genericized** — All plugin-specific examples replaced with generic placeholders. Lens is now fully plugin-agnostic in code and documentation.

### Removed (v1.3.0)

- `DEFAULT_KEYWORD_MAP` in `keyword-matcher.js` — Was hardcoding 10 specific skill names from bkit and other plugins.

## [1.2.0] - 2026-02-22

### Added (v1.2.0)

- **MCP tool detection** — Scanner now detects `.mcp.json` files and lists MCP tool servers
- **LSP server detection** — Scanner reads `lspServers` from `plugin.json` for language servers
- **Hybrid plugin support** — Plugins with both Skills and MCP are marked with `hasMcp` flag
- **Type column** in scan output — Each entry shows its type: Skill, MCP, or LSP
- **`mcpServers` wrapper format** — Handles both direct `{"server": {...}}` and wrapped `{"mcpServers": {"server": {...}}}` formats
- **Language extraction** for LSP entries from `extensionToLanguage` mappings
- **`readPluginDescription()`** helper for MCP/LSP entries without skill metadata
- **`parseMcpFile()`** and **`parseLspPlugin()`** functions in skill-scanner.js

### Changed

- `scanInstalledSkills()` now returns entries with `type` field (`'skill'`, `'mcp'`, `'lsp'`)
- `formatSkillTable()` shows Type column and breakdown summary (e.g. "48 skills, 4 MCP tools, 2 LSP servers")
- `commands/` directory scanning — Previously only scanned `skills/`, now scans both
- `extractFullDescription()` — Fixed YAML block scalar parsing for empty lines
- `extractTriggers()` — Improved regex to handle multi-line triggers and YAML keys
- `yamlValue()` — Stops at `Triggers:` and `argument-hint:` to avoid polluting descriptions
- Domain detection expanded from 14 to 24 patterns (added Workflow, Fullstack, Database, Storage, QA, Branding, Enterprise, Navigator, Config, Schema, SDK)

### Fixed

- Triggers were always empty (0/48) due to YAML block scalar regex not handling empty lines
- `commands/*.md` files were not being scanned (only `skills/*/SKILL.md` was scanned)
- Domain misclassification (e.g. `/dynamic` classified as Auth instead of Fullstack)

## [1.1.0] - 2026-02-21

### Added

- Session hooks (SessionStart, UserPromptSubmit)
- Multilingual keyword matching (EN, KO, JA, ZH, ES, FR, DE, IT)
- Session memory persistence
- Plugin discovery registry
- Lens suggestion line in responses
- `lens.config.json` for configuration

### Changed

- Rebranded from Compass to Lens
- 4-phase workflow: Scan → Recommend → Execute → Discover

## [1.0.0] - 2026-02-20

### Added

- Initial release as Compass
- Basic skill scanning from `skills/` directory
- Simple keyword matching
- Skill recommendation
