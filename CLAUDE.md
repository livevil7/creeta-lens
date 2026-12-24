# lens — Plan-first execution engine for Claude Code

Plan-first execution engine for Claude Code: plan with /cp, build in parallel with /cc, sync repos with /cs, keep machine tooling current with /cu and /ci.

## Version

- Current: **v3.60.0**
- Updated: 2026-12-24
- v3.60.0 feat: **`/cp` 의 독립 조사 · 사전 점검 · deep 협의도 잔량이 많은 Codex 또는 AGY** — `cross-verify.sh` 의 기본이 두 모드 모두 `auto`. 조사 에이전트는 Claude. 대표 지시 2026-12-24.
- v3.59.0 feat: **`/cc` 의 일은 Claude, 교차 검토만 Codex 또는 AGY** — `scripts/pick-reviewer.js` 가 부를 때마다 두 구독의 남은 양을 읽어 많이 남은 쪽을 고르고, 안 되면 다른 쪽으로 넘긴다. 읽기 위임과 `delegate.sh` 는 삭제. 대표 지시 2026-12-24. SoT: `docs/rules/harness-rules.md` §4.9.
- v3.58.1 fix: **`/cu` 3.58.0 을 다른 PC 에서 처음 돌리자 나온 것 넷** — 따라갈 수 없는 스킬 링크(win002 WinError 448) 하나가 스캔 전체를 죽이던 것 · 옛 Claude Code(2.1.280)에 없는 `marketplace update --json` 으로 마켓 갱신이 전부 실패하던 것 · brew `node`·`ruby` 런타임이 auto 이던 것 · 설치판보다 낮은 판으로의 「올리기」가 auto 이던 것. 시험 140/140.
- v3.58.0 feat: **`/cu` 가 스킬·마켓플레이스·uv 도구까지 찾아 올린다** — 스캔 첫머리 마켓별 갱신(실패 마켓은 「확인 못 함」) · 범위별 플러그인 · 새 소스 `skillrepo`(스킬 링크가 가리키는 저장소 + 받아 둔 하위 저장소, ff 만) · `uv` · `skillcopy`(`.upstream.json` 원본 표시로 복사본 갱신, 짝 먼저 · 미리 검증 후 한꺼번에 · 되돌림) · `links`(옛 판 링크 재지정) · `report` 명령. 대표 질문 *"/cu 를 하면 tools 에 있는 거랑 플러그인이랑 싹 다 찾아서 update 하게끔 설계가 안 되어 있지?"*(2026-12-05). 시험 137/137 · OMEN 실측 재스캔 0.
- v3.57.2 fix: **Claude Code 2.1.334+ 에서 계획서 페이지 답을 다시 받는다** — 2.1.334 부터 이 로그인은 내장 `Artifact` · `ArtifactComments` 가 막히고 `claude-artifacts` MCP 로 바뀌어(로컬 세션은 페이지 답으로 깨워지지 않음 · 페이지가 올린 답은 `read_comments` 에 안 보임) 답이 사라졌다. `/cp` · `/ct` MCP 레인: 발행 뒤 `declare_capabilities {comments:{}}` · 1분 주기 확인(`CronCreate`)으로 `read_all_comments` · 질문 블록은 못 보내면 일반 댓글(`lensCpDeliver`). 시험 cp-questions 14/14 · plan-coverage 110/110.
- v3.57.1 fix: **`/cs` 가 묶음 폴더 안 레포까지 동기화한다** — 작업 루트는 최대 3단계(레포를 만나면 멈춤 · node_modules · 숨김 · 묶음 안 링크 · `.git` 파일 폴더 제외), 홈 · 마켓 · 워크트리 루트는 1단계, 홈 판정은 device:inode(ROG 실측: `GIT_ROOTS` 의 `C:/Users/user` 와 `$HOME` 의 `/c/Users/user` 불일치로 홈을 3단계까지 훑던 것을 배포 전에 잡음), 중복 제거 `stat -L`. 대표 질문 *"cs가 … 폴더를 그룹한 것의 하위 폴더는 못본다고 하는데. 맞아?"*(2026-12-04). 테스트 `tests/test_git_sync.sh` 122/122 · ROG 받기 전용 71/71.
- v3.57.0 feat: **스프린트 모드 `/cm`** — `/ct` 관제를 켜 두는 모드로: 보드 · 분야 표 · 확인 주기 · 확인 프롬프트를 기록하고(`lib/sprint-mode.js`), 세션 시작 훅이 재시작 · 요약 · 분기 뒤 역할 블록을 다시 넣는다. `/ct` 절차는 그대로. 대표 지시 *"이건 스프린트 같은 모드잖아"*(2026-11-29).
- v3.56.0 feat: **`/cp`·`/cc` 가 처음부터 짜기 전에 있는 라이브러리·모듈을 먼저 찾아 쓴다** — `/cp` P0.7 「가져다 쓸 것 찾기」(조사 3축 뒤 · 🛠 어떻게 전 — 레포 안 모듈 → 표준 → 설치된 의존성 → 새 패키지 → 직접 작성(사유), 외부 패키지는 context7) · 계약 섹션 `## 📦 쓸 라이브러리·모듈`(결정 블록 · 승인 보고 📦 줄 · 핸드오프 `[LIBRARIES]`) · 게이트가 2026-11-18 이후 신규·개선 계획서에 필수(제목만 있는 빈 섹션도 빠진 것, 이전은 경고) · `/cc` 1.3b 배정 · 정찰 ④ · Worker 「📦 가져다 쓸 것」 칸과 보고 줄 · Supervisor 「재사용 감사」(보고를 실제 코드의 import·호출과 대조, 이유 없는 직접 작성은 점수와 무관하게 불합격). 대표 지시 *"굳이 처음부터 개발하지 않아도 되는걸 다 처음부터 짜고 앉아 있어"*(2026-11-17). 테스트 `lib/plan-coverage.test.js` 105/105.
- Source of truth: `.claude-plugin/plugin.json`
- v3.55.1 fix: **중복 등록(user · local) 근본 원인** — `upgrade.py` 가 레지스트리만 지우고 `<폴더>/.claude/settings.local.json` 의 `enabledPlugins["lens@CreetaCorp"]` 를 남겨, 그 폴더의 다음 세션이 local 등록을 다시 만들었다. 이제 그 줄도 백업 후 지운다(project 범위는 안 건드림). 테스트 `scripts/upgrade.test.py` 6/6.
- v3.55.0 feat: **`/cd` 가 언제나 정리한다** — 계획서 0건이어도 마지막 정리를 돌리고(워크스페이스 루트면 `prune_branches.py --finish --repo-root`), base 밖 통합 가지(`live-theme` 등)에 병합된 작업 가지도 `merged_elsewhere` 로 지우며(lease = 그 통합 가지 tip), 등록 풀린 `<레포>-*` 빈 폴더도 지운다. 대표 지시 *"cd를 하면 확실하게 정리를 하게 만들어"*(2026-11-08). 테스트 `scripts/prune_finish.test.py` 35/35.
- v3.54.0 feat: **`/cp` 가 쓸 스킬을 계획에서 고른다** — Phase 2.3 · 계약 섹션 `## 🧰 쓸 스킬`(페이지 결정 블록·승인 보고 `🧰` 줄·핸드오프 `[SKILLS]`) · 게이트가 2026-11-02 이후 계획서에 필수(이전은 경고) · `/cc` 1.3 은 `[SKILLS]` 를 출발점으로. 대표 지시 *"cp단계에서 스킬도 바로 고르고 계획서에서도 내가 바로 알수 있게"*(2026-11-01).
- v3.52.0 feat: **`/cd` 가 끝까지 닫는다** — 병합(`pr-manual` 레포는 PR 까지) → 완료 내용은 계획서·git 에서 채움(질문 없음) → history 커밋·푸시 → `prune_branches.py --finish` 로 병합된 브랜치·워크트리 전부 정리 + 원래 체크아웃 base 최신화. 이름만 예약한 계획서는 `never-branched`(`--no-pr`). 테스트 `scripts/prune_finish.test.py`.
- v3.51.0 feat: **`/cp`·`/cc` 에 Jev 레인** — 항목 N개를 선택지로 판별하는 일(짝 맞추기·분류)을 `scripts/jev.js` 로. 문턱 0.80 · `--one-to-one` 충돌 검사 내장. 세기·숫자·언어 판정·되돌릴 수 없는 자동 반영에는 쓰지 않는다(SnapHolo 실측). SoT: `docs/rules/harness-rules.md` §4.9.1.
- v3.50.0 feat: **`/cp` 질문을 계획서 페이지 안에서 받는다.** 대표 지시 *"객관식이던 주관식이건 내가 답변을 할 수 있는걸 아티팩트 자체에 작성을 해서 물어보게끔"*(2026-09-24). artifact 레인에서 승인·🙋 대표 결정·모호성 질문은 `templates/cp-questions.html` 블록(JSON 만 채워 붙인다)으로 묻고, 답은 `comments` capability `sendToClaude` 댓글 한 건으로 세션에 온다 — 질문창은 watch 가 없을 때만. 테스트 `templates/cp-questions.test.js`. SoT: `docs/rules/harness-rules.md` §4.13.
- v3.48.0 fix: **실사용 오류 일괄 수정 — 세션 17개·자동 실행 3,557건 대화 기록 조사 근거.** 대표 지적 *"완료 조건 17건이 아직 확인되지 않아 이어서 작업합니다 … 이런게 계속 떠"* · *"설문창을 제대로 못띄워서 그냥 계속 텍스트로 질문을 하네?"*(2026-09-22). ① **세션 상태 저장소**(`lib/session-store.js`) — 진행보고 시계·현황판·Stop 차단 카운터를 `session_id` 별로(워크스페이스 세션끼리 공유되던 것) ② **Stop 은 대기를 막지 않는다** — `background_tasks`(subagent·workflow) 통과, manual 비차단, 사용자 화면 문구 삭제, 해제는 조용히 ③ **질문창** — 기록 지연으로 거짓 거부(9/16 이후 31회 중 30회)하던 것을 `tool_use_id` 판단 보류로 ④ **계획서 작성자** — 서브에이전트는 자기 기록의 모델로 ⑤ **`lens-gate` · `lens-cli`** — 스킬의 `node -e` 한 줄 전부 대체, 증거는 Lens 가 검사를 직접 돌려야 met(schema 2) ⑥ Workflow 백그라운드를 done 으로 적던 것(`lib/spawn-envelope.js`) ⑦ 커밋 뒤 Codex 리뷰가 빈 diff 에 PASS 하던 것 ⑧ 훅 timeout 단위(초) ⑨ `.lens/` 를 `info/exclude` 에 자동 등록 ⑩ `/cp` 는 md 를 그대로 Artifact 로, 첫 링크를 조사 전에. SoT: `docs/rules/harness-rules.md` §4.10·§4.12, 계획서 `docs/tasks/2026-09-22-lens-runtime-fixes.md`.
- v3.41.0 breaking: **Grok 레인 제거.** 대표 지시 *"lens 스킬에 Grok 들어가 있는거 제거해. 그거 구독 취소했어."*(2026-09-15). `/cc` 읽기 위임·Phase 1.35 정찰은 Codex 하나로, Phase 4.5 는 **Supervisor + Codex 2중 검증**으로, `/cp` Phase 0.5 외부 조사도 Codex 만. `scripts/grok-review.sh` 삭제, `delegate.sh`·`cross-verify.sh` 는 `grok` 을 usage 오류로 거부한다. 과거 버전 노트·CHANGELOG·계획서의 Grok 언급은 이력이라 그대로 둔다. 상세: `CHANGELOG.md` · `docs/rules/codex-integration.md` §8.6.
- v3.40.0 feat: **승인 한 번이면 끝까지 — `/cc` 무정지 실행.** 대표 지시 *"맞아 그건 필요해. 진행해."*(2026-09-14) · 근거 *"1,2,3 다 해. 싹다 해 멀 자꾸 하나하나 할라그래 싹 다 하라고."*(2026-09-04). 승인 뒤 마지막 검증까지 묻지 않고, **정지 3종**(되돌리기 어려운 행동 · 돈/외부 발송 · 범위 변경)만 멈추고, 그중 배포·머지=배포·DB 변경·대량 삭제·force push·발송은 계획에 있어도 멈춘다(대표가 "묻지 말고 하라" 고 한 것만 예외). `/cc` 5.0 경로 전환은 자동, manual 검증은 끝에 한 번 `검증 확인`. `hooks/pre-tool-ask.js` 가 이 세션의 게이트 원장이 열린 동안 허용 header 6개(`실행 승인`·`정지:비가역`·`정지:외부영향`·`정지:범위변경`·`검증 확인`·`실행 종료`) 외 질문창을 거부한다. 상세: `CHANGELOG.md` · `docs/rules/harness-rules.md` §4.11.
- v3.39.0 feat/breaking: **`/cp` 가 세 엔진의 네이티브 화면으로 계획서를 보여준다 + 양식 강제 해제 + UX 소음 제거.** 대표 지적 *"cp 양식이 너무 템플렛화, md·html 강제 때문에 각 플랫폼 기획문서 아티팩트를 못 쓰고 보기 어려운 md 로만 기획서가 나온다"* · *"개선할 때는 AS-IS → TO-BE"* · *"update todo 하면 없다고만 찡찡"* · *"보고도 없이 질문부터"*(2026-09-14) + UX 전수 조사(발굴 145건 → 101후보). ① **슬라이드 덱·보드·`_shared.css` 파이프라인 삭제**(`lib/board-builder.js`·템플릿 5종·`/cp html`) — 표시는 엔진 네이티브 레인 artifact → inline(Codex visualize) → sendfile → browser(`lib/md-render.js` 가 md 를 렌더). `show-report.js --shown <method> <ref> <id>`, 기록에 md 해시 → **띄운 뒤 바뀌면 stale** ② **166줄 리터럴 골격 → 계약 카드 60줄**(Codex 는 앞 200줄만 읽는다 — 세션 로그 실측). 계약 섹션 6(+deep 3)만 제목으로 요구, 순서·나머지는 주제가 정한다 ③ **kind: 신규 · 개선(AS-IS → TO-BE 필수) · 조사보고** — `validatePlanStructure(content, grade, kind)` ④ **Todo = 엔진 네이티브 도구**(TodoWrite · update_plan · todo_write, 없으면 계획서 📌 체크리스트). `deriveTodoItems` 는 단계 없음을 경고로 내리고, 번호·표 목표와 🛠 어떻게 블록을 읽고, `problems`(사람 말)/`hints`(Phase) 두 층. Claude 5 세션의 TodoWrite 부재 원인 = `CLAUDE_CODE_ENABLE_TODO_TOOLS` ⑤ **승인**: 보고 → 질문 순서를 `hooks/pre-tool-ask.js` 가 강제, 선택지는 결과 문장(지금 실행/고칠 곳 있음/계획만 보관), 승인 기록(status·approved_at·🧭 결정), `/cc` 가 `[APPROVED]` 계획을 다시 승인받지 않음, `/goal` 복붙 안내 삭제, 죽은 `/cp done` → `/cd` ⑥ **게이트 오탐 4종**(자리표시자·셀 안 파이프·상태 부분일치·목표 이중 계산) — 워크스페이스 계획서 105건 기준 회귀 0, 완전 통과 19→33 ⑦ **훅 루트 = `resolveProjectRoot`**(파일 경로 → git toplevel → env → cwd) — 워크스페이스 세션의 `.lens/` 오판·Stop 게이트 거짓 통과 해소, 원장 사용자 색인, Stop 차단에 사용자 메시지·상한 2, 진행보고 "대기 N초" 정직화, 계획서 훅 반복 억제, 세션 배너 compact 재출력 금지, `/cp …?` 질문은 강제 실행 안 함. 상세: `CHANGELOG.md` + `docs/tasks/2026-09-14-cp-native-artifacts.md` + `docs/rules/harness-rules.md` §4.8·§4.10.
- v3.38.0 feat: **엔진 배분(3엔진) + 실행 Todo 파생.** 사용자 지시 2건(2026-09-05). ① `/cc` 는 난이도로 모델을 고르기 **전에 엔진**을 고른다 — `claude` 레인은 쓰기·Skill·MCP·세션 컨텍스트가 필요한 것만이고, 읽고 답하는 일은 **구독 정액이라 한계비용 0** 인 Codex(현재 `gpt-6-astra`)·Grok 으로 간다. 배관은 `scripts/delegate.sh` 하나(`--task ID:ENGINE:FILE` 를 붙인 만큼 동시 실행, 벽시계 = max(엔진)). **외부 레인은 읽기 전용 — 양보 불가**: Codex 가 쓰면 Phase 4.5 에서 자기 코드의 독립 리뷰어일 수 없어 3중 게이트가 조용히 2중이 된다. Phase 1.35 는 fan-out 전 정찰을 Grok 에 위임한다(Leader 가 세션 최상위 모델로 레포를 읽는 것이 가장 비싸다). TOP(`fable`) 상한 **3→2**. ② `/cp` Phase 4 는 산문 15줄에서 **명령 한 줄**로 바뀌었다 — `deriveTodoItems()` 가 성공기준 + 인벤토리 `포함` 전건 + Plan A 단계를 결정론으로 뽑고, 게이트 9 가 그 개수를 승인 화면에 표시한다(인벤토리 14행 → Todo 3개로 줄던 지점). 테스트: `plan-coverage` 47/47 · `test_delegate.sh` 17/17 · 실엔진 동시 디스패치 35초 실측. SoT: `docs/rules/harness-rules.md` §4.9 · §4.1.
- v3.37.0 feat: **`/cp` 가 계획서를 띄운다 + 계획은 TOP 티어(`fable`)가 쓴다.** 소유자 지적 *"저장했으니 승인해라 이렇게만 보고를 해 … 맨날 계획서 찾는다고 탐색기 찾고 뭐하고 아주 지겨워 죽겠어"* / *"기획할 때는 왠만하면 fable 5.1 을 쓰게 해"*(2026-09-04). **안 본 문서에 대한 승인은 승인이 아니다.** 산출물 3종은 v3.20 대부터 정확히 만들어졌고 "풀 경로로 링크하라" 산문도 v3.25 부터 있었다 — 진 이유는 강도가 아니라 **성질**이다. 파일 생성은 모델 출력에 흔적이 남지만(산문만으로 18개 레포 이행, §6) **브라우저를 여는 일은 흔적을 안 남긴다.** 처방: ① **`lib/report-viewer.js`+`scripts/show-report.js`** — html(없으면 md)을 OS 기본 프로그램으로 열고 `.lens/report-shown.json` 에 기록. `browser`·`artifact` 만 "봤다"로 치고 SSH·헤드리스는 `remote` 로 정직하게 남겨 **게이트를 통과시키지 않는다** ② **Phase 4.5 신설** — 위치가 핵심. Pre-mortem(P3)이 md 를 바꾸므로 2.6 산출물을 띄우면 화면과 승인 대상이 어긋난다. P3 이후·P5 직전에 갱신 후 띄운다 ③ **Phase 5.0 §7 표시 게이트 · §8 `planner_model` 게이트**, 5.1 승인 화면 고정 블록, P6 Modify 는 재표시(열어 둔 탭은 수정 전 문서다) ④ **계획 = 사다리의 Critical 칸** — 세션이 TOP 이면 세션 내부, 아니면 P1~2.5 를 `Agent(model:"fable")` 에 **컨텍스트 전량과 함께** 위임하고 frontmatter `planner_model` 에 기록. TOP 상한은 그대로(1 spawn) ⑤ `hooks/post-tool-plan-doc.js` 가 두 지시를 문서 작성 시점에 주입(충족되면 조용). 테스트 `lib/report-viewer.test.js` 20/20 · 회귀 105/105 · Windows 실화면 실측. ⚠️ **v3.37.1 fix**: `.md` 를 OS 에 그대로 넘기면 Windows 에서 `start` 가 **exit 0 을 내면서 아무것도 안 연다**(연결 프로그램 부재 실측) — 표시 게이트는 통과하는데 화면엔 아무것도 없었다. win32 확장자 연결 확인 + 덱 없으면 `.lens/preview/{id}.html` 로 감싸서 연다. 상세: `CHANGELOG.md` + `docs/rules/harness-rules.md` §4.1·§4.8.
- v3.33.0 feat/fix: **`/cs` 가 체크아웃된 브랜치 하나만 따라잡고 있었다.** 소유자 지적 *"로컬 커밋 따라잡는게 기본적으로 CS에 있어야 하는거 아니야?"*(2026-08-18). 발단은 `snapholo` 가 `/cs` 를 정상 완주하고도 아무것도 못 받은 것. 진단 둘이 서로를 가리고 있었다 — ① **pull 이 `@{u}`(HEAD 의 upstream) 만 봤다** → 체크아웃 안 된 브랜치는 후보에조차 없어 몇 번을 돌려도 뒤처진 채 `변경 없음` 으로 보고됐다. 실측: `Returns_ERP_v20` 로컬 `main` **194커밋** 뒤(staging 체크아웃), `snapholo` **226커밋** 뒤(task 브랜치 체크아웃). ERP 는 `staging → main` 승격이 배포 절차라 낡은 로컬 main 위 승격 = 사고. ② **`fetch` 에 `--prune` 이 없었다** → 지워진 원격의 트래킹 ref 가 영구 잔존하고, 그걸 추적하는 로컬 브랜치는 `0/0`="최신"으로 보인다. **①을 가리는 기전이 정확히 이것.** 실측 8개 repo 39개. 처방: ① **`fetch --prune`** ② **다중 브랜치 따라잡기** — `fetch <remote> <br>:<br>` 로 워킹트리·체크아웃 불변, ff 아니면 git 이 거부. 조건 3개 전부 충족 시에만(같은 **이름**의 원격 추적 / 고유커밋 0 / 실제 뒤처짐) — 이름 조건이 없으면 `feat/x → origin/main`(실측 배선)이 base 복제본이 된다. 다른 워크트리 점유 브랜치는 조용히 건너뜀 ③ HEAD 는 최신인데 다른 브랜치만 전진한 repo 를 `변경 없음` → **`📥 Pulled`** 로 재분류(`repo (main +194)`). 테스트 S11·S12 신설, 88 → **98/98 PASS**. 상세: `CHANGELOG.md`.
- v3.32.0 feat/fix: **`/cp` 가 양식에 맞춰 내용을 버리는 것을 멈춘다.** 소유자 지적 *"양식에 너무 얽매여서 해야 할 것들을 너무 줄여서 너무 빼먹는다"*(2026-08-17, 2026-07-15 재발). **산문 처방(원칙 0, v3.21)은 두 번 졌다** — 진단 ① 리터럴 템플릿이 섹션마다 불릿 2개·표 1행을 보여줘 *예시의 모양*이 산문 규칙을 이겼다 ② `Pre-mortem 최대 12건`·`분량은 합격 기준이 아니다` 같은 **셀 수 있는 캡**이 원칙과 공존했다(캡이 이긴다) ③ **누락을 잡는 검사가 없었다** — 게이트는 섹션의 *존재*만 봤고 조사 결과가 문서에 실렸는지 대조하는 단계가 0. 누락 비용이 0 이라 압축이 무료였다. 처방: ① **📋 작업 인벤토리(커버리지 원장) + Phase 2.45 신설** — 문서 쓰기 *전에* 요청·조사·대화 언급을 전수 수집해 항목마다 **포함(+반영 위치)** 또는 **제외(+사유)** 확정 ② **`validatePlanCoverage()` 코드 게이트**(Phase 5.0 §4.6 · Deep S7) — 포함인데 위치 공란 / 제외인데 사유 없음 = reject. 승인 화면에 `인벤토리 N건 → 포함 M / 제외 K` 표시 ③ **원칙 0-A** — "템플릿은 크기 예시가 아니라 섹션 계약", 예시의 항목 수 따라하기 금지 + **섹션 목록은 최소집합이지 상한이 아니다**(주제가 요구하면 새 `##` 생성) ④ 반복 섹션 6곳 anti-exemplar 앵커 · 필수 본문 7→8 · 부록표에 열린 행 ⑤ **fix**: 12건 캡 제거(캡은 항목당 표현 길이지 항목 수가 아니다), "분량은 합격 기준이 아니다" 양방향 명시, 슬라이드 6장 캡은 HTML 뷰 전용(md 가 SoT). 테스트 `lib/plan-coverage.test.js` 16/16. 상세: `CHANGELOG.md`.
- v3.31.0 breaking: **`/cs` 가 미러가 된다 — 런이 끝나면 클라우드가 곧 최신.** 근거는 소유자의 목적 진술 *"병합을 하던 뭘 하던 그건 모르겠고, 깔끔하게 클라우드에 올려놓고 다른 컴에서 그대로 받아 작업"*(2026-08-14) — **"PR 보장" 전제 자체가 철회됐다**(경위: `docs/rules/branch-lifecycle.md` §8). ① **기본이 base 직push 미러** — `sync/` 브랜치·PR·`gh` 불필요, ff 전제(force 금지, 거부되면 로컬 커밋 보존 → 다음 런 재시도). ② **`LENS_SYNC_PR` 의미 반전** — 기본 `0`(미러), `1` 이 레거시 PR-and-merge opt-in. `LENS_SYNC_AUTO_MERGE` 는 레거시 경로 전용. ③ **성공 = 불변식**(로컬==origin/base ∧ dirty 0 ∧ 열린 sync PR 0) — 미충족은 사유 버킷으로, "겉보기 32/32" 뒤에 미병합이 숨지 않는다. ④ **reconcile 신설** — 자기 `sync/` 잔여물을 매 런 회수(열린 PR 병합·삭제, 병합 증명된 브랜치만 atomic 이중 lease 삭제, 미증명 보존). 실측 부채: 열린 자동 PR 6건·잔여 브랜치 14개, 회수한 런 0. ⑤ `syncPolicy: "pr-manual"`(ERP=배포 게이트, staging 하드가드 이중화) · task 브랜치 가드 스크립트 이관 · base 밖 브랜치 나이 보고(7일↑ 경고). ⑥ **fix**: 머지 실패가 `pushed` 로 집계되던 결함, 미병합 시 `reset --hard` 유실 기전(2026-08-02 기전) 제거, `--json` 무효 JSON 2줄, `for-each-ref` glob 이 `sync/x` 를 놓치던 문제. 상세: `CHANGELOG.md`.
- v3.30.0 feat/fix: **미릴리즈 18커밋 정리 릴리즈.** ① **브랜치 생명주기 병합** — 2주간 `feat/branch-lifecycle` 에 갇혀 있던 작업(Codex 12차 리뷰, P1 26건·P2 30건 수정)을 v3.29.0 위로 병합. 충돌 5건 해소: `/c`·`/ccp` 는 master 의 삭제 채택(v3.29 폐지 결정 존중), `harness-rules.md` 는 양쪽 §4.5 번호 충돌을 §4.7 이동으로 해소. ② **진행보고 2분 복원** — v3.29.0 의 5분은 사용자 전역 지침("2분 주기")에 대한 회귀였다. **수행 주체는 Leader 유지**(Monitor 폐지 그대로) — 누가/얼마나자주 두 축은 독립. ③ **fix: `/cu` winget 소스가 한국어 Windows 에서 통째로 누락** — 21건→0건 조용한 실패. 원인 2개(영문 전용 헤더 라벨 + 컬럼 위치를 문자 인덱스로 반환했으나 소비자는 표시 폭을 기대). 로케일 별칭은 구체적인 것부터(`장치 ID` > `ID`). 실캡처 픽스처 + 회귀 테스트 3건, 71/71. 상세: `CHANGELOG.md`.
- v3.29.0 breaking: **하네스 감축 — 네이티브가 흡수한 규율 걷어내기.** LLM 세대가 오르며 Lens 가 대신 강제하던 규율이 Claude Code 하네스로 흡수됐다. 라이브 세션(2.1.222) 시스템 프롬프트·도구 설명과 문장 단위 대조 후 중복 제거. ① **`/c`·`/ccp` 스킬 폐지** — `/c`(777줄)는 하네스 본체+TodoWrite 가 기본 수행, `/ccp`(228줄)는 Workflow Quality patterns 과 항목명까지 1:1 + `claude ultrareview`·`/code-review`·`/security-review` 가 대체(실행 증명 축은 `/cc` P6 QA 존치). ② **전담 Monitor 에이전트 폐지** — 하네스가 완료 시 본체를 자동 재호출하고 `ScheduleWakeup` 설명이 폴링을 금지한다. **진행보고 의무는 유지, 수행 주체만 Leader 본체로.** ③ **오케스트레이션 규율 6항목·QA 패턴 4항목·"침묵은 성공이 아니다" 삭제** — 전부 Agent·Workflow·Monitor 도구 설명에 존재. ④ **Karpathy 4규칙 전문 복붙 12곳 → 1곳**(`/cc` 워커 dispatch — 서브에이전트는 전역 지침을 못 읽음). ⑤ **SessionStart 주입 4,804B → 603B** — 스킬표·추천규칙·Suggestion Line 제거(호스트가 이미 제공), 키워드 추천기 `lib` 2개+캐시+죽은 설정 4키 삭제. ⑥ `harness-rules.md` §4.5(Rule 1↔되묻기 충돌 심사)·§4.6(Monitor 폐지)·§5(추적표) 신설, §1 예외 3→2(만능 우회로 폐지, 남은 예외의 전제가 미검증임을 명시). ⑦ **fix: 슬래시 OVERRIDE 가 v3.13 이후 무동작이었다** — `autoRecommend:false` 조기 반환이 그 아래 OVERRIDE 까지 죽이고 있었음, 복구·실측. 상세: `CHANGELOG.md` + `docs/history/2026-08-07-harness-thinning-audit.md`.
- v3.28.0 fix: **`/cs` 가 조용히 덜 하고 있던 것 3건** — ① **홈 직하 repo 를 통째로 놓쳤다.** 루트가 `Documents/Git`·`projects`·`git` 뿐이라 홈 바로 밑 repo 는 어디에도 안 걸렸다. 실측: Mac Mini 36개 중 **32개만** 돌고 있었고, 빠진 4개에 **Claude 파일 메모리가 사는 `livevil-setting`** 이 있었다 → `$HOME` 을 루트에 추가(dedup 로 중복 없음). ② **없어진 원격 13개를 매번 '실패'로 쌓았다** → `⚠️ 원격 없음` 분리 + 재시도 스킵 + `--json` 에 `missing_remote`. ③ **SessionStart 자동 pull 이 헤드리스 `claude -p` 에도 붙는다**(실측 누적 20,027 세션) → 환경 스니핑 대신 **최소 간격 가드**(기본 30분, `LENS_SYNC_PULL_INTERVAL_MIN`). ⚠️ 무인 서버는 여전히 cron 이 답이다. 상세: `CHANGELOG.md`.
- v3.27.0 breaking: **`/cs` PR-only → PR-and-merge** — PR 은 "무엇을 올렸는지"의 기록이지 통과 게이트가 아니다. v3.25.0 이 자동 머지를 잘라내면서 **1순위 목적(전 레포 GitHub 동기화)이 막혀 있었다** — 병합 전까지 변경이 로컬 워킹트리에도 다른 머신에도 없어 라이브 메모리가 두 번 사라졌고(2026-08-02 17개·2026-08-04) PR 3건 방치로 Mac Mini 가 26커밋 뒤처졌다. 원인은 목적의 전도 — 당시 사용자 선택은 "PR + 자동 머지"였는데 Codex 의 *"auto-merge 면 PR 은 기록용 포장"* 반박이 채택됐다. **그 "기록용 포장"이 이 도구가 원한 것 그 자체였다.** 이제 PR 생성 후 같은 실행에서 병합하고, 거부되면 `미병합` 으로 보고한다. 되감기의 진짜 원인은 `reset --hard` 가 아니라 **base 가 커밋을 못 받는 것**이었다(커밋은 sync 브랜치에 있으므로 `checkout base` 만으로 빠진다). 탈출구 `LENS_SYNC_AUTO_MERGE=0`. 상세: `CHANGELOG.md`.
- v3.25.0 feat/breaking: **계획 엔진 개편**. ① **`/cpp` 폐지 → `/cp deep` 흡수** (3등급 fast/standard/deep, 트리거 22개 이관, `planner: cpp` 하위호환). ② **등급 기준 = 분량이 아니라 위험도** + `/cp fast|standard|deep` 명시 지정 + **양방향 불일치 가드**(낮춰=강한경고/높여=가벼운안내). ③ **골격 신규 필수**: 🚧비목표·🔀**검토된 대안**·🚫DO NOT CHANGE·⚠️리스크 레지스터·❓미해결 질문(차단만 0). 필수 7 + 조건부 부록. ④ **실행 진입 게이트**(`/cc`·`/c`) — 작성 시점은 우회 경로가 많아 실행 시점에 검사. 미달 시 실행 거부. ⑤ **되먹임 고리** — 핸드오프 4블록 확장 + worker 프롬프트 주입 + 편차 기록 + 실행 지표(추가 질문 수). ⑥ **모델 상속 폐기** — 모든 spawn 모델 명시, `/ccp` TOP 6→1, `/cc` 연쇄승격→위험도 기반, TOP 상한. 계측 훅 배선. ⑦ **`/cs` PR-only** — 커밋 **전** 브랜치 분기, fail-closed, base=upstream, 미병합≠동기화완료. ⑧ `validatePlanStructure` 부활(v3.4 골격에서 3세대 드리프트). ⑨ 진행보고 생존확인 의무. ⑩ codex 타임아웃 규모분기(180/300/600). 상세: `CHANGELOG.md` + `docs/tasks/2026-07-20-lens-plan-engine-overhaul.md`.
- v3.24.0 feat: **모델 정책 전환 — 고정 모델명 폐지, 난이도 사다리 + 최신 최고 모델 자동 추종** (사용자 지시: 무차별 최고 모델 배정 금지). ① Claude 축 — Easy=경량(현재 haiku)/Medium=중간(현재 sonnet)/Hard=**TOP**(세션이 enum 최상위 이상이면 상속, 미만이면 enum 최상위 명시 — 현재 fable). 칸=상대 위치라 모델 세대와 함께 자동 상승. `/c`·`/cc` 사다리 통일(`/cc` v3.11 "전부 opus" 폐기), `/ccp`=Hard 성격→TOP, Supervisor/QA=최고 Worker 티어 동급, Monitor=haiku. ② codex 축 — `-m gpt-5.5` 폐지 → **resolver**(`~/.codex/models_cache.json` priority-1 동적 선택, 현재 gpt-5.6-sol) + `MODEL_ARG` 배열 분기(빈 `-m ""` 차단) + ⚠️ 강등 플래그 의무. ③ capability-assumptions에 모델 드리프트 감시 채널. 상세: `CHANGELOG.md` + `docs/rules/codex-integration.md` §4·§6 + `docs/rules/harness-rules.md` §4.1.
- v3.23.0 feat: **`/cp flow` 신설 + Fable 하네스 규칙 이식**. ① FLOW 모드 — 프로젝트의 "이용자 단계별 화면 ↔ 엔진/모듈 ↔ 종속·재사용"을 한 장의 인터랙티브 플로우차트로 그려 `docs/rules/flow.md`(SoT)+`flow.html`(뷰, **05-dark-developer 토큰**) = 전체 그림 Rule. 템플릿 쌍(`templates/flow.template.md`+`flow-viewer.example.html`, livevil-boost 일반화) + CONVERT `doc_kind: flow` 가드(flow 뷰어가 task 덱으로 덮이는 사고 차단). ② 하네스 규칙 — 공개 추출본(Claude Code 2.1.172 Fable, 비공식·재서술) 기반 `docs/rules/harness-rules.md` SoT + 6개 스킬 역할별 인라인(워커 "작업 규율"·Monitor "침묵은 성공이 아니다"·/cc 오케스트레이션 규율·/ccp QA 패턴·/cp·/cpp elicitation gate·/cr 리서치 규율). **additive-only 원칙**(하네스가 이미 강제하면 재복붙 금지). 상세: `CHANGELOG.md`.
- v3.21.1 fix: **`/cc` 병렬 미실행 + 스킬 미활용 회귀 수정** (13에이전트 조사+적대적 검증). ① Worker 가 **Task 도구에 바인딩 안 됨** — 어느 버전에도 "Task 도구로 spawn" 지시가 없어(멘션 0건) Leader 가 혼자 순차 처리/텍스트 나열로 빠짐 → Phase 3.2 에 "Task 도구 N회 병렬 호출(순차 await 금지)" 구체 directive 복원. ② **Supervisor 스킬 감사 슬래시 불일치**(v3.20.0 도입) — Worker `Skill invoked: ui-ux-pro-max`(슬래시 없음) vs 감사 `/{skill_name}`(슬래시) → 정상 호출도 0점→재할당 루프. 매칭 문자열 통일. ③ Phase 1.3 가 주입된 스킬 인벤토리 표를 SoT 로 참조하도록 명시. 상세: `CHANGELOG.md`.
- v3.21.0 feat: **계획서 과잉요약 차단 + 필수 섹션 확장** — 계획 md 가 `/cc` 실행 TodoWrite 보다 짧게 요약되던 근본 원인(brevity 조항 vs 누락금지 모순)을 **원칙 0 "간결=군더더기 제거이지 누락이 아니다"**(최상위 override, 충돌 시 완전성 승, **계획 md ≥ 실행 Todo**)로 차단. `/cpp` "항목당 한 줄"→"필요한 만큼"(천장 오해 제거), spine 6→8섹션. 신규 필수: **🧰 실행 전략&자원**(난이도·권장 모델·병렬 에이전트수[ultracode]·활용 설치 스킬 자동감지·기존 자원), **💡 시사점/⚠️ 주의점/🔀 Side Effect**, **✅ 검증 전략**(Playwright/데이터/staging·범위·보고 명시), **❓ Why=6하원칙**. 양쪽 게이트 강제(`/cp` Phase 5.0 내용완전성·`/cpp` S6/S7). 상세: `CHANGELOG.md`.
- v3.18.0 feat: **`/cpp` 대형 기획안 재포지셔닝** — Codex 협의·HTML 슬라이드 등 모든 글자수/분량 캡 해제, 큰 작업이면 항목 전량 수록. `/cp`=간결(캡 유지). 분량캡의 원래 목적(코딩 주저리 차단)을 **"항목당 사용자 언어 한 줄+전량+체크리스트"**로 대체. 신규 **task-deep HTML 양식**(슬라이드 무제한, Plan N장), `/cp html` 이 `planner: cpp` 감지해 task-deep 위임(6장 회귀 차단). 상세: `CHANGELOG.md`.
- v3.17.0 feat: 계획 스킬(`/cp`·`/cpp`)을 **What / Why / How / Review** 4대 골격으로 통일 + **❓ Why(왜) 신규 필수 섹션**(문제·동기·안 하면 생기는 비용 — 비면 게이트 reject, Fast 도 한 줄 필수). `/cp` 문서 템플릿 What→Why→How→Review 재배치(Plan A/B 는 How 하위로, 내용 보존)·Goal 게이트 4→5조건, `/cpp` spine 5→6섹션·S0/S7 Why, `/cc` 핸드오프에 `[WHY]` 블록. 더불어 **`/cc`↔`/ccp` 경계 재조준** — `/cc`=개발(빌드), `/ccp`=개발됐거나 가동 중인 것 전체 리뷰→QA→수정(핵심 페어 `/cc`→`/ccp`, 메커니즘 불변). 상세: `CHANGELOG.md`.
- v3.16.0 feat: 신규 skill **`/ccp`** (Lens Power Verify) — 적대적 검증·수복 엔진. 이미 만들어진 것(출처 불문 — 다른 세션·수동·PR·방금 빌드)을 받아 **실제 실행(Playwright/앱/curl)으로 작동 증명** → **4 렌즈 적대적 다중검증**(기능·엣지·회귀·UX, UI면 +접근성/반응형, API면 +보안/권한) → **만장일치 게이트**(blocking refute 1+면 fail) → 최소 수복(실패 축만, pass 축 freeze) → 증거 리포트(verified true/false). 경계(Codex 합의): `/cc`=만들면서 검증, `/ccp`=이미 만들어진 것 독립 감사. **안전장치**(Codex): read-only 우선·파괴적(배포·DB·결제·대량삭제) 승인 게이트·5회+예산 cap·동일실패 2회 전략전환·정직한 종료(verified=false). 더불어 **5분 진행보고 공통 규칙** — `/cc`(2→5분)·`/cp`·`/cpp`·`/ccp` 모두 장시간 작업 시 5분 주기 진행보고. 상세: `CHANGELOG.md` + `docs/tasks/2026-06-11-ccp-power-verify.md`.
- v3.15.0 feat: 신규 skill **`/cpp`** (Lens Power Plan) — 빌드레디 심층 계획 엔진. `/cp` 와 의도된 **fast/deep 페어**. 사용자 언어 목표(고정)만 잠그고 본문은 **주제 적응형**(고정 Plan A/B 폐기), 전방위 fan-out 조사(6축 병렬 서브에이전트), 도메인 딥스펙(UI→ASCII 와이어프레임+상태+문구+데이터바인딩), **Codex 교차 협의 양보불가 하드게이트**(미감지=정지·보고), 빌드레디 태스크(경로+변경+검증+[P]/의존), EARS 검증. 벤치마크: GitHub Spec Kit(constitution/clarify/analyze)·AWS Kiro(EARS/waves)·obra Superpowers(writing-plans). 더불어 **`/cp` 슬림화** — 속도 등급(Fast/Standard) 도입: Fast 는 Codex·Plan B·Pre-mortem·HTML 슬라이드 skip 후 Goal→Plan A→md+board→승인 직행(빠른 수정용), Deep 신호는 `/cpp` 로 라우팅. Goal 은 등급 무관 항상 필수. 상세: `CHANGELOG.md` + `docs/tasks/2026-06-11-cpp-power-plan.md`.
- v3.11.0 feat: codex 호출 + Claude 실행을 **깊게+빠르게**로 통일(토큰 비용 비고려). codex 표준 호출에 `-m gpt-5.5 -c model_reasoning_effort=xhigh -c service_tier=priority -o "$OUT"`(깊이·속도 독립 다이얼), `-o` 본문 수거+고유 파일명. `/cc` Worker/Supervisor/QA → `opus` 고정(Monitor만 haiku). 군더더기 제거: blocking timeout(background 모델과 모순) + 취약한 stdout awk 파싱. 모델 drift 정리(GPT-5.2→gpt-5.5). 실측 근거: low 추론은 xhigh보다 토큰 6배+속도 이득 0. 상세: `CHANGELOG.md` + `docs/rules/codex-integration.md` §4·§5·§7.
- v3.10.0 feat: 신규 skill **`/cps`** (Lens Start) — 어떤 레포든 `docs/START_HERE.md`(레포 first-read 진입점 + 질문 라우팅)를 실제 docs 스캔 기반으로 생성. 인벤토리는 추론 금지(허구 경로 0, 근거 부족은 `(Not documented yet)`), 기존 파일은 diff+승인 게이트(비파괴), CLAUDE.md 포인터는 없을 때만 1줄 조건부 주입. 더불어 **`/cp done` 강화** — 새 task 만이 아니라 `docs/tasks/` 의 기존 task 를 전수 재평가해 "완료추정/진행중/수동확인필요" 자동 분류 + 완료추정 일괄 아카이브 제안(신호 상충 시 안전쪽 우선, 자동삭제 금지, DONE Phase 2~4 불변). 상세: `CHANGELOG.md`.
- v3.9.0 feat: Codex 를 **공동 조사자·검증자**로 격상 — 이종 모델 더블 검증. `/cp` Phase 0.5(Codex 병렬 독립 조사) + Phase 2.4(듀얼 합성·교차검증, `🔀 듀얼 합성` 섹션), `/cc` Phase 4.5(Codex 코드리뷰 게이트 — Supervisor+Codex 둘 다 pass 여야 진행). trivial 제외 항상, Codex 부재 시 graceful degrade. 산출물 링크 풀 경로 강제. 상세: `CHANGELOG.md` + `docs/rules/codex-integration.md` §8.5.
- v3.8.0 feat: `/cp` Goal 을 **사람 중심 2층 구조**로 전환 — 🎯 목표는 "무엇이 가능해지는가"(사람 언어, 기술 토큰 금지), 기술 증거(`201`/`user row` 등)는 전부 ✅검증 표로 격리. Goal 인터뷰(Phase 0.0), 서브골 분해(0.2), 검증표 `종류`(auto/manual) 칼럼, Goal 게이트에 기술토큰·매핑 검사 추가. `lib/plan-manager.js` 전면 동기화(8-lang dict / generatePlanContent / extractGoal 다국어 헤더). 상세: `CHANGELOG.md`.
- v3.7.0 feat: plan 문서에 `✅ 검증(Verification)` 섹션 신설(필수, `REQUIRED_SECTIONS`) — 각 성공 기준의 검증 방법+기대 결과 표. 네이티브 Claude Code `/goal` 연동(`/cp` 가 `/goal` 명령 emit, `/cc` 가 증거를 transcript 에 명시). placeholder 정규식이 `%{}`/`${}` 오판하던 회귀 수정. 상세: `CHANGELOG.md`.
- v3.6.2 fix: `/cp` PLAN/DONE 흐름에 HTML 보고서+board 생성을 **필수 Phase(2.6 / 3.5)** 로 박음 — 부록 섹션에만 있어 md 만 나오던 문제 해결. `reportFormat` opt-in 무관, 한 번에 md+HTML+board 산출. 상세: `CHANGELOG.md`.
- v3.6.1 fix: board "convert to html" 버튼이 `file://`(비보안 컨텍스트)에서 clipboard 차단 시 수동복사 모달로 폴백 (`isSecureContext` 게이트). 상세: `CHANGELOG.md`.
- v3.6.0 breaking: `/cp` board 전면 재설계 — `docs/{tasks,history,rules}/` 3-폴더 통합 인덱스 `board_<repo>.html` 생성 (schema v3), `/cp html <md>` CONVERT 모드 신설, `docs/reports/` 폴더 폐지 (비파괴적: 기존 reports/ + board.html 그대로 보존). 상세: `CHANGELOG.md`.
- v3.4.0 breaking: plan 문서가 Goal-first 구조로 전환 (`Goal → Plan A → Plan B → Risks → Progress → Status`). `/cc` 는 Goal-aware 실행 엔진으로 격상 (SUCCESS_CRITERIA 미달 시 done 차단, Plan A↔B 사용자 confirm 전환). 상세: `CHANGELOG.md`.

## Skills

| Skill | Description | Workflow |
|-------|-------------|----------|
| `/cc` | 개발(빌드) — 병렬 멀티에이전트 엔진 | Scan → Multi-Match → Parallel Execute → Synthesize |
| `/cp` | 계획 엔진 — **2등급(기본/deep) · 3종류(신규/개선/조사보고)** | 계약 카드 → 목표·왜·종류 + 조기 보고 → 조사 3축 + 외부 레인 → 인벤토리 → 문서(계약 섹션 + 주제가 요구하는 것) → Pre-mortem → Todo 파생·네이티브 등록 → **엔진 네이티브 화면으로 띄우기** → 게이트 → 보고 → 질문 1회. deep = 6축 조사 + Codex 하드게이트 + 빌드레디 태스크 |
| `/ct` | 관제탑 — 여러 Claude Code 세션을 역할 이름으로 묶어 배정·보고 6줄·관제판 결정·점검·재시작 복구·일괄 마감 (Claude Code 전용) | 표식 on(`lens-cli control`) → 세션 표(ListAgents) → 역할 기준 배정(`templates/ct-assign.md`) → 관제판(`templates/ct-board.html` = cp 질문 블록) → `/ct 점검`(첫 줄 `plan scan` 멈춘 계획) → `/ct 마감`(→ `/cd` 일괄 모드) → off. 백엔드 `lib/control-mode.js` · `hooks/pre-tool-ask.js` 가 참여 세션 질문창을 관제로 돌림 |
| `/cm` | 스프린트 모드 — `/ct` 관제를 켜 두는 모드로: 보드 · 분야 표 · 확인 주기 · 확인 프롬프트를 기록하고, 재시작 · 요약 · 분기 뒤 세션 시작 훅이 그 세션의 역할 블록을 다시 넣는다 (Claude Code 전용) | `/cm start`(`lens-cli sprint start` + control on + CronCreate) → 작업 세션 `/cm join <분야>`(같은 분야 옛 세션은 교체) → 세션 시작마다 역할 블록(40줄 이하, 관제면 「CronList 먼저 — 없으면 다시 걸기」) → `/cm 점검`(= `/ct 점검` + heartbeat + 상태 표) → `/cm end`(기록 · control off · CronDelete). 백엔드 `lib/sprint-mode.js` · 기록 `~/.claude/lens/sprint.json` · 기본 확인 프롬프트 `templates/cm-check.md` |
| `/cps` | Repo orientation doc | Scan docs → Assemble 4 sections → Diff gate → Write → Conditional CLAUDE.md pointer |
| `/cr` | Creeta Research (라이브 딥리서치) | Refine topic → Read live-research substrate → multi-angle parallel gather (Exa·GitHub·YouTube·community·RSS) → cross-check conflicts → report to conversation (no file saved) |
| `/crv` | Self-modernization audit | Load registry → probe/web native capabilities → classify KEEP/THIN/OBSOLETE + upgrade/ergonomics → (deep) conversation mining → report + /cp handoff → stamp |
| `/ci` | Install sync (per-user) | Dry-run diff (manifest ↔ installed) → 4-bucket preview (install/remove/foreign/ok) → approve → install missing (marketplace add + `install --scope user`) → remove **only excluded** (backup + per-item confirm) → foreign report-only → re-diff. Self-protecting: never uninstalls Lens. Backend `lib/install-sync.js` |

- `/cc <request>` decomposes the request and runs the pieces as parallel Task agents, then synthesizes outputs
- `/cp <request>` generates a work plan document, gets user approval, then executes
- `/cps` generates/updates `docs/START_HERE.md` — a repo's first-read orientation + question-routing entry point
- `/ci` syncs installed plugins to a per-user manifest (`~/.claude/lens/manifest.json`): installs missing, removes only explicitly-excluded (backup + per-item confirm), reports foreign read-only
- Any command with no args shows full skill inventory

## Hooks (7)

| Hook | Event | File | When |
|------|-------|------|------|
| SessionStart | Session start (once) | `hooks/session-start.js` | Loads session memory + plan history, inits dashboard + plans dir, emits the `/crv` staleness nudge. **Injects no skill inventory** (v3.29 — the host already provides one) |
| UserPromptSubmit | Every message | `scripts/user-prompt-handler.js` | **v3.48** — stamps this session's `lastContactAt` (the user just saw the screen). The `/command` OVERRIDE is gone: it read the wrong input field (`userMessage`, not `prompt`) so it never fired, and fixed it would have injected "Do NOT call AskUserQuestion". Output `{}` |
| PreToolUse | Before Task tool | `hooks/pre-tool-task.js` | Registers sub-agent as "running" in dashboard |
| PreToolUse | Before AskUserQuestion | `hooks/pre-tool-ask.js` | **v3.39** — denies a question dialog with no report written since the last tool result (<40 chars). **v3.40** — while this session's gate ledger is open (an approved `/cc` run), denies any question whose header is not `실행 승인`·`정지:비가역`·`정지:외부영향`·`정지:범위변경`·`검증 확인`·`실행 종료`. Fail-open. `LENS_ASK_GUARD=0` |
| PostToolUse | After Write/Edit | `hooks/post-tool-plan-doc.js` | Plan doc gates (structure·coverage·kind) as advisory context. v3.39: root from the file path, no approval hints once `status: approved`, identical message not repeated, machine-only absolute path warning |
| PostToolUse | After Task tool | `hooks/post-tool-task.js` | Marks a **synchronous** sub-agent `done`/`error` with its duration. A **background** launch is marked `launched` (completion never observed) — never `done`, and excluded from "all complete" wording |
| PostToolUse | After every tool | `hooks/post-tool-progress.js` | Enforces the 2-minute progress-report rule: injects a reminder when background work is in flight and the last report is over 2 minutes old. Silent otherwise |
| Stop | Every turn end | `hooks/stop.js` | Finalizes the session and sweeps orphaned `running`/`pending` agents to `error`. **`launched` is exempt** — an unobserved agent is not a failed one |
| SubagentStop | A subagent finishes | `hooks/subagent-stop.js` | **v3.48** — resolves this session's `launched` dashboard entry by `agent_id` (the async envelope's `agentId`) → `done`. Oldest untagged launched of the same type as fallback |
| PostToolUseFailure | Task/Agent/Workflow failed | `hooks/post-tool-task.js --failed` | **v3.48** — marks the entry `error` by `tool_use_id` |

## Libraries (lib/)

| Module | File | Key Exports | Description |
|--------|------|-------------|-------------|
| Skill Scanner | `skill-scanner.js` | `scanInstalledSkills()`, `formatSkillTable()`, `detectDomain()` | Scans `~/.claude/plugins/cache/`. Skills, MCP, LSP, Hybrid. Used only for the SessionStart one-line count since v3.29 |
| Memory Store | `memory-store.js` | `loadMemory()`, `saveMemory()`, `recordSessionStart()`, `recordSkillUsage()`, `recordPlanCreation()` | Persists at `~/.claude/lens/.lens-memory.json`. Usage counts, recent skills, plan history |
| Agent Tracker | `agent-tracker.js` | `initSession()`, `registerAgent()`, `completeAgent()`, `endSession()` | Tracks Task agent lifecycle in `.lens/agent-dashboard.json`. Atomic writes, error logs |
| Plan Manager | `plan-manager.js` | `getPlansDir()`, `ensurePlansDir()`, `getStatePath()`, `generateSlug()`, `generateFileName()`, `generatePlanId()`, `savePlanState()`, `loadPlanState()`, `listPlans()`, `formatPlanSummary()`, `generatePlanContent()`, `parsePlanFrontmatter()`, `updatePlanStatus()`, `validatePlanStructure()`, `validatePlanCoverage()`, `deriveTodoItems()`, `readInventoryTable()`, `REQUIRED_SECTIONS`, `extractGoal()`, `extractPlanBTriggers()` | Plan file naming (`YYYY-MM-DD-slug.md`), Goal-first document generation (8-lang headers), YAML frontmatter parsing, status lifecycle, state at `.lens/plan-state.json`. v3.4+ `extractGoal` / `extractPlanBTriggers` 는 `/cc` 핸드오프 진입 시 SUCCESS_CRITERIA 와 Plan B Trigger 매칭에 사용. **v3.32+ `validatePlanCoverage` = 커버리지 원장 게이트** — `validatePlanStructure` 가 섹션의 *존재*를 보는 반면 이쪽은 **항목의 누락**을 본다(📋 작업 인벤토리 표: 포함이면 반영 위치, 제외면 사유). `/cp` Phase 5.0 게이트 4.6 · Deep S7 에서 호출. **v3.38+ `deriveTodoItems` = 실행 Todo 파생** — 성공기준(최상위) + 인벤토리 `포함` 행 전건 + Plan A 단계를 결정론으로 뽑는다. `/cp` Phase 4 가 손으로 짜는 대신 이걸 돌리고, Phase 5.0 게이트 9 가 개수를 승인 화면에 표시한다(인벤토리 14행 → Todo 3개로 줄던 지점). 표 파서 `readInventoryTable` 은 커버리지 게이트와 공유. 테스트 `lib/plan-coverage.test.js` (47단언) |
| Session Store | `session-store.js` | `bind()`, `filePath()`, `read()`, `write()`, `update()`, `isSubagentCall()`, `topTierDelegated()`, `prune()` | **v3.48** — 훅 런타임 상태(`progress`·`dashboard`·`blocks`)를 `~/.claude/lens/sessions/<session_id>/` 에. `session_id` 없으면 null → 호출부가 종전 레포 경로로 폴백. 테스트 `lib/session-store.test.js` |
| Spawn Envelope | `spawn-envelope.js` | `classify()`, `responseText()`, `isAgentLaunchEnvelope()`, `isWorkflowLaunchEnvelope()`, `workflowName()` | **v3.48** — Agent·Workflow 백그라운드 런치 판별 공용(post-tool-task·post-tool-progress). 3.47 은 두 훅이 각자 정규식을 들고 어긋나 Workflow 를 done 으로 적었다 |
| Hook Utils | `hook-utils.js` | `resolveProjectRoot()`, `safeWriteJson()`, … | **v3.39 `resolveProjectRoot({filePath, cwd})`** — the repo a hook acts for: a `docs/tasks`·`history`·`rules` path → git toplevel → `CLAUDE_PROJECT_DIR` → cwd (never home). Every hook and `.lens/` state file uses it. Test `lib/hook-utils.test.js` |
| Report Viewer | `report-viewer.js` | `recordShown()`, `showState()`, `wasShown()`, `recordArtifact()`, `resolveTarget()`, `documentSha()` | **v3.42 — 기록만 한다.** 표시 방식은 `artifact` · `inline` (Codex visualize) · `sendfile` 셋뿐이고 **전부 엔진이 수행**한다. 브라우저 레인·md 렌더러·OS opener 는 삭제(대표: "보드나 html 이건 안 해도 돼"). Records carry the md sha → `showState` returns `stale` after an edit. md is the document; a legacy `.html` deck is only a fallback. v3.37 history: **v3.37 — 계획서를 사용자 화면에 실제로 띄운다.** 소유자 지적(2026-09-04) *"저장했으니 승인해라 이렇게만 보고를 해 … 맨날 계획서 찾는다고 탐색기 찾고"*. `docs/tasks/{id}.html`(없으면 `.lens/preview/{id}.html` 로 원문을 감싼 페이지)을 OS 기본 프로그램으로 열고 `.lens/report-shown.json` 에 기록. **win32 는 확장자 연결을 먼저 확인한다** — `.md` 는 연결이 없으면 `start` 가 exit 0 을 내면서 아무것도 안 연다(v3.37.1 실측). **`browser`·`artifact` 만 "봤다"로 친다** — SSH·헤드리스는 `remote` 로 정직하게 남기고 게이트를 통과시키지 않는다(Artifact 폴백 필요). CLI = `scripts/show-report.js` (`--check` / `--artifact`). `/cp` Phase 4.5 + Phase 5.0 게이트 §7 + `hooks/post-tool-plan-doc.js`. 테스트 `lib/report-viewer.test.js` (20단언) |

## Folder Structure

```
lens/
├── .claude-plugin/
│   ├── plugin.json            # Plugin manifest (version source of truth)
│   └── marketplace.json       # Marketplace registration
├── skills/
│   ├── cc/SKILL.md            # /cc — parallel multi-agent engine
│   ├── cp/SKILL.md            # /cp — plans on each engine's native surface (2 grades · 3 kinds)
│   └── …                      # ci, cps, cr, crv, cs, cu, lens-upgrade
├── hooks/
│   ├── hooks.json             # Hook registration
│   ├── session-start.js       # SessionStart handler
│   ├── pre-tool-task.js       # PreToolUse (Task) — denies a spawn with no model (v3.42)
│   ├── pre-tool-plan-doc.js   # PreToolUse (Write|Edit) — the plan is written by the top tier or not at all (v3.42)
│   ├── post-tool-task.js      # PostToolUse (Task) handler
│   └── stop.js                # Stop handler
├── scripts/
│   ├── user-prompt-handler.js # UserPromptSubmit handler
│   ├── cross-verify.sh        # Phase 4.5 cross review driver (codex or agy, by quota left)
│   ├── codex-review.sh        # Review lane (--engine codex|agy; prompt = codex) — read-only
│   ├── pick-reviewer.js       # v3.59 — reads what is left on Codex and AGY, ranks them
│   └── show-report.js         # Records/opens the plan on the user's screen (/cp Phase 4.5: --shown · --check)
├── lib/
│   ├── skill-scanner.js       # Plugin scanner (Skills, MCP, LSP)
│   ├── memory-store.js        # Session memory persistence
│   ├── agent-tracker.js       # Agent dashboard state management
│   ├── plan-manager.js        # Plan document management
│   └── report-viewer.js       # show record · stale detection (v3.42 — records only; Lens opens nothing)
├── templates/                     # AI reference only — code (generatePlanContent) does NOT read these at runtime
│   ├── plan.template.md           # /cp work plan structure reference
│   ├── cp-questions.html          # /cp 질문 블록 — 계획서 페이지에 그대로 붙인다 (v3.50, test: cp-questions.test.js)
│   ├── execution-result.template.md # Post-execution result structure reference
│   └── synthesis.template.md      # /cc synthesis output structure reference
├── docs/
│   ├── DOCUMENTATION-GUIDE.md # Documentation standards
│   └── DOCUMENT-CONVENTIONS.md # Document writing conventions
├── lens.config.json          # Runtime configuration
├── CLAUDE.md                  # This file (AI briefing)
├── CHANGELOG.md               # Version history
├── README.md                  # User-facing documentation
└── LICENSE                    # MIT
```

## Configuration (lens.config.json)

| Option | Default | Description |
|--------|---------|-------------|
| `memoryPath` | `null` | Custom memory file path (null = `~/.claude/lens/`) |
| `planDir` | `null` | Custom plan file directory (null = project `docs/`) |
| `defaultPlanLanguage` | `null` | Force plan language (null = auto-detect from user) |
| `saveSynthesisResults` | `true` | Save /cc synthesis results to .lens/results/ |
| `resultsDir` | `null` | Custom results directory (null = `.lens/results/`) |
| `autoCommitOnComplete` | `true` | `/cc`/`/cps`: auto commit+sync after gates pass. Respects `.gitignore` (does NOT extra-filter secrets — user version-controls secrets deliberately); branch-first; diverged→report-only. Set `false` to opt out |
| `capabilityAuditNudge` | `true` | Show `/crv` staleness nudge at session start (Lens repo only, no network) |
| `capabilityAuditIntervalDays` | `30` | Days before the `/crv` audit is considered stale |

## Detection Targets

| Type | Detection Method | Example |
|------|-----------------|---------|
| Skill | `skills/*/SKILL.md`, `commands/*.md` | `/commit`, `/pdca` |
| MCP | `.mcp.json` (direct + `mcpServers` wrapper) | context7, playwright |
| LSP | `lspServers` in `plugin.json` | typescript |
| Hybrid | Skill + MCP in same plugin | Marked with `hasMcp` flag |

## Runtime Files (git-ignored)

| File | Location | Purpose |
|------|----------|---------|
| `.lens-memory.json` | `~/.claude/lens/` | Session memory (usage counts, history) |
| `agent-dashboard.json` | `.lens/` (project root) | Agent lifecycle tracking |
| `plan-state.json` | `.lens/` (project root) | Plan status tracking (draft→approved→completed) |
| `*.md` plan files | `docs/` (project root) | Work plan documents (`YYYY-MM-DD-slug.md`). Config `planDir` overrides |
| `*.md` synthesis files | `.lens/results/` | `/cc` synthesis results (when `saveSynthesisResults` is true) |

## Languages

EN, KO, JA, ZH, ES, FR, DE, IT (8 languages)

## 문서

- 먼저 읽기: [docs/START_HERE.md](docs/START_HERE.md) — 레포 진입점 + 질문 라우팅
- 진행 중인 작업: `docs/tasks/` 확인
- 프로젝트 규칙: `docs/rules/` 확인
- 라이브 리서치: [docs/rules/live-research.md](docs/rules/live-research.md) — 라이브리서치 substrate(/cpp·/cr 참조)
- 작업 히스토리: `docs/history/` 참조
- 변경 이력: [CHANGELOG.md](CHANGELOG.md)
