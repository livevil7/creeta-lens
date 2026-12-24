#!/usr/bin/env bash
# Lens — cross verification driver (v3.36, Grok lane removed v3.41).
#
# Lane 1 is the Claude Supervisor, which runs inside the session and needs no
# plumbing. This script owns the external lane — Codex or AGY, whichever
# subscription has more left right now (v3.59) — and exists so the
# Leader types one line instead of backgrounding a script, tracking its output
# path and parsing its verdict format by hand.
#
# That ergonomic point is the whole lesson of v3.34: the 40-line inline recipe
# for a single Codex call was measured at 7 uses across 3,065 transcripts and 0
# inside /cc. The plumbing has to disappear entirely or the lane goes unused.
#
# v3.41 (2026-09-15): the Grok lane (v3.36–v3.40) was removed when the owner
# cancelled the Grok subscription. `--lanes` stays so a future lane is one case
# arm, not a rewrite.
#
# Usage:
#   scripts/cross-verify.sh --mode review --tag p45 [--plan MD | --base BRANCH] [--out DIR] [--timeout 420] [--effort high]
#   scripts/cross-verify.sh --mode prompt --tag p05 --prompt-file FILE [...]
#
# Arguments — the same table heads scripts/codex-review.sh; keep the two in step:
#   --mode review|prompt  review = structured review of the change set (/cc Phase 4.5)
#                         prompt = free-form prompt from a file (/cp P0.5, deep D2)
#   --prompt-file FILE    prompt mode input
#   --base BRANCH         review: also review the commits since
#                         merge-base(origin/BRANCH, HEAD) — passed to each lane
#   --out PATH            here: the lane output folder (default .lens/verify);
#                         each lane writes DIR/TAG-LANE.out + .out.stderr.log
#                         codex-review: the result file
#   --timeout SEC         here 420 · codex-review 300
#   --effort LEVEL        default high
#   cross-verify only:
#   --tag NAME            required — names the output files
#   --plan MD             read `base:` from the plan's frontmatter as --base
#                         (an explicit --base wins)
#   --lanes auto|codex|agy  which lane to run. auto (review default) = the one with
#                         more subscription left (scripts/pick-reviewer.js), and
#                         the other when that one is unavailable. prompt mode is
#                         codex only. A missing CLI is reported, never fatal.
#   --dir DIR             old name of --out (kept for existing callers)
#
# v3.48.0: --out was rejected here while codex-review required it (13:29 "--out
# is required", 15:31 "unknown arg: --out" in one session), and a lane whose
# diff was empty answered "pass". An empty diff is now `verdict=unverified`
# and does not vote.
#
# Output — a PICK line (auto only), one LANE line per lane, one FINDING line per high finding, one VERDICT
# line. Parse the VERDICT line; read a lane's `out=` file only when you want the
# detail behind it, and `<out>.stderr.log` when a lane timed out or went down.
#
# Exit codes:
#   0  ran (read VERDICT to learn pass/fail) — including the all-lanes-down case
#   1  bad usage
#
# Exit status deliberately does NOT encode the verdict. A non-zero exit would be
# indistinguishable from "the script itself broke", and a review gate that cannot
# tell those apart fails open on infrastructure errors.

set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

MODE=review
TAG=""
PROMPT_FILE=""
TIMEOUT=420
EFFORT=high
LANES=""
DIR=".lens/verify"
BASE=""
PLAN=""

while [ $# -gt 0 ]; do
  case "$1" in
    --mode)        MODE="${2:-}"; shift 2 ;;
    --tag)         TAG="${2:-}"; shift 2 ;;
    --prompt-file) PROMPT_FILE="${2:-}"; shift 2 ;;
    --timeout)     TIMEOUT="${2:-}"; shift 2 ;;
    --effort)      EFFORT="${2:-}"; shift 2 ;;
    --lanes)       LANES="${2:-}"; shift 2 ;;
    --dir|--out)   DIR="${2:-}"; shift 2 ;;
    --base)        BASE="${2:-}"; shift 2 ;;
    --plan)        PLAN="${2:-}"; shift 2 ;;
    -h|--help)     sed -n '2,58p' "$0"; exit 0 ;;
    *) echo "unknown arg: $1" >&2; exit 1 ;;
  esac
done

[ -n "$TAG" ] || { echo "--tag is required (names the output files)" >&2; exit 1; }
[ "$MODE" = "prompt" ] && [ -z "$PROMPT_FILE" ] && { echo "--mode prompt needs --prompt-file" >&2; exit 1; }
[ -n "$LANES" ] || { [ "$MODE" = "review" ] && LANES=auto || LANES=codex; }
mkdir -p "$DIR" || { echo "cannot create $DIR" >&2; exit 1; }

# The plan names its base branch; without it a review right after a commit sees
# only the (empty) worktree. First frontmatter block only, quotes and CR dropped.
if [ -n "$PLAN" ] && [ -z "$BASE" ]; then
  [ -f "$PLAN" ] || { echo "plan not found: $PLAN" >&2; exit 1; }
  BASE="$(awk 'NR==1 { if ($0 !~ /^---\r?$/) exit; next }
               /^---\r?$/ { exit }
               /^base:/ { sub(/^base:[ \t]*/, ""); gsub(/["\047\r]/, ""); sub(/[ \t]+$/, ""); print; exit }' "$PLAN")"
  [ "$BASE" = "null" ] && BASE=""
fi
BASE_ARG=()
[ -n "$BASE" ] && BASE_ARG=(--base "$BASE")

# ── Run the lanes concurrently ───────────────────────────
# Backgrounded and waited on here rather than left to the caller: two lanes are
# only worth having if they cost one lane's wall clock.
# ⚠️ 연상배열(declare -A)을 쓰지 않는다 — macOS 기본 bash 는 3.2 이고 거기서
# `declare -A` 는 실패한다. 그 뒤 `PID[$lane]` 의 문자열 첨자는 산술식으로
# 평가돼 "expression recursion level exceeded" 로 터지고, 레인 관리가 통째로
# 무너진다. 실측(2026-09-20): macmini·mac-001 둘 다 /bin/bash 3.2.57 이고
# mac-001 에는 새 bash 가 없다. 레인 목록은 순서가 고정이므로 같은 순서로
# 도는 세 루프에 인덱스를 태우면 연상배열이 필요 없다.
SPARE=""
if [ "$LANES" = "auto" ]; then
  ranked="$(node "$HERE/pick-reviewer.js" 2>/dev/null)" || ranked="$(printf 'codex ?\nagy ?')"
  LANES="$(printf '%s\n' "$ranked" | awk 'NR==1{print $1}')"
  SPARE="$(printf '%s\n' "$ranked" | awk 'NR==2{print $1}')"
  echo "PICK ${LANES:-none} left: $(printf '%s\n' "$ranked" | awk '$1{printf "%s%s=%s%%", s, $1, $2; s=" "}')"
fi

LANE_PID=(); LANE_RCF=(); LANE_OUTF=(); LANE_START=()
launch() {
li=0
for lane in ${LANES//,/ }; do
  case "$lane" in
    codex|agy) script="$HERE/codex-review.sh" ;;
    *) echo "unknown lane: $lane (want auto, codex or agy)" >&2; exit 1 ;;
  esac
  [ -f "$script" ] || { echo "missing lane script: $script" >&2; exit 1; }

  LANE_OUTF[$li]="$DIR/$TAG-$lane.out"
  LANE_RCF[$li]="$(mktemp "${TMPDIR:-/tmp}/lane_rc_XXXXXX")"
  LANE_START[$li]="$(date +%s)"

  # Truncate before launching. A helper that exits at the detect/auth step never
  # reaches its own `: > $OUT`, so last run's verdict would still be sitting at
  # this path — and a stale FAIL read as a fresh one is the worst kind of wrong,
  # because it looks like the gate working.
  : > "${LANE_OUTF[$li]}"
  # A lane's stderr is how a timeout explains itself — it used to go to /dev/null.
  : > "${LANE_OUTF[$li]}.stderr.log"

  if [ "$MODE" = "prompt" ]; then
    ( bash "$script" --mode prompt --engine "$lane" --prompt-file "$PROMPT_FILE" --out "${LANE_OUTF[$li]}" \
        --timeout "$TIMEOUT" --effort "$EFFORT" >/dev/null 2>>"${LANE_OUTF[$li]}.stderr.log" </dev/null
      echo $? > "${LANE_RCF[$li]}" ) &
  else
    ( bash "$script" --mode review --engine "$lane" ${BASE_ARG[@]+"${BASE_ARG[@]}"} --out "${LANE_OUTF[$li]}" \
        --timeout "$TIMEOUT" --effort "$EFFORT" >/dev/null 2>>"${LANE_OUTF[$li]}.stderr.log" </dev/null
      echo $? > "${LANE_RCF[$li]}" ) &
  fi
  LANE_PID[$li]=$!
  li=$((li+1))
done

for p in ${LANE_PID[@]+"${LANE_PID[@]}"}; do wait "$p" 2>/dev/null; done
}
launch
# The picked engine could not run at all (no CLI, no login, limit hit): ask the
# other one, inside what is left of the same time limit.
if [ -n "$SPARE" ] && [ "$(cat "${LANE_RCF[0]}" 2>/dev/null)" = "2" ]; then
  left=$(( TIMEOUT - ($(date +%s) - ${LANE_START[0]}) ))
  if [ "$left" -ge 60 ]; then
    echo "SWITCH $LANES unavailable -> $SPARE (${LANE_OUTF[0]}.stderr.log)"
    rm -f "${LANE_RCF[0]}"
    TIMEOUT="$left"
    LANES="$SPARE"
    launch
  fi
fi

# ── Read each lane's verdict ─────────────────────────────
# Both review lanes are supposed to write {verdict, high_findings}, but a lane
# that timed out mid-stream leaves an event log or a fragment. The extractor
# takes the last well-formed object it can find and reports `unknown` rather than
# guessing — an unreadable lane must not silently read as pass.
EXTRACT='
const fs=require("fs");
let raw=""; try{ raw=fs.readFileSync(process.argv[1],"utf8"); }catch{}
const pick=o=>o&&typeof o==="object"&&typeof o.verdict==="string"?o:null;
let hit=null;
try{ hit=pick(JSON.parse(raw)); }catch{}
if(!hit){
  for(const line of raw.split(/\r?\n/)){
    if(!line.trim()) continue;
    let o=null; try{ o=JSON.parse(line); }catch{ continue }
    const cand=pick(o)||pick(o.item)||(o.item&&typeof o.item.text==="string"?safe(o.item.text):null);
    if(cand) hit=cand;
  }
}
if(!hit){
  const m=raw.match(/\{[^{}]*"verdict"[\s\S]*?\}/g);
  if(m) for(const s of m){ const c=safe(s); if(c) hit=c; }
}
function safe(s){ try{ const m=s.match(/\{[\s\S]*\}/); return pick(JSON.parse(m?m[0]:s)); }catch{ return null } }
if(!hit){ console.log("unknown"); process.exit(0); }
if(hit.verdict==="unverified"){ console.log("unverified"); process.exit(0); }
const f=Array.isArray(hit.high_findings)?hit.high_findings:[];
console.log(hit.verdict==="fail"||f.length?"fail":"pass");
f.forEach(x=>console.log("F "+String(x).replace(/[\r\n]+/g," ")));
'

any_fail=0; lanes_ok=0; lanes_down=0
SUMMARY="$(mktemp "${TMPDIR:-/tmp}/lane_sum_XXXXXX")"

li=0
for lane in ${LANES//,/ }; do
  rc="$(cat "${LANE_RCF[$li]}" 2>/dev/null || echo 2)"; rm -f "${LANE_RCF[$li]}"
  out="${LANE_OUTF[$li]}"
  el=$(( $(date +%s) - ${LANE_START[$li]} ))
  li=$((li+1))

  case "$rc" in
    0) status=ok ;;
    3) status=timeout ;;
    *) status=unavailable ;;
  esac

  # Only a lane that actually finished gets read. A timed-out lane can leave a
  # half-written file, and an unavailable one leaves the empty file truncated
  # above; parsing either would attribute a verdict to a lane that never voted.
  verdict="-"; findings=0
  if [ "$status" = "ok" ] && [ -s "$out" ]; then
    if [ "$MODE" = "review" ] && command -v node >/dev/null 2>&1; then
      res="$(node -e "$EXTRACT" "$out" 2>/dev/null)"
      verdict="$(printf '%s\n' "$res" | head -1)"
      findings="$(printf '%s\n' "$res" | grep -c '^F ' || true)"
      printf '%s\n' "$res" | sed -n "s/^F /FINDING $lane /p" >> "$SUMMARY"
    elif [ "$MODE" = "prompt" ]; then
      verdict="collected"
    fi
  fi

  # A lane that is down does not vote, and neither does one whose output could
  # not be parsed. Counting either as a passing vote would weaken the gate at
  # exactly the moment a tool breaks — which is the failure this change set is
  # about, so it must not be reintroduced one layer up.
  case "$status:$verdict" in
    ok:pass|ok:fail|ok:collected) lanes_ok=$((lanes_ok+1)) ;;
    ok:unverified) lanes_down=$((lanes_down+1)); status=unverified ;;  # e.g. empty diff — nothing was reviewed
    *) lanes_down=$((lanes_down+1)); [ "$status" = "ok" ] && status=unparsable ;;
  esac
  [ "$verdict" = "fail" ] && any_fail=1

  echo "LANE $lane status=$status verdict=$verdict findings=$findings elapsed=${el}s out=$out"
done

cat "$SUMMARY"; rm -f "$SUMMARY"

if [ "$MODE" = "prompt" ]; then
  echo "VERDICT COLLECTED lanes_ok=$lanes_ok lanes_down=$lanes_down"
elif [ "$any_fail" = "1" ]; then
  echo "VERDICT FAIL lanes_ok=$lanes_ok lanes_down=$lanes_down"
elif [ "$lanes_ok" = "0" ]; then
  echo "VERDICT UNVERIFIED lanes_ok=0 lanes_down=$lanes_down"
else
  echo "VERDICT PASS lanes_ok=$lanes_ok lanes_down=$lanes_down"
fi
exit 0
