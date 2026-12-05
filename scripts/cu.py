#!/usr/bin/env python3
"""
Lens /cu — multi-source updater.

Sources: winget / npm-global / vscode-ext / claude-plugin / cli-special / pip-global / brew /
skillrepo / uv / skillcopy / links.
Package managers enumerate their own items — no per-tool hardcoding. A source
that is not installed on this machine simply drops out (per-machine principle).
Skill sources are found only through the three skill folders (~/.claude/skills,
~/.codex/skills, ~/.agents/skills): where their links point, and `.upstream.json`
marker files inside copied skills.

Modes:
  cu.py scan              Emit JSON object {"items": [...], "source_errors": [...]}
                          (registered marketplaces are refreshed first)
  cu.py upgrade <id>      Run the upgrade for one item by id.
  cu.py report <after>    Compare the pre-upgrade snapshot with a rescan JSON file.

Item shape (scan output, "items" array):
  {
    "id":        "<source>:<pkg>"  e.g. "winget:Git.Git", "npm:wrangler",
                 "plugin:lens@CreetaCorp", "cli:claude", "vscode:__all__", "pip:__all__",
                 "plugin:<name>@<mkt>#<scope>" (same plugin installed in several scopes),
                 "skillrepo:<repo path>", "uv:<tool>", "skillcopy:<copy path>", "links:__stale__",
    "kind":      category label (same values as "source"),
    "source":    "winget" | "npm" | "vscode" | "plugin" | "cli" | "pip" | "brew" |
                 "skillrepo" | "uv" | "skillcopy" | "links",
    "name":      human label (winget names may be console-width truncated — display only,
                 never used for decisions),
    "installed": version string or null,
    "latest":    version string or null (lookup failed / not knowable),
    "needs_update": true | false | null — null when unknown OR when installed/latest
                 have different shapes (semver vs SHA). Shape mismatch is NEVER true.
    "risk":      "auto" | "hold" | "never"
                 auto  = run without asking, hold = only via /cu all,
                 never = not even /cu all (data-directory software, winget itself, drivers, pip),
    "hold_reason": string or null (why not auto),
    "upgrade_cmd": shell hint (always shown to the user),
    "can_auto":  true if this script can run the upgrade itself,
    "note":      optional one-liner shown alongside the item
  }

"source_errors": [{"source": "...", "error": "..."}] — REAL failures only
(timeout, parse failure). A package manager that is simply not installed is
not an error; that source just doesn't appear.

`cu.py scan --snapshot` also writes the full result to
~/.claude/lens/cu-last-scan.json so post-upgrade "what changed from what" is
recoverable. Only the pre-upgrade scan passes the flag — a plain `scan` never
writes, so the mandatory post-run rescan cannot clobber the record it is meant
to be compared against. A requested snapshot that cannot be written is fatal
(exit 1) rather than a warning, so upgrades never proceed without the record.

Exit codes:
  scan:    0 on success, 1 on unrecoverable error
  upgrade: 0 success, 1 failure, 2 unknown id, 3 auto-upgrade not supported
           (user must run the printed command themselves)
"""

import datetime
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

# Force UTF-8 stdout on Windows so Korean labels don't mojibake in bash output.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8")
        except Exception:
            pass

HOME = Path.home()
PLUGINS_DIR = HOME / ".claude" / "plugins"
SNAPSHOT_PATH = HOME / ".claude" / "lens" / "cu-last-scan.json"
_POSIX = os.name != "nt"  # 실행 비트(파일 권한)가 있는 OS — 복사본 쓰기에서만 쓴다

# ---------- 위험도/중복 정책 (SoT — 정책 전부가 이 블록에 모여 있어야 감사 가능) ----------
#
# risk 3단계:
#   auto  — 묻지 않고 실행 (플러그인 전부 / npm patch·minor / vscode 집계 /
#           winget 중 아래 조건 미해당 전부)
#   hold  — 기본 실행 안 함, /cu all 로만 (메이저 점프 / 언어 런타임 /
#           시스템 구성요소 / 비승격+머신스코프 / 버전 파싱 불가)
#   never — /cu all 로도 실행 안 함, 명령만 제시 (데이터 디렉터리 보유 SW /
#           winget 자신 / 드라이버류 / pip 글로벌) — Pre-mortem P1

# id 부분 일치(소문자) — 언어 런타임·시스템 구성요소 → hold
HOLD_KEYWORDS = (
    "nodejs", "python", "java", "jdk",            # 언어 런타임
    "vcredist", "microsoft.edge", "microsoft.teams",  # 시스템 구성요소
)

# id 토큰 정확 일치(소문자) — 짧은 런타임 이름 → hold. brew 는 `node`·`ruby` 로
# 나와 위 부분 일치로는 못 잡는다(12-05 macmini: brew node 26.9→26.14 가 auto 였다)
HOLD_TOKENS = {"node", "ruby", "deno", "go", "perl", "php"}

# id 토큰 정확 일치(소문자) — 데이터 디렉터리 보유 SW·드라이버류 → never
# 부분 일치를 쓰면 "redis" ⊂ "vcredist" 오매칭으로 엉뚱한 항목이 영구 제외된다
NEVER_KEYWORDS = (
    "postgresql", "mysql", "mariadb", "mongodb", "redis",  # 데이터 디렉터리
    "driver",                                              # 드라이버류
)

# winget id 정확 일치 → never (winget이 자기 자신을 올리는 중 이후 호출 불안정)
NEVER_WINGET_IDS = {"Microsoft.AppInstaller"}

# winget 은 "올릴 것이 없음"도 0 이 아닌 코드로 끝낸다 — 정상 상태이지 실패가 아니다.
# 종료코드는 로케일과 무관하므로 영어 메시지 문자열보다 판정 근거로 안전하다.
#
# ⚠️ winget 은 HRESULT 를 종료코드로 낸다. Python subprocess 는 32비트 원값을
# 그대로 받지만 셸(bash)은 하위 1바이트만 보여준다 — **같은 상황이 2316632107 과
# 43 으로 달리 보인다.** 셸에서 잰 값을 그대로 상수로 쓰면 Python 경로에서 전혀
# 안 맞는다(실측으로 당한 함정). 양쪽 표현을 모두 인정한다.
# 실측 (winget 1.29.280):
#   0x8A15002B (2316632107, low 43) "No available upgrade found."
#   0x8A150014 (2316632084, low 20) "No installed package found matching input criteria."
WINGET_NOTHING_TO_DO_RC = (0x8A15002B, 0x8A150014)
WINGET_NOTHING_TO_DO_LOW = (0x2B, 0x14)


def _winget_nothing_to_do(rc):
    """winget 종료코드가 "올릴 것 없음"인가 — HRESULT 원값과 셸 마스킹값 모두 인정."""
    return rc in WINGET_NOTHING_TO_DO_RC or (rc & 0xFF) in WINGET_NOTHING_TO_DO_LOW

# special 항목이 있으면 같은 대상의 generic 항목을 제거 (이중 업그레이드 방지)
SPECIAL_DEDUP = {
    "cli:claude": ("npm:@anthropic-ai/claude-code",),
}

# 낡은 것만 목록에 내는 소스 — 올린 뒤 재스캔에서 항목이 사라지면 그것이 「최신」이다
OUTDATED_ONLY_SOURCES = ("npm", "winget", "brew")

# 스캔 출력 순서 (= 실행 순서). 짝 프로그램은 복사본 갱신 안에서, 링크 재지정은
# 플러그인 갱신 안에서 다시 확인하므로 순서에만 기대지 않는다.
SOURCE_ORDER = ("cli", "plugin", "skillrepo", "uv", "skillcopy", "links",
                "winget", "npm", "vscode", "pip", "brew")


def _resolve(exe):
    """Resolve an executable name to a full path; needed on Windows where
    subprocess.run([\"claude\"]) without shell=True cannot find a .cmd shim."""
    found = shutil.which(exe)
    return found or exe


def run(cmd, timeout=120, **kw):
    if cmd and isinstance(cmd, list):
        cmd = [_resolve(cmd[0])] + cmd[1:]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True,
                            encoding="utf-8", errors="replace", timeout=timeout, **kw)
        return p.returncode, (p.stdout or "").strip(), (p.stderr or "").strip()
    except FileNotFoundError:
        return 127, "", "not found"
    except subprocess.TimeoutExpired:
        return 124, "", "timeout"


def github_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "lens-cu"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read())
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError):
        return None


def _strip_v(v):
    if not v:
        return v
    return v.lstrip("v").removeprefix("rust-v")


def github_latest_tag(repo):
    data = github_json(f"https://api.github.com/repos/{repo}/releases/latest")
    if data and isinstance(data, dict):
        return _strip_v(data.get("tag_name"))
    # Some repos (e.g. openai/codex) tag releases without using GitHub "latest"
    tags = github_json(f"https://api.github.com/repos/{repo}/tags?per_page=1")
    if tags and isinstance(tags, list) and tags:
        return _strip_v(tags[0].get("name"))
    return None


# ---------- Version comparison / risk classification ----------

def _version_form(v):
    """'sha' (hex commit), 'ver' (leading digit), or None (unparseable)."""
    if not v:
        return None
    v = _strip_v(str(v).strip())
    if re.fullmatch(r"[0-9a-fA-F]{7,40}", v) and not v.isdigit():
        return "sha"
    if v[:1].isdigit():
        return "ver"
    return None


def compare_versions(installed, latest):
    """needs_update 판정. 형태가 다르면(semver vs SHA 등) None — 절대 True 금지.

    이 가드가 agentmemory/insane-search 오탐(semver ↔ HEAD SHA 비교)의 재발을
    막는 유일한 지점이므로, needs_update 계산은 반드시 여기 한 곳으로 모은다 (R4).
    """
    if not installed or not latest:
        return None
    fi, fl = _version_form(installed), _version_form(latest)
    if fi is None or fl is None or fi != fl:
        return None
    a = _strip_v(str(installed).strip())
    b = _strip_v(str(latest).strip())
    if fi == "sha":
        a, b = a.lower(), b.lower()
        # 12자 축약 SHA vs 전체 SHA 는 prefix 일치를 동일로 본다
        return not (a.startswith(b) or b.startswith(a))
    return a != b


def _major_component(v):
    if not v:
        return None
    m = re.match(r"v?(\d+)", str(v).strip())
    return int(m.group(1)) if m else None


def is_major_jump(installed, latest):
    """첫 숫자 성분 비교. 파싱 불가 시 True(보수적 — 판단 불가를 auto로 넘기지 않는다)."""
    a, b = _major_component(installed), _major_component(latest)
    if a is None or b is None:
        return True
    return a != b


def _never_token_hit(pkg_id):
    """NEVER_KEYWORDS 토큰 검사 — classify_risk 와 never_reason 의 공용 판정.

    토큰 정확 일치가 기본이다(`redis` 가 `vcredist` 를 잡으면 VC++ 재배포
    패키지가 영구 제외돼 버린다). 다만 드라이버는 이름이 거의 항상 복합어라
    (`Intel.WirelessDriver` → 토큰 `wirelessdriver`) 접미사까지 본다.
    """
    tokens = set(re.split(r"[^a-z0-9]+", (pkg_id or "").lower()))
    if any(k in tokens for k in NEVER_KEYWORDS):
        return True
    return any(t.endswith("driver") for t in tokens)


def classify_risk(source, pkg_id, installed, latest, elevated, user_scope_ids):
    """→ (risk, hold_reason). risk in ('auto','hold','never'). 정책 상수가 SoT."""
    if source in ("plugin", "cli", "vscode"):
        return ("auto", None)
    if source == "pip":
        return ("never", "시스템 파이썬 의존성 — 자동 갱신 제외")
    low = (pkg_id or "").lower()
    if source in ("winget", "brew"):
        if pkg_id in NEVER_WINGET_IDS:
            return ("never", "winget 자신 — 업그레이드 중 winget 호출 불안정")
        if _never_token_hit(pkg_id):
            return ("never", "데이터 디렉터리 보유/드라이버류 — 자동 갱신 영구 제외")
        if any(k in low for k in HOLD_KEYWORDS) or HOLD_TOKENS & set(re.split(r"[^a-z0-9]+", low)):
            return ("hold", "언어 런타임·시스템 구성요소")
        if source == "winget" and not elevated and pkg_id not in (user_scope_ids or set()):
            return ("hold", "관리자 권한 필요 (머신 스코프 패키지 + 비승격 셸)")
    if _major_component(installed) is None or _major_component(latest) is None:
        return ("hold", "버전 파싱 불가 — 보수적 보류")
    if is_major_jump(installed, latest):
        return ("hold", "메이저 버전 점프")
    # brew 는 설치판보다 낮은 판도 outdated 로 낸다(12-05 openssl@3 3.6.4 → 3.5.10) — 올리면 내려간다
    a, b = (tuple(int(x) for x in re.findall(r"\d+", str(v))) for v in (installed, latest))
    if a and b and b < a:
        return ("hold", "새 판이 설치판보다 낮음 — 내려가는 변경")
    return ("auto", None)


def dedup_items(items):
    """SPECIAL_DEDUP 규칙으로 중복 제거 — special 항목이 있으면 generic 항목을 뺀다."""
    present = {it["id"] for it in items}
    remove = set()
    for special_id, generic_ids in SPECIAL_DEDUP.items():
        if special_id in present:
            remove.update(generic_ids)
    return [it for it in items if it["id"] not in remove]


def upgrade_targets(items, mode):
    """실행 대상 산출. default → auto만, all → auto+hold. never는 어느 모드에도 불포함.

    이미 최신인 항목(`needs_update is False`)은 제외한다. 스캔은 최신 여부와
    무관하게 설치된 플러그인·CLI 를 전부 내보내므로, risk 만 보고 실행하면
    무관한 항목 하나가 낡았을 때 **최신 플러그인까지 전부 재설치**된다.

    `needs_update is None`(최신 조회 불가)은 기본적으로 제외하되, `aggregate`
    항목은 예외다 — VS Code 확장 일괄 갱신은 개별 최신 조회 수단이 없어 항상
    None 이지만 실행 자체가 의도된 동작이다.
    """
    # 화이트리스트로 판정한다 — `mode != "default"` 로 뒤집으면 오타·빈 문자열
    # 같은 미지의 값이 전부 hold 를 포함시킨다(fail-open). 판단 불가는 보수적으로.
    allowed = ("auto", "hold") if mode == "all" else ("auto",)
    out = []
    for it in items:
        if it.get("risk") not in allowed:
            continue
        nu = it.get("needs_update")
        if nu is False:
            continue
        if nu is None and not it.get("aggregate"):
            continue
        out.append(it)
    return out


def never_reason(item_id):
    """item_id 가 never 등급이면 사유 문자열, 아니면 None.

    classify_risk 와 **같은 정책 상수**로 판정한다 — 두 곳이 갈라지면 한쪽이
    거짓말을 한다. id 만 보므로 스캔·네트워크 비용이 0이다.

    upgrade_targets 로 걸러도 cmd_upgrade 는 별도 진입점이라 그 필터를 거치지
    않는다. never 는 되돌릴 수 없는 항목이므로, 거부는 호출자(에이전트)의
    필터링에 의존하지 않고 **패키지 매니저가 실제로 돌기 직전 이 지점에서**
    코드로 강제한다.
    """
    source, _, rest = item_id.partition(":")
    if source == "pip":
        return "시스템 파이썬 의존성 — 자동 갱신 제외"
    if source in ("winget", "brew"):
        if rest in NEVER_WINGET_IDS:
            return "winget 자신 — 업그레이드 중 winget 호출 불안정"
        if _never_token_hit(rest):
            return "데이터 디렉터리 보유/드라이버류 — 자동 갱신 영구 제외"
    return None


# ---------- winget table parsing ----------

def _cell_to_index(line, cell):
    """winget은 표시 폭(display cell) 기준으로 컬럼을 정렬한다. CJK 문자가 섞인
    행은 문자 인덱스 < 표시 폭이 되므로 표시 폭 → 문자 인덱스로 변환한다.
    ASCII 행은 그대로 통과한다."""
    if line.isascii():
        return min(cell, len(line))
    w = 0
    for i, ch in enumerate(line):
        if w >= cell:
            return i
        w += 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
    return len(line)


# winget 헤더는 OS 표시 언어를 따른다. 영문 라벨만 찾으면 비영문 로케일에서 표 전체를
# 못 읽고 소스가 통째로 조용히 빠진다 (2026-08-08 한국어 Windows 실측: 21건 -> 0건 보고).
# 별칭은 **구체적인 것부터** 둔다 - 한국어 Id 컬럼은 "장치 ID" 이고, 여기서 "ID" 를 먼저
# 맞히면 컬럼 시작이 "장치" 가 아니라 "ID" 로 잡혀 경계가 오른쪽으로 밀린다.
WINGET_HEADER_ALIASES = {
    "Id":        ("장치 ID", "장치ID", "Id", "ID"),
    "Version":   ("버전", "Version"),
    "Available": ("사용 가능", "사용가능", "Available"),
    "Source":    ("원본", "Source"),
}


def _display_width(text):
    """문자열의 콘솔 표시 폭. CJK(W/F)는 2칸."""
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in text)


def _find_header_label(header, aliases):
    """별칭 중 처음 걸리는 것의 **표시 폭 오프셋**을 돌려준다.

    문자 인덱스가 아니라 표시 폭이어야 한다 - _cell_to_index() 가 표시 폭을 입력으로
    받기 때문이다. ASCII 헤더는 둘이 같아 종전 동작이 그대로 유지되지만, 한글 헤더에서는
    달라서 문자 인덱스를 쓰면 컬럼 경계가 왼쪽으로 밀린다.
    """
    for alias in aliases:
        if alias.isascii():
            m = re.search(r"\b" + re.escape(alias) + r"\b", header)
        else:
            m = re.search(re.escape(alias), header)
        if m:
            return _display_width(header[:m.start()])
    return None


def _winget_header_cols(header):
    """헤더 행에서 Id/Version/Available/Source 컬럼 시작 **표시 폭**을 산출."""
    pos = {col: _find_header_label(header, aliases)
           for col, aliases in WINGET_HEADER_ALIASES.items()}
    if pos["Id"] is None or pos["Version"] is None or pos["Available"] is None:
        return None
    return pos


def _looks_like_winget_header(line):
    """헤더 후보인가 - Id/Version/Available 세 라벨이 로케일 무관하게 다 보이는가."""
    return all(_find_header_label(line, WINGET_HEADER_ALIASES[c]) is not None
               for c in ("Id", "Version", "Available"))


def parse_winget_upgrade(text):
    """winget upgrade --include-unknown 출력 → [{'id','name','installed','latest'}].

    - 헤더 행의 컬럼 시작 위치로 경계를 산출한다 (단순 split()은
      "Microsoft Visual C++ 2015-2022 Redistributable (x64)" 같은 이름에서 깨진다).
    - id 컬럼만 판정에 신뢰한다 (P3 — 이름은 콘솔 폭에 따라 …로 잘리므로 보고용).
    - 구분선/요약줄/빈 줄은 제외. 그 외 파싱 불가 행은 stderr로 알리고 건너뛴다.
    """
    items = []
    cols = None
    for raw in (text or "").splitlines():
        line = raw.rstrip()
        s = line.strip()
        if not s:
            continue
        if _looks_like_winget_header(line):
            got = _winget_header_cols(line)
            if got:
                cols = got  # 두 번째 표 섹션이 나오면 경계 재산출
                continue
        if cols is None:
            continue  # 헤더 전 진행률/잡음
        if set(s) <= {"-"}:
            continue  # 구분선
        if re.fullmatch(r"\d+ upgrades? available\.?", s):
            continue  # 요약줄 (영어 로케일)
        i_id = _cell_to_index(line, cols["Id"])
        # 표의 Id 컬럼에 **닿지도 않는** 줄은 패키지 행이 아니다 — 요약·안내문이다.
        # 위의 정규식은 영어 출력에만 맞아서, 한글 Windows 의
        # "25 업그레이드를 사용할 수 있습니다." 는 여기까지 흘러와 매 실행마다
        # "파싱 건너뜀" 경고를 냈다(실측: sj-omen·sj-x1 전부). 경고는 사용자에게
        # 고장으로 읽히는데 실제로는 아무것도 누락되지 않았다 — 25건 표시에
        # 25건을 다 읽었다. 폭으로 판정하면 로케일과 무관하게 조용히 걸러진다.
        if i_id >= len(line):
            continue
        i_ver = _cell_to_index(line, cols["Version"])
        i_avail = _cell_to_index(line, cols["Available"])
        i_src = _cell_to_index(line, cols["Source"]) if cols["Source"] is not None else len(line)
        pkg_id = line[i_id:i_ver].strip()
        installed = line[i_ver:i_avail].strip()
        latest = line[i_avail:i_src].strip()
        if not pkg_id or " " in pkg_id:
            print(f"cu: winget 행 파싱 건너뜀: {s[:80]!r}", file=sys.stderr)
            continue
        items.append({
            "id": pkg_id,
            "name": line[:i_id].strip(),
            "installed": installed,
            "latest": latest,
        })
    return items


def _source_tool(src):
    """소스별 실행 파일 이름. 없는 소스는 None."""
    return {"winget": "winget", "npm": "npm", "pip": "pip", "brew": "brew", "uv": "uv"}.get(src)


def _source_applies_here(src):
    """이 플랫폼에서 그 소스를 기대할 수 있는가.

    macOS 에 winget 이 없는 것은 결함이 아니라 당연한 상태다. 반대로 macOS 에
    brew 가 PATH 에 없는 것은 **알려야 할 사실**이다 — 그 머신의 brew 패키지가
    통째로 검사되지 않은 채 "최신" 으로 보고되기 때문이다.
    """
    sysname = platform.system()
    if src == "winget":
        return sysname == "Windows"
    if src == "brew":
        return sysname in ("Darwin", "Linux")
    return True


# ---------- Source scanners (each returns (items, error_or_None)) ----------

def scan_winget():
    if platform.system() != "Windows" or not shutil.which("winget"):
        return [], None
    rc, out, err = run(["winget", "upgrade", "--include-unknown"])
    if rc == 124:
        return [], "winget: timeout"
    rows = parse_winget_upgrade(out)
    # "올릴 것 없음"이 먼저다 — 이건 정상 결과이고 표도 헤더도 없다. 아래 실패
    # 판정보다 앞에 두지 않으면 전부 최신인 머신에서 winget 이 고장난 것처럼 보고된다.
    if not rows and (_winget_nothing_to_do(rc)
                     or re.search(r"No (available upgrade|installed package)", out)):
        return [], None
    # winget 은 실패해도 진단문을 stdout 으로 낸다. "stdout 이 비었나"로 성공을
    # 판정하면 그 경우가 성공으로 통과하고, 파싱할 표가 없으니 결과가 빈 목록이
    # 되어 **소스 전체가 조용히 사라진다** — 사용자에겐 "winget 최신"으로 보인다.
    # 판정 기준은 stdout 유무가 아니라 "행을 실제로 파싱했는가"다.
    if rc != 0 and not rows:
        return [], f"winget: exit {rc} {(err or out).strip()[:160]}"
    m = re.search(r"(\d+) upgrades? available", out)
    if not rows and m and int(m.group(1)) > 0:
        return [], "winget: 표 파싱 실패 (upgrades available 표시됨)"
    # 헤더/요약줄 탐지는 영어 컬럼명에 의존한다. 비영어 로케일 머신에서는 출력이
    # 있는데도 한 행도 못 읽고, 위의 영어 요약줄 가드마저 안 걸려 "winget 최신"으로
    # 조용히 보고될 수 있다. 출력이 있는데 헤더를 못 찾았으면 실패로 올린다.
    if not rows and out.strip() and not any(
            _winget_header_cols(ln) for ln in out.splitlines()):
        return [], "winget: 표 헤더 미발견 (로케일 차이 가능) — 목록을 읽지 못했습니다"
    items = []
    for r in rows:
        items.append({
            "id": f"winget:{r['id']}",
            "kind": "winget",
            "source": "winget",
            "name": r["name"] or r["id"],
            "installed": r["installed"],
            "latest": r["latest"],
            "upgrade_cmd": (
                f"winget upgrade --id {r['id']} --silent "
                "--accept-source-agreements --accept-package-agreements "
                "--disable-interactivity"
            ),
            "can_auto": True,
            "note": None,
        })
    return items, None


def _is_elevated():
    rc, _, _ = run(["net", "session"])
    return rc == 0


def _winget_user_scope_ids():
    """비승격일 때만 호출 (P6). user 스코프로 설치된 winget id 집합."""
    rc, out, _ = run(["winget", "list", "--scope", "user"])
    if not out:
        return set()
    ids = set()
    pos = None
    for line in out.splitlines():
        s = line.strip()
        if not s:
            continue
        if pos is None:
            m_id = re.search(r"\bId\b", line)
            m_ver = re.search(r"\bVersion\b", line)
            if m_id and m_ver:
                pos = (m_id.start(), m_ver.start())
            continue
        if set(s) <= {"-"}:
            continue
        cand = line[_cell_to_index(line, pos[0]):_cell_to_index(line, pos[1])].strip()
        if cand and " " not in cand:
            ids.add(cand)
    return ids


def scan_npm_global():
    if not shutil.which("npm"):
        return [], None
    # npm은 outdated 존재 시 exit 1이 정상 (W4) — 종료코드가 아니라 stdout JSON으로 판정
    rc, out, err = run(["npm", "outdated", "-g", "--depth=0", "--json"])
    if rc == 124:
        return [], "npm: timeout"
    if not out:
        return ([], None) if rc in (0, 1) else ([], f"npm: exit {rc} {err[:120]}")
    try:
        data = json.loads(out)
    except ValueError:
        return [], "npm: JSON 파싱 실패"
    if isinstance(data, dict) and "error" in data:
        return [], f"npm: {data['error'].get('summary', 'error')}"
    items = []
    for pkg, info in data.items():
        items.append({
            "id": f"npm:{pkg}",
            "kind": "npm",
            "source": "npm",
            "name": pkg,
            "installed": info.get("current"),
            "latest": info.get("latest"),
            "upgrade_cmd": f"npm install -g {pkg}@latest",
            "can_auto": True,
            "note": None,
        })
    return items, None


def _find_code():
    found = shutil.which("code")
    if found:
        return found
    base = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Microsoft VS Code" / "bin"
    for cand in (base / "code.cmd", base / "code"):
        if cand.exists():
            return str(cand)
    return None


def scan_vscode_ext():
    """개별 확장은 열거하지 않는다 — CLI에 최신 조회 수단이 없다. 단일 집계 항목
    하나만 내고, 업그레이드는 `code --update-extensions` 1회 + 전후 diff 보고."""
    code = _find_code()
    if not code:
        return [], None
    return [{
        "id": "vscode:__all__",
        "kind": "vscode",
        "source": "vscode",
        "name": "VS Code 확장 일괄 갱신",
        "installed": None,
        "latest": None,
        "upgrade_cmd": "code --update-extensions",
        "can_auto": True,
        "aggregate": True,   # needs_update 를 알 수 없어도 실행 대상 — 아래 upgrade_targets 참조
        "note": "개별 최신 조회 수단 없음 — 실행 전후 --list-extensions diff로 결과 보고",
    }], None


def scan_pip_global():
    if not shutil.which("pip"):
        return [], None
    rc, out, err = run(["pip", "list", "--outdated", "--format=json"])
    if rc == 124:
        return [], "pip: timeout"
    if rc != 0:
        return [], f"pip: exit {rc} {err[:120]}"
    try:
        data = json.loads(out or "[]")
    except ValueError:
        return [], "pip: JSON 파싱 실패"
    if not data:
        return [], None
    # P4: 개별 열거 금지 — 집계 1행 (hold 목록 도배로 진짜 결정 대상이 묻히는 것 방지)
    n = len(data)
    return [{
        "id": "pip:__all__",
        "kind": "pip",
        "source": "pip",
        "name": f"pip 글로벌 outdated {n}건",
        "installed": None,
        "latest": None,
        "upgrade_cmd": "pip list --outdated  # 개별 확인 후 직접 판단",
        "can_auto": False,
        "note": None,
        "risk": "never",
        "hold_reason": f"시스템 파이썬 의존성 — 자동 갱신 제외 (outdated {n}건)",
    }], None


def scan_brew():
    if not shutil.which("brew"):
        return [], None
    rc, out, err = run(["brew", "outdated", "--json=v2"])
    if rc == 124:
        return [], "brew: timeout"
    if rc != 0:
        return [], f"brew: exit {rc} {err[:120]}"
    try:
        data = json.loads(out or "{}")
    except ValueError:
        return [], "brew: JSON 파싱 실패"
    items = []
    for section in ("formulae", "casks"):
        for f in data.get(section) or []:
            name = f.get("name")
            if not name:
                continue
            installed = (f.get("installed_versions") or [None])[-1]
            items.append({
                "id": f"brew:{name}",
                "kind": "brew",
                "source": "brew",
                "name": name,
                "installed": installed,
                "latest": f.get("current_version"),
                "upgrade_cmd": f"brew upgrade {name}",
                "can_auto": True,
                "note": None,
            })
    return items, None


# ---------- Skill folders (skillrepo / skillcopy / links 공용) ----------
#
# 개인 폴더 이름은 모른다 — 세 스킬 폴더의 항목이 「가리키는 곳」과 사본 안의
# 원본 표시 파일만 본다. 경로는 호출 시점에 HOME / PLUGINS_DIR 에서 계산한다.

UPSTREAM_MARKER = ".upstream.json"


def _skill_dirs():
    return [HOME / ".claude" / "skills", HOME / ".codex" / "skills", HOME / ".agents" / "skills"]


def _skill_entries():
    """세 스킬 폴더의 항목 → (항목 경로, 실제 경로). 링크·정션이면 실제 경로는 대상."""
    for d in _skill_dirs():
        try:
            kids = sorted(d.iterdir())
        except OSError:
            continue
        for e in kids:
            try:
                real = os.path.realpath(e)
            except OSError:
                # 따라갈 수 없는 링크(12-05 win002 관리자 ssh: WinError 448 신뢰 안 되는 탑재 지점)
                # 하나 때문에 스캔 전체가 죽지 않게 — 따라갈 수 없으면 /cu 가 할 일도 없다
                continue
            yield e, Path(real)


def _norm(p):
    return os.path.normcase(os.path.realpath(p))


def _under(p, root):
    return _norm(p).startswith(_norm(root) + os.sep)


def _repo_state(repo):
    """git 저장소 갱신 판정 → (risk, needs_update, hold_reason, head, upstream) — sha 12자.

    fetch 가 실패하면 옛 원격 기록으로 「최신」이라 하지 않는다 (needs_update None).
    뒤처지지 않았으면 수정 중·앞섬이어도 /cu 가 할 일은 없다 → 최신.
    """
    # --prune: 원격에서 지워진 가지의 추적 참조가 남아 「최신」으로 보이지 않게
    fetched = run(["git", "-C", str(repo), "fetch", "--quiet", "--prune"])[0] == 0
    rc, out, _ = run(["git", "-C", str(repo), "status", "--porcelain=v2", "--branch"])
    if rc != 0:
        return "hold", None, "git 상태를 읽지 못함", None, None
    info, dirty = {}, False
    for ln in out.splitlines():
        if ln.startswith("# "):
            k, _, v = ln[2:].partition(" ")
            info[k] = v
        elif ln:
            dirty = True
    head = (info.get("branch.oid") or "")[:12] or None
    if info.get("branch.head") == "(detached)":
        return "hold", None, "분리된 HEAD", head, None
    if "branch.ab" not in info:
        return "hold", None, "추적 가지 없음", head, None
    if not fetched:
        return "hold", None, "원격에서 받지 못함", head, None
    ahead, behind = (abs(int(x)) for x in info["branch.ab"].split())
    rc, up, _ = run(["git", "-C", str(repo), "rev-parse", "@{u}"])
    up = up[:12] if rc == 0 else None
    if behind == 0:
        return "auto", False, None, head, up
    if dirty:
        return "hold", True, "수정 중인 파일 있음", head, up
    if ahead:
        return "hold", True, "원격보다 앞선 커밋 있음", head, up
    return "auto", True, None, head, up


def _skill_repos():
    """스킬 항목이 든 git 최상위 저장소 + 그 저장소가 무시하는 바로 아래 독립 저장소.

    플러그인 캐시·마켓 안은 플러그인 몫이라 뺀다. 상위 저장소가 고정한 하위 모듈은
    당기면 상위의 고정이 깨지므로 뺀다.
    """
    roots = {}

    def add(top):
        if not _under(top, PLUGINS_DIR):
            roots.setdefault(_norm(top), Path(os.path.realpath(top)))

    for _e, real in _skill_entries():
        if not real.is_dir() or _under(real, PLUGINS_DIR):
            continue
        rc, out, _ = run(["git", "-C", str(real), "rev-parse",
                          "--show-toplevel", "--show-superproject-working-tree"])
        lines = out.splitlines()
        if rc == 0 and len(lines) == 1:  # 둘째 줄 = 상위 저장소 → 하위 모듈
            add(lines[0])
    for top in list(roots.values()):
        try:
            kids = [c.name for c in sorted(top.iterdir()) if c.is_dir() and (c / ".git").exists()]
        except OSError:
            continue
        if kids:
            # 추적되는 경로(하위 모듈 포함)는 check-ignore 에 나오지 않는다.
            # -z: 비ASCII 폴더 이름이 따옴표·8진수로 바뀌지 않게
            _, out, _ = run(["git", "-C", str(top), "check-ignore", "-z", "--stdin"],
                            input="".join(k + "/\0" for k in kids))
            for name in out.split("\0"):
                if name:
                    add(top / name.rstrip("/"))
    return list(roots.values())


def scan_skillrepo():
    items = []
    for repo in _skill_repos():
        risk, needs, reason, head, up = _repo_state(repo)
        items.append({
            "id": "skillrepo:" + repo.as_posix(),
            "kind": "skillrepo",
            "source": "skillrepo",
            "name": repo.name,
            "installed": head,
            "latest": up,
            "needs_update": needs,
            "risk": risk,
            "hold_reason": reason,
            "upgrade_cmd": f'git -C "{repo.as_posix()}" pull --ff-only',
            "can_auto": True,
            "note": None,
        })
    return items, None


def _uv_git_install(tool_dir, tool):
    """PEP 610 direct_url.json → (commit_id, url, 판 고정 여부). git 설치가 아니면 None."""
    want = re.sub(r"[-_.]+", "_", tool).lower()
    infos = (list(tool_dir.glob("Lib/site-packages/*.dist-info"))           # Windows
             + list(tool_dir.glob("lib/python*/site-packages/*.dist-info")))  # macOS/Linux
    for di in infos:
        # <이름>-<판>.dist-info — 이름 안의 - 는 _ 로 정규화돼 있어 첫 - 가 경계다
        if re.sub(r"[-_.]+", "_", di.name.split("-", 1)[0]).lower() != want:
            continue
        try:
            d = json.loads((di / "direct_url.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        vcs = d.get("vcs_info") or {}
        if vcs.get("vcs") != "git":
            return None
        return vcs.get("commit_id"), d.get("url"), bool(vcs.get("requested_revision"))
    return None


def scan_uv():
    """uv 도구. git 설치는 원격 HEAD 커밋, PyPI 설치는 PyPI 최신판과 비교.
    태그·커밋·가지(requested_revision)나 == 로 고정해 설치한 것은 조회하지 않고 hold."""
    if not shutil.which("uv"):
        return [], None
    rc, out, err = run(["uv", "tool", "list", "--show-version-specifiers"])
    if rc == 124:
        return [], "uv: timeout"
    if rc != 0:
        return [], f"uv: exit {rc} {err[:120]}"
    _, tool_root, _ = run(["uv", "tool", "dir"])
    items = []
    for ln in out.splitlines():
        m = re.match(r"(\S+) v(\S+)(?:\s+\[required:\s*(.*)\])?\s*$", ln)
        if not m or ln.startswith("-"):  # "- <실행 파일>" 줄
            continue
        tool, ver, req = m.group(1), m.group(2), m.group(3) or ""
        it = {
            "id": f"uv:{tool}",
            "kind": "uv",
            "source": "uv",
            "name": tool,
            "installed": ver,
            "latest": None,
            "upgrade_cmd": f"uv tool upgrade {tool}",
            "can_auto": True,
            "note": None,
        }
        git = _uv_git_install(Path(tool_root) / tool, tool) if tool_root else None
        if git:
            commit, url, pinned = git
            it["installed"] = (commit or "")[:12] or None
            it["note"] = f"git 설치 (v{ver})"
            if pinned:
                it.update(risk="hold", hold_reason="설치 때 판을 고정함")
            else:
                rc, ls, _ = run(["git", "ls-remote", "--", url, "HEAD"])
                remote = ls.split()[0] if rc == 0 and ls else None
                it["latest"] = remote[:12] if remote else None
                # 전체 sha 를 직접 맞댄다 — 12자 표시는 숫자뿐이면 판 번호로 읽히고 접두사가 같을 수 있다
                it["needs_update"] = (commit.lower() != remote.lower()) if commit and remote else None
                it.update(risk="auto", hold_reason=None)
        elif "==" in req:
            it.update(risk="hold", hold_reason="설치 때 판을 고정함")
        else:  # 위험도는 classify_risk 가 판정한다 (큰 판 → hold)
            info = (github_json(f"https://pypi.org/pypi/{tool}/json") or {}).get("info") or {}
            it["latest"] = info.get("version")
        items.append(it)
    return items, None


def _blob_oid(data, oid):
    """git 이 data 에 붙일 blob id — 비교할 oid 길이로 sha1 / sha256 을 고른다."""
    h = hashlib.sha1 if len(oid) == 40 else hashlib.sha256
    return h(b"blob %d\0" % len(data) + data).hexdigest()


def _same_content(path, oid):
    """사본 파일이 원본 blob 과 같은가 — 줄 끝(CRLF/LF) 차이는 무시한다.

    표준 filecmp 는 줄 끝만 달라도 다르다고 본다. 사본 쪽 해시를 원본 트리의 blob
    id 와 맞대므로 원본 파일 내용을 받지 않아도 된다.
    """
    try:
        data = path.read_bytes()
    except OSError:
        return False
    return _blob_oid(data, oid) == oid or (
        b"\r\n" in data and _blob_oid(data.replace(b"\r\n", b"\n"), oid) == oid)


def _upstream_files(cache, sha, upath):
    """원본 커밋의 upath 아래 일반 파일 → {사본 기준 상대 경로: (blob id, mode)}. 실패하면 None."""
    p = upath.strip("/")
    prefix = "" if p in ("", ".") else p + "/"
    args = ["git", "-C", str(cache), "ls-tree", "-r", "-z", sha]
    if prefix:
        args += ["--", p]
    rc, out, _ = run(args)
    if rc != 0:
        return None
    files = {}
    for rec in out.split("\0"):
        meta, _, path = rec.partition("\t")
        f = meta.split()
        # 심링크(120000)·하위 모듈(commit)은 사본에 파일로 쓸 수 없다
        if len(f) != 3 or f[1] != "blob" or f[0] == "120000":
            continue
        rel = path[len(prefix):]
        if rel != UPSTREAM_MARKER:
            files[rel] = (f[2], f[0])
    return files


def _bad_rel(rel):
    """원본 트리 경로가 사본 밖으로 나가거나 이 OS 에서 다른 뜻이 되는가 (.. · .git · \\ · : · 절대경로)."""
    return rel.startswith("/") or any(
        part.lower() in ("", ".", "..", ".git") or "\\" in part or ":" in part
        for part in rel.split("/"))


def _case_clash(copy_dir, rels):
    """원본 경로끼리, 또는 원본 경로 ↔ 사본에 이미 있는 경로가 대소문자만 다르면 그 rel.

    플랫폼과 무관하게 본다 — 대소문자를 가리지 않는 PC 로 사본이 퍼지면 한쪽이 덮인다.
    폴더 조각까지 맞대고, 사본 쪽은 디스크에 실제로 적힌 이름(os.walk)을 쓴다."""
    have = {}
    for dirpath, dirs, files in os.walk(copy_dir):
        for name in dirs + files:
            r = Path(dirpath, name).relative_to(copy_dir).as_posix()
            have[r.lower()] = r
        # 링크·정션 폴더는 이름만 담고 들어가지 않는다 — os.walk 는 정션을 따라 내려간다
        dirs[:] = [d for d in dirs if not _is_link(Path(dirpath, d))]
    mine = {}
    for rel in rels:
        parts = rel.split("/")
        for i in range(1, len(parts) + 1):
            p = "/".join(parts[:i])
            if mine.setdefault(p.lower(), p) != p or have.get(p.lower(), p) != p:
                return rel
    return None


def _skillcopy_plan(copy_dir, cache, synced, new, upath):
    """쓰기 전에 전부 검사 → ([(rel, oid, mode, 내용을 쓸지)], None) 또는 (None, 보류 사유).

    하나라도 걸리면 아무것도 쓰지 않는다: 이상한 이름 · 사본 안의 링크 · 손으로 고친
    사본 · 파일↔폴더 자리 충돌 · 원본에 새로 생긴 파일이 사본 전용 파일과 겹침.
    """
    old = _upstream_files(cache, synced, upath)
    cur = _upstream_files(cache, new, upath)
    if old is None or cur is None:
        return None, "원본 표시를 읽지 못함"
    rels = list(old) + [r for r in cur if r not in old]
    for rel in rels:
        if _bad_rel(rel):
            return None, f"원본에 쓸 수 없는 경로 이름이 있음: {rel}"
    for rel in rels:
        p = copy_dir
        for part in rel.split("/"):
            p = p / part
            if _is_link(p):  # 링크를 따라 사본 밖에 쓰거나 읽지 않는다
                return None, f"사본 안에 링크가 있어 쓰지 않음: {rel}"
    clash = _case_clash(copy_dir, cur)
    if clash:
        return None, f"대소문자만 다른 파일 이름이 겹침: {clash}"
    if not all(_same_content(copy_dir / rel, oid) for rel, (oid, _m) in old.items()):
        return None, "사본을 손으로 고침"
    # 실행 비트도 synced 판과 같아야 손대지 않은 사본이다 (Windows 에는 비트가 없다)
    if _POSIX and any(bool((copy_dir / rel).stat().st_mode & 0o100) != (m == "100755")
                      for rel, (_oid, m) in old.items()):
        return None, "사본을 손으로 고침"
    plan = []
    for rel, (oid, mode) in cur.items():
        dst = copy_dir / rel
        parents = [copy_dir.joinpath(*rel.split("/")[:i]) for i in range(1, rel.count("/") + 1)]
        if dst.is_dir() or any(d.exists() and not d.is_dir() for d in parents):
            return None, f"사본에 파일·폴더 자리가 겹침: {rel}"
        same = _same_content(dst, oid)
        if rel not in old and dst.exists() and not same:
            return None, f"원본에 새로 생긴 파일이 사본 전용 파일과 겹침: {rel}"
        plan.append((rel, oid, mode, not same))
    return plan, None


def _tree_id(cache, sha, upath):
    p = upath.strip("/")
    spec = f"{sha}^{{tree}}" if p in ("", ".") else f"{sha}:{p}"
    rc, out, _ = run(["git", "-C", str(cache), "rev-parse", "--verify", "-q", spec])
    return out if rc == 0 and out else None


_UPSTREAM_FETCHED = {}  # 한 번의 scan / upgrade 안에서 같은 주소는 한 번만 받는다


def _upstream_cache(url):
    """원본을 ~/.claude/lens/cu-upstreams 에 받아 두고 fetch → 경로, 실패하면 None."""
    if url not in _UPSTREAM_FETCHED:
        _UPSTREAM_FETCHED[url] = _fetch_upstream(url)
    return _UPSTREAM_FETCHED[url]


def _fetch_upstream(url):
    d = HOME / ".claude" / "lens" / "cu-upstreams" / hashlib.sha1(url.encode("utf-8")).hexdigest()[:12]
    if (d / ".git").is_dir():
        # --prune: 원격에서 지워진 가지가 남아 「표시의 가지가 있다」로 보이지 않게
        return d if run(["git", "-C", str(d), "fetch", "--quiet", "--prune", "origin"])[0] == 0 else None
    try:
        d.parent.mkdir(parents=True, exist_ok=True)
    except OSError:
        return None
    # 부분 clone — 커밋·트리만 받고 파일 내용은 쓸 때 받는다. -- : 주소가 옵션으로 읽히지 않게
    if run(["git", "clone", "--quiet", "--filter=blob:none", "--no-checkout", "--", url, str(d)])[0] == 0:
        return d
    # 부분 받기를 거부하는 원격 — 일반 clone 으로
    return d if run(["git", "clone", "--quiet", "--no-checkout", "--", url, str(d)])[0] == 0 else None


def _skillcopy_check(copy_dir):
    """복사본 스킬 판정 → {risk, needs_update, hold_reason, installed, latest, ...}.

    맞출 때 쓸 값(marker · marker_text · cache · new)도 함께 담는다. 사본이 「마지막으로
    맞춘 원본 판(synced)」과 다르면 손으로 고친 것이라 덮어쓰지 않는다(hold).
    """
    res = {"risk": "hold", "needs_update": None, "hold_reason": None,
           "installed": None, "latest": None, "marker": {}}
    try:
        text = (copy_dir / UPSTREAM_MARKER).read_bytes().decode("utf-8")
        mk = json.loads(text)
        url, upath, synced = mk["git"], mk["path"], mk["synced"]
        if not all(isinstance(v, str) and v for v in (url, upath, synced)):
            raise ValueError("empty field")
        pairs = mk.get("pairs")
        if pairs is not None and not (isinstance(pairs, str) and pairs.strip()):
            raise ValueError("pairs must be a non-empty string")
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        res["hold_reason"] = "원본 표시를 읽지 못함"
        return res
    res.update(installed=synced[:12], marker=mk, marker_text=text)
    if run(["git", "-C", str(copy_dir), "rev-parse", "--show-toplevel"])[0] != 0:
        res["hold_reason"] = "사본이 git 저장소 밖"
        return res
    cache = _upstream_cache(url)
    if cache is None:
        res["hold_reason"] = "원본을 받지 못함"
        return res
    if not mk.get("ref"):
        # ref 를 생략하면 원격 기본 가지를 따른다 — 기본 가지가 바뀌어도 clone 때의 origin/HEAD 가
        # 남으므로 원격에 물어 맞춘다 (주소마다 한 번)
        key = (url, "set-head")
        if key not in _UPSTREAM_FETCHED:
            _UPSTREAM_FETCHED[key] = run(
                ["git", "-C", str(cache), "remote", "set-head", "origin", "--auto"])[0] == 0
        if not _UPSTREAM_FETCHED[key]:
            res["hold_reason"] = "원본 기본 가지를 확인하지 못함"
            return res
    ref = f"origin/{mk['ref']}" if mk.get("ref") else "origin/HEAD"
    rc, new, _ = run(["git", "-C", str(cache), "rev-parse", "--verify", "-q", ref + "^{commit}"])
    if mk.get("ref") and (rc != 0 or not new):
        res["hold_reason"] = "원본에 그 가지가 없음"
        return res
    old_tree = _tree_id(cache, synced, upath)
    new_tree = _tree_id(cache, new, upath) if rc == 0 and new else None
    if not (old_tree and new_tree):
        res["hold_reason"] = "원본 표시를 읽지 못함"
        return res
    res.update(latest=new[:12], cache=cache, new=new)
    if old_tree == new_tree:
        res.update(risk="auto", needs_update=False)
        return res
    _plan, why = _skillcopy_plan(copy_dir, cache, synced, new, upath)
    if why:
        res.update(needs_update=True, hold_reason=why)
        return res
    res.update(risk="auto", needs_update=True)
    return res


def scan_skillcopy():
    _UPSTREAM_FETCHED.clear()
    items, seen = [], set()
    for _e, real in _skill_entries():
        if _norm(real) in seen or not (real / UPSTREAM_MARKER).is_file():
            continue
        seen.add(_norm(real))
        chk = _skillcopy_check(real)
        pair = chk["marker"].get("pairs")
        items.append({
            "id": "skillcopy:" + real.as_posix(),
            "kind": "skillcopy",
            "source": "skillcopy",
            "name": real.name,
            "installed": chk["installed"],
            "latest": chk["latest"],
            "needs_update": chk["needs_update"],
            "risk": chk["risk"],
            "hold_reason": chk["hold_reason"],
            "upgrade_cmd": f'cu.sh upgrade "skillcopy:{real.as_posix()}"',
            "can_auto": True,
            "note": f"짝 {pair} 을 먼저 올린다" if pair else None,
        })
    return items, None


def _is_junction(p):
    if hasattr(p, "is_junction"):  # Python 3.12+
        return p.is_junction()
    try:
        return getattr(os.lstat(p), "st_reparse_tag", 0) == 0xA0000003  # IO_REPARSE_TAG_MOUNT_POINT
    except OSError:
        return False


def _is_link(p):
    return p.is_symlink() or _is_junction(p)


def _remove_link(p):
    """링크만 지운다 — 대상은 그대로. 링크에 rmtree 를 쓰면 대상 내용이 지워진다."""
    if os.name == "nt" and (_is_junction(p) or p.is_dir()):
        os.rmdir(p)
    else:
        os.unlink(p)


def _make_link(link, target):
    """디렉터리 링크 — Windows 는 정션(PowerShell), 그 밖은 심링크. 성공 여부."""
    if os.name == "nt":
        # 경로는 환경 변수로 넘긴다 — 명령 문자열에 끼우면 PowerShell 이 굽은 따옴표(‘ ’)까지
        # 문자열 경계로 읽어 경로가 깨지거나 명령이 섞인다
        env = dict(os.environ, CU_LINK=str(link), CU_TARGET=str(target))
        rc, _, _ = run(["powershell", "-NoProfile", "-NonInteractive", "-Command",
                        "$ErrorActionPreference='Stop'; New-Item -ItemType Junction "
                        "-Path $env:CU_LINK -Target $env:CU_TARGET | Out-Null"], env=env)
        return rc == 0 and _is_junction(link)
    try:
        os.symlink(target, link, target_is_directory=True)
        return True
    except OSError:
        return False


def _cache_parts(p, cache):
    """p(링크면 대상)가 플러그인 캐시 안이면 캐시 기준 경로 조각 (마켓, 플러그인, 판, ...)."""
    if not p:
        return None
    try:
        rel = os.path.relpath(os.path.realpath(p), os.path.realpath(cache))
    except ValueError:  # 다른 드라이브
        return None
    parts = Path(rel).parts
    return parts if parts and parts[0] != os.pardir else None


def _stale_links():
    """옛 판을 가리키는 스킬 링크 → [(링크, 새 대상 또는 None, 건너뛸 사유 또는 None)].

    새 대상 None = 설치된 판 폴더는 있는데 그 하위 경로가 없다(걷어 낸다). 설치 기록의
    판 폴더 자체가 디스크에 없으면 판단할 근거가 없으니 건너뛴다(링크 그대로)."""
    try:
        reg = json.loads((PLUGINS_DIR / "installed_plugins.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    cache = PLUGINS_DIR / "cache"
    current = {}  # (마켓, 플러그인) → [(범위, 설치 경로, 판 이름)] — 설치 기록의 모든 범위
    for entries in (reg.get("plugins") or {}).values():
        for e in entries or []:
            parts = _cache_parts(e.get("installPath"), cache)
            if parts and len(parts) == 3:
                key = tuple(os.path.normcase(x) for x in parts[:2])
                current.setdefault(key, []).append(
                    (e.get("scope"), Path(e["installPath"]), os.path.normcase(parts[2])))
    out = []
    for link, _real in _skill_entries():
        parts = _cache_parts(link, cache) if _is_link(link) else None
        if not parts or len(parts) < 3:
            continue
        installs = current.get(tuple(os.path.normcase(x) for x in parts[:2]))
        if not installs or any(os.path.normcase(parts[2]) == ver for _s, _r, ver in installs):
            continue  # 설치 기록에 없는 플러그인이거나 어느 범위의 지금 판
        # 다시 걸 판: user 범위 먼저, 그다음 기록 순서 — 디스크에 있고 그 하위 경로가 있는 판만
        ordered = [r for _s, r, _v in sorted(installs, key=lambda x: x[0] != "user") if r.is_dir()]
        if not ordered:
            out.append((link, None, "설치 기록의 새 판 폴더가 디스크에 없음"))
            continue
        new = next((r.joinpath(*parts[3:]) for r in ordered if r.joinpath(*parts[3:]).exists()), None)
        out.append((link, new, None))
    return out


def _relink(link, target):
    """링크를 새 대상으로 다시 건다. 실패하면 원래 링크를 되돌려 둔다."""
    bak = link.with_name(link.name + ".cu-old")
    if os.path.lexists(bak):  # POSIX rename 은 있는 것을 덮는다 — 아무것도 덮지 않고 건너뛴다
        fix = (f"Rename-Item -LiteralPath '{bak}' -NewName '{bak.name}.bak'" if os.name == "nt"
               else f"mv '{bak}' '{bak}.bak'")
        print(f"건너뜀 — 옛 링크를 잠시 옮길 자리 {bak} 가 이미 있다. 확인해 옮긴 뒤 다시 실행: {fix}",
              file=sys.stderr)
        return False
    os.rename(link, bak)
    if not _make_link(link, target):
        try:
            os.rename(bak, link)
        except OSError as e:
            fix = (f"Rename-Item -LiteralPath '{bak}' -NewName '{link.name}'" if os.name == "nt"
                   else f"mv '{bak}' '{link}'")
            print(f"원래 링크를 되돌리지 못함 ({e}) — 옛 링크가 {bak} 에 남아 있다. 직접 실행: {fix}",
                  file=sys.stderr)
        return False
    try:
        _remove_link(bak)
    except OSError as e:
        print(f"옛 링크를 지우지 못함: {bak} ({e})", file=sys.stderr)
    return True


def relink_stale():
    """옛 판을 가리키는 스킬 링크를 설치된 판으로 다시 건다 → 0 전부 성공 / 1 하나라도 실패."""
    failed = 0
    for link, new, skip in _stale_links():
        try:
            if skip:
                print(f"건너뜀 — {skip}: {link} (링크 그대로)")
            elif new is None:
                _remove_link(link)
                print(f"링크 걷어 냄 (새 판에 그 경로 없음): {link}")
            elif _relink(link, new):
                print(f"링크 재지정: {link} -> {new}")
            else:
                failed += 1
                print(f"링크 재지정 실패 — 원래 링크를 그대로 둠: {link} (새 대상 {new})",
                      file=sys.stderr)
        except OSError as e:
            failed += 1
            print(f"링크 처리 실패: {link} ({e})", file=sys.stderr)
    return 1 if failed else 0


def scan_links():
    found = _stale_links()
    stale = [s for s in found if not s[2]]  # 새 판 폴더가 없어 건너뛸 것은 고칠 대상이 아니다
    if not stale:
        return [], None
    gone = sum(1 for _, new, _skip in stale if new is None)
    return [{
        "id": "links:__stale__",
        "kind": "links",
        "source": "links",
        "name": "옛 판을 가리키는 스킬 링크",
        "installed": None,
        "latest": None,
        "needs_update": True,
        "risk": "auto",
        "hold_reason": None,
        "upgrade_cmd": "cu.sh upgrade links:__stale__",
        "can_auto": True,
        "note": f"옛 판 링크 {len(stale)}개 (새 판에 경로가 없어 걷어 낼 것 {gone}개, "
                f"새 판 폴더가 없어 건너뛸 것 {len(found) - len(stale)}개)",
    }], None


# ---------- CLI scanner (special-path only) ----------

def scan_claude():
    rc, out, _ = run(["claude", "--version"])
    if rc != 0 or not out:
        return None
    installed = out.split()[0]
    return {
        "id": "cli:claude",
        "kind": "cli",
        "source": "cli",
        "name": "Claude Code",
        "installed": installed,
        "latest": github_latest_tag("anthropics/claude-code"),
        "upgrade_cmd": "claude update",
        "can_auto": True,
        "note": "전용 `claude update` 경로 — npm generic 재설치로 대체 금지 (자기 자신 실행 중)",
    }


# ---------- Plugin scanner ----------

def _marketplace_remote_url(marketplace):
    """마켓플레이스 원격 URL. 클론의 git origin → known_marketplaces.json 순.
    (공식 마켓플레이스 클론은 .git 없이 배포되므로 레지스트리 폴백이 필수)"""
    mp_root = PLUGINS_DIR / "marketplaces" / marketplace
    if mp_root.exists():
        rc, url, _ = run(["git", "-C", str(mp_root), "remote", "get-url", "origin"])
        if rc == 0 and url:
            return url
    km = PLUGINS_DIR / "known_marketplaces.json"
    if km.exists():
        try:
            src = (json.loads(km.read_text(encoding="utf-8"))
                   .get(marketplace) or {}).get("source") or {}
        except Exception:
            return None
        if src.get("url"):
            return src["url"]
        if src.get("repo"):
            return f"https://github.com/{src['repo']}.git"
    return None


def _marketplace_origin_head(marketplace):
    """Return short SHA of marketplace remote HEAD, or None."""
    url = _marketplace_remote_url(marketplace)
    if not url:
        return None
    rc, out, _ = run(["git", "ls-remote", url, "HEAD"])
    if rc != 0 or not out:
        return None
    sha = out.split()[0]
    return sha[:12] if sha else None


def _marketplace_latest(name, marketplace, installed):
    """Look up latest version of plugin <name> in marketplace <marketplace>.

    Resolution order (설계 3):
      1. plugin.version in marketplace manifest
      2. version in marketplaces/<mp>/<source>/.claude-plugin/plugin.json
         (source가 './plugin' 같은 로컬 상대경로인 마켓플레이스 — 오탐의 근본 수정)
      3. plugin.source.ref (github source pinned to a tag)
      4. marketplace remote HEAD short SHA — 설치본도 SHA일 때만 (semver↔SHA 비교 금지)
      5. None — 추측하지 않는다
    """
    mp_root = PLUGINS_DIR / "marketplaces" / marketplace
    if not mp_root.exists():
        return None
    entry = None
    for mf in (mp_root / ".claude-plugin" / "marketplace.json", mp_root / "marketplace.json"):
        if not mf.exists():
            continue
        try:
            data = json.loads(mf.read_text(encoding="utf-8"))
        except Exception:
            continue
        plugins = data.get("plugins")
        if isinstance(plugins, list):
            entry = next((p for p in plugins if p.get("name") == name), None)
        elif isinstance(plugins, dict):
            entry = plugins.get(name)
        if entry:
            break
    if entry:
        ver = entry.get("version")
        if ver:
            return _strip_v(ver)
        src = entry.get("source")
        if isinstance(src, str) and src.startswith("."):
            pj = mp_root / src / ".claude-plugin" / "plugin.json"
            if pj.exists():
                try:
                    ver = json.loads(pj.read_text(encoding="utf-8")).get("version")
                    if ver:
                        return _strip_v(ver)
                except Exception:
                    pass
        if isinstance(src, dict):
            ref = src.get("ref")
            if ref:
                return _strip_v(ref)
        ref = entry.get("ref")
        if ref:
            return _strip_v(ref)
    if _version_form(installed) == "sha":
        return _marketplace_origin_head(marketplace)
    return None


def refresh_marketplaces():
    """등록된 마켓마다 원격에서 갱신 → (실패한 마켓 이름 집합, source_errors 항목).

    PC 에 받아 둔 옛 사본과 비교하면 「최신」이 거짓이 된다(12-05 실측: 마켓 8곳
    뒤처짐). 마켓별 성공 여부가 있어야 실패한 마켓만 「확인 못 함」으로 둘 수 있어
    한 번에 전부가 아니라 하나씩 `--json` 으로 부른다.
    """
    try:
        names = list(json.loads(
            (PLUGINS_DIR / "known_marketplaces.json").read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return set(), []
    failed, errors = set(), []
    flag = ["--json"]
    for name in names:
        rc, out, err = run(["claude", "plugin", "marketplace", "update", name] + flag,
                           timeout=60)
        if flag and rc != 0 and "unknown option '--json'" in (err + out):
            # 옛 Claude Code(12-05 2.1.280)엔 --json 이 없다 — 종료코드로만 판정
            flag = []
            rc, out, err = run(["claude", "plugin", "marketplace", "update", name], timeout=60)
        try:
            res = json.loads(out.splitlines()[-1]) if out else {}
        except ValueError:
            res = {}
        if not isinstance(res, dict):
            res = {}
        if rc == 0 and res.get("outcome", "ok") == "ok":
            continue
        failed.add(name)
        errors.append({"source": f"marketplace:{name}",
                       "error": (res.get("message") or err or out or f"exit {rc}")[:160]})
    return failed, errors


def scan_plugins(failed_markets=()):
    """설치된 플러그인. 범위(user·project·local) 항목이 여럿이면 범위마다 낸다.
    갱신에 실패한 마켓의 플러그인은 옛 목록으로 판정하지 않는다 (latest None)."""
    reg = PLUGINS_DIR / "installed_plugins.json"
    if not reg.exists():
        return []
    try:
        data = json.loads(reg.read_text(encoding="utf-8"))
    except Exception:
        return []
    out = []
    for full_name, entries in (data.get("plugins") or {}).items():
        if not entries:
            continue
        if "@" in full_name:
            name, marketplace = full_name.split("@", 1)
        else:
            name, marketplace = full_name, ""
        multi = len(entries) > 1  # 하나뿐이면 예전 id 그대로 (하위 호환)
        for entry in entries:
            installed = entry.get("version") or "?"
            # 레지스트리가 버전을 모르는 플러그인(context7·playwright)은 커밋 SHA가
            # 곧 설치 버전 — SHA 대 SHA 비교가 성립하도록 대체한다.
            if installed == "unknown":
                installed = entry.get("gitCommitSha") or "?"
            latest = (_marketplace_latest(name, marketplace, installed)
                      if marketplace and marketplace not in failed_markets else None)
            # claude-plugins-official uses git SHAs; truncate for display parity
            if installed and len(installed) > 12 and all(c in "0123456789abcdef" for c in installed):
                installed = installed[:12]
            if latest and len(latest) > 12 and all(c in "0123456789abcdef" for c in latest):
                latest = latest[:12]
            is_lens = (name == "lens")
            scope = entry.get("scope")
            # project·local 범위는 프로젝트마다 따로 설치된다 — 프로젝트 경로까지 넣어 id 를 가른다
            tag = (f"{scope}:{entry.get('projectPath') or ''}"
                   if scope in ("project", "local") else scope)
            out.append({
                "id": f"plugin:{full_name}#{tag}" if multi else f"plugin:{full_name}",
                "kind": "plugin",
                "source": "plugin",
                "name": f"{full_name} ({tag})" if multi else full_name,
                "installed": _strip_v(installed) or installed,
                "latest": latest,
                "upgrade_cmd": (
                    f"claude plugin update {full_name}" + (f" --scope {scope}" if multi else "")
                    if not is_lens else
                    "/lens-upgrade (위임)"
                ),
                "can_auto": True,
                "note": "lens 자체는 /lens-upgrade 스크립트로 위임" if is_lens else None,
            })
    return out


# ---------- Aggregate ----------

def _scanners():
    """(소스, 스캐너) — 호출 시점에 이름을 풀어 짝 항목 조회와 cmd_scan 이 같은 목록을 쓴다."""
    return (
        ("skillrepo", scan_skillrepo),
        ("uv", scan_uv),
        ("skillcopy", scan_skillcopy),
        ("links", scan_links),
        ("winget", scan_winget),
        ("npm", scan_npm_global),
        ("vscode", scan_vscode_ext),
        ("pip", scan_pip_global),
        ("brew", scan_brew),
    )


def _classify_items(items):
    """needs_update · risk 를 채운다. 스캐너가 미리 채운 값은 그대로 둔다."""
    # 승격 판정은 winget 항목이 있을 때만, --scope user 조회는 비승격일 때만 (P6)
    winget_present = any(i["source"] == "winget" for i in items)
    elevated = _is_elevated() if winget_present else True
    user_scope_ids = _winget_user_scope_ids() if (winget_present and not elevated) else set()
    for i in items:
        if "needs_update" not in i:  # skillrepo·skillcopy·links 는 git 판정으로 미리 채운다
            i["needs_update"] = compare_versions(i.get("installed"), i.get("latest"))
        if "risk" not in i:  # pip 집계행은 스캐너가 건수 포함 사유를 미리 채운다 (P4)
            pkg = i["id"].split(":", 1)[1]
            i["risk"], i["hold_reason"] = classify_risk(
                i["source"], pkg, i.get("installed"), i.get("latest"),
                elevated, user_scope_ids)
    return items


def cmd_scan(write_snapshot=False):
    items = []
    source_errors = []
    sources_skipped = []
    # cli-special: 전용 업데이트 경로가 있는 것만 (claude / lens 플러그인)
    it = scan_claude()
    if it:
        items.append(it)
    # 마켓을 원격에서 먼저 갱신해야 플러그인 비교가 진짜 최신판 기준이 된다
    failed_markets, market_errors = refresh_marketplaces()
    source_errors.extend(market_errors)
    items.extend(scan_plugins(failed_markets))
    # 도구가 PATH 에 없으면 스캐너는 (빈 목록, None) 을 돌려준다 — 즉 **오류도
    # 아니고 항목도 없다**. 그러면 그 소스는 리포트에서 통째로 사라지고 사용자는
    # "검사했는데 올릴 게 없다" 로 읽는다. 실측(2026-09-20): 비로그인 셸의 두 macOS
    # 머신에서 brew 가 PATH 에 없어 brew 패키지가 한 건도 집계되지 않았는데
    # source_errors 는 0 이었다. 검사하지 않은 것과 검사해서 깨끗한 것은 다르다.
    for src_name, fn in _scanners():
        got, err = fn()
        items.extend(got)
        if err:
            source_errors.append({"source": src_name, "error": err})
            continue
        if got:
            continue
        if not _source_applies_here(src_name):
            continue  # 플랫폼에 없는 게 당연한 소스 — 말할 것 없음
        tool = _source_tool(src_name)
        missing = (not _find_code()) if src_name == "vscode" else (
            bool(tool) and not shutil.which(tool))
        if missing:
            sources_skipped.append({
                "source": src_name,
                "reason": "%s 를 PATH 에서 찾지 못했다 — 이 소스는 검사되지 않았다"
                          % (tool or "code"),
            })
    items = _classify_items(dedup_items(items))
    # 출력 순서 = 실행 순서. 같은 소스 안은 스캐너 순서 그대로 (안정 정렬)
    items.sort(key=lambda i: SOURCE_ORDER.index(i["source"])
               if i["source"] in SOURCE_ORDER else len(SOURCE_ORDER))
    payload = json.dumps({"items": items, "source_errors": source_errors,
                          "sources_skipped": sources_skipped},
                         indent=2, ensure_ascii=False)
    # 사전 스냅샷 — 무확인 실행 후 "무엇이 어떤 버전에서 갔는지" 사후 재구성용 (T5).
    # **명시 요청(`scan --snapshot`)일 때만 쓴다.** 모든 스캔이 같은 경로에 쓰면
    # 실행 후 필수 재스캔이 업그레이드 전 상태를 덮어써서, 정작 필요한 시점에
    # before/after 대조가 불가능해진다.
    if write_snapshot:
        try:
            SNAPSHOT_PATH.parent.mkdir(parents=True, exist_ok=True)
            SNAPSHOT_PATH.write_text(payload, encoding="utf-8")
            _run_log_path().write_text("[]", encoding="utf-8")  # 이번 실행의 올리기 기록을 새로 시작
        except OSError as e:
            # 경고만 내고 성공으로 끝내면, 감사 기록 없이 무확인 업그레이드가
            # 진행된다 — 정작 "무엇이 올라갔나"를 물어야 할 때 답할 수 없다.
            # 명시 요청된 스냅샷이 실패하면 실패로 끝낸다.
            print(f"cu: 스냅샷 저장 실패 ({e}) — 사전 기록 없이 업그레이드하면 "
                  "사후 대조가 불가능합니다", file=sys.stderr)
            return 1
    print(payload)
    return 0


def cmd_report(after_path):
    """사전 스냅샷(scan --snapshot)과 재스캔 JSON 을 맞대어
    {upgraded, failed, held, unchanged} 를 낸다 — 각 원소 id·before·after·reason."""
    try:
        before = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))["items"]
        rescan = json.loads(Path(after_path).read_text(encoding="utf-8"))
        after = {i["id"]: i for i in rescan["items"]}
    except (OSError, ValueError, KeyError) as e:
        print(f"cu: report 입력을 읽지 못함 ({e})", file=sys.stderr)
        return 1
    # 재스캔에서 검사하지 못한 소스 — 그 소스의 항목이 안 보이는 것은 「올라감」이 아니다
    unchecked = {e.get("source") for e in
                 (rescan.get("source_errors") or []) + (rescan.get("sources_skipped") or [])}
    runs = {}  # id → 이번 실행에서 마지막 올리기 종료 코드 (cmd_upgrade 가 남긴 기록)
    try:
        for e in json.loads(_run_log_path().read_text(encoding="utf-8")):
            runs[e["id"]] = e["rc"]
    except (OSError, ValueError, KeyError, TypeError):
        pass
    out = {"upgraded": [], "failed": [], "held": [], "unchanged": []}
    for b in before:
        a = after.get(b["id"])
        row = {"id": b["id"], "before": b.get("installed"),
               "after": a.get("installed") if a else None, "reason": None}
        was_stale = b.get("needs_update") is True
        rc = runs.get(b["id"])
        # 낡은 것만 보이는 항목이 검사한 소스의 목록에서 빠졌다 = 올라갔다
        gone = a is None and b.get("source") not in unchecked and (
            b.get("source") in OUTDATED_ONLY_SOURCES or b["id"] == "links:__stale__")
        if rc == 3:  # 실행 순간 보류 사유로 거부됨 — 오류가 아니다
            key, row["reason"] = "held", "실행 순간 보류됨(rc=3)"
        elif rc not in (None, 0):  # 재스캔이 최신으로 보여도 올리기 명령이 실패했으면 실패다
            key, row["reason"] = "failed", f"올리기 명령이 실패함(rc={rc})"
        elif rc == 0 and a is not None and a.get("needs_update") is True:
            # 위험도와 무관하게 — 명령은 성공했다는데 재스캔이 아직 낡았다고 하면 실패다
            key, row["reason"] = "failed", "올렸지만 재스캔에서 여전히 낡음"
        elif rc == 0 and b.get("aggregate"):
            # 묶음 항목(VS Code 확장)은 재스캔에서도 늘 판정 불가 — 명령 성공이 곧 결과다
            key, row["reason"] = "upgraded", "묶음 갱신 명령 성공"
        elif rc == 0 and a is not None and a.get("needs_update") is None:
            # 위험도와 무관하게 — 올렸는데 결과를 확인할 수 없으면 「올라감」이라 하지 않는다
            key, row["reason"] = "failed", "올렸지만 재스캔에서 판정하지 못함"
        elif was_stale and a is not None and a.get("needs_update") is False:
            # 위험도와 무관하게 — /cu all 로 hold 를 올렸으면 그것도 올라간 것이다
            key, row["reason"] = "upgraded", "재스캔에서 최신"
        elif was_stale and gone and rc == 0:  # 이번 실행에서 올린 기록이 있을 때만
            key, row["after"] = "upgraded", b.get("latest")
            row["reason"] = "재스캔 목록에서 빠짐 (낡은 것만 보이는 항목)"
        elif was_stale and gone:
            key, row["reason"] = "unchanged", "목록에서 사라짐 — 이번 실행에서 올리지 않음"
        elif b.get("risk") in ("hold", "never"):
            key, row["reason"] = "held", b.get("hold_reason")
        elif not was_stale:
            key = "unchanged"
        elif a is None and b.get("source") in unchecked:
            key, row["reason"] = "failed", "재스캔에서 그 소스를 검사하지 못함"
        elif a is not None and a.get("needs_update") is True:
            key, row["reason"] = "failed", "재스캔에서도 낡음"
        else:  # 재스캔에서 판정 못 함(needs_update None) · 목록에서 사라짐 — 「그대로」라 하지 않는다
            key, row["reason"] = "failed", "재스캔에서 판정하지 못함"
        out[key].append(row)
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


# ---------- Upgrade dispatch ----------

def _upgrade_claude():
    claude = _resolve("claude")
    print(f">>> {claude} update")
    # 하위 프로그램의 종료 코드는 0/1 로 — 3(보류)·2(모르는 id)는 cu 가 정한 뜻이다
    return 0 if subprocess.call([claude, "update"]) == 0 else 1


def _upgrade_lens():
    # Find the active lens install path from installed_plugins.json
    reg = PLUGINS_DIR / "installed_plugins.json"
    if not reg.exists():
        print("ERR: installed_plugins.json missing", file=sys.stderr)
        return 1
    data = json.loads(reg.read_text(encoding="utf-8"))
    entries = (data.get("plugins") or {}).get("lens@CreetaCorp") or []
    if not entries:
        print("ERR: lens@CreetaCorp not installed", file=sys.stderr)
        return 1
    install_path = Path(entries[0].get("installPath", ""))
    script = install_path / "scripts" / "upgrade.sh"
    if not script.exists():
        # fall back to repo-local copy (dev mode)
        repo_script = Path(__file__).resolve().parent / "upgrade.sh"
        if repo_script.exists():
            script = repo_script
        else:
            print(f"ERR: upgrade.sh not found at {script}", file=sys.stderr)
            return 1
    print(f">>> bash {script} --yes")
    return 0 if subprocess.call(["bash", str(script), "--yes"]) == 0 else 1


def _plugin_scope_info(full_name, scope=None, project_path=None):
    """Return (scope, project_path) for an installed plugin from the registry.

    `claude plugin update` defaults to --scope user; plugins installed at
    local/project scope fail with "not installed at scope user" unless the
    actual scope is passed. local/project scopes also resolve by cwd, so we
    return the projectPath to run the update from.

    `scope`/`project_path` (from an id like plugin:x@m#project:<path>) pick that entry.
    """
    reg = PLUGINS_DIR / "installed_plugins.json"
    if not reg.exists():
        return None, None
    try:
        data = json.loads(reg.read_text(encoding="utf-8"))
    except Exception:
        return None, None
    entries = (data.get("plugins") or {}).get(full_name) or []
    if scope:
        # 기록에 그 범위가 없어도 요청한 범위로 부른다 — user 범위로 새지 않게
        e = next((x for x in entries if x.get("scope") == scope
                  and (project_path is None or x.get("projectPath") == project_path)),
                 {"scope": scope, "projectPath": project_path})
        return e.get("scope"), e.get("projectPath")
    if not entries:
        return None, None
    e = entries[0]
    return e.get("scope"), e.get("projectPath")


def _upgrade_plugin_generic(full_name, scope=None, project_path=None):
    claude = _resolve("claude")
    scope, project_path = _plugin_scope_info(full_name, scope, project_path)
    cmd = [claude, "plugin", "update", full_name]
    if scope:
        cmd += ["--scope", scope]
    # local/project scopes resolve by cwd → run from the plugin's project dir
    cwd = None
    if scope in ("local", "project"):
        if not project_path or not Path(project_path).is_dir():
            # 현재 폴더에서 돌리면 엉뚱한 프로젝트(또는 user 범위)를 올린다
            print(f"보류 — 프로젝트 경로가 없음: {project_path} ({full_name}, {scope} 범위)")
            return 1
        cwd = project_path
    print(">>> " + " ".join(cmd) + (f"   (cwd={cwd})" if cwd else ""))
    return 0 if subprocess.call(cmd, cwd=cwd) == 0 else 1


def _upgrade_winget(pkg_id):
    winget = _resolve("winget")
    args = [
        winget, "upgrade", "--id", pkg_id,
        "--silent",
        "--accept-source-agreements",
        "--accept-package-agreements",
        "--disable-interactivity",
    ]
    # 상한 가드 — `--disable-interactivity` 는 winget 내부 프롬프트만 막고 OS 의
    # UAC 대화상자는 못 막는다. /cu all 로 머신 스코프 항목을 올리다 권한 상승
    # 창이 뜨면 여기서 무한 대기한다(R2 잔여 경로). 죽이고 안내로 넘긴다.
    #
    # 재시도 1회 — winget 은 설정된 소스 중 하나(예: msstore)가 일시적으로
    # 죽어도 명령 전체를 실패시킨다. 실측: `0x8a15003b Rest API internal error`
    # 로 5건이 전부 exit 59 였고, 같은 명령을 한 번 더 돌리자 통과했다. 한 번의
    # 일시 장애로 그날의 자동 갱신이 통째로 날아가지 않게 한다.
    for attempt in (1, 2):
        print(">>> " + " ".join(args) + (f"   (재시도 {attempt})" if attempt > 1 else ""))
        try:
            rc = subprocess.call(args, timeout=600)
        except subprocess.TimeoutExpired:
            print(f"winget 업그레이드가 600초를 넘겨 중단했습니다 ({pkg_id}) — "
                  "UAC 권한 상승 대기로 보입니다. 관리자 셸에서 직접 실행하세요.",
                  file=sys.stderr)
            return 1
        # 종료코드 규약(0/1/2/3)을 지킨다 — winget 의 원시 코드를 그대로 넘기면
        # 호출자가 해석할 수 없는 값(43, 59 …)이 새어 나간다. 원시 코드는 진단용
        # 으로 출력하고, 반환은 규약 값으로 사상한다.
        if rc == 0:
            return 0
        if _winget_nothing_to_do(rc):
            print(f"winget: 올릴 것 없음 (winget rc={rc})")
            return 0
        if attempt == 2:
            print(f"winget 업그레이드 실패 ({pkg_id}, winget rc={rc})", file=sys.stderr)
            return 1
        print(f"winget exit {rc} — 소스 일시 장애 가능. 한 번 재시도합니다.",
              file=sys.stderr)


def parse_npm_blocked_scripts(text):
    """npm 의 「install scripts not yet covered by allowScripts」 경고 → 막힌 패키지 이름."""
    names = []
    for m in re.finditer(r"allow-scripts\s+(@?[^@\s]+)@\S+\s+\(", text or "", re.I):
        if m.group(1) not in names:
            names.append(m.group(1))
    return names


def _npm_bin_works(pkg):
    """방금 설치한 실행 파일(npm prefix -g 아래)을 --version 으로 돌려 본다.
    PATH 의 같은 이름은 다른 설치일 수 있어 쓰지 않는다."""
    rc, root, _ = run(["npm", "root", "-g"])
    rc2, prefix, _ = run(["npm", "prefix", "-g"])
    if rc != 0 or not root or rc2 != 0 or not prefix:
        return False
    try:
        bins = json.loads((Path(root) / pkg / "package.json").read_text(encoding="utf-8")).get("bin")
    except (OSError, ValueError):
        return False
    short = pkg.rsplit("/", 1)[-1]
    names = [short] if isinstance(bins, str) else list(bins or {})
    if not names:
        return False
    name = short if short in names else names[0]
    exe = Path(prefix) / f"{name}.cmd" if os.name == "nt" else Path(prefix) / "bin" / name
    if not exe.is_file():
        return False
    return run([str(exe), "--version"], timeout=30, stdin=subprocess.DEVNULL)[0] == 0


def _upgrade_npm(pkg):
    npm = _resolve("npm")
    print(f">>> {npm} install -g {pkg}@latest")
    p = subprocess.run([npm, "install", "-g", f"{pkg}@latest"], capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    sys.stdout.write(p.stdout or "")
    sys.stderr.write(p.stderr or "")
    if p.returncode != 0:
        return 1
    # 전역 설치는 설치 스크립트가 기본으로 막힌다 — npm 의 보안 기본값이라 자동 허용은
    # 하지 않는다. 막힌 뒤에도 실행 파일이 돌면 경고만, 안 돌면 허용 명령을 알린다.
    blocked = parse_npm_blocked_scripts((p.stdout or "") + "\n" + (p.stderr or ""))
    if not blocked:
        return 0
    if _npm_bin_works(pkg):
        print(f"경고: 설치 스크립트가 막힌 패키지({', '.join(blocked)})가 있지만 "
              f"{pkg} 실행 파일은 동작합니다 (allow-scripts 미허용 그대로).")
        return 0
    print(f"실패: 설치 스크립트가 막혀 {pkg} 실행 파일이 돌지 않습니다. 직접 판단해 실행하세요:")
    print(f"npm install -g --allow-scripts={','.join(blocked)} {pkg}")
    return 1


def _upgrade_vscode_all():
    code = _find_code()
    if not code:
        print("ERR: code CLI not found", file=sys.stderr)
        return 1
    _, before, _ = run([code, "--list-extensions", "--show-versions"])
    print(f">>> {code} --update-extensions")
    rc = subprocess.call([code, "--update-extensions"])
    _, after, _ = run([code, "--list-extensions", "--show-versions"])
    changed = sorted(set(after.splitlines()) - set(before.splitlines()))
    if changed:
        print("업데이트된 확장:")
        for line in changed:
            print(f"  {line}")
    else:
        print("변경된 확장 없음 (diff 0건)")
    return 0 if rc == 0 else 1


def _upgrade_brew(name):
    brew = _resolve("brew")
    print(f">>> {brew} upgrade {name}")
    return 0 if subprocess.call([brew, "upgrade", name]) == 0 else 1


def _pull_ff(repo):
    """fast-forward 당기기 (호출 전에 _repo_state 가 fetch 해 둔다).

    판정한 @{u} 의 sha 를 한 번 읽어 고정하고, 그 sha 로 겹침을 검사하고, 그 sha 만 들인다 —
    pull 처럼 다시 받으면 검사하지 않은 커밋이 섞인다. 들어올 변경이 무시된 로컬 파일을
    덮으면 당기지 않는다(3): git 은 무시된 파일을 버려도 되는 것으로 보고 말없이 덮어쓴다."""
    rc, up, _ = run(["git", "-C", str(repo), "rev-parse", "--verify", "-q", "@{u}^{commit}"])
    if rc != 0 or not up:
        return _refuse("추적 가지 없음", repo, f'git -C "{repo}" pull --ff-only')
    _, incoming, _ = run(["git", "-C", str(repo), "diff", "--name-only", "-z", "HEAD", up])
    _, ignored, _ = run(["git", "-C", str(repo), "ls-files", "-z", "--others", "--ignored",
                         "--exclude-standard"])
    hit = sorted((set(incoming.split("\0")) & set(ignored.split("\0"))) - {""})
    if hit:
        return _refuse(f"들어올 변경이 무시된 로컬 파일을 덮음: {hit[0]}", repo,
                       f'git -C "{repo}" merge --ff-only {up}  # 그 파일을 옮겨 둔 뒤')
    print(f">>> git -C {repo} merge --ff-only {up}")
    return 0 if subprocess.call(["git", "-C", str(repo), "merge", "--ff-only", up]) == 0 else 1


# 실행 순간 재확인에서 일시 장애(받기 실패 등)는 오류(1), 그 밖의 보류 사유는 거부(3)
_TRANSIENT_HOLDS = ("원격에서 받지 못함", "git 상태를 읽지 못함", "원본을 받지 못함",
                    "원본 기본 가지를 확인하지 못함",
                    "짝 올리기 실패", "짝 판이 올라간 것을 확인하지 못함", "짝 소스를 검사하지 못함")


def _refuse(why, target, cmd):
    """보류 사유로 실행하지 않음 → 3(자동 실행하지 않음, 명령을 출력함). 일시 장애면 1."""
    print(f"보류 — {why}: {target} (건드리지 않았다)")
    print(f"  정리한 뒤 직접 실행: {cmd}")
    return 1 if why.startswith(_TRANSIENT_HOLDS) else 3


def _upgrade_skillrepo(repo):
    """당기기 직전에 저장소 상태를 다시 본다 (실행 경계) — 스캔 뒤에 바뀌었을 수 있다.
    수정 중 · 앞섬 · 분리된 HEAD · 추적 가지 없음 · 받기 실패면 당기지 않는다."""
    risk, needs, reason = _repo_state(repo)[:3]
    if risk != "auto":
        return _refuse(reason, repo, f'git -C "{repo}" pull --ff-only')
    if not needs:
        print(f"이미 최신: {repo}")
        return 0
    return _pull_ff(repo)


def _upgrade_uv(tool):
    uv = _resolve("uv")
    print(f">>> {uv} tool upgrade {tool}")
    return 0 if subprocess.call([uv, "tool", "upgrade", tool]) == 0 else 1


def _npm_installed(pkg):
    _, out, _ = run(["npm", "ls", "-g", "--depth=0", "--json", pkg])
    try:
        return pkg in (json.loads(out or "{}").get("dependencies") or {})
    except (ValueError, AttributeError):
        return False


def _pair_ready(pair_id):
    """짝 항목을 먼저 맞춘다 → None(사본을 바꿔도 됨) 또는 멈춘 사유.

    짝은 스캔 항목 id 로만 푼다 — 표시 파일의 문자열을 명령으로 실행하지 않는다.
    올리기는 cmd_upgrade 를 거쳐 never 거부 경계를 그대로 지나고, 재스캔으로 짝이
    실제로 최신이 된 것을 확인한 뒤에만 사본을 바꾼다.
    """
    # 중복 제거로 일반 스캔에서 빠지는 id(예: claude 의 npm 판)는 전용 항목으로만 올린다
    special = next((s for s, generic in SPECIAL_DEDUP.items() if pair_id in generic), None)
    if special:
        return f"짝은 전용 항목 id 로 지정: {special}"
    src = pair_id.partition(":")[0]
    # cli·plugin 은 _scanners 밖(cmd_scan 이 따로 부름) — 위 안내가 가리키는 cli:claude 도 찾아야 한다
    extra = {"cli": lambda: ([x for x in [scan_claude()] if x], None),
             "plugin": lambda: (scan_plugins(), None)}
    scan = extra.get(src) or (dict(_scanners()).get(src) if src != "skillcopy" else None)
    if scan is None:
        return "짝 항목을 찾지 못함"
    tool = _source_tool(src)
    if tool and not shutil.which(tool):  # 검사하지 못한 소스를 「최신」으로 읽지 않는다
        return f"짝 소스를 검사하지 못함 ({tool} 없음)"

    def find():
        got, err = scan()
        if err:
            return None, err
        return next((i for i in _classify_items(got) if i["id"] == pair_id), None), None

    def absent():
        # 낡은 것만 보이는 소스에서 안 보이는 것은 「최신」일 수도 「설치 안 됨」일 수도 있다
        if src == "npm":
            pkg = pair_id.partition(":")[2]
            if not _npm_installed(pkg):
                return "짝이 설치되어 있지 않음"
            # 설치돼 있어도 설치 스크립트가 막혀 돌지 않을 수 있다 — A7 과 같은 실행 확인
            return None if _npm_bin_works(pkg) else "짝이 실행되지 않음"
        return "짝 판을 확인하지 못함" if src in OUTDATED_ONLY_SOURCES else "짝 항목을 찾지 못함"

    it, err = find()
    if err:
        return f"짝 소스를 검사하지 못함 ({err})"
    if it is None:
        return absent()
    if it["needs_update"] is False:
        return None
    if it["needs_update"] is None:
        return "짝 판을 확인하지 못함"
    if never_reason(pair_id) or it["risk"] != "auto":
        return "짝이 보류·제외 등급"
    print(f">>> 짝 먼저: {pair_id}")
    if cmd_upgrade(pair_id) != 0:
        return "짝 올리기 실패"
    it, err = find()
    if err:
        return "짝 판이 올라간 것을 확인하지 못함"
    if it is None:  # 올린 뒤 목록에서 빠졌어도 설치를 다시 확인한다
        return absent()
    return None if it["needs_update"] is False else "짝 판이 올라간 것을 확인하지 못함"


def _replace_bytes(dst, data, mode=None):
    """같은 폴더의 새 임시 파일(겹치지 않는 이름, O_EXCL)에 쓰고 권한을 맞춘 뒤 os.replace 로
    바꿔치기 — 하드링크로 묶인 밖 파일은 바뀌지 않고(연결이 끊긴다), 중간에 끊겨도 반쯤 쓴
    파일이 남지 않는다. 실패하면 그 임시 파일만 지운다."""
    fd, tmp = tempfile.mkstemp(dir=str(dst.parent), prefix=".cu-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        if mode is not None:
            os.chmod(tmp, mode)
        os.replace(tmp, dst)
    except BaseException:  # Ctrl-C 로 끊겨도 임시 파일을 남기지 않는다
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def _skillcopy_apply(copy_dir, chk):
    """원본 HEAD 의 파일을 사본에 바이트 그대로 쓰고, 맨 마지막에 표시의 synced 를 올린다.

    쓰기 직전에 계획을 다시 검사해 하나라도 걸리면 아무것도 쓰지 않는다. 쓰다가 실패하면
    새로 만든 파일·폴더는 지우고 덮어쓴 파일은 미리 읽어 둔 바이트로 되돌린다.
    원본에서 사라진 파일은 지우지 않는다 — 사본에만 있는 자료가 지워지지 않게.
    """
    cache, new, mk = chk["cache"], chk["new"], chk["marker"]
    plan, why = _skillcopy_plan(copy_dir, cache, mk["synced"], new, mk["path"])
    if why:
        return _refuse(why, copy_dir, f'cu.sh upgrade "skillcopy:{copy_dir.as_posix()}"')
    blobs = {}
    for rel, oid, _mode, write in plan:
        if write:
            p = subprocess.run(["git", "-C", str(cache), "cat-file", "blob", oid], capture_output=True)
            if p.returncode != 0:
                print(f"원본 파일을 받지 못함: {rel} (사본을 건드리지 않았다)", file=sys.stderr)
                return 1
            blobs[rel] = p.stdout
    marker = copy_dir / UPSTREAM_MARKER
    # 최상위 synced 만 바꾼다 (키 순서 유지) — 정규식은 중첩된 같은 이름 키를 고칠 수 있다
    text = json.dumps(dict(mk, synced=new), indent=2, ensure_ascii=False) + "\n"
    undo, made = [], []  # (경로, 원래 바이트 또는 None, 원래 mode) · 새로 만든 폴더

    def keep(dst):
        if not _under(dst, copy_dir):  # 링크를 걸러 냈어도 쓰기 직전에 한 번 더
            raise OSError(f"사본 밖 경로: {dst}")
        undo.append((dst, dst.read_bytes(), dst.stat().st_mode) if dst.exists() else (dst, None, None))

    def perm(dst, exe):
        """새 파일에 줄 권한 — 원래 권한(없으면 umask 기본값)에 원본의 실행 비트. Windows 는 None."""
        if not _POSIX:
            return None
        if dst.exists():
            base = dst.stat().st_mode & 0o777
        else:
            umask = os.umask(0)
            os.umask(umask)
            base = 0o666 & ~umask
        return base | 0o111 if exe else base & ~0o111

    try:
        for rel, _oid, mode, write in plan:
            dst = copy_dir / rel
            exe = mode == "100755"
            # 실행 비트만 바뀐 파일도 제자리 chmod 대신 같은 바이트를 새 파일로 바꿔치기한다 —
            # 하드링크로 묶인 밖 파일의 권한까지 바뀌지 않게
            flip = _POSIX and not write and bool(dst.stat().st_mode & 0o100) != exe
            if not (write or flip):
                continue
            keep(dst)
            if write:
                for d in reversed(Path(rel).parents):  # 위에서 아래로 없는 폴더를 만든다
                    if not (copy_dir / d).exists():
                        (copy_dir / d).mkdir()
                        made.append(copy_dir / d)
            _replace_bytes(dst, blobs[rel] if write else dst.read_bytes(), perm(dst, exe))
        keep(marker)
        _replace_bytes(marker, text.encode("utf-8"), perm(marker, False))
        if json.loads(marker.read_bytes().decode("utf-8")).get("synced") != new:
            raise OSError("표시의 synced 갱신을 확인하지 못함")
    except BaseException as e:  # Ctrl-C 등으로 끊겨도 사본을 반쯤 바뀐 채로 두지 않는다
        for dst, data, mode in reversed(undo):
            try:
                if data is None:
                    if dst.exists():
                        dst.unlink()
                else:
                    _replace_bytes(dst, data, mode & 0o7777 if _POSIX else None)
            except BaseException as e2:  # 되돌리기는 끝까지 한다
                print(f"되돌리지 못한 파일: {dst} ({e2!r})", file=sys.stderr)
        for d in reversed(made):
            try:
                d.rmdir()
            except BaseException:  # 빈 새 폴더 정리도 끝까지
                pass
        if not isinstance(e, (OSError, ValueError)):
            print(f"사본 쓰기가 중단됨 — 바꾼 파일을 되돌렸다: {copy_dir}", file=sys.stderr)
            raise
        print(f"사본 쓰기 실패 ({e}) — 바꾼 파일을 되돌렸다: {copy_dir}")
        return 1
    written = sum(1 for p in plan if p[3])
    print(f"사본 갱신: 파일 {written}개 · synced {mk['synced'][:12]} -> {new[:12]} ({copy_dir})")
    cur = {p[0] for p in plan}
    gone = sorted(r for r in (_upstream_files(cache, mk["synced"], mk["path"]) or {}) if r not in cur)
    if gone:
        print(f"원본에서 사라진 파일 {len(gone)}개 — 사본에서 지우지 않았다: {', '.join(gone)}")
    return 0


def _upgrade_skillcopy(copy_dir):
    """복사본 스킬 갱신. 순서를 코드로 강제한다:
    ① 사본이 든 저장소를 먼저 당김 → ② 다시 판정 → ③ 손으로 고친 사본은 보류 →
    ④ 짝 항목 먼저 → ⑤ 원본으로 덮어쓰기."""
    _UPSTREAM_FETCHED.clear()
    copy_dir = Path(os.path.realpath(copy_dir))
    rerun = f'cu.sh upgrade "skillcopy:{copy_dir.as_posix()}"'
    rc, top, _ = run(["git", "-C", str(copy_dir), "rev-parse", "--show-toplevel"])
    if rc == 0 and top:
        # ① 다른 PC 가 이미 올린 갱신을 먼저 받는다. 뒤처졌는데 깨끗이 당길 수 없으면 멈춘다 —
        # 낡은 저장소 위에 쓰면 그 갱신과 부딪힌다. 추적 가지가 없는 로컬 저장소만 그대로 간다.
        risk, needs, reason = _repo_state(Path(top))[:3]
        sup = run(["git", "-C", top, "rev-parse", "--show-superproject-working-tree"])[1]
        if needs and sup:  # 상위 저장소가 고정한 판 — 여기서 당기면 그 고정이 깨진다
            return _refuse("사본이 하위 모듈 안에 있어 당기지 않음", copy_dir,
                           f'git -C "{sup}" submodule update --remote  # 상위 저장소에서 판단')
        if risk == "auto":
            pulled = _pull_ff(Path(top)) if needs else 0
            if pulled != 0:
                return pulled  # 3 = 거부(무시된 파일 보호), 1 = 실패
        elif reason != "추적 가지 없음":
            return _refuse(reason, f"사본이 든 저장소 {top}", f'git -C "{top}" pull --ff-only')
    chk = _skillcopy_check(copy_dir)  # ② ③
    if chk["needs_update"] is False:
        print(f"이미 최신: {copy_dir}")
        return 0
    if chk["risk"] != "auto":
        return _refuse(chk["hold_reason"], copy_dir, rerun)
    pair = chk["marker"].get("pairs")
    if pair:  # ④
        why = _pair_ready(pair)
        if why:
            return _refuse(f"{why} ({pair})", copy_dir, f'cu.sh upgrade "{pair}"  # 그 뒤 {rerun}')
        # 짝을 올리는 사이 표시가 바뀌었으면 처음 판정이 무효다 — 아무것도 쓰지 않는다
        try:
            now = json.loads((copy_dir / UPSTREAM_MARKER).read_bytes().decode("utf-8"))
        except (OSError, ValueError):
            now = None
        if now != chk["marker"]:  # 표시 전체를 맞댄다 — 짝 이름 등 어느 키가 바뀌어도 무효
            return _refuse("올리는 도중 원본 표시가 바뀜", copy_dir, rerun)
    return _skillcopy_apply(copy_dir, chk)  # ⑤


def cmd_upgrade(item_id):
    # never 등급은 여기서 무조건 거부한다. /cu all 이든 직접 호출이든 관계없다.
    reason = never_reason(item_id)
    if reason:
        print(f"거부 — never 등급: {reason}")
        print(f"  자동 갱신 대상이 아닙니다. 직접 판단해 실행하세요: {item_id}")
        return 3
    rc = _dispatch_upgrade(item_id)
    _log_run(item_id, rc)
    return rc


def _run_log_path():
    return SNAPSHOT_PATH.with_name("cu-last-run.json")


def _log_run(item_id, rc):
    """항목별 올리기 결과를 덧붙인다 — 재스캔에는 안 보이는 실패(npm 실행 확인 실패 등)를
    report 가 「올라감」으로 세지 않게. scan --snapshot 이 새로 시작한다."""
    path = _run_log_path()
    try:
        log = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    except (OSError, ValueError):
        log = []
    if not isinstance(log, list):
        log = []
    log.append({"id": item_id, "rc": rc,
                "at": datetime.datetime.now().astimezone().isoformat(timespec="seconds")})
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")
    except OSError as e:
        print(f"cu: 실행 기록 저장 실패 ({e}) — report 가 이 결과를 모른다", file=sys.stderr)


def _dispatch_upgrade(item_id):
    if item_id == "cli:claude":
        return _upgrade_claude()
    if item_id.startswith("plugin:"):
        full_name, _, tag = item_id[len("plugin:"):].partition("#")
        scope, _, project_path = tag.partition(":")  # #project:<경로> · #user
        if full_name == "lens@CreetaCorp":
            rc = _upgrade_lens()
        else:
            rc = _upgrade_plugin_generic(full_name, scope or None, project_path or None)
        # 옛 판을 가리키게 된 스킬 링크를 바로 새 판으로 — 실패를 묻지 않는다
        if rc == 0 and relink_stale() != 0:
            print(f"플러그인은 올렸지만 스킬 링크 재지정에 실패함 — 위 사유를 정리한 뒤: "
                  f"cu.sh upgrade links:__stale__ ({item_id})")
            rc = 1
        return rc
    source, _, rest = item_id.partition(":")
    if source == "skillrepo":
        return _upgrade_skillrepo(Path(rest))
    if source == "uv":
        return _upgrade_uv(rest)
    if source == "skillcopy":
        return _upgrade_skillcopy(Path(rest))
    if item_id == "links:__stale__":
        return relink_stale()
    if item_id.startswith("winget:"):
        return _upgrade_winget(item_id.split(":", 1)[1])
    if item_id.startswith("npm:"):
        return _upgrade_npm(item_id.split(":", 1)[1])
    if item_id == "vscode:__all__":
        return _upgrade_vscode_all()
    if item_id.startswith("brew:"):
        return _upgrade_brew(item_id.split(":", 1)[1])
    print(f"ERR: unknown id {item_id}", file=sys.stderr)
    return 2


# ---------- Entry ----------

def main():
    if len(sys.argv) < 2:
        print("usage: cu.py scan | cu.py upgrade <id> | cu.py report <after.json>", file=sys.stderr)
        return 1
    mode = sys.argv[1]
    if mode == "scan":
        return cmd_scan(write_snapshot="--snapshot" in sys.argv[2:])
    if mode == "upgrade":
        if len(sys.argv) < 3:
            print("usage: cu.py upgrade <id>", file=sys.stderr)
            return 1
        return cmd_upgrade(sys.argv[2])
    if mode == "report":
        if len(sys.argv) < 3:
            print("usage: cu.py report <after.json>", file=sys.stderr)
            return 1
        return cmd_report(sys.argv[2])
    print(f"unknown mode: {mode}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
