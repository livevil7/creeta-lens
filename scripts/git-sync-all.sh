#!/bin/bash
# =============================================
# git-sync-all.sh — 모든 독립 repo 일괄 동기화
# =============================================
# 용도: Dropbox처럼 모든 기기에서 자동 sync
# 호출: git-sync-all.sh [pull|push|sync]
#   pull : 모든 repo fetch --prune + fast-forward (behind 해소).
#          체크아웃된 브랜치는 pull, 같은 이름의 원격을 추적하는 **다른 로컬
#          브랜치도** 체크아웃 없이 ff 한다 (v3.33.0 — HEAD 만 보던 사각지대).
#   push : 모든 repo 자동 commit + push (dirty, ahead 해소)
#   sync : pull + push (기본값)
#
# 스캔 루트: GIT_ROOTS 환경변수가 우선. 없으면 $HOME 기준 표준 후보를
# 자동 탐지(존재하는 디렉터리만 채택). 사용자명/머신 의존 없음.
#
# 기본은 미러(v3.31): base 에 직접 commit + push. LENS_SYNC_PR=1 은 레거시
# PR 경로 opt-in. 레포별 정책은 lens.config.json 의 syncPolicy (pr-manual).
# =============================================

set -uo pipefail

# 인자 파싱: [pull|push|sync] 와 --json 을 위치 무관하게 받음.
ACTION="sync"
JSON_MODE=0
for _arg in "$@"; do
  case "$_arg" in
    --json) JSON_MODE=1 ;;
    pull|push|sync) ACTION="$_arg" ;;
  esac
done
DATE_ISO=$(date +%Y-%m-%d)
DATE_READABLE=$(date "+%Y-%m-%d %H:%M")

# ── 스캔 루트 자동 감지 ─────────────────────
# GIT_ROOTS 가 명시되어 있으면 그것을 사용.
# 그렇지 않으면 $HOME 기준 표준 후보들 — 머신/사용자명에 무관.
# 존재하는 디렉터리만 아래 수집 루프에서 실제로 처리됨.
# $HOME 은 macOS / Linux / Windows(Git Bash) 모두에서 사용자 홈을 가리킴.
if [ -n "${GIT_ROOTS:-}" ]; then
  ROOTS=($GIT_ROOTS)
else
  ROOTS=(
    "$HOME/Documents/Git"
    "$HOME/Documents/GIT"
    "$HOME/projects"
    "$HOME/Projects"
    "$HOME/git"
    # 홈 바로 밑에 둔 repo 도 잡는다 (v3.28.0). 실측: Mac Mini 는 livevil-setting·
    # livevil-research·namane-mkt·creeta-homepage 4개가 홈 직하라 스캔에서 통째로
    # 빠져 있었다 — 그중 livevil-setting 은 Claude 파일 메모리가 사는 repo 다.
    # 수집 루프가 .git 있는 1레벨만 담고 device:inode 로 dedup 하므로 겹쳐도 안전.
    "$HOME"
    "$HOME/.claude/plugins/marketplaces"
  )
fi

# ── repo 목록 수집 (중첩 제외) ─────
# 작업 폴더 루트는 묶음 폴더(snapholo/·Game/ …) 안까지 최대 3단계를 내려간다 (v3.57.1).
# 실측(2026-12-04 ROG): 묶음 정리 뒤 1단계만 보던 수집이 51개 중 48개를 조용히 놓쳤다.
# repo 를 만나면 담고 그 안으로는 내려가지 않는다 — repo 안에 받아 둔 남의 repo 는 대상이
# 아니다. node_modules 는 건너뛰고, glob `*/` 는 숨김 폴더를 원래 빼 준다.
# $HOME 과 플러그인 마켓 폴더는 1단계 그대로 — 홈 아래를 깊이 훑으면 AppData 등까지 돈다.
# 재귀 함수 + 배열 append 만 써서 macOS 기본 bash 3.2 에서도 돈다 (연상배열 금지, 아래 참조).
_scan_repos() { # $1=폴더 $2=남은 깊이 $3=1 이면 루트 바로 아래
  local d
  for d in "$1"/*/; do
    d="${d%/}"
    [ -d "$d" ] || continue
    [ "${d##*/}" = "node_modules" ] && continue
    # 링크는 따라 내려가지 않는다 — 루트 밖을 가리킬 수 있다. 루트 바로 아래의 레포 링크만
    # 종전처럼 담는다 (묶음 폴더 안의 링크는 레포여도 담지 않는다)
    if [ -L "$d" ]; then
      [ "$3" = 1 ] && [ -d "$d/.git" ] && REPOS+=("$d")
      continue
    fi
    if [ -d "$d/.git" ]; then
      REPOS+=("$d")
    elif [ -e "$d/.git" ]; then
      # .git 이 파일(연결 워크트리·서브모듈)이면 레포 안이다
      continue
    elif [ "$2" -gt 1 ]; then
      # 상위 폴더를 루트로 줬어도 홈 · 마켓 폴더에 닿으면 거기서부터는 1단계만
      case "$(_dir_id "$d")" in
        "$_home_id"|"$_mkt_id") _scan_repos "$d" 1 0 ;;
        *) _scan_repos "$d" $(( $2 - 1 )) 0 ;;
      esac
    fi
  done
}
# 홈 판정은 글자가 아니라 폴더 정체(device:inode, 아래 중복 제거와 같은 방식)로 — 실측(ROG):
# GIT_ROOTS 에 홈이 `C:/Users/user` 로, $HOME 은 `/c/Users/user` 로 들어 있어 글자 비교가
# 빗나가 홈을 3단계까지 훑었다. 대소문자만 다른 경로·링크로 들어온 경로도 같이 잡는다.
_dir_id() { stat -L -c '%d:%i' "$1" 2>/dev/null || stat -L -f '%d:%i' "$1" 2>/dev/null; }
_home_id=$(_dir_id "$HOME")
_mkt_id=$(_dir_id "$HOME/.claude/plugins/marketplaces")
REPOS=()
for root in "${ROOTS[@]}"; do
  [ -d "$root" ] || continue
  # 루트 자체가 repo일 수도 있음 — 그러면 그 안은 훑지 않던 종전처럼 1단계만
  if [ -d "$root/.git" ]; then
    REPOS+=("$root")
  fi
  _rid=$(_dir_id "$root")
  if [ -n "$_rid" ] && { [ "$_rid" = "$_home_id" ] || [ "$_rid" = "$_mkt_id" ]; }; then
    _depth=1
  else
    _depth=3
  fi
  [ -e "$root/.git" ] && _depth=1
  _scan_repos "$root" "$_depth" 1
done

# 중복 제거 — device:inode 로 dedup 하여 Windows 케이스 무차별 / 심볼릭 링크
# 같은 가짜 중복까지 흡수. GNU stat (Linux/Git Bash) 와 BSD stat (macOS) 모두 지원.
# ⚠️ 연상배열(declare -A)을 쓰면 안 된다 — macOS 기본 bash 는 3.2 이고 거기서
# `declare -A` 는 실패한다. 그 뒤 `_seen_id[$id]` 의 문자열 첨자는 산술식으로
# 평가돼 "expression recursion level exceeded" 로 매 항목이 터지고, 결과적으로
# **REPOS 가 0개**가 된다 — /cs 가 아무 레포도 동기화하지 않고 조용히 성공한다.
# 실측(2026-09-20): macmini·mac-001 둘 다 /bin/bash 3.2.57, mac-001 에는 새
# bash 가 아예 없다. 그래서 개행 구분 문자열 + case 로 bash 3.2 에서도 도는
# 방식으로 바꾼다 (동작은 동일, 레포 수십 개 규모에서 비용 차이 없음).
_dedup=()
_seen_ids=$'\n'
for p in "${REPOS[@]}"; do
  id=$(stat -L -c '%d:%i' "$p" 2>/dev/null || stat -L -f '%d:%i' "$p" 2>/dev/null || echo "$p")
  _idkey=$'\n'"$id"$'\n'
  case "$_seen_ids" in
    *"$_idkey"*) ;;
    *) _seen_ids="$_seen_ids$id"$'\n'; _dedup+=("$p") ;;
  esac
done
REPOS=("${_dedup[@]}")

# ── lens.config.json 읽기 (T2) ─────────────
# 스크립트 기준 ../lens.config.json 에서 레포별 정책을 읽는다. 셸 파싱만
# (No Node/jq — 단순 평면 구조 전제). 파일 부재·파싱 실패는 "없음"과 동일
# 취급하고 보수 동작한다 — staging 하드가드는 config 와 무관하게 항상 작동.
CFG_FILE="$(cd "$(dirname "$0")/.." 2>/dev/null && pwd)/lens.config.json"
[ -f "$CFG_FILE" ] || CFG_FILE=""

# _cfg_get <맵키> <레포명> → 값 (없으면 빈 문자열)
# 예: _cfg_get baseBranch Returns_ERP_v20 → staging
_cfg_get() {
  [ -n "$CFG_FILE" ] || return 0
  sed -n 's/.*"'"$1"'"[[:space:]]*:[[:space:]]*{\(.*\)}.*/\1/p' "$CFG_FILE" 2>/dev/null \
    | tr ',' '\n' \
    | sed -n 's/.*"'"$2"'"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' \
    | head -1
}

# _cfg_flag <키> → true|false (최상위 스칼라 불리언, 없으면 빈 문자열)
# _cfg_get 은 맵("baseBranch": {...}) 전용이라 최상위 불리언을 읽지 못한다.
_cfg_flag() {
  [ -n "$CFG_FILE" ] || return 0
  sed -n 's/.*"'"$1"'"[[:space:]]*:[[:space:]]*\(true\|false\).*/\1/p' "$CFG_FILE" 2>/dev/null | head -1
}

# ── 시크릿 게이트 (v3.46) ────────────────────────────────────
# `git add -A` 는 .gitignore 에 안 걸린 것을 전부 담는다. 평소에는 그게 계약
# 이지만, **원격 머신을 대신 커밋해 줄 때**는 얘기가 다르다 — 그 머신의
# .gitignore 상태를 여기서 알 수 없고, 잘못 올라간 시크릿은 되돌릴 수 없다.
# 실측(2026-09-20, 4대): `.env.mirror` · `.env.bak-YYYYMMDD` 처럼 **변형 이름**
# 이라 패턴을 빠져나간 미추적 시크릿이 여러 레포에 있었다.
# 걸리면 **커밋하지 않고 보고만** 한다 — 막는 쪽이 틀렸을 때의 대가(한 번 더
# 손으로 커밋)가, 통과시켰을 때의 대가(공개 유출)보다 압도적으로 싸다.
SECRET_GUARD="${LENS_SYNC_SECRET_GUARD:-1}"
SECRET_RE="${LENS_SYNC_SECRET_RE:-(^|/)\.env($|\.|-)|\.env\.|\.bak($|-|\.)|\.pem$|\.key$|\.p12$|\.pfx$|id_rsa|id_ed25519|secret|credential|\.mirror($|\.)}"

# _secret_hits <repo> → 걸린 경로들 (없으면 빈 문자열)
_secret_hits() {
  [ "$SECRET_GUARD" = "1" ] || return 0
  git -C "$1" status --porcelain 2>/dev/null \
    | sed 's/^...//' \
    | grep -Ei "$SECRET_RE" 2>/dev/null \
    | head -5
}

# gh 가용성 — 회수(T4①)·PR 경로만 gh 를 쓴다. 미러 push 는 gh 무의존.
if command -v gh >/dev/null 2>&1; then GH_OK=1; else GH_OK=0; fi

# ── 병합 완료 브랜치 자동 정리 (T7, v3.45) ─────────────────────────
# 판정·보호·lease 는 prune_branches.py 에 전부 있다. 셸로 다시 구현하지 않고
# 호출한다 — 병합 증명은 patch-id + merge-tree 2단이라 두 벌로 갈라지면 한쪽이
# 반드시 틀린다. python 이 없으면 정리를 건너뛰고 보고만 한다(pull·미러 push
# 경로가 python 무의존이라는 성질은 그대로 유지된다).
PY=""
for _c in python3 python; do command -v "$_c" >/dev/null 2>&1 && { PY="$_c"; break; }; done
PRUNE_SCRIPT="$(cd "$(dirname "$0")" 2>/dev/null && pwd)/prune_branches.py"
# 스위치 우선순위: 환경변수 > lens.config.json autoDeleteMergedBranch > 기본 on
PRUNE_MERGED="${LENS_SYNC_PRUNE_MERGED:-}"
if [ -z "$PRUNE_MERGED" ]; then
  if [ "$(_cfg_flag autoDeleteMergedBranch)" = "false" ]; then PRUNE_MERGED=0; else PRUNE_MERGED=1; fi
fi

# ── 로그 함수 ─────────────────────────────
total=${#REPOS[@]}
success=0
failed=()
missing_remote=()   # 원격이 사라진 repo — 고장이 아니라 상태 (v3.28.0)
pulled=()
pushed=()
unchanged=()
reclaimed=()        # 이전 런이 남긴 sync/ 잔여물 회수 (v3.31 T4)
task_branch=()      # task 브랜치 체크아웃 — commit·push 건너뜀 (v3.31 T3)
policy_hold=()      # PR 생성까지만, 머지는 사람 (pr-manual 등, v3.31 T2)
nonbase=()          # base 밖 미머지 브랜치 — 정보 표시 (v3.31 T6)
pruned=()           # 병합 증명돼 이번 런이 삭제한 브랜치 (v3.45 T7)
prune_hold=()       # 정리가 fail-closed 로 막힌 repo (v3.45 T7)
secret_hold=()      # 시크릿 후보가 있어 commit 을 보류한 repo (v3.46)
fleet_lines=()      # 함대 동기화 결과 (v3.47) — 플러그인·스킬·CLI

# --json 모드에선 사람용 출력은 전부 stderr 로, stdout 은 마지막 JSON 한 줄만.
log() { if [ "$JSON_MODE" = 1 ]; then printf "%s\n" "$*" >&2; else printf "%s\n" "$*"; fi; }
hr() { log "────────────────────────────────────────"; }

log ""
log "╔══════════════════════════════════════════════╗"
log "║  git-sync-all.sh — $ACTION"
log "║  시간: $DATE_READABLE"
log "║  대상: $total repos"
log "╚══════════════════════════════════════════════╝"

# ── 각 repo 처리 ──────────────────────────
for repo in "${REPOS[@]}"; do
  name=$(basename "$repo")
  branch=$(git -C "$repo" rev-parse --abbrev-ref HEAD 2>/dev/null)
  if [ -z "$branch" ]; then
    failed+=("$name: detached HEAD or bad repo")
    continue
  fi

  # upstream 없으면 스킵
  upstream=$(git -C "$repo" rev-parse --abbrev-ref @{u} 2>/dev/null || echo "")
  if [ -z "$upstream" ]; then
    unchanged+=("$name (no upstream)")
    continue
  fi

  did_pull=false
  did_push=false
  merged=false
  repo_err=""
  tb_branch=""       # T3: task 브랜치면 그 이름
  hold_msg=""        # T2/T5: 사람 결정 대기 사유 (pr-manual 등)
  rec_fail=""        # T4: 회수 실패·보류 사유
  push_ran=0         # T5: push 케이스가 실제 판정 대상인지

  # ── PULL 단계 ─────────────────────────
  if [ "$ACTION" = "pull" ] || [ "$ACTION" = "sync" ]; then
    # fetch — 원격이 사라진 repo 를 "실패" 와 분리한다 (v3.28.0).
    # GitHub 에서 지워진 옛 repo 를 매번 실패로 쌓으면 진짜 문제가 노이즈에 묻히고
    # 재시도 비용도 계속 든다. 실측: Mac Mini 36개 중 13개가 이 상태였다.
    #
    # --prune (v3.33.0): 원격에서 사라진 브랜치의 트래킹 ref 를 매 런 정리한다.
    # 없으면 죽은 ref 가 영구히 남고, 그게 upstream 인 로컬 브랜치는 0/0 으로
    # 보여 "최신" 으로 오인된다 — 뒤처짐을 가리는 기전이다. 실측(2026-08-18):
    # 8개 repo 에 39개가 쌓여 있었고, snapholo 는 그 때문에 로컬 base 가
    # 226커밋 뒤처진 것이 매 런 보이지 않았다. 회수 경로(아래)도 이미 같은
    # 이유로 자체 --prune 을 하고 있었다 — 여기서 하면 그쪽은 no-op 이 된다.
    fetch_out=$(git -C "$repo" fetch --prune --quiet 2>&1 | head -5); fetch_rc=$?
    if [ "$fetch_rc" != "0" ]; then
      if printf '%s' "$fetch_out" | grep -qiE 'repository not found|does not exist|could not read from remote repository'; then
        missing_remote+=("$name")
        continue
      fi
      repo_err="fetch failed"
    else
      behind=$(git -C "$repo" rev-list --count HEAD..@{u} 2>/dev/null || echo "0")
      ahead=$(git -C "$repo" rev-list --count @{u}..HEAD 2>/dev/null || echo "0")

      # ── 체크아웃 안 된 로컬 브랜치 따라잡기 (v3.33.0) ──────────
      # v3.32 까지 pull 은 `@{u}` — 즉 **HEAD 의 upstream 하나**만 봤다.
      # 그래서 체크아웃돼 있지 않은 브랜치는 영원히 뒤처진다. 실측(2026-08-18):
      #   Returns_ERP_v20  staging 체크아웃 → 로컬 main 194커밋 뒤
      #   snapholo         task 브랜치 체크아웃 → 로컬 main 226커밋 뒤
      # 둘 다 매 런 "변경 없음" 으로 보고됐다. ERP 는 staging→main 승격이
      # 배포 절차라, 194커밋 낡은 로컬 main 위에서 승격하면 사고다.
      #
      # 체크아웃을 바꾸지 않고 ff 한다 — `fetch <remote> <br>:<br>` 는 워킹트리를
      # 건드리지 않고 non-current 브랜치만 전진시키며, ff 가 아니면 git 이 거부한다.
      # 조건 3개를 모두 만족할 때만: ① 같은 이름의 원격 브랜치를 추적 ② 고유커밋
      # 0 ③ 뒤처짐 있음. ①이 없으면 `feat/x → origin/main` 처럼 다른 이름을
      # 추적하는 브랜치가 base 복제본이 되어버린다(실측된 실제 배선이다).
      # 다른 워크트리가 점유한 브랜치는 git 이 거부하므로 조용히 건너뛴다.
      ff_names=""
      while IFS='|' read -r _lb _lu; do
        [ -n "$_lu" ] || continue
        [ "$_lb" != "$branch" ] || continue
        [ "$_lu" = "${_lu%%/*}/$_lb" ] || continue
        git -C "$repo" rev-parse --verify -q "$_lu" >/dev/null 2>&1 || continue
        _lahead=$(git -C "$repo" rev-list --count "$_lu".."$_lb" 2>/dev/null || echo "1")
        _lbehind=$(git -C "$repo" rev-list --count "$_lb".."$_lu" 2>/dev/null || echo "0")
        [ "$_lahead" = "0" ] && [ "$_lbehind" != "0" ] || continue
        if git -C "$repo" fetch -q "${_lu%%/*}" "$_lb:$_lb" 2>/dev/null; then
          ff_names="${ff_names:+$ff_names, }$_lb +$_lbehind"
        fi
      done < <(git -C "$repo" for-each-ref --format='%(refname:short)|%(upstream:short)' refs/heads)

      if [ "$behind" != "0" ]; then
        if [ "$ahead" != "0" ]; then
          repo_err="diverged (ahead=$ahead behind=$behind, 수동 해결 필요)"
        else
          # fast-forward 안전
          if git -C "$repo" pull --ff-only --quiet 2>&1; then
            pulled+=("$name (+$behind${ff_names:+, $ff_names})")
            ff_names=""      # 위 항목에 이미 실렸다 — 중복 집계 금지
            did_pull=true
          else
            repo_err="pull failed"
          fi
        fi
      fi
      # HEAD 는 최신인데 다른 로컬 브랜치만 뒤처져 있던 경우. v3.32 까지
      # 이걸 "변경 없음" 으로 보고한 것이 위 실측 2건을 가린 사각지대다.
      if [ -n "$ff_names" ]; then
        pulled+=("$name ($ff_names)")
        did_pull=true
      fi
    fi
  fi

  # PULL 실패면 해당 repo는 여기서 끝
  if [ -n "$repo_err" ]; then
    failed+=("$name: $repo_err")
    continue
  fi

  # ── PUSH 단계 ─────────────────────────
  if [ "$ACTION" = "push" ] || [ "$ACTION" = "sync" ]; then
    # marketplace repos는 PULL-ONLY (push 건너뜀)
    case "$repo" in
      */.claude/plugins/marketplaces/*)
        # marketplace는 fetch + pull만 수행, push는 안 함
        ;;
      *)
        # ── 미러 푸시 (v3.31 기본) ────────────────────────────────
        # 기본은 base 직push 미러다 — 런이 끝나면 "원격 base == 로컬,
        # 잔여물 0" 이 불변식이다. PR 경로는 ① LENS_SYNC_PR=1 (레거시
        # opt-in, v3.31 에서 의미 반전) ② syncPolicy=pr-manual (배포 게이트
        # 레포) 두 경우만 탄다.
        push_ran=1

        # T3: task 브랜치 가드 — task 브랜치는 /cc·사람 소유다
        # (branch-lifecycle §2 — /cs 는 task 브랜치를 소유하지 않는다).
        # commit·push·회수 전부 건너뛴다. ff pull 은 위에서 이미 수행됐다.
        case "$branch" in
          feat/*|fix/*|ops/*|docs/*|agent/*|claude/*|codex/*|task/*|feature/*|backup/*)
            tb_branch="$branch"
            ;;
        esac

        if [ -z "$tb_branch" ]; then
          upstream_remote="${upstream%%/*}"
          base_branch="${upstream#*/}"

          # T2: 레포별 정책 (lens.config.json) + 하드가드 이중화 — config
          # 부재·파싱 실패와 무관하게 staging 은 미러 직push 금지
          # (ERP 는 staging 머지=배포다. branch-lifecycle §1.2)
          cfg_base=$(_cfg_get baseBranch "$name")
          cfg_policy=$(_cfg_get syncPolicy "$name")
          if [ "$branch" = "staging" ] || [ "$base_branch" = "staging" ]; then
            cfg_policy="pr-manual"
          fi

          if [ -n "$cfg_base" ] && [ "$cfg_base" != "$branch" ]; then
            # config 가 지정한 base 가 아닌 브랜치 체크아웃 — push 전체 skip
            repo_err="base 불일치(현재 $branch, config $cfg_base) — push 건너뜀"
          else
            # ── T4: reconcile — 이전 런이 남긴 sync/ 잔여물 회수 ──
            # ① 열린 sync/ PR: 병합·회수. pr-manual·AUTO_MERGE=0 은 보고만.
            #    조회·머지는 --repo 로 레포를 못 박는다 (branch-lifecycle §7.1
            #    — gh 가 기본 레포를 오인하면 남의 PR 이 "성공"으로 돌아온다).
            sync_pr_heads=""
            did_reclaim=0
            # del_skip: ②(원격 sync/ 삭제)를 막는 fail-closed 사유. PR 유무를
            # 모른 채 지우면 열린 PR 의 head 가 사라져 PR 이 닫힌다 (§7).
            del_skip=""
            gh_repo=$(git -C "$repo" remote get-url "$upstream_remote" 2>/dev/null \
              | sed -n -e 's/\.git$//' -e 's#^git@github\.com:##p' -e 's#^https://github\.com/##p')
            if [ -z "$gh_repo" ]; then
              : # GitHub 레포가 아니다 — sync PR 이라는 개념이 없으므로 "미상" 도 아니다
            elif [ "$GH_OK" = 0 ]; then
              del_skip="gh 미설치 — PR 유무 미상"
            else
              # baseRefName 까지 받는다: **지금 체크아웃한 base 로 가는 PR 만**
              # 회수 대상이다. base 가 다른 PR 을 자동머지하면 배포 게이트가
              # 통째로 우회된다 (ERP 가 main 에 있을 때 staging 행 PR. §1.2)
              sync_pr_list=$(gh pr list --repo "$gh_repo" --state open \
                --json number,headRefName,baseRefName \
                --jq '.[] | select(.headRefName | startswith("sync/")) | "\(.number) \(.headRefName) \(.baseRefName)"' \
                2>/dev/null </dev/null); gh_list_rc=$?
              if [ "$gh_list_rc" != 0 ]; then
                # 조회 실패는 "PR 없음" 과 구분한다 — 상태 미상이면 지우지 않는다
                del_skip="PR 상태 조회 불가(gh exit $gh_list_rc)"
              elif [ -n "$sync_pr_list" ]; then
                while read -r _prn _prh _prb; do
                  [ -n "$_prn" ] || continue
                  # 열린 PR 의 head 는 base 자격과 무관하게 ② 삭제 대상에서 제외
                  sync_pr_heads="$sync_pr_heads $_prh"
                  if [ "$_prb" != "$base_branch" ]; then
                    hold_msg="${hold_msg:+$hold_msg; }sync PR #$_prn base 불일치(PR→${_prb:-미상}, 현재 $base_branch) — 수동 확인"
                  elif [ "$cfg_policy" = "pr-manual" ]; then
                    hold_msg="${hold_msg:+$hold_msg; }sync PR #$_prn 대기 — 배포 게이트, 머지는 사람"
                  elif [ "${LENS_SYNC_AUTO_MERGE:-1}" = "0" ]; then
                    hold_msg="${hold_msg:+$hold_msg; }sync PR #$_prn 대기 — LENS_SYNC_AUTO_MERGE=0"
                  elif gh pr merge "$_prn" --repo "$gh_repo" --merge --delete-branch >/dev/null 2>&1 </dev/null; then
                    # exit 0 ≠ 병합 완료 — merge queue 는 QUEUED 로도 0 을 낸다.
                    # 실제 state 가 MERGED 일 때만 회수로 집계한다.
                    _prstate=$(gh pr view "$_prn" --repo "$gh_repo" --json state \
                      --jq .state 2>/dev/null </dev/null || true)
                    if [ "$_prstate" = "MERGED" ]; then
                      reclaimed+=("$name PR #$_prn 병합·회수")
                      did_reclaim=1
                    else
                      hold_msg="${hold_msg:+$hold_msg; }sync PR #$_prn 병합 대기(state=${_prstate:-미상}) — 다음 런 재확인"
                    fi
                  else
                    rec_fail="${rec_fail:+$rec_fail; }⚠️ sync PR #$_prn 회수 불가(충돌 등) — 수동 확인"
                  fi
                done <<EOF
$sync_pr_list
EOF
              fi
            fi

            # ② 열린 PR 이 없는 원격 sync/* 브랜치: base 포함이 **증명된
            #    것만** 삭제한다. 판정 직전 fetch 한 SHA 로 atomic 이중 lease
            #    (§7.1) — base 쪽은 no-op refspec 이고, 어느 쪽이든 원격이
            #    진전됐으면 push 전체가 거부된다(재시도·force 금지).
            #    미증명·미머지는 절대 삭제하지 않는다 (§3.2 — CLOSED 미머지
            #    PR 의 브랜치 보존).
            # sync 액션은 PULL 단계가 방금 fetch 했다 — push 단독 실행·회수
            # 직후, 그리고 **잔여 sync/* 가 남아 있을 때만** 다시 fetch 한다.
            # --prune 이 핵심: 사람이 PR 을 머지하고 head 를 지웠는데 stale 한
            # origin/sync/* 트래킹 ref 가 남아 있으면, ②의 lease 가 존재하지
            # 않는 원격 ref 를 상대로 영구히 거부된다.
            if [ "$ACTION" = "push" ] || [ "$did_reclaim" = 1 ] \
               || [ -n "$(git -C "$repo" for-each-ref --count=1 --format='%(refname)' \
                            "refs/remotes/$upstream_remote/sync/" 2>/dev/null)" ]; then
              git -C "$repo" fetch --prune -q "$upstream_remote" 2>/dev/null || true
            fi

            # 회수한 병합분을 로컬 base 로 당겨온다. 이게 없으면 sync 런이
            # 자기가 방금 회수한 커밋 때문에 behind 로 끝나 불변식이 자가 실패한다.
            # (실패해도 여기서 멈추지 않는다 — 불변식 판정이 잡아준다)
            if [ "$did_reclaim" = 1 ] && [ "$branch" = "$base_branch" ] \
               && [ -z "$(git -C "$repo" status --porcelain 2>/dev/null)" ]; then
              git -C "$repo" merge --ff-only -q "@{u}" >/dev/null 2>&1 \
                || rec_fail="${rec_fail:+$rec_fail; }회수 후 로컬 base ff 실패 — 원격과 갈라짐, 수동 확인"
            fi

            base_sha=$(git -C "$repo" rev-parse -q --verify "refs/remotes/$upstream_remote/$base_branch" 2>/dev/null || echo "")
            # split remote(fetch URL ≠ push URL)면 우리가 본 refs 와 지울 대상이
            # 다른 서버일 수 있다 — 지우지 않는다 (§7 fail-closed).
            if [ -z "$del_skip" ]; then
              _u_fetch=$(git -C "$repo" remote get-url "$upstream_remote" 2>/dev/null)
              _u_push=$(git -C "$repo" remote get-url --push "$upstream_remote" 2>/dev/null)
              [ "$_u_fetch" = "$_u_push" ] || del_skip="split remote(fetch≠push URL)"
            fi
            if [ -n "$base_sha" ]; then
              for _sbref in $(git -C "$repo" for-each-ref --format='%(refname)' "refs/remotes/$upstream_remote/sync/*" 2>/dev/null); do
                _sbname=${_sbref#refs/remotes/$upstream_remote/}
                case " $sync_pr_heads " in *" $_sbname "*) continue ;; esac
                if [ -n "$del_skip" ]; then
                  rec_fail="${rec_fail:+$rec_fail; }$_sbname 삭제 보류 — $del_skip"
                  continue
                fi
                _sb_sha=$(git -C "$repo" rev-parse -q --verify "$_sbref" 2>/dev/null) || continue
                # 병합 증명 2단 (§5): ① 조상 → ② patch 동등 (git cherry)
                _proven=0
                if git -C "$repo" merge-base --is-ancestor "$_sb_sha" "$base_sha" 2>/dev/null; then
                  _proven=1
                elif _cherry=$(git -C "$repo" cherry "$base_sha" "$_sb_sha" 2>/dev/null); then
                  printf '%s\n' "$_cherry" | grep -q '^+' || _proven=1
                fi
                if [ "$_proven" = 1 ]; then
                  if git -C "$repo" push --atomic \
                       --force-with-lease="refs/heads/$base_branch:$base_sha" \
                       --force-with-lease="refs/heads/$_sbname:$_sb_sha" \
                       "$upstream_remote" "$base_sha:refs/heads/$base_branch" ":refs/heads/$_sbname" \
                       >/dev/null 2>&1; then
                    reclaimed+=("$name $_sbname 삭제(병합 증명)")
                  else
                    rec_fail="${rec_fail:+$rec_fail; }$_sbname 삭제 보류 — 원격 진전(lease 거부), 다음 런 재판정"
                  fi
                fi
              done

              # ③ 로컬 잔여 sync/* — 이전 런이 중단되면 로컬에만 남는다. 원격과
              #    같은 2단 증명(조상 → patch 동등)을 통과한 것만 지운다. 증명이
              #    끝난 브랜치라 -D 를 쓴다. 미증명·체크아웃 중은 보존·보고.
              for _lb in $(git -C "$repo" for-each-ref --format='%(refname:short)' refs/heads/sync/ 2>/dev/null); do
                if [ "$_lb" = "$branch" ]; then
                  hold_msg="${hold_msg:+$hold_msg; }로컬 $_lb 보존 — 체크아웃 중"
                  continue
                fi
                _lb_sha=$(git -C "$repo" rev-parse -q --verify "refs/heads/$_lb" 2>/dev/null) || continue
                _lproven=0
                if git -C "$repo" merge-base --is-ancestor "$_lb_sha" "$base_sha" 2>/dev/null; then
                  _lproven=1
                elif _lcherry=$(git -C "$repo" cherry "$base_sha" "$_lb_sha" 2>/dev/null); then
                  printf '%s\n' "$_lcherry" | grep -q '^+' || _lproven=1
                fi
                if [ "$_lproven" = 1 ]; then
                  git -C "$repo" branch -D "$_lb" >/dev/null 2>&1 \
                    && reclaimed+=("$name 로컬 $_lb 삭제(병합 증명)")
                else
                  hold_msg="${hold_msg:+$hold_msg; }로컬 $_lb 보존 — 병합 미증명"
                fi
              done
            fi

            # ── dirty·ahead 해소 ──
            dirty=$(git -C "$repo" status --porcelain 2>/dev/null | wc -l | tr -d ' ')
            ahead=$(git -C "$repo" rev-list --count @{u}..HEAD 2>/dev/null || echo "0")

            if [ "$dirty" != "0" ] || [ "$ahead" != "0" ]; then
              use_pr=0
              [ "${LENS_SYNC_PR:-0}" != "0" ] && use_pr=1   # 레거시 PR 모드 opt-in
              [ "$cfg_policy" = "pr-manual" ] && use_pr=1   # 정책 — 미러 금지

              # workflow 스코프 사전 감지: .github/workflows 변경이 끼면 토큰에
              # workflow 스코프가 없을 때 GitHub 이 push 를 거부한다 (사유 표기용).
              wf=$( { git -C "$repo" status --porcelain 2>/dev/null | awk '{print $NF}';
                      git -C "$repo" diff --name-only "@{u}..HEAD" 2>/dev/null; } \
                    | grep -c '^\.github/workflows/' || true )

              if [ "$use_pr" = 0 ]; then
                # ── T1 미러(기본): base 에 직접 commit + push — 1급 경로 ──
                # push 는 ff 전제. force 계열 절대 금지 — 원격이 앞서면 거부되고
                # failed 로 보고된다. 로컬 커밋은 그대로 남아 다음 런이 재시도
                # 한다(자기치유). 이 경로엔 reset 이 없다 — 유실 기전 원천 부재.
                _shits=$(_secret_hits "$repo")
                if [ -n "$_shits" ]; then
                  # 커밋 자체를 안 한다. 워킹트리는 그대로 두므로 사람이
                  # .gitignore 를 고치거나 파일을 치운 뒤 다음 런이 정상 진행한다.
                  secret_hold+=("$name: $(printf '%s' "$_shits" | tr '\n' ' ')")
                  repo_err="시크릿 후보 감지 — commit·push 보류(.gitignore 확인 후 재실행)"
                elif [ "$dirty" != "0" ]; then
                  git -C "$repo" add -A
                  git -C "$repo" commit -m "chore: auto-sync $DATE_ISO" --quiet 2>/dev/null \
                    || repo_err="commit failed (git user.name/email 미설정 확인)"
                fi
                ahead=$(git -C "$repo" rev-list --count @{u}..HEAD 2>/dev/null || echo "0")
                if [ -z "$repo_err" ] && [ "$ahead" != "0" ]; then
                  if git -C "$repo" push --quiet "$upstream_remote" HEAD >/dev/null 2>&1; then
                    pushed+=("$name (+$ahead, mirror)"); did_push=true
                  elif [ "$wf" -gt 0 ]; then
                    repo_err="push 거부 — .github/workflows 변경 포함 (gh 토큰에 workflow 스코프 없음). 로컬 커밋 보존됨"
                  else
                    repo_err="push 실패 (원격이 앞서면 ff 거부 — pull 후 재실행). 로컬 커밋 보존됨"
                  fi
                fi
              elif [ "$GH_OK" = 0 ]; then
                # fail-closed — PR 경로(opt-in·pr-manual)는 gh 없이 직접 push 로
                # 우회하지 않는다 (배포 게이트 우회 금지).
                repo_err="gh 미설치 — PR 생성 불가 (직접 push 로 우회하지 않음)"
              else
                # ── PR 경로 — 레거시 opt-in(LENS_SYNC_PR=1) 또는 pr-manual ──
                # 순서가 핵심: **커밋 전에** 브랜치를 만든다. 기본 브랜치에
                # 먼저 커밋하고 push 한 뒤 PR 을 만들면 비교할 변경이 없다.
                sync_branch="sync/$DATE_ISO-$(date +%H%M%S)"
                if ! git -C "$repo" checkout -q -b "$sync_branch" 2>/dev/null; then
                  repo_err="브랜치 생성 실패 ($sync_branch)"
                else
                  _shits=$(_secret_hits "$repo")
                  if [ -n "$_shits" ]; then
                    secret_hold+=("$name: $(printf '%s' "$_shits" | tr '\n' ' ')")
                    repo_err="시크릿 후보 감지 — commit·push 보류(.gitignore 확인 후 재실행)"
                  elif [ "$dirty" != "0" ]; then
                    git -C "$repo" add -A
                    git -C "$repo" commit -m "chore: auto-sync $DATE_ISO" --quiet 2>/dev/null \
                      || repo_err="commit failed (git user.name/email 미설정 확인)"
                  fi

                  if [ -z "$repo_err" ]; then
                    if git -C "$repo" push -q -u "$upstream_remote" "$sync_branch" 2>/dev/null; then
                      # 중복 PR 방지 — 같은 head 로 열린 PR 이 있으면 재사용
                      pr=$(git -C "$repo" rev-parse --show-toplevel >/dev/null 2>&1 && \
                           (cd "$repo" && gh pr list --head "$sync_branch" --state open \
                              --json number --jq '.[0].number' 2>/dev/null) || true)
                      if [ -z "$pr" ] || [ "$pr" = "null" ]; then
                        (cd "$repo" && gh pr create --base "$base_branch" --head "$sync_branch" \
                            --title "chore: auto-sync $DATE_ISO" \
                            --body "\`/cs\` 자동 동기화. base: \`$base_branch\`

변경 파일:
$(git -C "$repo" diff --name-only "$upstream_remote/$base_branch..$sync_branch" 2>/dev/null | sed 's/^/- /' | head -50)

> ⚠️ **병합 전까지 다른 머신은 이 변경을 받지 못합니다.**" >/dev/null 2>&1) \
                          || repo_err="PR 생성 실패 (gh 인증/권한 확인)"
                      fi
                      if [ -z "$repo_err" ]; then
                        # 머지 여부: 기본은 같은 런에서 병합(잔여물 0). pr-manual
                        # 은 머지를 시도하지 않는다 — 배포 게이트, 머지는 사람.
                        do_merge=1
                        merge_queued=0
                        [ "${LENS_SYNC_AUTO_MERGE:-1}" = "0" ] && do_merge=0
                        [ "$cfg_policy" = "pr-manual" ] && do_merge=0
                        if [ "$do_merge" = 1 ]; then
                          if [ -z "$pr" ] || [ "$pr" = "null" ]; then
                            pr=$( (cd "$repo" && gh pr list --head "$sync_branch" --state open \
                                     --json number --jq '.[0].number' 2>/dev/null) || true )
                          fi
                          if [ -n "$pr" ] && [ "$pr" != "null" ]; then
                            if (cd "$repo" && gh pr merge "$pr" --merge --delete-branch >/dev/null 2>&1); then
                              # exit 0 ≠ 병합 완료 — merge queue 는 QUEUED 로도 0 을
                              # 낸다. state 가 MERGED 일 때만 "병합됨" 으로 집계한다.
                              _prstate=$( (cd "$repo" && gh pr view "$pr" --json state \
                                             --jq .state 2>/dev/null </dev/null) || true )
                              if [ "$_prstate" = "MERGED" ]; then
                                merged=true
                              else
                                merge_queued=1
                              fi
                            else
                              # T5②: 병합 실패를 조용히 pushed 로 집계하지 않는다
                              repo_err="PR #$pr 병합 실패 — 수동 확인 필요 (변경은 sync 브랜치·원격 PR 에 보존)"
                            fi
                          else
                            repo_err="병합할 PR 번호 조회 실패"
                          fi
                        fi
                        if [ -z "$repo_err" ]; then
                          if $merged; then
                            pushed+=("$name (PR #$pr → $base_branch, 병합됨)")
                          elif [ "$merge_queued" = 1 ]; then
                            hold_msg="${hold_msg:+$hold_msg; }PR #$pr 병합 대기(state=${_prstate:-미상}) — 다음 런 재확인"
                          elif [ "$cfg_policy" = "pr-manual" ]; then
                            hold_msg="${hold_msg:+$hold_msg; }PR $sync_branch → $base_branch 생성 — 배포 게이트, 머지는 사람"
                          else
                            hold_msg="${hold_msg:+$hold_msg; }PR $sync_branch → $base_branch 생성 — LENS_SYNC_AUTO_MERGE=0, 머지 보류"
                          fi
                          did_push=true
                        fi
                      fi
                    else
                      if [ "$wf" -gt 0 ]; then
                        repo_err="push 거부 — .github/workflows 변경 포함 (gh 토큰에 workflow 스코프 없음)"
                      else
                        repo_err="브랜치 push 실패"
                      fi
                    fi
                  fi

                  # 원래 브랜치로 복귀. T5③: reset --hard 는 **병합이 확인됐을
                  # 때만** 실행한다 — 미병합·실패 시 로컬 워킹트리를 원격 기준
                  # 으로 되감지 않는다 (2026-08-02 유실 기전 제거. 커밋은 sync
                  # 브랜치와 원격 PR 에 보존되어 있다).
                  git -C "$repo" checkout -q "$base_branch" 2>/dev/null || true
                  if [ -z "$repo_err" ] && $merged; then
                    # 병합됐으면 base 를 원격에서 당겨온다 — 방금 올린 변경이
                    # 로컬 워킹트리에 그대로 남는다(되감기 없음). --prune 은 방금
                    # --delete-branch 로 사라진 sync/ head 의 트래킹 ref 를 지운다
                    # (아래 T6 목록에 "base 밖 브랜치" 로 남지 않게).
                    git -C "$repo" fetch --prune -q "$upstream_remote" 2>/dev/null || true
                    git -C "$repo" reset -q --hard "$upstream_remote/$base_branch" 2>/dev/null || true
                  fi
                fi
              fi
            fi
          fi
        fi
        ;;
    esac
  fi

  # ── T6: 비-base 원격 브랜치 수집 (사람 리포트 전용) ──
  # base 에 없는 작업은 다른 머신에 도달하지 않는다 — 나이와 함께 노출한다.
  # 수집은 PUSH·회수 **뒤에** 한다 — 이번 런이 방금 회수·삭제한 브랜치가 목록에
  # 남으면 "방치" 로 오인된다 (회수 fetch 의 --prune 이 트래킹 ref 를 정리한다).
  # fetch 된 refs 만 본다(네트워크 왕복 없음). base 추정: config → upstream
  # (task/sync 브랜치 체크아웃이면 upstream 은 base 가 아니므로 origin/HEAD).
  _t6_base=$(_cfg_get baseBranch "$name")
  if [ -z "$_t6_base" ]; then
    _t6_base="${upstream#*/}"
    case "$_t6_base" in
      feat/*|fix/*|ops/*|docs/*|agent/*|claude/*|codex/*|task/*|feature/*|backup/*|sync/*)
        _t6_base=$(git -C "$repo" symbolic-ref -q "refs/remotes/${upstream%%/*}/HEAD" 2>/dev/null | sed 's#.*/##')
        ;;
    esac
  fi
  # ── T7: 병합 증명된 base 밖 브랜치 자동 정리 (v3.45) ──
  # 왜 필요한가: 이 목록을 "리포트 전용" 으로만 두니 매 런 같은 브랜치가 다시
  # 떴고, 스킬은 "지우지 마라 — prune_branches.py + 사람 몫" 이라고만 해서
  # 에이전트에게 남는 합법 수단이 **사용자에게 묻는 것** 하나뿐이었다. 질문이
  # 설계로 박혀 있던 것이다. 내용이 base 에 전부 들어간 브랜치는 잃을 것이
  # 없으므로 판단 대상이 아니다 — 지운다. lens.config.json 의
  # autoDeleteMergedBranch 는 이미 true 였는데 /cs 만 그걸 안 읽고 있었다.
  #
  # 안전은 전부 prune_branches.py 가 진다(여기서 재구현하지 않는다):
  # `delete` 판정(모든 패치가 base 에 있음)만 삭제하고, 열린 PR 의 head ·
  # 레포 기본 브랜치 · protectedBranches · base 아닌 통합 브랜치 이름 ·
  # `keep` · `unknown` 은 건드리지 않으며, gh 조회 실패 / 기본 브랜치 미확인 /
  # fetch≠push URL 이면 fail-closed 로 아무것도 지우지 않는다. 삭제는 판정
  # 시점 SHA 에 묶인 lease 로 나가고, 원격이 움직였으면 거부되고 살아남는다.
  #
  # T6 수집 **앞에** 둔다 — push --delete 가 트래킹 ref 까지 지우므로, 방금
  # 정리한 브랜치가 아래 "미머지" 목록에 남아 방치로 오인되지 않는다.
  # marketplace 는 남의 레포다 — 절대 제외(PULL-ONLY 와 같은 이유).
  _pr_ok=1
  [ "$ACTION" = "pull" ] && _pr_ok=0
  [ "$PRUNE_MERGED" = "1" ] || _pr_ok=0
  [ -n "$PY" ] && [ -f "$PRUNE_SCRIPT" ] || _pr_ok=0
  [ -n "$_t6_base" ] || _pr_ok=0
  case "$repo" in */.claude/plugins/marketplaces/*) _pr_ok=0 ;; esac
  if [ "$_pr_ok" = 1 ]; then
    _pr_out=$("$PY" "$PRUNE_SCRIPT" --repo "$repo" --remote "${upstream%%/*}" --apply 2>&1)
    _pr_del=$(printf '%s
' "$_pr_out" | sed -n 's/^삭제 완료: //p' | head -1)
    if [ -n "$_pr_del" ] && [ "$_pr_del" != "없음" ]; then
      pruned+=("$name: $_pr_del")
    fi
    if printf '%s' "$_pr_out" | grep -q -- '--apply 차단 (fail-closed)'; then
      prune_hold+=("$name: 정리 차단(fail-closed) — 삭제된 것 없음. gh 인증·원격 기본 브랜치 확인")
    fi
  fi

  if [ -n "$_t6_base" ]; then
    # 패턴은 glob 이 아니라 prefix — for-each-ref 의 `*` 는 슬래시를 넘지
    # 않아 sync/x 같은 중첩 이름을 놓친다 (실측). prefix 는 하위 전부 매칭.
    _t6_list=$(git -C "$repo" for-each-ref \
      --format='%(refname:short) %(committerdate:unix)' \
      "refs/remotes/${upstream%%/*}" 2>/dev/null || true)
    _now_ts=$(date +%s)
    if [ -n "$_t6_list" ]; then
      while read -r _rn _ct; do
        [ -n "$_rn" ] || continue
        case "$_rn" in */*) ;; *) continue ;; esac   # origin/HEAD 의 short "origin" 제외
        _short=${_rn#*/}
        [ "$_short" = "$_t6_base" ] && continue
        [ "$_short" = "HEAD" ] && continue
        # base 대비 고유 커밋이 없으면 "base 밖 작업" 이 아니다. 보호돼 삭제되지
        # 않는 ref(레포 기본 브랜치 등)가 0커밋·0파일로 매 런 목록에 남던 노이즈를
        # 없앤다 — 실측: Returns_ERP_v20 의 origin/main 은 base(staging) 대비
        # 0커밋인데도 영구히 "base 밖" 으로 찍혔다.
        _uniq=$(git -C "$repo" rev-list --count "${upstream%%/*}/$_t6_base".."$_rn" 2>/dev/null || echo 1)
        [ "${_uniq:-1}" = "0" ] && continue
        _days=$(( (_now_ts - ${_ct:-$_now_ts}) / 86400 ))
        if [ "$_days" -gt 7 ]; then
          nonbase+=("$name: $_short — ⚠️ ${_days}일째 base 밖")
        else
          nonbase+=("$name: $_short (${_days}일)")
        fi
      done <<EOF
$_t6_list
EOF
    fi
  fi

  if [ -n "$repo_err" ]; then
    failed+=("$name: $repo_err")
    continue
  fi

  # ── 버킷 분류 (T2/T3/T4) — 성공(✅)으로 세지 않는다 ──
  if [ -n "$tb_branch" ]; then
    task_branch+=("$name ($tb_branch)")
    continue
  fi
  if [ -n "$rec_fail" ]; then
    failed+=("$name: $rec_fail")
    continue
  fi
  if [ -n "$hold_msg" ]; then
    policy_hold+=("$name: $hold_msg")
    continue
  fi

  # ── T5①: 불변식 — 성공 = 로컬 base tip == origin/base tip && dirty 0.
  #    열린 sync PR 은 위 hold/rec_fail 버킷이 이미 걸렀다 (gh 가능 시).
  #    push 케이스가 실제로 돈 레포만 판정하고, behind 는 sync 액션에서만
  #    본다 — push 단독 실행은 pull 을 약속하지 않는다.
  if [ "$push_ran" = 1 ]; then
    inv=""
    inv_dirty=$(git -C "$repo" status --porcelain 2>/dev/null | wc -l | tr -d ' ')
    inv_ahead=$(git -C "$repo" rev-list --count @{u}..HEAD 2>/dev/null || echo "0")
    [ "$inv_dirty" != "0" ] && inv="dirty=$inv_dirty"
    [ "$inv_ahead" != "0" ] && inv="${inv:+$inv }ahead=$inv_ahead"
    if [ "$ACTION" = "sync" ]; then
      inv_behind=$(git -C "$repo" rev-list --count HEAD..@{u} 2>/dev/null || echo "0")
      [ "$inv_behind" != "0" ] && inv="${inv:+$inv }behind=$inv_behind"
    fi
    if [ -n "$inv" ]; then
      failed+=("$name: 불변식 미충족($inv) — 원격 base == 로컬이 아직 아님")
      continue
    fi
  fi

  if ! $did_pull && ! $did_push; then
    unchanged+=("$name")
  fi
  success=$((success+1))
done

# ── 요약 리포트 ───────────────────────────
hr
log "✅ 성공: $success / $total"
if [ ${#pulled[@]} -gt 0 ]; then
  log ""
  log "📥 Pulled (${#pulled[@]}):"
  for x in "${pulled[@]}"; do log "   • $x"; done
fi
if [ ${#pushed[@]} -gt 0 ]; then
  log ""
  log "📤 Pushed (${#pushed[@]}):"
  for x in "${pushed[@]}"; do log "   • $x"; done
fi
if [ ${#reclaimed[@]} -gt 0 ]; then
  log ""
  log "♻️ 회수 (${#reclaimed[@]}) — 이전 런이 남긴 sync/ 잔여물:"
  for x in "${reclaimed[@]}"; do log "   • $x"; done
fi
if [ ${#policy_hold[@]} -gt 0 ]; then
  log ""
  log "🔒 정책 보류 (${#policy_hold[@]}) — 머지는 사람이 결정합니다:"
  for x in "${policy_hold[@]}"; do log "   • $x"; done
  log "   ⚠️ 머지 전까지 다른 머신은 이 변경을 받지 못합니다."
fi
if [ ${#task_branch[@]} -gt 0 ]; then
  log ""
  log "⏸️ task 브랜치 — commit·push 건너뜀 (${#task_branch[@]}) — /cc·사람 소유:"
  for x in "${task_branch[@]}"; do log "   • $x"; done
fi
if [ ${#missing_remote[@]} -gt 0 ]; then
  log ""
  log "⚠️ 원격 없음 (${#missing_remote[@]}) — GitHub 에 저장소가 없습니다. 고장이 아니라 상태입니다:"
  log "   $(printf '%s ' ${missing_remote[@]+"${missing_remote[@]}"})"
  log "   로컬 전용 아카이브이거나 원격이 삭제·이름변경된 repo 입니다."
fi
if [ ${#failed[@]} -gt 0 ]; then
  log ""
  log "❌ 실패 (${#failed[@]}):"
  for x in "${failed[@]}"; do log "   • $x"; done
  log ""
  log "⚠️ 실패한 repo는 수동으로 확인하세요."
fi
if [ ${#unchanged[@]} -gt 0 ] && [ ${#unchanged[@]} -lt 20 ]; then
  log ""
  log "○ 변경 없음 (${#unchanged[@]}): ${unchanged[*]}"
fi
# ── T9: 함대 동기화 (v3.47) ────────────────────────────────────────────
# /cs 는 "이 머신을 클라우드와 같게" 만드는 명령이다. 레포만 맞추고 플러그인·
# 스킬·도구가 머신마다 다르면 같은 명령이 머신마다 다르게 동작한다 — 실측
# (2026-09-20): Lens 가 3.37.1/3.38.0/3.40.0/없음/3.45.0 으로 다섯 대가 전부
# 달랐고, macOS 두 대에서는 /cs 자신이 레포를 0개로 세면서 성공을 보고했다.
# 그래서 레포 동기화 끝에 같은 런에서 함대 상태까지 맞춘다.
#
# SoT 는 Lens 가 아니라 사용자의 livevil-setting 이다 — 플러그인 목록은
# 사용자 자산이지 이 플러그인의 것이 아니다. 없으면 조용히 건너뛴다.
# 끄기: LENS_SYNC_FLEET=0
if [ "${LENS_SYNC_FLEET:-1}" = "1" ] && [ "$ACTION" != "pull" ]; then
  _fleet_sh=""
  for _d in "$HOME/livevil-setting" "$HOME/Documents/GIT/livevil-setting" \
            "$HOME/projects/livevil-setting"; do
    if [ -f "$_d/scripts/fleet-sync.sh" ]; then _fleet_sh="$_d/scripts/fleet-sync.sh"; break; fi
  done
  if [ -n "$_fleet_sh" ]; then
    _fl_out=$(bash "$_fleet_sh" 2>&1)
    _fl_rc=$?
    # 요약 두 줄만 끌어온다. 전체를 쏟으면 레포 리포트가 묻힌다.
    _fl_sum=$(printf '%s\n' "$_fl_out" | sed -n 's/^\([a-z0-9-]*\) · 변경 \(.*\)$/\1 · 변경 \2/p' | tail -1)
    [ -n "$_fl_sum" ] && fleet_lines+=("$_fl_sum")
    printf '%s\n' "$_fl_out" | grep -E '^   (✔|⚠️) ' | while read -r _l; do printf '%s\n' "$_l"; done \
      > "${TMPDIR:-/tmp}/lens-fleet.$$" 2>/dev/null
    while read -r _l; do [ -n "${_l:-}" ] && fleet_lines+=("$_l"); done < "${TMPDIR:-/tmp}/lens-fleet.$$"
    rm -f "${TMPDIR:-/tmp}/lens-fleet.$$"
    [ "$_fl_rc" != 0 ] && [ ${#fleet_lines[@]} -eq 0 ] && fleet_lines+=("fleet-sync 실패 (rc=$_fl_rc)")
  fi
fi

if [ ${#fleet_lines[@]} -gt 0 ]; then
  log ""
  log "🧩 함대 동기화 (플러그인·스킬·CLI) — SoT: livevil-setting/claude-code/skills.json"
  for x in "${fleet_lines[@]}"; do log "   $x"; done
fi

# ── 시크릿 보류 (v3.46) ──
if [ ${#secret_hold[@]} -gt 0 ]; then
  log ""
  log "🔐 시크릿 후보 — commit·push 보류 (${#secret_hold[@]}):"
  for x in "${secret_hold[@]}"; do log "   • $x"; done
  log "   ↳ .gitignore(또는 .git/info/exclude)에 넣거나 파일을 치운 뒤 다시 실행하세요."
fi
# ── T7: 병합 완료 브랜치 자동 정리 결과 ──
if [ ${#pruned[@]} -gt 0 ]; then
  log ""
  log "🧹 병합 완료 브랜치 정리 (${#pruned[@]}) — 내용이 base 에 전부 들어가 있어 삭제:"
  for x in "${pruned[@]}"; do log "   • $x"; done
fi
if [ ${#prune_hold[@]} -gt 0 ]; then
  log ""
  log "⚠️ 브랜치 정리 보류 (${#prune_hold[@]}):"
  for x in "${prune_hold[@]}"; do log "   • $x"; done
fi
if [ "$ACTION" != "pull" ]; then
  if [ "$PRUNE_MERGED" != "1" ]; then
    log ""
    log "ℹ️ 병합 완료 브랜치 자동 정리 꺼짐 (autoDeleteMergedBranch=false 또는 LENS_SYNC_PRUNE_MERGED=0)."
  elif [ -z "$PY" ]; then
    log ""
    log "ℹ️ python 없음 — 병합 완료 브랜치 자동 정리 건너뜀 (동기화 자체는 영향 없음)."
  fi
fi
# ── T6: 아직 base 에 없는 작업 — 정보 표시 ──
# 여기 남는 것은 **내용이 base 에 없는** 브랜치뿐이다(병합 증명된 것은 위에서
# 이미 지웠고, 0커밋 ref 는 목록에서 뺐다). 즉 지우면 작업이 사라지는 것들이라
# 이 런이 처리할 일은 없다. 이 목록은 상태 표시이지 질문거리가 아니다 —
# 매 런 "이거 어떻게 할까요" 를 만들지 않기 위해 문구로 못 박는다.
if [ ${#nonbase[@]} -gt 0 ]; then
  log ""
  log "🌿 아직 base 에 없는 작업 (${#nonbase[@]}) — 정보 표시. 이번 런이 처리할 것은 없습니다:"
  for x in "${nonbase[@]}"; do log "   • $x"; done
  log "   ↳ 지우면 작업이 사라지는 브랜치입니다. 합치려면 해당 task 에서 /cd 를 쓰세요."
fi
if [ "$GH_OK" = 0 ] && [ "$ACTION" != "pull" ]; then
  log ""
  log "⚠️ gh 미설치 — 회수 ①(열린 sync PR 병합) ②(원격 sync/ 브랜치 삭제) 모두 건너뜀."
  log "   PR 유무를 모르는 채로 지우면 열린 PR 의 head 가 사라지므로 지우지 않습니다(fail-closed)."
  log "   미러 push 는 gh 무의존이라 정상 동작합니다."
fi
hr

# ── --json: 마지막 한 줄로 구조화 결과 (consumer 가 stdout 파싱) ──────────
if [ "$JSON_MODE" = 1 ]; then
  # bash 배열 → JSON 배열 (따옴표/역슬래시 이스케이프)
  _json_arr() {
    local first=1 out="[" x esc
    for x in "$@"; do
      esc=${x//\\/\\\\}; esc=${esc//\"/\\\"}
      if [ $first = 1 ]; then first=0; else out+=","; fi
      out+="\"$esc\""
    done
    printf '%s]' "$out"
  }
  # failed 에서 diverged 를 분리 (수동 해결 필요 vs 진짜 실패). set -u 하에서
  # 빈 배열 확장이 터지지 않도록 ${arr[@]+"${arr[@]}"} 방어형 사용 (bash 3.2 대비).
  diverged=(); real_failed=()
  for x in ${failed[@]+"${failed[@]}"}; do
    case "$x" in *diverged*) diverged+=("$x") ;; *) real_failed+=("$x") ;; esac
  done
  # printf 인자 수 == %s 수 (12개). 과거 stray `\n` 인자가 끼어 포맷이 재사용돼
  # 무효 JSON 2줄이 나오던 결함 수정 (T5④). 신규 3필드는 additive — 기존
  # 필드·순서 불변.
  printf '{"action":"%s","total":%s,"success":%s,"pulled":%s,"pushed":%s,"unchanged":%s,"diverged":%s,"missing_remote":%s,"failed":%s,"reclaimed":%s,"task_branch":%s,"policy_hold":%s,"pruned":%s}\n' \
    "$ACTION" "$total" "$success" \
    "$(_json_arr ${pulled[@]+"${pulled[@]}"})" \
    "$(_json_arr ${pushed[@]+"${pushed[@]}"})" \
    "$(_json_arr ${unchanged[@]+"${unchanged[@]}"})" \
    "$(_json_arr ${diverged[@]+"${diverged[@]}"})" \
    "$(_json_arr ${missing_remote[@]+"${missing_remote[@]}"})" \
    "$(_json_arr ${real_failed[@]+"${real_failed[@]}"})" \
    "$(_json_arr ${reclaimed[@]+"${reclaimed[@]}"})" \
    "$(_json_arr ${task_branch[@]+"${task_branch[@]}"})" \
    "$(_json_arr ${policy_hold[@]+"${policy_hold[@]}"})" \
    "$(_json_arr ${pruned[@]+"${pruned[@]}"})"
fi
