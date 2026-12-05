#!/usr/bin/env python3
"""
Lens /cu — multi-source scanner unit tests (no external deps, assert only).

Focus: the safety invariants from docs/tasks/2026-07-30-cu-multi-source-autoupdate.md
  1. parse_winget_upgrade — the winget table parser trusts only the `Id` column;
     the fixture is a REAL `winget upgrade --include-unknown` capture, not
     hand-typed (hand-typed fixtures pass while real output breaks parsing).
  2. compare_versions — semver vs SHA (or any shape mismatch) must resolve to
     None, never True. This is the root cause of the agentmemory/insane-search
     false positives documented in the plan.
  3. classify_risk / upgrade_targets — three-tier risk (auto/hold/never).
     `/cu all` must never include `never` items (Pre-mortem P1: typing "all"
     is not consent to a data-loss upgrade like PostgreSQL).
  4. dedup_items — cli:claude and npm:@anthropic-ai/claude-code must not both
     appear (same tool, two sources).

Run: python scripts/cu.test.py  → prints results, exit 0 iff all pass.

NOTE: at the time this file was written, scripts/cu.py did not yet implement
these functions (a parallel worker was building them). Failures here are
expected until that work lands — that is the point of writing tests first.
"""

import importlib.util
import pathlib
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

SCRIPT_DIR = pathlib.Path(__file__).parent
FIXTURE_DIR = SCRIPT_DIR.parent / "tests" / "fixtures"

try:
    spec = importlib.util.spec_from_file_location("cu", SCRIPT_DIR / "cu.py")
    cu = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cu)
except Exception as e:
    print(f"FATAL: failed to import scripts/cu.py: {type(e).__name__}: {e}")
    sys.exit(1)

passed = 0
failed = 0


def test(name, fn):
    global passed, failed
    try:
        fn()
        passed += 1
        print("  ok - " + name)
    except AssertionError as e:
        failed += 1
        print(f"  FAIL - {name}: {e}")
    except Exception as e:
        failed += 1
        print(f"  FAIL - {name}: {type(e).__name__}: {e}")


print("cu.test.py")

# =========================================================================
# 1. parse_winget_upgrade — real `winget upgrade --include-unknown` capture
# =========================================================================
print("\n[1] parse_winget_upgrade")

WINGET_FIXTURE = (FIXTURE_DIR / "winget-upgrade.txt").read_text(encoding="utf-8")
_winget_items = None
ALPHA_RE = re.compile(r"[A-Za-z]")


def _parsed_winget():
    global _winget_items
    if _winget_items is None:
        _winget_items = cu.parse_winget_upgrade(WINGET_FIXTURE)
    return _winget_items


def _winget_by_id(pkg_id):
    for it in _parsed_winget():
        if it["id"] == pkg_id:
            return it
    return None


def test_count():
    items = _parsed_winget()
    assert len(items) == 19, (
        f"fixture's summary line says '19 upgrades available.', got {len(items)} items"
    )


test("parses exactly 19 items (matches fixture's '19 upgrades available.')", test_count)


def test_git():
    it = _winget_by_id("Git.Git")
    assert it is not None, "Git.Git not found in parsed items"
    assert it["installed"] == "2.54.0", f"Git.Git installed expected '2.54.0', got {it['installed']!r}"
    assert it["latest"] == "2.55.0.3", f"Git.Git latest expected '2.55.0.3', got {it['latest']!r}"


test("Git.Git -> installed=2.54.0 latest=2.55.0.3", test_git)


def test_vcredist():
    it = _winget_by_id("Microsoft.VCRedist.2015+.x64")
    assert it is not None, (
        "Microsoft.VCRedist.2015+.x64 not found — name has spaces/parens/hyphen "
        "('Microsoft Visual C++ 2015-2022 Redistributable (x64) - 14.44.35211')"
    )
    assert it["installed"] == "14.44.35211.0", f"VCRedist installed expected '14.44.35211.0', got {it['installed']!r}"
    assert it["latest"] == "14.51.36247.0", f"VCRedist latest expected '14.51.36247.0', got {it['latest']!r}"


test("Microsoft.VCRedist.2015+.x64 (name has spaces/parens/hyphen) parses cleanly", test_vcredist)


def test_notion():
    it = _winget_by_id("Notion.Notion")
    assert it is not None, "Notion.Notion not found — name embeds a version number ('Notion 7.23.0')"
    assert it["installed"] == "7.23.0", f"Notion installed expected '7.23.0', got {it['installed']!r}"
    assert it["latest"] == "7.27.0", f"Notion latest expected '7.27.0', got {it['latest']!r}"


test("Notion.Notion (name embeds version '7.23.0') parses cleanly", test_notion)


# --- 로케일 회귀 (2026-08-08) --------------------------------------------
# 한국어 Windows 에서 헤더가 "이름 / 장치 ID / 버전 / 사용 가능 / 원본" 이라
# 영문 라벨만 찾던 파서가 표를 통째로 못 읽었다. /cu 는 winget 소스를 조용히
# 0건으로 보고했고 사용자에게는 "다 최신"으로 보였다 (실제 대기 21건).
# 픽스처는 그 머신의 실제 캡처다.
KO_FIXTURE = (FIXTURE_DIR / "winget-ko-header.txt").read_text(encoding="utf-8")
_ko_items = None


def _parsed_ko():
    global _ko_items
    if _ko_items is None:
        _ko_items = cu.parse_winget_upgrade(KO_FIXTURE)
    return _ko_items


def test_ko_header_parses():
    items = _parsed_ko()
    assert len(items) == 10, (
        f"한국어 로케일 헤더에서 10행을 읽어야 한다 (0 이면 로케일 회귀), got {len(items)}"
    )


test("한국어 로케일 헤더('이름/장치 ID/버전/사용 가능/원본')를 읽는다", test_ko_header_parses)


def test_ko_columns_not_shifted():
    """헤더 위치를 문자 인덱스로 잡으면 CJK 헤더에서 경계가 왼쪽으로 밀린다.
    표시 폭으로 잡아야 id/version/available 이 제자리에 온다."""
    it = next((x for x in _parsed_ko() if x["id"] == "Amazon.AWSCLI"), None)
    assert it is not None, "Amazon.AWSCLI 를 못 찾음 — 컬럼 경계가 밀렸을 가능성"
    assert it["installed"] == "2.35.20.0", f"installed 기대 '2.35.20.0', got {it['installed']!r}"
    assert it["latest"] == "2.36.17", f"latest 기대 '2.36.17', got {it['latest']!r}"


test("CJK 헤더에서 컬럼 경계가 밀리지 않는다 (표시 폭 기준)", test_ko_columns_not_shifted)


def test_ko_id_column_start():
    """한국어 Id 컬럼 라벨은 '장치 ID' 다. 별칭 순서가 잘못돼 'ID' 를 먼저 맞히면
    컬럼 시작이 '장치' 가 아니라 'ID' 로 잡혀 id 가 잘린다."""
    header = KO_FIXTURE.splitlines()[0]
    cols = cu._winget_header_cols(header)
    assert cols is not None, "한국어 헤더에서 컬럼 위치를 못 구했다"
    label_start = cu._display_width(header[:header.index("장치 ID")])
    assert cols["Id"] == label_start, (
        f"Id 컬럼은 '장치' 에서 시작해야 한다 (기대 {label_start}, got {cols['Id']})"
    )


test("Id 컬럼 별칭이 '장치 ID' 전체를 잡는다 ('ID' 부분매치 아님)", test_ko_id_column_start)


def test_wechat():
    it = _winget_by_id("Tencent.WeChat.Universal")
    assert it is not None, "Tencent.WeChat.Universal not found"
    assert it["installed"] == "4.1.11.23", f"WeChat installed expected '4.1.11.23', got {it['installed']!r}"
    assert it["latest"] == "4.1.12.26", f"WeChat latest expected '4.1.12.26', got {it['latest']!r}"


test("Tencent.WeChat.Universal -> installed=4.1.11.23 latest=4.1.12.26", test_wechat)


def test_awscli():
    it = _winget_by_id("Amazon.AWSCLI")
    assert it is not None, "Amazon.AWSCLI not found"
    assert it["installed"] == "2.35.20.0", f"AWSCLI installed expected '2.35.20.0', got {it['installed']!r}"
    assert it["latest"] == "2.36.11", f"AWSCLI latest expected '2.36.11', got {it['latest']!r}"


test("Amazon.AWSCLI -> installed=2.35.20.0 latest=2.36.11", test_awscli)


def test_no_separator_or_summary_leak():
    ids = [it["id"] for it in _parsed_winget()]
    for pid in ids:
        assert "---" not in pid, f"separator line leaked into id column: {pid!r}"
        assert "upgrades" not in pid, f"summary line leaked into id column: {pid!r}"


test("no separator/summary line leaked into the id column", test_no_separator_or_summary_leak)


def test_version_shapes_are_clean():
    for it in _parsed_winget():
        for field in ("installed", "latest"):
            v = it[field]
            assert not ALPHA_RE.search(v), (
                f"{it['id']} {field}={v!r} contains alphabetic characters "
                f"— name text likely bled into the version column (parser split on wrong boundary)"
            )


test(
    "no installed/latest value has alphabetic chars bleeding in from the name column",
    test_version_shapes_are_clean,
)

# =========================================================================
# 2. compare_versions / is_major_jump — semver/SHA shape guard
# =========================================================================
print("\n[2] compare_versions / is_major_jump")


def test_semver_vs_sha_agentmemory():
    r = cu.compare_versions("0.9.28", "8c90741c633c")
    assert r is None, f"semver vs SHA must be None (unknown) — this is the agentmemory false-positive, got {r!r}"


test("compare_versions('0.9.28','8c90741c633c') is None (semver vs SHA)", test_semver_vs_sha_agentmemory)


def test_semver_vs_sha_insane_search():
    r = cu.compare_versions("0.13.0", "687824e6d5f3")
    assert r is None, f"semver vs SHA must be None — this is the insane-search false-positive, got {r!r}"


test("compare_versions('0.13.0','687824e6d5f3') is None (semver vs SHA)", test_semver_vs_sha_insane_search)


def test_equal_versions():
    r = cu.compare_versions("2.11.0", "2.11.0")
    assert r is False, f"identical versions must be False (no update needed), got {r!r}"


test("compare_versions('2.11.0','2.11.0') is False", test_equal_versions)


def test_minor_bump():
    r = cu.compare_versions("0.9.2", "0.13.0")
    assert r is True, f"expected True, got {r!r}"


test("compare_versions('0.9.2','0.13.0') is True", test_minor_bump)


def test_major_jump_railway():
    r = cu.compare_versions("4.65.0", "5.30.1")
    assert r is True, f"compare_versions expected True, got {r!r}"
    mj = cu.is_major_jump("4.65.0", "5.30.1")
    assert mj is True, f"is_major_jump('4.65.0','5.30.1') expected True, got {mj!r}"


test("4.65.0->5.30.1: compare_versions True and is_major_jump True (@railway/cli)", test_major_jump_railway)


def test_major_jump_shopify():
    r = cu.compare_versions("3.94.3", "4.5.2")
    assert r is True, f"compare_versions expected True, got {r!r}"
    mj = cu.is_major_jump("3.94.3", "4.5.2")
    assert mj is True, f"is_major_jump('3.94.3','4.5.2') expected True, got {mj!r}"


test("3.94.3->4.5.2: compare_versions True and is_major_jump True (@shopify/cli)", test_major_jump_shopify)


def test_patch_not_major():
    r = cu.compare_versions("1.1.409", "1.1.411")
    assert r is True, f"compare_versions expected True, got {r!r}"
    mj = cu.is_major_jump("1.1.409", "1.1.411")
    assert mj is False, f"is_major_jump('1.1.409','1.1.411') expected False (patch bump), got {mj!r}"


test("1.1.409->1.1.411: compare_versions True but is_major_jump False (pyright patch)", test_patch_not_major)


def test_sha_vs_sha_diff():
    r = cu.compare_versions("8c90741c633c", "687824e6d5f3")
    assert r is True, f"different SHAs (same shape) must be True, got {r!r}"


test("compare_versions(SHA, different SHA) is True", test_sha_vs_sha_diff)


def test_sha_vs_sha_same():
    r = cu.compare_versions("8c90741c633c", "8c90741c633c")
    assert r is False, f"identical SHAs must be False, got {r!r}"


test("compare_versions(SHA, same SHA) is False", test_sha_vs_sha_same)


def test_latest_none():
    r = cu.compare_versions("1.0.0", None)
    assert r is None, f"latest=None must be None, got {r!r}"


test("compare_versions(installed, None) is None", test_latest_none)


def test_latest_empty():
    r = cu.compare_versions("1.0.0", "")
    assert r is None, f"latest='' must be None, got {r!r}"


test("compare_versions(installed, '') is None", test_latest_empty)


def test_major_jump_parse_failure_conservative():
    mj = cu.is_major_jump("unknown", "2.0.0")
    assert mj is True, f"unparseable version must default is_major_jump=True (conservative), got {mj!r}"


test("is_major_jump('unknown','2.0.0') is True (parse failure -> conservative True)", test_major_jump_parse_failure_conservative)

# =========================================================================
# 3. classify_risk (auto / hold / never) + upgrade_targets
# =========================================================================
print("\n[3] classify_risk / upgrade_targets")


def _risk(source, pkg_id, installed, latest, elevated, user_scope_ids):
    return cu.classify_risk(source, pkg_id, installed, latest, elevated, user_scope_ids)


# -- never: /cu all must never touch these --
def test_never_postgres():
    risk, reason = _risk("winget", "PostgreSQL.PostgreSQL.18", "18.4-1", "18.4-2", True, set())
    assert risk == "never", f"PostgreSQL must be never (data-directory DB), got {risk!r}"
    assert reason, "never items must carry a non-empty hold_reason"


test("winget:PostgreSQL.PostgreSQL.18 -> never (data-directory DB)", test_never_postgres)


def test_never_appinstaller():
    risk, reason = _risk("winget", "Microsoft.AppInstaller", "1.29.279.0", "1.29.280.0", True, set())
    assert risk == "never", f"App Installer (winget itself) must be never, got {risk!r}"


test("winget:Microsoft.AppInstaller -> never (winget upgrading itself)", test_never_appinstaller)


def test_never_pip_all():
    risk, reason = _risk("pip", "pip:__all__", "N/A", "N/A", True, set())
    assert risk == "never", f"pip global aggregate must be never, got {risk!r}"


test("pip:pip:__all__ -> never (system python deps)", test_never_pip_all)


def test_all_mode_never_excluded():
    # needs_update is always populated by cmd_scan, so real items carry it;
    # upgrade_targets skips already-current rows, hence True here.
    items = [
        {"id": "winget:BurntSushi.ripgrep.MSVC", "risk": "auto", "needs_update": True},
        {"id": "winget:OpenJS.NodeJS.LTS", "risk": "hold", "needs_update": True},
        {"id": "winget:PostgreSQL.PostgreSQL.18", "risk": "never", "needs_update": True},
    ]
    targets = cu.upgrade_targets(items, "all")
    ids = {t["id"] for t in targets}
    assert "winget:PostgreSQL.PostgreSQL.18" not in ids, (
        "/cu all MUST NOT include never-risk items "
        "(Pre-mortem P1: typing 'all' is not consent to a data-loss upgrade)"
    )
    assert "winget:BurntSushi.ripgrep.MSVC" in ids, "auto item must be included in mode=all"
    assert "winget:OpenJS.NodeJS.LTS" in ids, "hold item must be included in mode=all"


test("upgrade_targets(mode='all') = auto+hold, never excluded (P1 guard)", test_all_mode_never_excluded)


def test_default_mode_auto_only():
    # needs_update is always populated by cmd_scan, so real items carry it;
    # upgrade_targets skips already-current rows, hence True here.
    items = [
        {"id": "winget:BurntSushi.ripgrep.MSVC", "risk": "auto", "needs_update": True},
        {"id": "winget:OpenJS.NodeJS.LTS", "risk": "hold", "needs_update": True},
        {"id": "winget:PostgreSQL.PostgreSQL.18", "risk": "never", "needs_update": True},
    ]
    targets = cu.upgrade_targets(items, "default")
    ids = {t["id"] for t in targets}
    assert ids == {"winget:BurntSushi.ripgrep.MSVC"}, f"mode=default must be auto-only, got {ids}"


test("upgrade_targets(mode='default') = auto only (no hold, no never)", test_default_mode_auto_only)


# -- hold: not run by default, run only by /cu all --
def test_hold_nodejs():
    risk, _ = _risk("winget", "OpenJS.NodeJS.LTS", "24.15.0", "24.18.0", True, set())
    assert risk == "hold", f"Node.js runtime must be hold, got {risk!r}"


test("winget:OpenJS.NodeJS.LTS -> hold (language runtime)", test_hold_nodejs)


def test_hold_python():
    risk, _ = _risk("winget", "Python.Python.3.13", "3.13.13", "3.13.14", True, set())
    assert risk == "hold", f"Python runtime must be hold, got {risk!r}"


test("winget:Python.Python.3.13 -> hold (language runtime)", test_hold_python)


def test_hold_vcredist():
    risk, _ = _risk("winget", "Microsoft.VCRedist.2015+.x64", "14.44.35211.0", "14.51.36247.0", True, set())
    assert risk == "hold", f"VC++ Redistributable must be hold (system component), got {risk!r}"


test("winget:Microsoft.VCRedist.2015+.x64 -> hold (system component)", test_hold_vcredist)


def test_hold_railway_major():
    risk, _ = _risk("npm", "@railway/cli", "4.65.0", "5.30.1", True, set())
    assert risk == "hold", f"major version jump must be hold, got {risk!r}"


test("npm:@railway/cli 4.65.0->5.30.1 -> hold (major jump)", test_hold_railway_major)


# -- auto: run without asking --
def test_auto_ripgrep():
    risk, _ = _risk("winget", "BurntSushi.ripgrep.MSVC", "15.1.0", "15.2.0", True, set())
    assert risk == "auto", f"expected auto, got {risk!r}"


test("winget:BurntSushi.ripgrep.MSVC -> auto", test_auto_ripgrep)


def test_auto_restic():
    risk, _ = _risk("winget", "restic.restic", "0.18.1", "0.19.1", True, set())
    assert risk == "auto", f"expected auto, got {risk!r}"


test("winget:restic.restic -> auto", test_auto_restic)


def test_auto_awscli():
    risk, _ = _risk("winget", "Amazon.AWSCLI", "2.35.20.0", "2.36.11", True, set())
    assert risk == "auto", f"expected auto, got {risk!r}"


test("winget:Amazon.AWSCLI -> auto", test_auto_awscli)


def test_auto_wrangler():
    risk, _ = _risk("npm", "wrangler", "4.93.0", "4.115.0", True, set())
    assert risk == "auto", f"expected auto (no major jump, not a runtime), got {risk!r}"


test("npm:wrangler 4.93.0->4.115.0 -> auto", test_auto_wrangler)


def test_auto_plugin_lens():
    risk, _ = _risk("plugin", "lens@CreetaCorp", "3.25.0", "3.26.0", True, set())
    assert risk == "auto", f"claude plugins must be auto (git-based, reverts on restart), got {risk!r}"


test("plugin:lens@CreetaCorp -> auto (claude plugins are always auto)", test_auto_plugin_lens)


# -- permission gate (non-elevated + machine-scope package) --
def test_hold_not_elevated_outside_user_scope():
    risk, reason = _risk("winget", "BurntSushi.ripgrep.MSVC", "15.1.0", "15.2.0", False, set())
    assert risk == "hold", f"non-elevated shell + machine-scope pkg must be hold, got {risk!r}"
    assert reason, "must carry a hold_reason"
    reason_l = reason.lower()
    assert ("권한" in reason) or ("admin" in reason_l) or ("elevat" in reason_l), (
        f"hold_reason must explain the permission gate, got {reason!r}"
    )


test(
    "non-elevated + id NOT in user_scope_ids -> hold with a permission-related reason",
    test_hold_not_elevated_outside_user_scope,
)


def test_auto_not_elevated_inside_user_scope():
    risk, _ = _risk("winget", "BurntSushi.ripgrep.MSVC", "15.1.0", "15.2.0", False, {"BurntSushi.ripgrep.MSVC"})
    assert risk == "auto", f"non-elevated but id IS in user_scope_ids must stay auto, got {risk!r}"


test("non-elevated + id IN user_scope_ids -> stays auto", test_auto_not_elevated_inside_user_scope)


def test_elevated_bypasses_permission_hold():
    risk, _ = _risk("winget", "BurntSushi.ripgrep.MSVC", "15.1.0", "15.2.0", True, set())
    assert risk == "auto", f"elevated shell must not be held for permission reasons, got {risk!r}"


test("elevated=True bypasses the permission hold entirely", test_elevated_bypasses_permission_hold)


# -- unparseable version: conservative hold --
def test_unparseable_version_is_hold():
    risk, _ = _risk("winget", "Some.Unknown.Package", "unknown", "2.0.0", True, set())
    assert risk == "hold", f"unparseable version must be hold (conservative default), got {risk!r}"


test("unparseable version ('unknown') -> hold (never default to auto on ambiguity)", test_unparseable_version_is_hold)

# =========================================================================
# 4. dedup_items — SPECIAL_DEDUP (cli:claude vs npm:@anthropic-ai/claude-code)
# =========================================================================
print("\n[4] dedup_items")


def test_dedup_removes_npm_when_cli_present():
    items = [
        {"id": "cli:claude", "name": "Claude Code"},
        {"id": "npm:@anthropic-ai/claude-code", "name": "claude-code (npm)"},
        {"id": "winget:Git.Git", "name": "Git"},
    ]
    result = cu.dedup_items(items)
    ids = [it["id"] for it in result]
    assert "npm:@anthropic-ai/claude-code" not in ids, (
        f"npm:@anthropic-ai/claude-code must be removed when cli:claude is present, got ids={ids}"
    )
    assert "cli:claude" in ids, f"cli:claude itself must survive dedup, got ids={ids}"
    assert len(ids) == len(set(ids)), f"result must not contain duplicate ids: {ids}"


test("cli:claude present -> npm:@anthropic-ai/claude-code removed (SPECIAL_DEDUP)", test_dedup_removes_npm_when_cli_present)


def test_dedup_keeps_npm_when_cli_absent():
    items = [
        {"id": "npm:@anthropic-ai/claude-code", "name": "claude-code (npm)"},
        {"id": "winget:Git.Git", "name": "Git"},
    ]
    result = cu.dedup_items(items)
    ids = [it["id"] for it in result]
    assert "npm:@anthropic-ai/claude-code" in ids, (
        f"without cli:claude present, the npm item must NOT be removed, got ids={ids}"
    )


test("cli:claude absent -> npm:@anthropic-ai/claude-code stays", test_dedup_keeps_npm_when_cli_absent)


def test_dedup_preserves_unrelated_items():
    items = [
        {"id": "cli:claude", "name": "Claude Code"},
        {"id": "npm:@anthropic-ai/claude-code", "name": "claude-code (npm)"},
        {"id": "winget:Git.Git", "name": "Git"},
        {"id": "plugin:lens@CreetaCorp", "name": "lens"},
    ]
    result = cu.dedup_items(items)
    ids = [it["id"] for it in result]
    assert "winget:Git.Git" in ids, f"unrelated item must survive, got ids={ids}"
    assert "plugin:lens@CreetaCorp" in ids, f"unrelated item must survive, got ids={ids}"
    assert len(result) == 3, f"expected exactly 3 items after removing 1 dup, got {len(result)}: {ids}"


test("unrelated items are preserved (no over-removal)", test_dedup_preserves_unrelated_items)


# =========================================================================
# [5] cmd_upgrade refuses `never` items on its own
#
# upgrade_targets() filters never out correctly, but cmd_upgrade is a
# SEPARATE entry point that does not pass through that filter. If the
# refusal lived only in the caller (the agent) or in SKILL.md prose, one
# wrong id would upgrade a database and the migration cannot be undone.
# These assertions prove the boundary is enforced in code, at the last
# point before the package manager actually runs.
# =========================================================================

def test_never_reason_flags_irreversible():
    for item_id, label in [
        ("winget:PostgreSQL.PostgreSQL.18", "PostgreSQL"),
        ("winget:Microsoft.AppInstaller", "winget itself"),
        ("pip:__all__", "pip global"),
        ("winget:Oracle.MySQL", "MySQL"),
        ("winget:MongoDB.Server", "MongoDB"),
        ("winget:Redis.Redis", "Redis"),
    ]:
        assert cu.never_reason(item_id), (
            f"{label} ({item_id}) must be reported as never, got None — "
            "an unguarded id here means an irreversible upgrade can dispatch"
        )


test("never_reason flags every irreversible id", test_never_reason_flags_irreversible)


def test_never_reason_does_not_overblock():
    # An over-broad guard silently blocks legitimate upgrades. Note that
    # 'vcredist' contains 'redis' as a substring — that is exactly the
    # collision token matching has to survive.
    for item_id in [
        "winget:Microsoft.VCRedist.2015+.x64",
        "winget:BurntSushi.ripgrep.MSVC",
        "winget:Git.Git",
        "npm:wrangler",
        "plugin:lens@CreetaCorp",
        "cli:claude",
        "vscode:__all__",
    ]:
        assert cu.never_reason(item_id) is None, (
            f"{item_id} is not a never item but never_reason blocked it"
        )


test("never_reason does not over-block (vcredist vs redis)", test_never_reason_does_not_overblock)


def test_cmd_upgrade_refuses_postgres():
    rc = cu.cmd_upgrade("winget:PostgreSQL.PostgreSQL.18")
    assert rc == 3, (
        f"cmd_upgrade must refuse a never item with exit 3, got {rc}. "
        "Anything else means the PostgreSQL upgrade actually dispatched."
    )


test("cmd_upgrade('winget:PostgreSQL.PostgreSQL.18') -> exit 3, no dispatch", test_cmd_upgrade_refuses_postgres)


def test_cmd_upgrade_refuses_appinstaller():
    rc = cu.cmd_upgrade("winget:Microsoft.AppInstaller")
    assert rc == 3, f"cmd_upgrade must refuse App Installer, got {rc}"


test("cmd_upgrade('winget:Microsoft.AppInstaller') -> exit 3", test_cmd_upgrade_refuses_appinstaller)


def test_cmd_upgrade_refuses_pip():
    rc = cu.cmd_upgrade("pip:__all__")
    assert rc == 3, f"cmd_upgrade must refuse pip globals, got {rc}"


test("cmd_upgrade('pip:__all__') -> exit 3", test_cmd_upgrade_refuses_pip)


def test_guard_matches_classifier():
    # The execution-boundary guard and the scan-time classifier must agree.
    # If they drift, one of them is lying to the user.
    for item_id in [
        "winget:PostgreSQL.PostgreSQL.18",
        "winget:Microsoft.AppInstaller",
        "winget:Microsoft.VCRedist.2015+.x64",
        "winget:BurntSushi.ripgrep.MSVC",
        "winget:Git.Git",
    ]:
        source, _, rest = item_id.partition(":")
        risk, _reason = cu.classify_risk(source, rest, "1.0.0", "1.0.1", True, {rest})
        blocked = cu.never_reason(item_id) is not None
        assert (risk == "never") == blocked, (
            f"{item_id}: classify_risk says {risk!r} but never_reason "
            f"{'blocks' if blocked else 'allows'} it — the two policies drifted"
        )


test("never_reason agrees with classify_risk (no policy drift)", test_guard_matches_classifier)


# =========================================================================
# [6] upgrade_targets excludes already-current items
#
# The scan emits every installed plugin and CLI regardless of freshness.
# Selecting purely on `risk` therefore reinstalls up-to-date plugins every
# time anything unrelated is stale.
# =========================================================================

def test_targets_skip_current_items():
    items = [
        {"id": "plugin:lens@CreetaCorp", "risk": "auto", "needs_update": False},
        {"id": "plugin:agentmemory@agentmemory", "risk": "auto", "needs_update": False},
        {"id": "cli:claude", "risk": "auto", "needs_update": False},
        {"id": "winget:restic.restic", "risk": "auto", "needs_update": True},
    ]
    got = [it["id"] for it in cu.upgrade_targets(items, "default")]
    assert got == ["winget:restic.restic"], (
        f"only the genuinely stale item should run, got {got} — "
        "up-to-date plugins would be reinstalled on every invocation"
    )


test("upgrade_targets skips needs_update=False items", test_targets_skip_current_items)


def test_targets_keep_aggregate_despite_null():
    items = [
        {"id": "vscode:__all__", "risk": "auto", "needs_update": None, "aggregate": True},
        {"id": "winget:Some.Thing", "risk": "auto", "needs_update": None},
    ]
    got = [it["id"] for it in cu.upgrade_targets(items, "default")]
    assert got == ["vscode:__all__"], (
        f"aggregate items run despite needs_update=None; plain unknowns do not. got {got}"
    )


test("upgrade_targets keeps aggregate items, drops plain unknowns", test_targets_keep_aggregate_despite_null)


def test_targets_all_mode_still_filters_current():
    items = [
        {"id": "winget:OpenJS.NodeJS.LTS", "risk": "hold", "needs_update": True},
        {"id": "winget:Python.Python.3.13", "risk": "hold", "needs_update": False},
        {"id": "winget:PostgreSQL.PostgreSQL.18", "risk": "never", "needs_update": True},
    ]
    got = [it["id"] for it in cu.upgrade_targets(items, "all")]
    assert got == ["winget:OpenJS.NodeJS.LTS"], (
        f"/cu all must still skip current items and never items, got {got}"
    )


test("upgrade_targets('all') filters current items and never", test_targets_all_mode_still_filters_current)


# =========================================================================
# [7] winget source failures are reported, not swallowed
#
# winget writes diagnostics to stdout even when it fails. Judging success
# by "was stdout empty" lets that case through, and with no parseable table
# the whole source vanishes — the user sees "winget is up to date".
# =========================================================================

def test_winget_nonzero_with_stdout_is_an_error():
    import unittest.mock as mock
    diagnostic = "Failed when searching source; results will not be included: winget\n"
    with mock.patch.object(cu, "run", return_value=(1, diagnostic, "")), \
         mock.patch.object(cu.platform, "system", return_value="Windows"), \
         mock.patch.object(cu.shutil, "which", return_value="winget"):
        items, err = cu.scan_winget()
    assert err, (
        "winget exiting nonzero with a stdout diagnostic must produce a "
        "source_errors entry, not a silent empty result"
    )
    assert items == [], f"no rows were parseable, so items must be empty; got {items}"


test("scan_winget: nonzero exit + stdout diagnostic -> reported error", test_winget_nonzero_with_stdout_is_an_error)


def test_winget_nonzero_but_parseable_keeps_rows():
    import unittest.mock as mock
    text = WINGET_FIXTURE
    with mock.patch.object(cu, "run", return_value=(1, text, "partial source failure")), \
         mock.patch.object(cu.platform, "system", return_value="Windows"), \
         mock.patch.object(cu.shutil, "which", return_value="winget"):
        items, err = cu.scan_winget()
    assert len(items) == 19, (
        f"rows that did parse must be preserved even on nonzero exit, got {len(items)}"
    )
    assert err is None, f"parseable output should not be reported as a failure, got {err!r}"


test("scan_winget: nonzero exit but parseable table -> rows kept", test_winget_nonzero_but_parseable_keeps_rows)


def test_winget_unparseable_locale_is_an_error():
    # Header detection keys off the English column names. On a non-English
    # locale the table is unreadable, and without this guard the source is
    # reported as "nothing to update" rather than as a failure.
    import unittest.mock as mock
    localized = (
        "이름                    아이디            버전        사용 가능\n"
        "-------------------------------------------------------------\n"
        "Git                     Git.Git             2.54.0      2.55.0.3\n"
    )
    with mock.patch.object(cu, "run", return_value=(0, localized, "")), \
         mock.patch.object(cu.platform, "system", return_value="Windows"), \
         mock.patch.object(cu.shutil, "which", return_value="winget"):
        items, err = cu.scan_winget()
    assert err, (
        "an unreadable (localized) table must surface as a source error, "
        f"not as an empty success; got items={items} err={err!r}"
    )


test("scan_winget: unreadable localized table -> reported error", test_winget_unparseable_locale_is_an_error)


# =========================================================================
# [8] upgrade_targets is fail-CLOSED on an unknown mode
#
# `mode != "default"` would make every typo ("All", "", "alll") include
# hold items — runtimes and system components. Ambiguity must narrow the
# blast radius, not widen it.
# =========================================================================

def test_unknown_mode_excludes_hold():
    items = [
        {"id": "winget:restic.restic", "risk": "auto", "needs_update": True},
        {"id": "winget:OpenJS.NodeJS.LTS", "risk": "hold", "needs_update": True},
    ]
    for mode in ("All", "ALL", "", "alll", "defaul", "true", None):
        got = [it["id"] for it in cu.upgrade_targets(items, mode)]
        assert got == ["winget:restic.restic"], (
            f"mode={mode!r} must not unlock hold items (fail-closed), got {got}"
        )


test("upgrade_targets: unknown mode is fail-closed (no hold)", test_unknown_mode_excludes_hold)


def test_exact_all_unlocks_hold():
    items = [
        {"id": "winget:restic.restic", "risk": "auto", "needs_update": True},
        {"id": "winget:OpenJS.NodeJS.LTS", "risk": "hold", "needs_update": True},
    ]
    got = {it["id"] for it in cu.upgrade_targets(items, "all")}
    assert got == {"winget:restic.restic", "winget:OpenJS.NodeJS.LTS"}, (
        f"exactly 'all' must unlock hold, got {sorted(got)}"
    )


test("upgrade_targets: exactly 'all' unlocks hold", test_exact_all_unlocks_hold)


# =========================================================================
# [9] driver ids reach `never` even as compound words
# =========================================================================

def test_driver_compound_names_are_never():
    for pkg_id in ("Intel.WirelessDriver", "NVIDIA.GeForceDriver",
                   "Realtek.AudioDriver"):
        assert cu.never_reason(f"winget:{pkg_id}"), (
            f"{pkg_id}: driver ids must be never — token-exact matching alone "
            "misses compound names like 'wirelessdriver'"
        )
        risk, _r = cu.classify_risk("winget", pkg_id, "1.0", "1.1", True, {pkg_id})
        assert risk == "never", f"{pkg_id}: classify_risk said {risk}, expected never"


test("driver compound ids -> never (both guard and classifier)", test_driver_compound_names_are_never)


def test_driver_suffix_does_not_overreach():
    # Guard against the suffix rule swallowing unrelated ids.
    for pkg_id in ("winget:Git.Git", "winget:BurntSushi.ripgrep.MSVC",
                   "winget:Microsoft.VCRedist.2015+.x64", "npm:wrangler"):
        assert cu.never_reason(pkg_id) is None, \
            f"{pkg_id} must not be caught by the driver suffix rule"


test("driver suffix rule does not over-match", test_driver_suffix_does_not_overreach)


# =========================================================================
# [10] npm scanner parses the real captured JSON
# =========================================================================

def test_npm_scanner_parses_fixture():
    import unittest.mock as mock
    raw = (FIXTURE_DIR / "npm-outdated.json").read_text(encoding="utf-8")
    with mock.patch.object(cu, "run", return_value=(1, raw, "")), \
         mock.patch.object(cu.shutil, "which", return_value="npm"):
        items, err = cu.scan_npm_global()
    assert err is None, f"npm outdated exits 1 when packages ARE outdated — that is not a failure; got {err!r}"
    by_id = {i["id"]: i for i in items}
    assert len(items) == 6, f"fixture has 6 outdated packages, got {len(items)}: {sorted(by_id)}"
    for pkg in ("npm:wrangler", "npm:pyright", "npm:mcporter", "npm:undici",
                "npm:@railway/cli", "npm:@shopify/cli"):
        assert pkg in by_id, f"{pkg} missing from npm scan: {sorted(by_id)}"
    assert by_id["npm:@railway/cli"]["installed"] == "4.65.0"
    assert by_id["npm:@railway/cli"]["latest"] == "5.30.1"
    assert by_id["npm:wrangler"]["installed"] == "4.93.0"
    assert by_id["npm:wrangler"]["latest"] == "4.115.0"


test("scan_npm_global: real fixture, exit 1 is not a failure", test_npm_scanner_parses_fixture)


# =========================================================================
# [11] CJK display-width correction
#
# winget aligns columns by display width, and a CJK character occupies two
# cells but one string index. Slicing by the header's cell offset therefore
# cuts a Korean row in the wrong place unless the width is converted back.
# This machine's winget output really does contain Korean package names, so
# the path is live, not hypothetical. Fixture rows are captured, not typed.
# =========================================================================

def test_cjk_width_correction():
    lines = (FIXTURE_DIR / "winget-cjk-rows.txt").read_text(
        encoding="utf-8").splitlines()
    header = lines[0]
    cols = cu._winget_header_cols(header)
    assert cols, f"CJK fixture header must be parseable, got {header[:60]!r}"

    rows = [l for l in lines[1:] if l.strip()]
    assert rows, "CJK fixture must contain at least one non-ASCII row"

    for line in rows:
        assert not line.isascii(), f"expected a CJK row, got ASCII: {line[:40]!r}"
        i_id = cu._cell_to_index(line, cols["Id"])
        i_ver = cu._cell_to_index(line, cols["Version"])
        pkg_id = line[i_id:i_ver].strip()
        # Without width correction the slice starts inside the Korean name,
        # so the "id" comes back carrying Hangul instead of a package id.
        assert pkg_id, f"id column came back empty for {line[:40]!r}"
        assert pkg_id.isascii(), (
            f"id column still contains non-ASCII ({pkg_id[:30]!r}) — the "
            "display-width conversion did not shift the offset correctly"
        )
        name = line[:i_id].strip()
        assert not name.isascii(), (
            f"the Korean name should stay in the name column, got {name[:30]!r}"
        )


test("_cell_to_index corrects CJK display width (real captured rows)", test_cjk_width_correction)


def test_cell_to_index_ascii_is_identity():
    line = "Git" + " " * 60 + "Git.Git"
    assert cu._cell_to_index(line, 63) == 63, \
        "ASCII rows must pass through unchanged (no width conversion)"
    assert cu._cell_to_index("short", 999) == len("short"), \
        "a cell beyond the line end must clamp to the line length"


test("_cell_to_index: ASCII identity and clamping", test_cell_to_index_ascii_is_identity)


# =========================================================================
# [12] "nothing to upgrade" is a normal result, not a source failure
#
# winget exits nonzero when there is nothing to do. Measured on winget
# 1.29.280: already-current = 43 ("No available upgrade found"),
# no match = 20 ("No installed package found matching input criteria").
# Reporting those as failures makes a fully up-to-date machine look broken.
# =========================================================================

def test_winget_nothing_to_upgrade_is_success():
    import unittest.mock as mock
    for rc, out in [
        (43, "No available upgrade found.\nNo newer package versions are available from the configured sources.\n"),
        (20, "No installed package found matching input criteria.\n"),
    ]:
        with mock.patch.object(cu, "run", return_value=(rc, out, "")), \
             mock.patch.object(cu.platform, "system", return_value="Windows"), \
             mock.patch.object(cu.shutil, "which", return_value="winget"):
            items, err = cu.scan_winget()
        assert err is None, (
            f"rc={rc} means 'nothing to upgrade', which is normal — "
            f"it must not be reported as a source failure; got {err!r}"
        )
        assert items == [], f"rc={rc} should yield no items, got {items}"


test("scan_winget: nothing-to-upgrade exit codes are not failures", test_winget_nothing_to_upgrade_is_success)


def test_winget_real_failure_still_reported():
    # The nothing-to-do allowance must not swallow genuine failures.
    import unittest.mock as mock
    with mock.patch.object(cu, "run", return_value=(1, "Failed to open source\n", "")), \
         mock.patch.object(cu.platform, "system", return_value="Windows"), \
         mock.patch.object(cu.shutil, "which", return_value="winget"):
        items, err = cu.scan_winget()
    assert err, "an actual failure must still be reported after the nothing-to-do allowance"


test("scan_winget: genuine failure still reported", test_winget_real_failure_still_reported)


# =========================================================================
# [13] a requested snapshot that cannot be written fails the scan
#
# Warning and returning 0 would let unconfirmed upgrades proceed with no
# audit record — exactly when the record matters most.
# =========================================================================

def _no_new_sources():
    """12-05 에 더한 단계(마켓 갱신·스킬 저장소·uv·복사본·링크)는 네트워크와
    실제 홈을 건드린다 — 스냅샷 계약만 보는 시험에서는 비운다."""
    import contextlib
    import unittest.mock as mock
    st = contextlib.ExitStack()
    st.enter_context(mock.patch.object(cu, "refresh_marketplaces", return_value=(set(), [])))
    for fn in ("scan_skillrepo", "scan_uv", "scan_skillcopy", "scan_links"):
        st.enter_context(mock.patch.object(cu, fn, return_value=([], None)))
    return st


def test_snapshot_failure_is_fatal_when_requested():
    import unittest.mock as mock
    with _no_new_sources(), mock.patch.object(cu.Path, "mkdir", side_effect=OSError("read-only fs")):
        rc = cu.cmd_scan(write_snapshot=True)
    assert rc == 1, (
        f"a failed --snapshot write must fail the scan (exit 1), got {rc} — "
        "otherwise upgrades run with no before/after record"
    )


test("cmd_scan(--snapshot): unwritable snapshot -> exit 1", test_snapshot_failure_is_fatal_when_requested)


def test_scan_without_snapshot_ignores_snapshot_errors():
    import unittest.mock as mock
    with _no_new_sources(), mock.patch.object(cu.Path, "mkdir", side_effect=OSError("read-only fs")):
        rc = cu.cmd_scan(write_snapshot=False)
    assert rc == 0, (
        f"a plain scan writes no snapshot, so it must not be affected; got {rc}"
    )


test("cmd_scan(no flag): unaffected by snapshot path errors", test_scan_without_snapshot_ignores_snapshot_errors)


# =========================================================================
# [14] winget exit codes are HRESULTs, and the shell masks them
#
# Python's subprocess returns the full 32-bit HRESULT; a shell shows only
# the low byte. The same situation therefore appears as 2316632107 or as
# 43. Constants measured in one place and used in the other silently match
# nothing — this was hit for real during verification.
# =========================================================================

def test_nothing_to_do_accepts_both_representations():
    for rc, label in [
        (0x8A15002B, "no available upgrade (full HRESULT)"),
        (0x8A150014, "no installed package (full HRESULT)"),
        (43, "no available upgrade (shell-masked low byte)"),
        (20, "no installed package (shell-masked low byte)"),
    ]:
        assert cu._winget_nothing_to_do(rc), (
            f"{label}: rc={rc} means 'nothing to do' and must be recognised"
        )


test("_winget_nothing_to_do: full HRESULT and masked byte both accepted", test_nothing_to_do_accepts_both_representations)


def test_real_failures_are_not_nothing_to_do():
    # 0x8A15003B (low byte 59) is the transient "Rest API internal error"
    # seen from a failing msstore source — a genuine failure, not a no-op.
    for rc in (1, 2, 0x8A15003B, 59):
        assert not cu._winget_nothing_to_do(rc), (
            f"rc={rc} is a real failure and must not be treated as 'nothing to do'"
        )


test("_winget_nothing_to_do: real failures rejected", test_real_failures_are_not_nothing_to_do)


def test_upgrade_winget_maps_to_exit_contract():
    # The documented contract is 0/1/2/3. Leaking winget's raw HRESULT
    # (43, 59, 2316632107 ...) leaves the caller unable to interpret it.
    import unittest.mock as mock
    with mock.patch.object(cu.subprocess, "call", return_value=0x8A15002B):
        rc = cu._upgrade_winget("restic.restic")
    assert rc == 0, f"'nothing to do' must map to 0 per the contract, got {rc}"

    with mock.patch.object(cu.subprocess, "call", return_value=0x8A15003B) as m:
        rc = cu._upgrade_winget("restic.restic")
    assert rc == 1, f"a persistent failure must map to 1, got {rc}"
    assert m.call_count == 2, (
        f"a transient-looking failure should be retried once, got {m.call_count} call(s)"
    )


test("_upgrade_winget: maps winget HRESULTs onto the 0/1/2/3 contract", test_upgrade_winget_maps_to_exit_contract)


def test_upgrade_winget_no_retry_on_success():
    import unittest.mock as mock
    with mock.patch.object(cu.subprocess, "call", return_value=0) as m:
        rc = cu._upgrade_winget("restic.restic")
    assert rc == 0 and m.call_count == 1, (
        f"success must not retry; rc={rc} calls={m.call_count}"
    )


test("_upgrade_winget: no retry on success", test_upgrade_winget_no_retry_on_success)


# =========================================================================
# [15] 12-05 — 마켓 갱신 · 스킬 저장소 · uv · 복사본 스킬 · 링크 · npm 설치
#      스크립트 · report · 출력 순서. 임시 폴더에 가짜 홈과 가짜 원격(로컬
#      bare 저장소)을 만들어 진짜 git 으로 돈다. claude·uv·npm·PyPI 는 mock.
# =========================================================================
print("\n[15] marketplaces / skillrepo / uv / skillcopy / links / report")

import contextlib
import io
import json
import os
import shutil
import stat
import subprocess
import tempfile
import unittest.mock as mock

GIT_CFG = ["-c", "user.name=cu-test", "-c", "user.email=cu@test.invalid",
           "-c", "core.autocrlf=false", "-c", "init.defaultBranch=main",
           "-c", "protocol.file.allow=always", "-c", "core.hooksPath=.no-hooks"]


def _git(cwd, *args):
    p = subprocess.run(["git"] + GIT_CFG + list(args), cwd=str(cwd), capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    assert p.returncode == 0, f"git {' '.join(args)} failed in {cwd}: {p.stderr.strip()}"
    return p.stdout.strip()


def _write(base, files):
    for rel, data in files.items():
        f = pathlib.Path(base, rel)
        if data is None:
            f.unlink()
            continue
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))


def _commit(repo, files, msg="c"):
    _write(repo, files)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", msg)
    return _git(repo, "rev-parse", "HEAD")


def _clone(where, bare, name):
    # cu.py 의 git pull 은 시스템 설정을 따른다 — 줄 끝 변환을 clone 에 박아 둔다
    _git(where, "clone", "-q", "-c", "core.autocrlf=false", str(bare), name)
    return pathlib.Path(where, name)


def _new_remote(root, name, files):
    """bare 원격 + 첫 커밋을 push 한 작업 clone → (bare, work)."""
    bare = root / f"{name}.git"
    _git(root, "init", "-q", "--bare", str(bare))
    work = _clone(root, bare, name)
    _commit(work, files, "init")
    _git(work, "push", "-q", "-u", "origin", "main")
    return bare, work


def _rm_tree(p):
    def onerr(func, path, _exc):
        try:
            os.chmod(path, stat.S_IWRITE)  # git 객체 파일은 읽기 전용
            func(path)
        except FileNotFoundError:
            pass
    if sys.version_info >= (3, 12):
        shutil.rmtree(p, onexc=onerr)
    else:
        shutil.rmtree(p, onerror=onerr)


SKILL_FOLDERS = (".claude/skills", ".codex/skills", ".agents/skills")


@contextlib.contextmanager
def _fake_home():
    """가짜 홈(세 스킬 폴더 + 플러그인 폴더)으로 cu 의 경로를 돌린다."""
    root = pathlib.Path(os.path.realpath(tempfile.mkdtemp(prefix="cu-test-")))
    home = root / "home"
    for sub in SKILL_FOLDERS + (".claude/plugins",):
        (home / sub).mkdir(parents=True)
    try:
        with mock.patch.object(cu, "HOME", home), \
             mock.patch.object(cu, "PLUGINS_DIR", home / ".claude" / "plugins"), \
             mock.patch.object(cu, "SNAPSHOT_PATH", home / ".claude" / "lens" / "cu-last-scan.json"):
            yield root, home
    finally:
        # 링크를 먼저 걷어 낸다 — 지우기가 링크를 따라 들어가지 않게
        for sub in SKILL_FOLDERS:
            for e in (home / sub).iterdir():
                if e.is_symlink() or cu._is_junction(e):
                    (os.rmdir if os.name == "nt" else os.unlink)(e)
        _rm_tree(root)


def _skill_link(home, folder, name, target):
    link = home / folder / "skills" / name
    assert cu._make_link(link, target), f"could not create link {link} -> {target}"
    return link


def _out(fn, *a):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = fn(*a)
    return rc, buf.getvalue()


def _same_path(p, q):
    return os.path.normcase(os.path.realpath(p)) == os.path.normcase(os.path.realpath(q))


_ALL_SCANS = ("scan_skillrepo", "scan_uv", "scan_skillcopy", "scan_links", "scan_winget",
              "scan_npm_global", "scan_vscode_ext", "scan_pip_global", "scan_brew")


@contextlib.contextmanager
def _stub_scan(results=None, markets=True):
    """cmd_scan 의 소스를 고정 결과로 바꾼다 (실제 패키지 매니저·네트워크 0)."""
    results = results or {}
    with contextlib.ExitStack() as st:
        st.enter_context(mock.patch.object(cu, "scan_claude", return_value=results.get("scan_claude")))
        if markets:
            st.enter_context(mock.patch.object(cu, "refresh_marketplaces", return_value=(set(), [])))
        if "scan_plugins" in results:
            st.enter_context(mock.patch.object(cu, "scan_plugins", return_value=results["scan_plugins"]))
        for fn in _ALL_SCANS:
            st.enter_context(mock.patch.object(cu, fn, return_value=results.get(fn, ([], None))))
        yield


def _write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


_real_which = shutil.which


def _which_with(*names):
    """이 PC 에 없어도 names 는 PATH 에 있는 것처럼 (나머지는 실제 PATH)."""
    return mock.patch.object(cu.shutil, "which",
                             side_effect=lambda n, *a, **k: _real_which(n) or (n if n in names else None))


# --- 1. 마켓 갱신이 플러그인 비교 전에 · 실패한 마켓은 「확인 못 함」 ---------
def test_marketplace_refresh_before_compare():
    with _fake_home() as (root, home):
        pd = cu.PLUGINS_DIR
        _write_json(pd / "known_marketplaces.json", {"good": {}, "bad": {}})
        _write_json(pd / "installed_plugins.json", {"version": 2, "plugins": {
            "a@good": [{"scope": "user", "version": "1.0.0", "installPath": str(pd / "cache/good/a/1.0.0")}],
            "b@bad": [{"scope": "user", "version": "1.0.0", "installPath": str(pd / "cache/bad/b/1.0.0")}],
        }})
        # 두 마켓 다 PC 에 받아 둔 사본은 1.1.0 을 말한다 — bad 는 갱신이 실패했으니 믿지 않는다
        for mkt, name in (("good", "a"), ("bad", "b")):
            _write_json(pd / "marketplaces" / mkt / ".claude-plugin" / "marketplace.json",
                        {"plugins": [{"name": name, "version": "1.1.0"}]})
        events = []

        def fake_run(cmd, **kw):
            if cmd[:4] == ["claude", "plugin", "marketplace", "update"]:
                assert "--json" in cmd and kw.get("timeout") == 60, (cmd, kw)
                events.append(("update", cmd[4]))
                if cmd[4] == "bad":
                    return 1, json.dumps({"command": "marketplace-update", "marketplace": "bad",
                                          "outcome": "failed", "message": "auth expired"}), "x Failed"
                return 0, "Refreshing...\n" + json.dumps({"command": "marketplace-update",
                                                          "outcome": "ok", "marketplace": cmd[4]}), ""
            raise AssertionError(f"unexpected command {cmd}")

        real_scan_plugins = cu.scan_plugins

        def spy_scan_plugins(*a, **kw):
            events.append(("scan_plugins",))
            return real_scan_plugins(*a, **kw)

        with _stub_scan(markets=False), mock.patch.object(cu, "run", side_effect=fake_run), \
             mock.patch.object(cu, "scan_plugins", side_effect=spy_scan_plugins):
            rc, out = _out(cu.cmd_scan)
        assert rc == 0, out
        data = json.loads(out)
        updates = [i for i, e in enumerate(events) if e[0] == "update"]
        assert {events[i][1] for i in updates} == {"good", "bad"}, events
        assert events.index(("scan_plugins",)) > max(updates), f"refresh must precede compare: {events}"
        by = {i["id"]: i for i in data["items"]}
        assert by["plugin:a@good"]["needs_update"] is True, by["plugin:a@good"]
        b = by["plugin:b@bad"]
        assert b["latest"] is None and b["needs_update"] is None, (
            f"failed market must be unknown, not judged from the stale copy: {b}")
        errs = [e for e in data["source_errors"] if e["source"] == "marketplace:bad"]
        assert len(errs) == 1 and "auth expired" in errs[0]["error"], data["source_errors"]
        assert not any(e["source"] == "marketplace:good" for e in data["source_errors"])


test("cu: marketplace refresh runs before plugin compare; failed market -> unknown",
     test_marketplace_refresh_before_compare)


# --- 2. 뒤처진 스킬 저장소 = auto · 수정 중 = hold ------------------------
def test_skillrepo_behind_and_dirty():
    with _fake_home() as (root, home):
        bare, mine = _new_remote(root, "skills", {"k/SKILL.md": "v1\n"})
        other = _clone(root, bare, "other")
        _commit(other, {"k/SKILL.md": "v2\n"})
        _git(other, "push", "-q")
        _skill_link(home, ".claude", "k", mine / "k")
        _skill_link(home, ".agents", "k", mine / "k")  # 같은 저장소 두 번 → 한 항목

        items, err = cu.scan_skillrepo()
        assert err is None, err
        assert len(items) == 1, items
        it = items[0]
        assert it["id"] == "skillrepo:" + mine.as_posix(), it["id"]
        assert it["source"] == "skillrepo" and it["name"] == "skills", it
        assert it["risk"] == "auto" and it["needs_update"] is True, it

        rc, out = _out(cu.cmd_upgrade, it["id"])
        assert rc == 0, out
        assert (mine / "k/SKILL.md").read_bytes() == b"v2\n"
        again = cu.scan_skillrepo()[0][0]
        assert again["needs_update"] is False and again["risk"] == "auto", again

        _commit(other, {"k/SKILL.md": "v3\n"})
        _git(other, "push", "-q")
        (mine / "k/SKILL.md").write_bytes(b"local edit\n")
        dirty = cu.scan_skillrepo()[0][0]
        assert dirty["risk"] == "hold" and dirty["hold_reason"] == "수정 중인 파일 있음", dirty

        _git(mine, "checkout", "--", "k/SKILL.md")
        _commit(mine, {"k/mine.md": "mine\n"})
        ahead = cu.scan_skillrepo()[0][0]
        assert ahead["risk"] == "hold" and ahead["hold_reason"] == "원격보다 앞선 커밋 있음", ahead


test("cu: skillrepo behind -> auto, dirty -> hold", test_skillrepo_behind_and_dirty)


# --- 3. 무시된 하위 저장소는 잡고, 하위 모듈은 뺀다 -------------------------
def test_nested_ignored_repo_and_submodule():
    with _fake_home() as (root, home):
        sbare, _sw = _new_remote(root, "subsrc", {"s.md": "s\n"})
        _pbare, parent = _new_remote(root, "parent", {".gitignore": "vendor/\n",
                                                      "skills/a/SKILL.md": "a\n"})
        _git(parent, "submodule", "add", "-q", str(sbare), "sub")
        _git(parent, "commit", "-qm", "sub")
        _git(parent, "push", "-q")
        vbare, vw = _new_remote(root, "vendorsrc", {"v.md": "v1\n"})
        vendor = _clone(parent, vbare, "vendor")
        _commit(vw, {"v.md": "v2\n"})
        _git(vw, "push", "-q")
        _skill_link(home, ".claude", "a", parent / "skills/a")
        _skill_link(home, ".claude", "subskill", parent / "sub")  # 하위 모듈을 가리키는 스킬

        items, err = cu.scan_skillrepo()
        assert err is None, err
        ids = {i["id"] for i in items}
        assert ids == {"skillrepo:" + parent.as_posix(), "skillrepo:" + vendor.as_posix()}, ids
        v = next(i for i in items if i["id"] == "skillrepo:" + vendor.as_posix())
        assert v["risk"] == "auto" and v["needs_update"] is True, v
        rc, out = _out(cu.cmd_upgrade, v["id"])
        assert rc == 0, out
        v2 = next(i for i in cu.scan_skillrepo()[0] if i["id"] == v["id"])
        assert v2["needs_update"] is False, v2


test("cu: nested ignored repo found, submodule skipped", test_nested_ignored_repo_and_submodule)


# --- 복사본 스킬 공용 준비 ----------------------------------------------------
def _skillcopy_fixture(root, home):
    """원본(bare+작업본) · 사본 저장소(bare+clone, 원본 표시 포함) · 스킬 링크."""
    ubare, uw = _new_remote(root, "upstream", {
        "skills/foo/a.md": "a1\n", "skills/foo/b.md": "b1\n",
        "skills/foo/sub/c.txt": "c1\n", "README.md": "r\n"})
    u1 = _git(uw, "rev-parse", "HEAD")
    marker = json.dumps({"git": str(ubare), "path": "skills/foo", "synced": u1,
                         "note": "keep me"}, indent=2) + "\n"
    cbare, repo = _new_remote(root, "copyrepo", {
        "copies/foo/a.md": b"a1\r\n",  # 줄 끝만 다른 사본 — 같은 것으로 본다
        "copies/foo/b.md": "b1\n",
        "copies/foo/sub/c.txt": "c1\n",
        "copies/foo/notes.log": "copy only\n",
        "copies/foo/.upstream.json": marker})
    copy = repo / "copies" / "foo"
    _skill_link(home, ".claude", "foo", copy)
    return {"ubare": ubare, "uw": uw, "u1": u1, "cbare": cbare, "repo": repo, "copy": copy,
            "marker": marker, "id": "skillcopy:" + copy.as_posix()}


def _push_upstream(fx, files):
    sha = _commit(fx["uw"], files)
    _git(fx["uw"], "push", "-q")
    return sha


def _snap(d):
    return {p.relative_to(d).as_posix(): p.read_bytes() for p in d.rglob("*") if p.is_file()}


# --- 4. 원본이 바뀐 사본을 맞추고, 표시를 올리고, 사본 전용 파일은 남긴다 -----
def test_skillcopy_update():
    with _fake_home() as (root, home):
        fx = _skillcopy_fixture(root, home)
        items, err = cu.scan_skillcopy()
        assert err is None and len(items) == 1, (items, err)
        assert items[0]["id"] == fx["id"] and items[0]["needs_update"] is False, items[0]

        _push_upstream(fx, {"README.md": "r2\n"})  # 경로 밖만 바뀜 → 여전히 최신
        assert cu.scan_skillcopy()[0][0]["needs_update"] is False

        u2 = _push_upstream(fx, {"skills/foo/a.md": "a2\n", "skills/foo/d.md": "d2\n",
                                 "skills/foo/b.md": None})
        it = cu.scan_skillcopy()[0][0]
        assert it["risk"] == "auto" and it["needs_update"] is True, it
        assert it["installed"] == fx["u1"][:12] and it["latest"] == u2[:12], it

        rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 0, out
        c = fx["copy"]
        assert (c / "a.md").read_bytes() == b"a2\n"
        assert (c / "d.md").read_bytes() == b"d2\n"
        assert (c / "sub/c.txt").read_bytes() == b"c1\n"
        assert (c / "b.md").read_bytes() == b"b1\n", "원본에서 사라진 파일은 지우지 않는다"
        assert (c / "notes.log").read_bytes() == b"copy only\n", "사본 전용 파일은 남는다"
        assert (c / ".upstream.json").read_bytes() == fx["marker"].replace(fx["u1"], u2).encode(), (
            "synced 만 바뀌고 다른 키·들여쓰기는 그대로여야 한다")
        assert "1" in out and "사라진" in out, out
        assert cu.scan_skillcopy()[0][0]["needs_update"] is False


test("cu: skillcopy updates to upstream, bumps synced, keeps copy-only files", test_skillcopy_update)


# --- 5. 사본이 든 저장소를 먼저 당기고, 이미 같으면 쓰지 않는다 ---------------
def test_skillcopy_pull_first():
    with _fake_home() as (root, home):
        fx = _skillcopy_fixture(root, home)
        u2 = _push_upstream(fx, {"skills/foo/a.md": "a2\n"})
        other = _clone(root, fx["cbare"], "otherpc")  # 다른 PC 가 이미 맞춰 올렸다
        mk = (other / "copies/foo/.upstream.json").read_bytes().decode("utf-8")
        _commit(other, {"copies/foo/a.md": "a2\n",
                        "copies/foo/.upstream.json": mk.replace(fx["u1"], u2)})
        _git(other, "push", "-q")

        with mock.patch.object(cu, "_skillcopy_apply", wraps=cu._skillcopy_apply) as spy:
            rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 0, out
        assert spy.call_count == 0, "already synced after the pull — nothing must be written"
        assert _git(fx["repo"], "status", "--porcelain") == ""
        assert _git(fx["repo"], "rev-parse", "HEAD") == _git(other, "rev-parse", "HEAD")
        assert (fx["copy"] / "a.md").read_bytes() == b"a2\n"


test("cu: skillcopy pulls containing repo first and skips identical write", test_skillcopy_pull_first)


# --- 6. uv 판정 4종 ------------------------------------------------------------
def test_uv_verdicts():
    with _fake_home() as (root, home):
        tools = root / "uvtools"

        def dist(tool, dist_dir, direct=None, layout="Lib/site-packages"):
            di = tools / tool / layout / dist_dir
            di.mkdir(parents=True)
            if direct:
                (di / "direct_url.json").write_text(json.dumps(direct), encoding="utf-8")

        dist("earshot", "earshot-1.0.0.dist-info",
             {"url": "https://example.invalid/earshot", "vcs_info": {"vcs": "git", "commit_id": "a" * 40}})
        dist("rea-video", "rea_video-0.1.0.dist-info",
             {"url": "https://example.invalid/rea", "vcs_info": {
                 "vcs": "git", "commit_id": "c" * 40, "requested_revision": "v0.1.0"}},
             layout="lib/python3.9/site-packages")
        dist("browser-use", "browser_use-0.13.10.dist-info")
        dist("tinybird", "tinybird-5.0.3.dist-info")
        dist("claude-real-video", "claude_real_video-0.10.7.dist-info")
        listing = "\n".join([
            "browser-use v0.13.10 [required: ==0.13.10]", "- browser-use",
            "claude-real-video v0.10.7", "- crv",
            "earshot v1.0.0 [required:  git+https://example.invalid/earshot]", "- earshot",
            "rea-video v0.1.0 [required:  git+https://example.invalid/rea@v0.1.0]", "- rea-video",
            "tinybird v5.0.3", "- tb"])

        def fake_run(cmd, **kw):
            if cmd[:3] == ["uv", "tool", "list"]:
                assert "--show-version-specifiers" in cmd, cmd
                return 0, listing, ""
            if cmd[:3] == ["uv", "tool", "dir"]:
                return 0, str(tools), ""
            if cmd[:2] == ["git", "ls-remote"]:
                url = "https://example.invalid/earshot"
                assert url in cmd, f"pinned git tool looked up: {cmd}"
                assert cmd[cmd.index(url) - 1] == "--", f"url must follow -- : {cmd}"
                return 0, "b" * 40 + "\tHEAD", ""
            raise AssertionError(f"unexpected command {cmd}")

        pypi = {"claude-real-video": "0.10.9", "tinybird": "6.0.0"}

        def fake_json(url):
            name = url.split("/pypi/")[1].split("/")[0]
            assert name in pypi, f"pinned tool must not be looked up: {url}"
            return {"info": {"version": pypi[name]}}

        with mock.patch.object(cu.shutil, "which", return_value="uv"), \
             mock.patch.object(cu, "run", side_effect=fake_run), \
             mock.patch.object(cu, "github_json", side_effect=fake_json):
            items, err = cu.scan_uv()
        assert err is None, err
        cu._classify_items(items)
        by = {i["id"]: i for i in items}
        assert set(by) == {"uv:earshot", "uv:rea-video", "uv:browser-use", "uv:tinybird",
                           "uv:claude-real-video"}, sorted(by)
        e = by["uv:earshot"]
        assert e["source"] == "uv" and e["risk"] == "auto" and e["needs_update"] is True, e
        assert e["installed"] == "a" * 12 and e["latest"] == "b" * 12, e
        for pinned in ("uv:rea-video", "uv:browser-use"):
            p = by[pinned]
            assert p["risk"] == "hold" and p["hold_reason"] == "설치 때 판을 고정함", p
        t = by["uv:tinybird"]
        assert t["risk"] == "hold" and t["needs_update"] is True and "메이저" in t["hold_reason"], t
        c = by["uv:claude-real-video"]
        assert c["risk"] == "auto" and c["needs_update"] is True and c["latest"] == "0.10.9", c

        with mock.patch.object(cu.shutil, "which", return_value=None), \
             mock.patch.object(cu, "run", side_effect=AssertionError("no uv -> no command")):
            assert cu.scan_uv() == ([], None)

        with mock.patch.object(cu.subprocess, "call", return_value=0) as m:
            rc, _ = _out(cu.cmd_upgrade, "uv:earshot")
        assert rc == 0 and m.call_args[0][0][1:] == ["tool", "upgrade", "earshot"], m.call_args


test("cu: uv verdicts (git sha, pinned, major, no uv)", test_uv_verdicts)


# --- 7. 옛 판 링크 재지정 · 없는 경로는 걷기 · 실패하면 원래 링크 ------------
def test_stale_links():
    with _fake_home() as (root, home):
        pd = cu.PLUGINS_DIR
        old = pd / "cache/mkt/plug/1.0.0"
        new = pd / "cache/mkt/plug/2.0.0"
        _write(old, {"skills/a/SKILL.md": "a1\n", "skills/gone/SKILL.md": "g1\n"})
        _write(new, {"skills/a/SKILL.md": "a2\n"})
        _write_json(pd / "installed_plugins.json", {"version": 2, "plugins": {
            "plug@mkt": [{"scope": "user", "version": "2.0.0", "installPath": str(new)}]}})
        la = _skill_link(home, ".agents", "a", old / "skills/a")
        lg = _skill_link(home, ".agents", "gone", old / "skills/gone")
        lc = _skill_link(home, ".claude", "cur", new / "skills/a")

        items, err = cu.scan_links()
        assert err is None and [i["id"] for i in items] == ["links:__stale__"], (items, err)
        assert items[0]["source"] == "links" and items[0]["risk"] == "auto", items[0]
        assert items[0]["needs_update"] is True and "2" in items[0]["note"], items[0]

        rc, out = _out(cu.cmd_upgrade, "links:__stale__")
        assert rc == 0, out
        assert cu._is_link(la) and _same_path(la, new / "skills/a"), os.path.realpath(la)
        assert not os.path.lexists(lg), "a link whose path is gone in the new version is removed"
        assert _same_path(lc, new / "skills/a")
        assert (old / "skills/gone/SKILL.md").exists() and (old / "skills/a/SKILL.md").exists(), (
            "the old cache version must not be touched")
        assert cu.scan_links() == ([], None)

        lf = _skill_link(home, ".codex", "f", old / "skills/a")
        with mock.patch.object(cu, "_make_link", return_value=False):
            rc, out = _out(cu.cmd_upgrade, "links:__stale__")
        assert rc == 1, out
        assert cu._is_link(lf) and _same_path(lf, old / "skills/a"), "failed relink must restore the link"
        assert [p.name for p in (home / ".codex/skills").iterdir()] == ["f"], "no leftovers"


test("cu: stale plugin links relinked, missing removed, failure restores", test_stale_links)


# --- 8. 손으로 고친 사본은 덮어쓰지 않는다 -------------------------------------
def test_skillcopy_hand_edited_held():
    with _fake_home() as (root, home):
        fx = _skillcopy_fixture(root, home)
        _commit(fx["repo"], {"copies/foo/b.md": "b1 hand edit\n"})
        _git(fx["repo"], "push", "-q")
        _push_upstream(fx, {"skills/foo/a.md": "a2\n"})
        it = cu.scan_skillcopy()[0][0]
        assert it["risk"] == "hold" and it["hold_reason"] == "사본을 손으로 고침", it
        before = _snap(fx["copy"])
        rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 3 and "사본을 손으로 고침" in out, (rc, out)
        assert _snap(fx["copy"]) == before


test("cu: hand-edited copy is held, not overwritten", test_skillcopy_hand_edited_held)


# --- 10. npm 설치 스크립트 차단 -------------------------------------------------
NPM_ALLOW_WARN = """npm warn allow-scripts 2 packages have install scripts not yet covered by allowScripts:
npm warn allow-scripts   @astryxdesign/cli@0.7.19 (postinstall: node scripts/postinstall.mjs)
npm warn allow-scripts   esbuild@0.28.2 (postinstall: node install.js)
npm warn allow-scripts
npm warn allow-scripts Run `npm install -g --allow-scripts=@astryxdesign/cli,esbuild` to allow these scripts once, or `npm config set allow-scripts=@astryxdesign/cli,esbuild --location=user` to allow them for all global installs.
"""


def test_npm_allow_scripts():
    assert cu.parse_npm_blocked_scripts(NPM_ALLOW_WARN) == ["@astryxdesign/cli", "esbuild"]
    assert cu.parse_npm_blocked_scripts("added 1 package in 2s\n") == []
    with _fake_home() as (root, home):
        groot = root / "npm-root"
        gprefix = root / "npm-prefix"
        _write_json(groot / "@astryxdesign/cli/package.json",
                    {"name": "@astryxdesign/cli", "bin": {"astryx": "bin/astryx.js"}})
        _write(gprefix, {("astryx.cmd" if os.name == "nt" else "bin/astryx"): "shim\n"})

        def run_with(warn, version_rc):
            calls = []

            def fake(cmd, *a, **kw):
                calls.append([str(x) for x in cmd])
                if "install" in cmd:
                    return subprocess.CompletedProcess(cmd, 0, "added 2 packages\n", warn)
                if "root" in cmd:
                    return subprocess.CompletedProcess(cmd, 0, str(groot) + "\n", "")
                if "prefix" in cmd:
                    return subprocess.CompletedProcess(cmd, 0, str(gprefix) + "\n", "")
                if "--version" in cmd:
                    return subprocess.CompletedProcess(cmd, version_rc, "0.7.19\n" if not version_rc else "",
                                                       "" if not version_rc else "Error: Cannot find module")
                raise AssertionError(f"unexpected command {cmd}")

            with mock.patch.object(cu.subprocess, "run", side_effect=fake):
                rc, out = _out(cu._upgrade_npm, "@astryxdesign/cli")
            for c in calls:
                assert not any("allow-scripts" in x or x == "config" for x in c), (
                    f"install scripts must never be auto-allowed: {c}")
            return rc, out, calls

        rc, out, calls = run_with(NPM_ALLOW_WARN, 1)
        assert rc == 1, out
        assert "npm install -g --allow-scripts=@astryxdesign/cli,esbuild @astryxdesign/cli" in out, out
        assert any(os.path.basename(c[0]).lower().split(".")[0] == "astryx" and "--version" in c
                   for c in calls), calls

        rc, out, _ = run_with(NPM_ALLOW_WARN, 0)
        assert rc == 0 and "allow-scripts" in out, out

        rc, out, calls = run_with("", 0)
        assert rc == 0 and len(calls) == 1, calls


test("cu: npm allow-scripts blocked packages parsed, smoke-fail gives command, never auto-allows",
     test_npm_allow_scripts)


# --- 12. report: 목록에서 빠진 npm 항목 = 올라감 ---------------------------------
def test_report_npm_missing_is_upgraded():
    with _fake_home() as (root, home):
        npm = ["wrangler", "pyright", "mcporter", "undici", "@astryxdesign/cli", "esbuild", "vercel"]

        def row(i, src, inst, lat, nu, risk="auto", reason=None):
            return {"id": i, "source": src, "installed": inst, "latest": lat,
                    "needs_update": nu, "risk": risk, "hold_reason": reason}

        before = [row(f"npm:{n}", "npm", "1.0.0", "1.1.0", True) for n in npm] + [
            row("npm:@railway/cli", "npm", "4.65.0", "5.30.1", True, "hold", "메이저 버전 점프"),
            row("plugin:x@m", "plugin", "1.0.0", "1.0.0", False),
            row("plugin:y@m", "plugin", "1.0.0", "1.1.0", True),
            row("plugin:z@m", "plugin", "1.0.0", "1.1.0", True),
        ]
        after = [
            row("npm:@railway/cli", "npm", "4.65.0", "5.30.1", True, "hold", "메이저 버전 점프"),
            row("plugin:x@m", "plugin", "1.0.0", "1.0.0", False),
            row("plugin:y@m", "plugin", "1.1.0", "1.1.0", False),
            row("plugin:z@m", "plugin", "1.0.0", "1.1.0", True),
        ]
        _write_json(cu.SNAPSHOT_PATH, {"items": before})
        # 목록에서 사라진 것을 「올라감」으로 세려면 이번 실행에서 올린 기록(rc=0)이 있어야 한다
        _write_json(cu.SNAPSHOT_PATH.with_name("cu-last-run.json"),
                    [{"id": f"npm:{n}", "rc": 0, "at": "t"} for n in npm])
        after_path = root / "after.json"
        _write_json(after_path, {"items": after})
        rc, out = _out(cu.cmd_report, str(after_path))
        assert rc == 0, out
        rep = json.loads(out)
        assert sorted(r["id"] for r in rep["upgraded"]) == sorted(
            [f"npm:{n}" for n in npm] + ["plugin:y@m"]), rep["upgraded"]
        assert [r["id"] for r in rep["failed"]] == ["plugin:z@m"], rep["failed"]
        assert [r["id"] for r in rep["held"]] == ["npm:@railway/cli"], rep["held"]
        assert [r["id"] for r in rep["unchanged"]] == ["plugin:x@m"], rep["unchanged"]
        w = next(r for r in rep["upgraded"] if r["id"] == "npm:wrangler")
        assert w["before"] == "1.0.0" and w["after"] == "1.1.0" and w["reason"], w
        with mock.patch.object(cu.sys, "argv", ["cu.py", "report", str(after_path)]):
            rc, _ = _out(cu.main)
        assert rc == 0


test("cu: report marks npm items missing after upgrade as upgraded", test_report_npm_missing_is_upgraded)


# --- 15. 짝이 never · 없음 · 실패면 사본은 그대로 --------------------------------
def test_skillcopy_pair_guards():
    # 짝 소스 도구가 PATH 에 있는지도 보므로 PC 마다 결과가 갈리지 않게 고정한다
    with _fake_home() as (root, home), _which_with("uv", "winget"):
        fx = _skillcopy_fixture(root, home)
        _push_upstream(fx, {"skills/foo/a.md": "a2\n"})
        c = fx["copy"]
        base = json.loads(fx["marker"])

        def with_pair(pair):
            (c / ".upstream.json").write_bytes((json.dumps(dict(base, pairs=pair), indent=4) + "\n").encode())
            return _snap(c)

        pg = {"id": "winget:PostgreSQL.PostgreSQL.18", "kind": "winget", "source": "winget",
              "name": "PostgreSQL", "installed": "18.4-1", "latest": "18.4-2",
              "upgrade_cmd": "", "can_auto": True, "note": None}
        ear = {"id": "uv:earshot", "kind": "uv", "source": "uv", "name": "earshot",
               "installed": "a" * 12, "latest": "b" * 12, "risk": "auto", "hold_reason": None,
               "upgrade_cmd": "uv tool upgrade earshot", "can_auto": True, "note": None}
        nothing_runs = mock.patch.object(cu.subprocess, "call", side_effect=AssertionError("must not run"))

        before = with_pair("winget:PostgreSQL.PostgreSQL.18")
        with mock.patch.object(cu, "scan_winget", side_effect=lambda: ([dict(pg)], None)), \
             mock.patch.object(cu, "_is_elevated", return_value=True), nothing_runs:
            rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 3 and _snap(c) == before, (rc, out)  # 3 = 보류 사유로 실행하지 않음

        before = with_pair("uv:no-such-tool")
        with mock.patch.object(cu, "scan_uv", side_effect=lambda: ([dict(ear)], None)), nothing_runs:
            rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 3 and "짝 항목을 찾지 못함" in out and _snap(c) == before, (rc, out)

        before = with_pair("rm -rf ~")  # 스캔 항목 id 가 아니면 명령으로 쓰지 않는다
        with nothing_runs:
            rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 3 and _snap(c) == before, (rc, out)

        before = with_pair("uv:earshot")
        with mock.patch.object(cu, "scan_uv", side_effect=lambda: ([dict(ear)], None)), \
             mock.patch.object(cu.subprocess, "call", return_value=1) as call:
            rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 1 and _snap(c) == before, (rc, out)
        assert call.call_count == 1 and call.call_args[0][0][1:] == ["tool", "upgrade", "earshot"]

        # 짝이 실제로 올라간 것이 재스캔으로 확인되면 그때 사본을 바꾼다
        scans = iter([([dict(ear)], None), ([dict(ear, latest="a" * 12)], None)])
        with mock.patch.object(cu, "scan_uv", side_effect=lambda: next(scans)), \
             mock.patch.object(cu.subprocess, "call", return_value=0):
            rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 0, out
        assert (c / "a.md").read_bytes() == b"a2\n"


test("cu: pair never/missing/failing leaves copy untouched", test_skillcopy_pair_guards)


# --- 16. 여러 범위에 설치된 플러그인은 낡은 범위만 ----------------------------
def test_multi_scope_plugin():
    with _fake_home() as (root, home):
        pd = cu.PLUGINS_DIR
        proj = root / "proj"
        proj.mkdir()
        _write_json(pd / "installed_plugins.json", {"version": 2, "plugins": {
            "x@m": [
                {"scope": "user", "version": "1.0.0", "installPath": str(pd / "cache/m/x/1.0.0")},
                {"scope": "project", "version": "1.1.0", "projectPath": str(proj),
                 "installPath": str(pd / "cache/m/x/1.1.0")},
            ],
            "y@m": [{"scope": "user", "version": "1.1.0", "installPath": str(pd / "cache/m/y/1.1.0")}],
        }})
        _write_json(pd / "marketplaces/m/.claude-plugin/marketplace.json",
                    {"plugins": [{"name": "x", "version": "1.1.0"}, {"name": "y", "version": "1.1.0"}]})
        items = cu.scan_plugins()
        cu._classify_items(items)
        by = {i["id"]: i for i in items}
        pid = f"plugin:x@m#project:{proj}"
        assert set(by) == {"plugin:x@m#user", pid, "plugin:y@m"}, sorted(by)
        assert by["plugin:x@m#user"]["needs_update"] is True
        assert by[pid]["needs_update"] is False
        assert [t["id"] for t in cu.upgrade_targets(items, "default")] == ["plugin:x@m#user"]

        with mock.patch.object(cu.subprocess, "call", return_value=0) as m:
            rc, _ = _out(cu.cmd_upgrade, "plugin:x@m#user")
        assert rc == 0 and m.call_count == 1
        assert m.call_args[0][0][1:] == ["plugin", "update", "x@m", "--scope", "user"], m.call_args
        assert m.call_args[1].get("cwd") is None

        with mock.patch.object(cu.subprocess, "call", return_value=0) as m:
            rc, _ = _out(cu.cmd_upgrade, pid)
        assert m.call_args[0][0][1:] == ["plugin", "update", "x@m", "--scope", "project"], m.call_args
        assert m.call_args[1].get("cwd") == str(proj)


test("cu: multi-scope plugin upgrades only the stale scope", test_multi_scope_plugin)


# --- 17. 스캔 출력은 정해진 소스 순서 ----------------------------------------
def test_scan_fixed_order():
    def mk(src, n):
        return {"id": f"{src}:{n}", "kind": src, "source": src, "name": n, "installed": "1.0.0",
                "latest": "1.0.0", "risk": "auto", "hold_reason": None, "upgrade_cmd": "",
                "can_auto": True, "note": None}

    results = {
        "scan_claude": mk("cli", "claude"),
        "scan_plugins": [mk("plugin", "p1@m"), mk("plugin", "p2@m")],
        "scan_skillrepo": ([mk("brew", "b"), mk("skillrepo", "r1")], None),
        "scan_uv": ([mk("links", "__stale__"), mk("uv", "u")], None),
        "scan_winget": ([mk("npm", "n"), mk("winget", "W.W"), mk("skillcopy", "c")], None),
        "scan_npm_global": ([mk("skillrepo", "r0"), mk("pip", "__all__")], None),
        "scan_brew": ([mk("vscode", "__all__")], None),
    }
    with _stub_scan(results), mock.patch.object(cu, "_is_elevated", return_value=True):
        rc, out = _out(cu.cmd_scan)
    assert rc == 0, out
    ids = [i["id"] for i in json.loads(out)["items"]]
    assert ids == ["cli:claude", "plugin:p1@m", "plugin:p2@m", "skillrepo:r1", "skillrepo:r0",
                   "uv:u", "skillcopy:c", "links:__stale__", "winget:W.W", "npm:n",
                   "vscode:__all__", "pip:__all__", "brew:b"], ids


test("cu: scan output follows fixed source order", test_scan_fixed_order)


# =========================================================================
# [16] 12-05 교차 리뷰 반영 — 데이터 보호·오판 재현 시험
# =========================================================================
print("\n[16] review fixes (copy safety, pairs, links, report)")


def _git_in(cwd, args, stdin):
    # 바이트로 넘긴다 — 텍스트 모드는 Windows 에서 \n 을 \r\n 으로 바꿔 mktree 이름이 깨진다
    p = subprocess.run(["git"] + GIT_CFG + list(args), cwd=str(cwd), input=stdin.encode("utf-8"),
                       capture_output=True)
    assert p.returncode == 0, f"git {' '.join(args)} failed: {p.stderr.decode('utf-8', 'replace').strip()}"
    return p.stdout.decode("utf-8").strip()


def _push_tree_with_name(fx, name):
    """원본 skills/foo 아래에 이상한 이름의 파일을 plumbing 으로 넣어 push (작업 트리로는 못 만든다)."""
    uw = fx["uw"]
    blob = _git_in(uw, ["hash-object", "-w", "--stdin"], "bad\n")

    def swap(listing, entry, oid):
        return "\n".join(f"040000 tree {oid}\t{entry}" if ln.endswith("\t" + entry) else ln
                         for ln in listing.splitlines()) + "\n"

    t_foo = _git_in(uw, ["mktree"], _git(uw, "ls-tree", "HEAD:skills/foo") + f"\n100644 blob {blob}\t{name}\n")
    t_skills = _git_in(uw, ["mktree"], swap(_git(uw, "ls-tree", "HEAD:skills"), "foo", t_foo))
    t_root = _git_in(uw, ["mktree"], swap(_git(uw, "ls-tree", "HEAD"), "skills", t_skills))
    commit = _git_in(uw, ["commit-tree", t_root, "-p", "HEAD", "-m", "bad name"], "")
    _git(uw, "push", "-q", "origin", f"{commit}:refs/heads/main")


def test_new_upstream_file_overlaps_copy_only():
    with _fake_home() as (root, home):
        fx = _skillcopy_fixture(root, home)
        _push_upstream(fx, {"skills/foo/notes.log": "upstream notes\n", "skills/foo/a.md": "a2\n"})
        it = cu.scan_skillcopy()[0][0]
        assert it["risk"] == "hold" and it["hold_reason"] == (
            "원본에 새로 생긴 파일이 사본 전용 파일과 겹침: notes.log"), it
        before = _snap(fx["copy"])
        rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 3 and _snap(fx["copy"]) == before, (rc, out)
    with _fake_home() as (root, home):  # 판정 뒤 쓰기 직전에 생긴 겹침도 막는다
        fx = _skillcopy_fixture(root, home)
        _push_upstream(fx, {"skills/foo/late.md": "upstream late\n", "skills/foo/a.md": "a2\n"})
        chk = cu._skillcopy_check(fx["copy"])
        assert chk["risk"] == "auto" and chk["needs_update"] is True, chk
        (fx["copy"] / "late.md").write_bytes(b"mine\n")
        before = _snap(fx["copy"])
        rc, out = _out(cu._skillcopy_apply, fx["copy"], chk)
        assert rc == 3 and _snap(fx["copy"]) == before, (rc, out)


test("cu: new upstream file colliding with a copy-only file is held, not overwritten",
     test_new_upstream_file_overlaps_copy_only)


def test_link_inside_copy_is_held():
    with _fake_home() as (root, home):
        fx = _skillcopy_fixture(root, home)
        outside = root / "outside"
        _write(outside, {"c.txt": "c1\n"})
        sub = fx["copy"] / "sub"
        (sub / "c.txt").unlink()
        sub.rmdir()
        assert cu._make_link(sub, outside)
        try:
            _push_upstream(fx, {"skills/foo/sub/c.txt": "c2\n", "skills/foo/a.md": "a2\n"})
            it = cu.scan_skillcopy()[0][0]
            assert it["risk"] == "hold" and it["hold_reason"] == (
                "사본 안에 링크가 있어 쓰지 않음: sub/c.txt"), it
            rc, out = _out(cu.cmd_upgrade, fx["id"])
            assert rc == 3, out
            assert (outside / "c.txt").read_bytes() == b"c1\n", "must not write through a link"
            assert (fx["copy"] / "a.md").read_bytes() == b"a1\r\n", "nothing at all is written"
        finally:
            (os.rmdir if os.name == "nt" else os.unlink)(sub)


test("cu: link inside a copy holds the whole copy, nothing written through it", test_link_inside_copy_is_held)


def test_bad_upstream_names_are_held():
    for name in ("..", "c:d.md", "a\\b.md", ".git"):
        with _fake_home() as (root, home):
            fx = _skillcopy_fixture(root, home)
            _push_upstream(fx, {"skills/foo/a.md": "a2\n"})
            _push_tree_with_name(fx, name)
            it = cu.scan_skillcopy()[0][0]
            assert it["risk"] == "hold" and name in (it["hold_reason"] or ""), (name, it)
            before = _snap(fx["copy"])
            rc, out = _out(cu.cmd_upgrade, fx["id"])
            assert rc == 3 and _snap(fx["copy"]) == before, (name, rc, out)


test("cu: unsafe upstream tree names hold the copy with zero writes", test_bad_upstream_names_are_held)


def test_file_folder_conflict_and_rollback():
    with _fake_home() as (root, home):  # 사본의 파일 자리에 원본은 폴더를 만든다
        fx = _skillcopy_fixture(root, home)
        _write(fx["copy"], {"x": "copy-only file named x\n"})
        _push_upstream(fx, {"skills/foo/a.md": "a2\n", "skills/foo/x/y.md": "y\n"})
        it = cu.scan_skillcopy()[0][0]
        assert it["risk"] == "hold" and "x/y.md" in (it["hold_reason"] or ""), it
        before = _snap(fx["copy"])
        rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 3 and _snap(fx["copy"]) == before, (rc, out)
    with _fake_home() as (root, home):  # 쓰는 도중 실패하면 되돌린다
        fx = _skillcopy_fixture(root, home)
        _push_upstream(fx, {"skills/foo/a.md": "a2\n", "skills/foo/d.md": "d\n",
                            "skills/foo/new/e.md": "e\n"})
        before = _snap(fx["copy"])
        real_replace = cu._replace_bytes
        calls = []

        def flaky(dst, data, *rest):  # 세 번째 파일 쓰기에서 실패 — 되돌리기 쓰기는 진짜로
            calls.append(dst)
            if len(calls) == 3:
                raise OSError("disk full (simulated)")
            return real_replace(dst, data, *rest)

        with mock.patch.object(cu, "_replace_bytes", side_effect=flaky):
            rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 1, out
        assert _snap(fx["copy"]) == before, "a failed write must restore the copy byte for byte"
        assert not (fx["copy"] / "new").exists(), "folders made by the failed write are removed"


test("cu: file/folder conflict holds with zero writes; a failing write rolls back",
     test_file_folder_conflict_and_rollback)


def test_pair_absent_from_outdated_list():
    real_run = cu.run
    with _fake_home() as (root, home), _which_with("npm", "winget"):
        fx = _skillcopy_fixture(root, home)
        _push_upstream(fx, {"skills/foo/a.md": "a2\n"})
        c = fx["copy"]
        base = json.loads(fx["marker"])

        def with_pair(pair):
            (c / ".upstream.json").write_bytes((json.dumps(dict(base, pairs=pair), indent=4) + "\n").encode())
            return _snap(c)

        def npm_ls(installed):
            def fake(cmd, *a, **k):
                if cmd[:2] == ["npm", "ls"]:
                    deps = {cmd[-1]: {"version": "1.0.0"}} if installed else {}
                    return (0 if installed else 1), json.dumps({"dependencies": deps}), ""
                return real_run(cmd, *a, **k)
            return mock.patch.object(cu, "run", side_effect=fake)

        none_outdated = mock.patch.object(cu, "scan_npm_global", return_value=([], None))
        before = with_pair("npm:@no-such/pkg")
        with none_outdated, npm_ls(False):
            rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 3 and "짝이 설치되어 있지 않음" in out and _snap(c) == before, (rc, out)

        before = with_pair("winget:Some.Tool")
        with mock.patch.object(cu, "scan_winget", return_value=([], None)):
            rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 3 and "짝 판을 확인하지 못함" in out and _snap(c) == before, (rc, out)

        before = with_pair("npm:@hypit/hypit")
        with mock.patch.object(cu, "scan_npm_global", return_value=([], "npm: timeout")):
            rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 1 and _snap(c) == before, (rc, out)

        with_pair("npm:@hypit/hypit")  # 설치돼 있고 실행되며 낡지 않았다 → 사본을 맞춘다
        with none_outdated, npm_ls(True), mock.patch.object(cu, "_npm_bin_works", return_value=True):
            rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 0 and (c / "a.md").read_bytes() == b"a2\n", (rc, out)


test("cu: pair missing from an outdated-only list is verified installed, else held",
     test_pair_absent_from_outdated_list)


def test_containing_repo_not_pullable_stops_copy():
    with _fake_home() as (root, home):
        fx = _skillcopy_fixture(root, home)
        _push_upstream(fx, {"skills/foo/a.md": "a2\n"})
        other = _clone(root, fx["cbare"], "otherpc")
        _commit(other, {"unrelated.md": "x\n"})
        _git(other, "push", "-q")
        (fx["repo"] / "junk.txt").write_bytes(b"untracked\n")
        head = _git(fx["repo"], "rev-parse", "HEAD")
        before = _snap(fx["copy"])
        rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 3 and "pull --ff-only" in out, (rc, out)
        assert _snap(fx["copy"]) == before and _git(fx["repo"], "rev-parse", "HEAD") == head


test("cu: skillcopy stops when its repo is behind but not cleanly pullable",
     test_containing_repo_not_pullable_stops_copy)


def test_skillrepo_upgrade_rechecks_state():
    with _fake_home() as (root, home):
        bare, mine = _new_remote(root, "skills", {"k/SKILL.md": "v1\n"})
        other = _clone(root, bare, "other")
        _commit(other, {"k/SKILL.md": "v2\n"})
        _git(other, "push", "-q")
        rid = "skillrepo:" + mine.as_posix()
        head = _git(mine, "rev-parse", "HEAD")
        (mine / "k/SKILL.md").write_bytes(b"local\n")
        with mock.patch.object(cu.subprocess, "call", side_effect=AssertionError("must not pull")):
            rc, out = _out(cu.cmd_upgrade, rid)
        assert rc == 3 and "수정 중인 파일 있음" in out and "pull --ff-only" in out, (rc, out)
        assert _git(mine, "rev-parse", "HEAD") == head and (mine / "k/SKILL.md").read_bytes() == b"local\n"
        _git(mine, "checkout", "--", "k/SKILL.md")
        _git(mine, "checkout", "-q", "--detach")
        with mock.patch.object(cu.subprocess, "call", side_effect=AssertionError("must not pull")):
            rc, out = _out(cu.cmd_upgrade, rid)
        assert rc == 3 and "분리된 HEAD" in out, (rc, out)


test("cu: skillrepo upgrade re-checks repo state and refuses dirty/detached", test_skillrepo_upgrade_rechecks_state)


def test_bad_pairs_value_is_held():
    for bad in (123, "", "   ", ["uv:earshot"]):
        with _fake_home() as (root, home):
            fx = _skillcopy_fixture(root, home)
            _push_upstream(fx, {"skills/foo/a.md": "a2\n"})
            mk = dict(json.loads(fx["marker"]), pairs=bad)
            (fx["copy"] / ".upstream.json").write_bytes(json.dumps(mk).encode())
            it = cu.scan_skillcopy()[0][0]
            assert it["risk"] == "hold" and it["hold_reason"] == "원본 표시를 읽지 못함", (bad, it)
            rc, out = _out(cu.cmd_upgrade, fx["id"])
            assert rc == 3, (bad, out)


test("cu: non-string or empty pairs in the marker is held, no traceback", test_bad_pairs_value_is_held)


def test_relink_considers_all_install_paths():
    with _fake_home() as (root, home):
        pd = cu.PLUGINS_DIR
        v1, v2, v3 = (pd / f"cache/mkt/plug/{v}" for v in ("1.0.0", "2.0.0", "3.0.0"))
        _write(v1, {"skills/a/SKILL.md": "1\n", "skills/b/SKILL.md": "1\n"})
        _write(v2, {"skills/a/SKILL.md": "2\n"})                       # user 판 — b 없음
        _write(v3, {"skills/a/SKILL.md": "3\n", "skills/b/SKILL.md": "3\n"})  # project 판
        proj = root / "proj"
        proj.mkdir()
        _write_json(pd / "installed_plugins.json", {"version": 2, "plugins": {"plug@mkt": [
            {"scope": "project", "version": "3.0.0", "projectPath": str(proj), "installPath": str(v3)},
            {"scope": "user", "version": "2.0.0", "installPath": str(v2)}]}})
        la = _skill_link(home, ".agents", "a", v1 / "skills/a")
        lb = _skill_link(home, ".agents", "b", v1 / "skills/b")
        l3 = _skill_link(home, ".claude", "b3", v3 / "skills/b")  # project 의 지금 판 — 옛 판 아님
        stale = {str(link): new for link, new, _skip in cu._stale_links()}
        assert set(stale) == {str(la), str(lb)}, stale
        rc, out = _out(cu.cmd_upgrade, "links:__stale__")
        assert rc == 0, out
        assert _same_path(la, v2 / "skills/a"), "user scope is preferred"
        assert _same_path(lb, v3 / "skills/b"), "falls back to an install that has the path"
        assert _same_path(l3, v3 / "skills/b")


test("cu: relink treats every install path as current and picks one that has the path",
     test_relink_considers_all_install_paths)


def test_same_scope_two_projects_get_distinct_ids():
    with _fake_home() as (root, home):
        pd = cu.PLUGINS_DIR
        pa, pb = root / "projA", root / "projB"
        pa.mkdir()
        pb.mkdir()
        _write_json(pd / "installed_plugins.json", {"version": 2, "plugins": {"x@m": [
            {"scope": "project", "version": "1.0.0", "projectPath": str(pa), "installPath": str(pd / "cache/m/x/1.0.0")},
            {"scope": "project", "version": "1.1.0", "projectPath": str(pb), "installPath": str(pd / "cache/m/x/1.1.0")},
        ]}})
        _write_json(pd / "marketplaces/m/.claude-plugin/marketplace.json",
                    {"plugins": [{"name": "x", "version": "1.1.0"}]})
        items = cu._classify_items(cu.scan_plugins())
        ida, idb = f"plugin:x@m#project:{pa}", f"plugin:x@m#project:{pb}"
        assert sorted(i["id"] for i in items) == sorted([ida, idb]), [i["id"] for i in items]
        assert [t["id"] for t in cu.upgrade_targets(items, "default")] == [ida]
        with mock.patch.object(cu.subprocess, "call", return_value=0) as m:
            rc, _ = _out(cu.cmd_upgrade, ida)
        assert rc == 0 and m.call_args[0][0][1:] == ["plugin", "update", "x@m", "--scope", "project"]
        assert m.call_args[1].get("cwd") == str(pa), m.call_args


test("cu: same scope in two projects gets distinct ids and upgrades in that project",
     test_same_scope_two_projects_get_distinct_ids)


def test_exec_bit_follows_upstream():
    with _fake_home() as (root, home):
        fx = _skillcopy_fixture(root, home)
        uw = fx["uw"]
        _write(uw, {"skills/foo/run.sh": "#!/bin/sh\necho hi\n"})
        _git(uw, "add", "-A")
        _git(uw, "update-index", "--chmod=+x", "skills/foo/run.sh", "skills/foo/b.md")  # b.md 는 비트만 바뀜
        _git(uw, "commit", "-qm", "exec")
        _git(uw, "push", "-q")
        new = _git(uw, "rev-parse", "HEAD")
        files = cu._upstream_files(cu._upstream_cache(str(fx["ubare"])), new, "skills/foo")
        assert files["run.sh"][1] == "100755" and files["b.md"][1] == "100755", files
        rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 0, out
        run_sh = fx["copy"] / "run.sh"
        assert run_sh.read_bytes() == b"#!/bin/sh\necho hi\n"
        if os.name != "nt":  # Windows 에는 실행 비트가 없다
            assert os.access(run_sh, os.X_OK) and os.access(fx["copy"] / "b.md", os.X_OK)


test("cu: executable bit from upstream mode 100755 is applied (POSIX)", test_exec_bit_follows_upstream)


def test_report_after_state_wins():
    with _fake_home() as (root, home):
        def row(i, src, inst, lat, nu, risk="auto", reason=None):
            return {"id": i, "source": src, "installed": inst, "latest": lat,
                    "needs_update": nu, "risk": risk, "hold_reason": reason}

        _write_json(cu.SNAPSHOT_PATH, {"items": [
            row("winget:Some.Big", "winget", "1.0", "2.0", True, "hold", "메이저 버전 점프"),
            row("npm:gone", "npm", "1.0.0", "1.1.0", True),
            row("links:__stale__", "links", None, None, True),
        ]})
        _write_json(cu.SNAPSHOT_PATH.with_name("cu-last-run.json"),
                    [{"id": "links:__stale__", "rc": 0, "at": "t"}])
        after_path = root / "after.json"
        _write_json(after_path, {
            "items": [row("winget:Some.Big", "winget", "2.0", "2.0", False, "hold", "메이저 버전 점프")],
            "source_errors": [{"source": "npm", "error": "npm: timeout"}], "sources_skipped": []})
        rc, out = _out(cu.cmd_report, str(after_path))
        assert rc == 0, out
        rep = json.loads(out)
        assert sorted(r["id"] for r in rep["upgraded"]) == ["links:__stale__", "winget:Some.Big"], rep
        assert [(r["id"], r["reason"]) for r in rep["failed"]] == [
            ("npm:gone", "재스캔에서 그 소스를 검사하지 못함")], rep
        assert rep["held"] == [], rep


test("cu: report uses the after state (hold run via all, unchecked source, links)", test_report_after_state_wins)


def test_clone_url_after_double_dash():
    with _fake_home() as (root, home):
        url = "--upload-pack=cu-test-should-not-run"
        calls = []
        real_run = cu.run

        def spy(cmd, *a, **k):
            calls.append([str(x) for x in cmd])
            return real_run(cmd, *a, **k)

        with mock.patch.object(cu, "run", side_effect=spy):
            assert cu._upstream_cache(url) is None
        clones = [c for c in calls if c[1:2] == ["clone"]]
        assert clones and all(c[c.index(url) - 1] == "--" for c in clones), clones


test("cu: git clone puts -- before the marker url", test_clone_url_after_double_dash)


def test_nested_ignored_repo_non_ascii_name():
    with _fake_home() as (root, home):
        _pbare, parent = _new_remote(root, "parent", {".gitignore": "벤더/\n", "skills/a/SKILL.md": "a\n"})
        vbare, _vw = _new_remote(root, "vendorsrc", {"v.md": "v1\n"})
        vendor = _clone(parent, vbare, "벤더")
        _skill_link(home, ".claude", "a", parent / "skills/a")
        ids = {i["id"] for i in cu.scan_skillrepo()[0]}
        assert "skillrepo:" + vendor.as_posix() in ids, ids


test("cu: nested ignored repo with a non-ASCII folder name is found", test_nested_ignored_repo_non_ascii_name)


def test_relink_restore_failure_reports_leftover():
    with _fake_home() as (root, home):
        pd = cu.PLUGINS_DIR
        old, new = pd / "cache/mkt/plug/1.0.0", pd / "cache/mkt/plug/2.0.0"
        _write(old, {"skills/a/SKILL.md": "1\n"})
        _write(new, {"skills/a/SKILL.md": "2\n"})
        _write_json(pd / "installed_plugins.json", {"version": 2, "plugins": {
            "plug@mkt": [{"scope": "user", "version": "2.0.0", "installPath": str(new)}]}})
        la = _skill_link(home, ".agents", "a", old / "skills/a")
        real_rename = os.rename
        n = []

        def flaky(src, dst):
            n.append(1)
            if len(n) == 2:
                raise OSError("busy (simulated)")
            return real_rename(src, dst)

        err = io.StringIO()
        with mock.patch.object(cu, "_make_link", return_value=False), \
             mock.patch.object(cu.os, "rename", side_effect=flaky), contextlib.redirect_stderr(err):
            rc, out = _out(cu.relink_stale)
        bak = la.with_name("a.cu-old")
        text = out + err.getvalue()
        assert rc == 1 and os.path.lexists(bak), (rc, text)
        assert str(bak) in text and ("Rename-Item" in text or "mv " in text), text
        os.rename(bak, la)


test("cu: relink restore failure prints the leftover .cu-old path and a manual command",
     test_relink_restore_failure_reports_leftover)


def test_upstream_fetched_once_per_scan():
    with _fake_home() as (root, home):
        fx = _skillcopy_fixture(root, home)
        copy2 = {f"copies/foo2/{p.relative_to(fx['copy']).as_posix()}": p.read_bytes()
                 for p in fx["copy"].rglob("*") if p.is_file()}
        _commit(fx["repo"], copy2)
        _skill_link(home, ".codex", "foo2", fx["repo"] / "copies/foo2")
        calls = []
        real_run = cu.run

        def spy(cmd, *a, **k):
            calls.append([str(x) for x in cmd])
            return real_run(cmd, *a, **k)

        with mock.patch.object(cu, "run", side_effect=spy):
            items, _ = cu.scan_skillcopy()
        assert len(items) == 2, items
        net = [c for c in calls if ("clone" in c or "fetch" in c) and any("cu-upstreams" in x for x in c)]
        assert len(net) == 1, net


test("cu: one scan fetches the same upstream url once", test_upstream_fetched_once_per_scan)


# =========================================================================
# [17] 12-05 교차 리뷰 2차 — 하드링크 · 링크 자리 · 표시 갱신 · 짝 · report
# =========================================================================
print("\n[17] review fixes round 2")


def test_hardlinked_copy_file_does_not_leak():
    with _fake_home() as (root, home):
        fx = _skillcopy_fixture(root, home)
        outside = root / "outside.md"
        outside.write_bytes(b"a1\r\n")
        (fx["copy"] / "a.md").unlink()
        os.link(outside, fx["copy"] / "a.md")  # 사본 파일이 밖 파일과 같은 내용 덩어리를 공유
        _push_upstream(fx, {"skills/foo/a.md": "a2\n"})
        rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 0, out
        assert (fx["copy"] / "a.md").read_bytes() == b"a2\n"
        assert outside.read_bytes() == b"a1\r\n", "writing the copy must not change a hard-linked outside file"


test("cu: hard-linked copy file is replaced, the outside file keeps its bytes", test_hardlinked_copy_file_does_not_leak)


def _stale_link_setup(home, write_new=True):
    pd = cu.PLUGINS_DIR
    old, new = pd / "cache/mkt/plug/1.0.0", pd / "cache/mkt/plug/2.0.0"
    _write(old, {"skills/a/SKILL.md": "1\n"})
    if write_new:
        _write(new, {"skills/a/SKILL.md": "2\n"})
    _write_json(pd / "installed_plugins.json", {"version": 2, "plugins": {
        "plug@mkt": [{"scope": "user", "version": "2.0.0", "installPath": str(new)}]}})
    return old, new, _skill_link(home, ".agents", "a", old / "skills/a")


def test_relink_skips_when_cu_old_exists():
    with _fake_home() as (root, home):
        old, new, la = _stale_link_setup(home)
        bak = la.with_name("a.cu-old")
        bak.write_bytes(b"keep me\n")  # 지난번에 남은 것 — 덮으면 안 된다
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            rc, out = _out(cu.relink_stale)
        text = out + err.getvalue()
        assert rc == 1, text
        assert bak.read_bytes() == b"keep me\n", "an existing .cu-old must not be overwritten"
        assert cu._is_link(la) and _same_path(la, old / "skills/a"), "the link is left as it was"
        assert str(bak) in text and ("Rename-Item" in text or "mv " in text), text


test("cu: relink skips a link whose .cu-old spot is taken, overwrites nothing", test_relink_skips_when_cu_old_exists)


def test_relink_keeps_link_when_install_dir_missing():
    with _fake_home() as (root, home):
        old, new, la = _stale_link_setup(home, write_new=False)  # 기록의 새 판 폴더가 디스크에 없다
        assert cu.scan_links() == ([], None)
        rc, out = _out(cu.relink_stale)
        assert rc == 0, out
        assert cu._is_link(la) and _same_path(la, old / "skills/a"), "link must stay when the new dir is absent"
        assert "건너뜀" in out, out


test("cu: missing install dir leaves the link in place (skipped, not removed)",
     test_relink_keeps_link_when_install_dir_missing)


def test_marker_synced_updated_as_json_top_level():
    with _fake_home() as (root, home):
        fx = _skillcopy_fixture(root, home)
        mk = {"meta": {"synced": "nested-not-mine"}, "git": str(fx["ubare"]), "path": "skills/foo",
              "synced": fx["u1"], "note": "한글 메모"}
        (fx["copy"] / ".upstream.json").write_bytes((json.dumps(mk, indent=4) + "\n").encode())
        u2 = _push_upstream(fx, {"skills/foo/a.md": "a2\n"})
        rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 0, out
        raw = (fx["copy"] / ".upstream.json").read_bytes().decode("utf-8")
        got = json.loads(raw)
        assert got["synced"] == u2 and got["meta"]["synced"] == "nested-not-mine", got
        assert list(got) == list(mk), "key order is kept"
        assert raw == json.dumps(dict(mk, synced=u2), indent=2, ensure_ascii=False) + "\n", raw


test("cu: marker synced is rewritten as JSON at the top level only", test_marker_synced_updated_as_json_top_level)


def test_pair_upgraded_then_gone_is_rechecked():
    real_run = cu.run
    with _fake_home() as (root, home), _which_with("npm", "winget"):
        fx = _skillcopy_fixture(root, home)
        _push_upstream(fx, {"skills/foo/a.md": "a2\n"})
        c = fx["copy"]
        base = json.loads(fx["marker"])

        def with_pair(pair):
            (c / ".upstream.json").write_bytes((json.dumps(dict(base, pairs=pair), indent=2) + "\n").encode())
            return _snap(c)

        def stale(src, name):
            return {"id": f"{src}:{name}", "kind": src, "source": src, "name": name, "installed": "1.0.0",
                    "latest": "1.1.0", "upgrade_cmd": "", "can_auto": True, "note": None}

        def npm_ls(installed):
            def fake(cmd, *a, **k):
                if cmd[:2] == ["npm", "ls"]:
                    return 0, json.dumps({"dependencies": {cmd[-1]: {}} if installed else {}}), ""
                return real_run(cmd, *a, **k)
            return mock.patch.object(cu, "run", side_effect=fake)

        before = with_pair("npm:@x/tool")
        scans = iter([([stale("npm", "@x/tool")], None), ([], None)])
        with mock.patch.object(cu, "scan_npm_global", side_effect=lambda: next(scans)), \
             mock.patch.object(cu, "_upgrade_npm", return_value=0), npm_ls(False):
            rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 3 and _snap(c) == before, (rc, out)

        before = with_pair("winget:Some.Tool")
        scans = iter([([stale("winget", "Some.Tool")], None), ([], None)])
        with mock.patch.object(cu, "scan_winget", side_effect=lambda: next(scans)), \
             mock.patch.object(cu, "_is_elevated", return_value=True), \
             mock.patch.object(cu, "_upgrade_winget", return_value=0):
            rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 3 and "짝 판을 확인하지 못함" in out and _snap(c) == before, (rc, out)

        with_pair("npm:@x/tool")
        scans = iter([([stale("npm", "@x/tool")], None), ([], None)])
        with mock.patch.object(cu, "scan_npm_global", side_effect=lambda: next(scans)), \
             mock.patch.object(cu, "_upgrade_npm", return_value=0), npm_ls(True), \
             mock.patch.object(cu, "_npm_bin_works", return_value=True):
            rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 0 and (c / "a.md").read_bytes() == b"a2\n", (rc, out)


test("cu: pair that vanished from an outdated list after upgrade is re-verified",
     test_pair_upgraded_then_gone_is_rechecked)


def test_npm_smoke_uses_installed_bin_path():
    with _fake_home() as (root, home):
        groot, gprefix = root / "npm-root", root / "npm-prefix"
        _write_json(groot / "@x/tool/package.json", {"name": "@x/tool", "bin": {"tool": "cli.js"}})
        exe = gprefix / ("tool.cmd" if os.name == "nt" else "bin/tool")
        calls = []

        def fake(cmd, *a, **kw):
            calls.append([str(x) for x in cmd])
            if "install" in cmd:
                return subprocess.CompletedProcess(cmd, 0, "", NPM_ALLOW_WARN)
            if "root" in cmd:
                return subprocess.CompletedProcess(cmd, 0, str(groot) + "\n", "")
            if "prefix" in cmd:
                return subprocess.CompletedProcess(cmd, 0, str(gprefix) + "\n", "")
            if "--version" in cmd:
                return subprocess.CompletedProcess(cmd, 0, "1.0.0\n", "")
            raise AssertionError(f"unexpected command {cmd}")

        with mock.patch.object(cu.subprocess, "run", side_effect=fake):
            rc, out = _out(cu._upgrade_npm, "@x/tool")
        assert rc == 1 and "--allow-scripts=" in out, (rc, out)
        assert not any("--version" in c for c in calls), "no installed bin -> no PATH lookup"

        _write(exe.parent, {exe.name: "shim\n"})
        calls.clear()
        with mock.patch.object(cu.subprocess, "run", side_effect=fake):
            rc, out = _out(cu._upgrade_npm, "@x/tool")
        assert rc == 0, out
        ver = [c for c in calls if "--version" in c]
        assert ver and _same_path(ver[0][0], exe), ver


test("cu: npm smoke check runs the bin under npm prefix -g, not a PATH name", test_npm_smoke_uses_installed_bin_path)


def test_report_counts_failed_runs_from_run_log():
    with _fake_home() as (root, home):
        log = cu.SNAPSHOT_PATH.with_name("cu-last-run.json")
        _write_json(log, [{"id": "old:item", "rc": 1, "at": "earlier"}])
        with _stub_scan():
            rc, _ = _out(cu.cmd_scan, True)
        assert rc == 0 and json.loads(log.read_text(encoding="utf-8")) == [], "scan --snapshot starts a new run log"
        _write_json(cu.SNAPSHOT_PATH, {"items": [{"id": "npm:x", "source": "npm", "installed": "1.0.0",
                                                   "latest": "1.1.0", "needs_update": True, "risk": "auto",
                                                   "hold_reason": None}]})
        with mock.patch.object(cu, "_upgrade_npm", return_value=1):
            assert _out(cu.cmd_upgrade, "npm:x")[0] == 1
        entries = json.loads(log.read_text(encoding="utf-8"))
        assert [(e["id"], e["rc"]) for e in entries] == [("npm:x", 1)] and entries[0]["at"], entries
        after = root / "after.json"
        _write_json(after, {"items": [], "source_errors": [], "sources_skipped": []})
        rep = json.loads(_out(cu.cmd_report, str(after))[1])
        assert [(r["id"], r["reason"]) for r in rep["failed"]] == [("npm:x", "올리기 명령이 실패함(rc=1)")], rep
        assert rep["upgraded"] == [], rep


test("cu: report counts a nonzero upgrade exit from the run log as failed", test_report_counts_failed_runs_from_run_log)


def test_report_hold_gone_and_unknown_after():
    with _fake_home() as (root, home):
        def row(i, src, nu, risk="auto", reason=None):
            return {"id": i, "source": src, "installed": "1.0.0", "latest": "2.0.0",
                    "needs_update": nu, "risk": risk, "hold_reason": reason}

        _write_json(cu.SNAPSHOT_PATH, {"items": [
            row("npm:@railway/cli", "npm", True, "hold", "메이저 버전 점프"),
            row("winget:Some.Big", "winget", True, "hold", "메이저 버전 점프"),
            row("plugin:p@m", "plugin", True),
        ]})
        _write_json(cu.SNAPSHOT_PATH.with_name("cu-last-run.json"),
                    [{"id": "npm:@railway/cli", "rc": 0, "at": "t"}])  # /cu all 로 올렸다
        after = root / "after.json"
        _write_json(after, {"items": [row("plugin:p@m", "plugin", None)], "source_errors": [],
                            "sources_skipped": [{"source": "winget", "reason": "PATH 에 없음"}]})
        rep = json.loads(_out(cu.cmd_report, str(after))[1])
        assert [r["id"] for r in rep["upgraded"]] == ["npm:@railway/cli"], rep
        assert [r["id"] for r in rep["held"]] == ["winget:Some.Big"], rep
        assert [(r["id"], r["reason"]) for r in rep["failed"]] == [("plugin:p@m", "재스캔에서 판정하지 못함")], rep


test("cu: report counts a vanished hold item as upgraded and an unknown rescan as failed",
     test_report_hold_gone_and_unknown_after)


def test_skillrepo_fetch_prunes_deleted_branch():
    with _fake_home() as (root, home):
        bare, mine = _new_remote(root, "skills", {"k/SKILL.md": "v1\n"})
        _git(mine, "checkout", "-q", "-b", "feat")
        _git(mine, "push", "-q", "-u", "origin", "feat")
        other = _clone(root, bare, "other")
        _git(other, "push", "-q", "origin", "--delete", "feat")
        _skill_link(home, ".claude", "k", mine / "k")
        it = cu.scan_skillrepo()[0][0]
        assert it["risk"] == "hold" and it["hold_reason"] == "추적 가지 없음", it


test("cu: skillrepo fetch prunes a deleted remote branch (not reported current)",
     test_skillrepo_fetch_prunes_deleted_branch)


# =========================================================================
# [18] 12-05 교차 리뷰 3차 — 임시 파일 · 대소문자 · 실행 비트 · 가지 · uv · report
# =========================================================================
print("\n[18] review fixes round 3")


def test_temp_file_never_clobbers_copy_files():
    with _fake_home() as (root, home):
        fx = _skillcopy_fixture(root, home)
        trap = fx["copy"] / "a.md.cu-tmp"
        trap.write_bytes(b"copy-only data that looks like a temp name\n")
        _push_upstream(fx, {"skills/foo/a.md": "a2\n"})
        rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 0, out
        assert (fx["copy"] / "a.md").read_bytes() == b"a2\n"
        assert trap.read_bytes() == b"copy-only data that looks like a temp name\n", "fixed temp names clobber"
        leftovers = [p.name for p in fx["copy"].rglob(".cu-*")]
        assert leftovers == [], leftovers


test("cu: writes use a unique temp file, never a fixed name that can clobber a copy file",
     test_temp_file_never_clobbers_copy_files)


def test_case_only_name_clash_is_held():
    with _fake_home() as (root, home):  # 원본 안에서 대소문자만 다른 두 파일
        fx = _skillcopy_fixture(root, home)
        _push_upstream(fx, {"skills/foo/b.md": "b2\n"})
        _push_tree_with_name(fx, "A.md")
        it = cu.scan_skillcopy()[0][0]
        assert it["risk"] == "hold" and (it["hold_reason"] or "").startswith(
            "대소문자만 다른 파일 이름이 겹침"), it
        before = _snap(fx["copy"])
        rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 3 and _snap(fx["copy"]) == before, (rc, out)
    with _fake_home() as (root, home):  # 원본의 새 파일 ↔ 사본에 이미 있는 다른 대소문자 파일
        fx = _skillcopy_fixture(root, home)
        _push_upstream(fx, {"skills/foo/NOTES.log": "upstream\n"})
        it = cu.scan_skillcopy()[0][0]
        assert it["risk"] == "hold" and it["hold_reason"] == (
            "대소문자만 다른 파일 이름이 겹침: NOTES.log"), it


test("cu: case-only path clashes hold the copy with zero writes", test_case_only_name_clash_is_held)


def test_exec_bit_only_change_breaks_hard_link():
    with _fake_home() as (root, home), mock.patch.object(cu, "_POSIX", True):
        fx = _skillcopy_fixture(root, home)
        outside = root / "outside-b.md"
        outside.write_bytes(b"b1\n")
        (fx["copy"] / "b.md").unlink()
        os.link(outside, fx["copy"] / "b.md")
        uw = fx["uw"]
        _git(uw, "update-index", "--chmod=+x", "skills/foo/b.md")  # 내용은 같고 비트만
        _git(uw, "commit", "-qm", "exec bit")
        _git(uw, "push", "-q")
        rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 0, out
        assert outside.read_bytes() == b"b1\n"
        assert os.stat(fx["copy"] / "b.md").st_nlink == 1, "bit-only change must replace the file, not chmod in place"
        assert os.stat(outside).st_nlink == 1


test("cu: exec-bit-only change replaces the file (hard link broken, no in-place chmod)",
     test_exec_bit_only_change_breaks_hard_link)


def test_marker_ref_branch_missing_is_held():
    with _fake_home() as (root, home):
        fx = _skillcopy_fixture(root, home)
        mk = json.loads(fx["marker"])
        (fx["copy"] / ".upstream.json").write_bytes(json.dumps(dict(mk, ref="no-such")).encode())
        it = cu.scan_skillcopy()[0][0]
        assert it["risk"] == "hold" and it["hold_reason"] == "원본에 그 가지가 없음", it
    with _fake_home() as (root, home):  # 처음엔 있던 가지가 원격에서 지워졌다 — fetch --prune
        fx = _skillcopy_fixture(root, home)
        _git(fx["uw"], "push", "-q", "origin", "main:refs/heads/feat")
        mk = json.loads(fx["marker"])
        (fx["copy"] / ".upstream.json").write_bytes(json.dumps(dict(mk, ref="feat")).encode())
        assert cu.scan_skillcopy()[0][0]["needs_update"] is False
        _git(fx["uw"], "push", "-q", "origin", "--delete", "feat")
        it = cu.scan_skillcopy()[0][0]
        assert it["risk"] == "hold" and it["hold_reason"] == "원본에 그 가지가 없음", it


test("cu: marker ref missing upstream (or pruned) is held", test_marker_ref_branch_missing_is_held)


def test_uv_git_compares_full_sha():
    with _fake_home() as (root, home):
        tools = root / "uvtools"
        cases = {  # 도구: (설치 commit_id, 원격 HEAD)
            "digits": ("123456789012" + "a" * 28, "ab" * 20),          # 12자가 숫자뿐 — 판 모양 비교가 깨진다
            "prefix": ("c" * 12 + "1" * 28, "c" * 12 + "2" * 28),      # 12자는 같고 전체는 다르다
            "same": ("d" * 40, "d" * 40),
        }
        for tool, (commit, _remote) in cases.items():
            di = tools / tool / "Lib/site-packages" / f"{tool}-1.0.0.dist-info"
            di.mkdir(parents=True)
            (di / "direct_url.json").write_text(json.dumps(
                {"url": f"https://example.invalid/{tool}", "vcs_info": {"vcs": "git", "commit_id": commit}}),
                encoding="utf-8")
        listing = "\n".join(f"{t} v1.0.0 [required:  git+https://example.invalid/{t}]" for t in cases)

        def fake_run(cmd, **kw):
            if cmd[:3] == ["uv", "tool", "list"]:
                return 0, listing, ""
            if cmd[:3] == ["uv", "tool", "dir"]:
                return 0, str(tools), ""
            if cmd[:2] == ["git", "ls-remote"]:
                return 0, cases[cmd[-2].rsplit("/", 1)[1]][1] + "\tHEAD", ""
            raise AssertionError(cmd)

        with mock.patch.object(cu.shutil, "which", return_value="uv"), \
             mock.patch.object(cu, "run", side_effect=fake_run):
            items, err = cu.scan_uv()
        by = {i["id"]: i for i in cu._classify_items(items)}
        assert by["uv:digits"]["needs_update"] is True, by["uv:digits"]
        assert by["uv:prefix"]["needs_update"] is True, by["uv:prefix"]
        assert by["uv:same"]["needs_update"] is False, by["uv:same"]
        assert by["uv:digits"]["installed"] == "123456789012" and len(by["uv:prefix"]["latest"]) == 12


test("cu: uv git install compares full commit sha, not 12-char display", test_uv_git_compares_full_sha)


def test_report_gone_without_run_is_unchanged():
    with _fake_home() as (root, home):
        def row(i, src):
            return {"id": i, "source": src, "installed": "1.0.0", "latest": "1.1.0",
                    "needs_update": True, "risk": "auto", "hold_reason": None}

        _write_json(cu.SNAPSHOT_PATH, {"items": [row("npm:idle", "npm"), row("links:__stale__", "links")]})
        after = root / "after.json"
        _write_json(after, {"items": [], "source_errors": [], "sources_skipped": []})
        rep = json.loads(_out(cu.cmd_report, str(after))[1])
        assert rep["upgraded"] == [], rep
        assert sorted((r["id"], r["reason"]) for r in rep["unchanged"]) == [
            ("links:__stale__", "목록에서 사라짐 — 이번 실행에서 올리지 않음"),
            ("npm:idle", "목록에서 사라짐 — 이번 실행에서 올리지 않음")], rep


test("cu: report counts a vanished item as upgraded only with a rc=0 run record",
     test_report_gone_without_run_is_unchanged)


def test_project_scope_without_project_dir_refuses():
    with _fake_home() as (root, home):
        pd = cu.PLUGINS_DIR
        gone = root / "deleted-project"
        _write_json(pd / "installed_plugins.json", {"version": 2, "plugins": {
            "x@m": [{"scope": "user", "version": "1.0.0", "installPath": str(pd / "cache/m/x/1.0.0")},
                    {"scope": "project", "version": "1.0.0", "projectPath": str(gone),
                     "installPath": str(pd / "cache/m/x/1.0.0")}],
            "z@m": [{"scope": "local", "version": "1.0.0", "installPath": str(pd / "cache/m/z/1.0.0")}],
        }})
        for pid in (f"plugin:x@m#project:{gone}", "plugin:z@m"):
            with mock.patch.object(cu.subprocess, "call", side_effect=AssertionError("must not run")):
                rc, out = _out(cu.cmd_upgrade, pid)
            assert rc == 1 and "프로젝트 경로가 없음" in out, (pid, rc, out)


test("cu: project/local plugin with a missing project dir is refused, not run from cwd",
     test_project_scope_without_project_dir_refuses)


def test_copy_inside_submodule_is_not_pulled():
    with _fake_home() as (root, home):
        fx = _skillcopy_fixture(root, home)
        _sbare, sup = _new_remote(root, "super", {"README.md": "super\n"})
        _git(sup, "submodule", "add", "-q", str(fx["cbare"]), "copysub")
        _git(sup, "commit", "-qm", "sub")
        sub = sup / "copysub"
        _git(sub, "config", "core.autocrlf", "false")
        other = _clone(root, fx["cbare"], "otherpc")
        _commit(other, {"unrelated.md": "x\n"})
        _git(other, "push", "-q")  # 하위 모듈이 뒤처진다
        _push_upstream(fx, {"skills/foo/a.md": "a2\n"})
        copy = sub / "copies" / "foo"
        head = _git(sub, "rev-parse", "HEAD")
        before = _snap(copy)
        rc, out = _out(cu.cmd_upgrade, "skillcopy:" + copy.as_posix())
        assert rc == 3 and "사본이 하위 모듈 안에 있어 당기지 않음" in out, (rc, out)
        assert _git(sub, "rev-parse", "HEAD") == head and _snap(copy) == before


test("cu: copy inside a submodule is not pulled; behind -> held, copy untouched",
     test_copy_inside_submodule_is_not_pulled)


def test_plugin_upgrade_fails_when_relink_fails():
    with _fake_home() as (root, home):
        old, new, la = _stale_link_setup(home)
        la.with_name("a.cu-old").write_bytes(b"leftover\n")
        err = io.StringIO()
        with mock.patch.object(cu.subprocess, "call", return_value=0), contextlib.redirect_stderr(err):
            rc, out = _out(cu.cmd_upgrade, "plugin:plug@mkt")
        assert rc == 1, out + err.getvalue()
        assert "링크" in out + err.getvalue()
        log = json.loads(cu.SNAPSHOT_PATH.with_name("cu-last-run.json").read_text(encoding="utf-8"))
        assert [(e["id"], e["rc"]) for e in log] == [("plugin:plug@mkt", 1)], log


test("cu: plugin upgrade reports failure (rc 1, run log) when relinking fails",
     test_plugin_upgrade_fails_when_relink_fails)


def test_refusal_exits_3_and_report_holds_it():
    with _fake_home() as (root, home):
        bare, mine = _new_remote(root, "skills", {"k/SKILL.md": "v1\n"})
        other = _clone(root, bare, "other")
        _commit(other, {"k/SKILL.md": "v2\n"})
        _git(other, "push", "-q")
        rid = "skillrepo:" + mine.as_posix()
        stale = {"source": "skillrepo", "installed": "a", "latest": "b", "needs_update": True,
                 "risk": "auto", "hold_reason": None}
        _write_json(cu.SNAPSHOT_PATH, {"items": [dict(stale, id=rid),
                                                   dict(stale, id="npm:x", source="npm")]})
        (mine / "k/SKILL.md").write_bytes(b"local\n")  # 스캔 뒤 수정됨 → 실행 순간 거부
        rc, out = _out(cu.cmd_upgrade, rid)
        assert rc == 3 and "pull --ff-only" in out, (rc, out)
        with mock.patch.object(cu, "_upgrade_npm", return_value=1):
            assert _out(cu.cmd_upgrade, "npm:x")[0] == 1
        after = root / "after.json"
        _write_json(after, {"items": [dict(stale, id=rid), dict(stale, id="npm:x", source="npm")],
                            "source_errors": [], "sources_skipped": []})
        rep = json.loads(_out(cu.cmd_report, str(after))[1])
        assert [r["id"] for r in rep["held"]] == [rid], rep
        assert [(r["id"], r["reason"]) for r in rep["failed"]] == [("npm:x", "올리기 명령이 실패함(rc=1)")], rep


test("cu: refusal at execution time exits 3 with a command; report counts rc=3 as held",
     test_refusal_exits_3_and_report_holds_it)


# =========================================================================
# [19] 12-05 교차 리뷰 4차 — 무시된 파일 · 표시 재확인 · 중단 · 기본 가지 · report
# =========================================================================
print("\n[19] review fixes round 4")


def test_pull_refuses_to_overwrite_ignored_local_file():
    with _fake_home() as (root, home):  # 스킬 저장소 올리기
        bare, mine = _new_remote(root, "skills", {"k/SKILL.md": "v1\n"})
        (mine / ".git/info/exclude").write_text("*.log\n", encoding="utf-8")
        (mine / "notes.log").write_bytes(b"my local notes\n")  # 무시된 로컬 파일
        other = _clone(root, bare, "other")
        _commit(other, {"notes.log": "upstream notes\n", "k/SKILL.md": "v2\n"})
        _git(other, "push", "-q")
        head = _git(mine, "rev-parse", "HEAD")
        rc, out = _out(cu.cmd_upgrade, "skillrepo:" + mine.as_posix())
        assert rc == 3 and "들어올 변경이 무시된 로컬 파일을 덮음: notes.log" in out, (rc, out)
        assert (mine / "notes.log").read_bytes() == b"my local notes\n"
        assert _git(mine, "rev-parse", "HEAD") == head
    with _fake_home() as (root, home):  # 복사본 ① 의 당기기도 같은 길
        fx = _skillcopy_fixture(root, home)
        (fx["repo"] / ".git/info/exclude").write_text("*.cache\n", encoding="utf-8")
        (fx["repo"] / "local.cache").write_bytes(b"local cache\n")
        other = _clone(root, fx["cbare"], "otherpc")
        _commit(other, {"local.cache": "theirs\n"})
        _git(other, "push", "-q")
        _push_upstream(fx, {"skills/foo/a.md": "a2\n"})
        before = _snap(fx["copy"])
        rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 3 and "무시된 로컬 파일을 덮음" in out, (rc, out)
        assert (fx["repo"] / "local.cache").read_bytes() == b"local cache\n" and _snap(fx["copy"]) == before


test("cu: fast-forward that would overwrite an ignored local file is refused (rc 3)",
     test_pull_refuses_to_overwrite_ignored_local_file)


def test_marker_changed_during_pair_upgrade_refuses():
    with _fake_home() as (root, home), _which_with("uv"):
        fx = _skillcopy_fixture(root, home)
        _push_upstream(fx, {"skills/foo/a.md": "a2\n"})
        c = fx["copy"]
        base = dict(json.loads(fx["marker"]), pairs="uv:earshot")
        (c / ".upstream.json").write_bytes((json.dumps(base, indent=2) + "\n").encode())
        ear = {"id": "uv:earshot", "kind": "uv", "source": "uv", "name": "earshot",
               "installed": "a" * 12, "latest": "b" * 12, "risk": "auto", "hold_reason": None,
               "upgrade_cmd": "", "can_auto": True, "note": None}
        scans = iter([([dict(ear)], None), ([dict(ear, latest="a" * 12)], None)])

        def pair_upgrade_that_moves_marker(tool):  # 짝을 올리는 사이 다른 손이 표시를 바꿨다
            (c / ".upstream.json").write_bytes(
                (json.dumps(dict(base, path="skills/other"), indent=2) + "\n").encode())
            return 0

        with mock.patch.object(cu, "scan_uv", side_effect=lambda: next(scans)), \
             mock.patch.object(cu, "_upgrade_uv", side_effect=pair_upgrade_that_moves_marker):
            rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 3 and "올리는 도중 원본 표시가 바뀜" in out, (rc, out)
        assert (c / "a.md").read_bytes() == b"a1\r\n", "nothing may be written after the marker moved"


test("cu: marker changed while the pair was upgrading -> nothing written (rc 3)",
     test_marker_changed_during_pair_upgrade_refuses)


def test_interrupt_during_write_rolls_back_and_propagates():
    with _fake_home() as (root, home):
        fx = _skillcopy_fixture(root, home)
        _push_upstream(fx, {"skills/foo/a.md": "a2\n", "skills/foo/d.md": "d\n"})
        before = _snap(fx["copy"])
        real_replace = cu._replace_bytes
        calls = []

        def interrupted(dst, data, *rest):
            calls.append(dst)
            if len(calls) == 2:
                raise KeyboardInterrupt()
            return real_replace(dst, data, *rest)

        raised = False
        with mock.patch.object(cu, "_replace_bytes", side_effect=interrupted):
            try:
                _out(cu.cmd_upgrade, fx["id"])
            except KeyboardInterrupt:
                raised = True
        assert raised, "the interrupt must propagate after rolling back"
        assert _snap(fx["copy"]) == before, "an interrupt mid-write must restore the copy byte for byte"


test("cu: KeyboardInterrupt mid-write rolls the copy back and still propagates",
     test_interrupt_during_write_rolls_back_and_propagates)


def test_default_branch_change_is_followed():
    with _fake_home() as (root, home):
        fx = _skillcopy_fixture(root, home)
        assert cu.scan_skillcopy()[0][0]["needs_update"] is False  # 캐시가 main 을 기본으로 받아 둔다
        uw = fx["uw"]
        _git(uw, "checkout", "-q", "-b", "trunk")
        trunk = _commit(uw, {"skills/foo/a.md": "trunk a\n"})
        _git(uw, "push", "-q", "-u", "origin", "trunk")
        _git(fx["ubare"], "symbolic-ref", "HEAD", "refs/heads/trunk")  # 원격 기본 가지를 바꾼다
        it = cu.scan_skillcopy()[0][0]
        assert it["needs_update"] is True and it["latest"] == trunk[:12], it
        real_run = cu.run

        def set_head_fails(cmd, *a, **k):
            if "set-head" in cmd:
                return 1, "", "error: Cannot determine remote HEAD"
            return real_run(cmd, *a, **k)

        with mock.patch.object(cu, "run", side_effect=set_head_fails):
            it = cu.scan_skillcopy()[0][0]
        assert it["risk"] == "hold" and it["hold_reason"] == "원본 기본 가지를 확인하지 못함", it


test("cu: copy without ref follows the upstream default branch (set-head --auto)",
     test_default_branch_change_is_followed)


def test_report_upgraded_but_still_stale_is_failed():
    with _fake_home() as (root, home):
        stale = {"id": "winget:Some.Big", "source": "winget", "installed": "1.0", "latest": "2.0",
                 "needs_update": True, "risk": "hold", "hold_reason": "메이저 버전 점프"}
        _write_json(cu.SNAPSHOT_PATH, {"items": [stale]})
        _write_json(cu.SNAPSHOT_PATH.with_name("cu-last-run.json"), [{"id": "winget:Some.Big", "rc": 0, "at": "t"}])
        after = root / "after.json"
        _write_json(after, {"items": [stale], "source_errors": [], "sources_skipped": []})
        rep = json.loads(_out(cu.cmd_report, str(after))[1])
        assert [(r["id"], r["reason"]) for r in rep["failed"]] == [
            ("winget:Some.Big", "올렸지만 재스캔에서 여전히 낡음")], rep
        assert rep["held"] == [], rep


test("cu: report counts rc=0 but still stale on rescan as failed, whatever the risk",
     test_report_upgraded_but_still_stale_is_failed)


def test_child_exit_codes_are_normalized():
    # 3 = 보류, 2 = 모르는 id — 하위 프로그램이 우연히 3·2 를 내도 「실패(1)」로 읽혀야 한다
    with _fake_home() as (root, home):
        pd = cu.PLUGINS_DIR
        _write_json(pd / "installed_plugins.json", {"version": 2, "plugins": {
            "x@m": [{"scope": "user", "version": "1.0.0", "installPath": str(pd / "cache/m/x/1.0.0")}],
            "lens@CreetaCorp": [{"scope": "user", "version": "1.0.0",
                                 "installPath": str(pd / "cache/CreetaCorp/lens/1.0.0")}]}})
        with mock.patch.object(cu.subprocess, "call", return_value=3), \
             mock.patch.object(cu, "_find_code", return_value="code"), \
             mock.patch.object(cu, "run", return_value=(0, "", "")):
            for name, fn, args in (("claude", cu._upgrade_claude, ()), ("lens", cu._upgrade_lens, ()),
                                   ("plugin", cu._upgrade_plugin_generic, ("x@m",)),
                                   ("vscode", cu._upgrade_vscode_all, ()), ("brew", cu._upgrade_brew, ("x",)),
                                   ("winget", cu._upgrade_winget, ("Some.Tool",))):
                rc, _ = _out(fn, *args)
                assert rc == 1, f"{name}: child exit 3 must map to 1, got {rc}"
        with mock.patch.object(cu.subprocess, "run",
                               return_value=subprocess.CompletedProcess(["npm"], 3, "", "")):
            rc, _ = _out(cu._upgrade_npm, "x")
        assert rc == 1, f"npm: child exit 3 must map to 1, got {rc}"


test("cu: child-process exit codes are normalized to 0/1 (3 and 2 keep their cu meaning)",
     test_child_exit_codes_are_normalized)


def test_case_clash_does_not_walk_into_links():
    with _fake_home() as (root, home):
        outside = root / "big-outside-tree"
        _write(outside, {"Deep/File.md": "x\n"})
        copy = root / "copy"
        copy.mkdir()
        link = copy / "linked"
        assert cu._make_link(link, outside)
        try:
            assert cu._case_clash(copy, ["linked/deep/file.md"]) is None, (
                "a folder link inside the copy must not be walked into")
        finally:
            (os.rmdir if os.name == "nt" else os.unlink)(link)


test("cu: case-clash scan does not walk into linked folders inside the copy",
     test_case_clash_does_not_walk_into_links)


# =========================================================================
# [20] 12-05 교차 리뷰 5차 — 고정 sha · 정션 경로 · 실행 비트 · 짝 · report · 중단 찌꺼기
# =========================================================================
print("\n[20] review fixes round 5")


def test_pull_ff_merges_the_checked_upstream_sha_only():
    with _fake_home() as (root, home):
        bare, mine = _new_remote(root, "skills", {"k/SKILL.md": "v1\n"})
        other = _clone(root, bare, "other")
        v2 = _commit(other, {"k/SKILL.md": "v2\n"})
        _git(other, "push", "-q")
        _git(mine, "fetch", "-q")  # 판정할 때 받아 둔 상태
        _commit(other, {"k/SKILL.md": "v3\n"})
        _git(other, "push", "-q")  # 판정 뒤에 원격에 올라온 것 — 들이면 안 된다
        calls = []
        real_call = cu.subprocess.call

        def spy(cmd, *a, **k):
            calls.append([str(x) for x in cmd])
            return real_call(cmd, *a, **k)

        with mock.patch.object(cu.subprocess, "call", side_effect=spy):
            rc, out = _out(cu._pull_ff, mine)
        assert rc == 0, out
        assert _git(mine, "rev-parse", "HEAD") == v2, "only the sha that was checked may be merged"
        assert any("merge" in c and "--ff-only" in c and v2 in c for c in calls), calls
        assert not any("pull" in c or "fetch" in c for c in calls), calls


test("cu: fast-forward merges the checked @{u} sha, no second fetch",
     test_pull_ff_merges_the_checked_upstream_sha_only)


def test_make_link_with_curly_quote_paths():
    with _fake_home() as (root, home):
        target = root / "tar‘get’ dir"
        _write(target, {"SKILL.md": "x\n"})
        link = root / "link’s ‘x’"
        assert cu._make_link(link, target), "a path with curly quotes must not break the link command"
        try:
            assert cu._is_link(link) and _same_path(link, target)
        finally:
            (os.rmdir if os.name == "nt" else os.unlink)(link)


test("cu: junction/symlink creation passes paths safely (curly quotes)", test_make_link_with_curly_quote_paths)


def test_exec_bit_differs_from_synced_is_hand_edit():
    with _fake_home() as (root, home):
        fx = _skillcopy_fixture(root, home)
        uw = fx["uw"]
        _git(uw, "update-index", "--chmod=+x", "skills/foo/b.md")
        _git(uw, "commit", "-qm", "b exec")
        _git(uw, "push", "-q")
        u2 = _git(uw, "rev-parse", "HEAD")
        # 사본은 u2 와 내용이 같지만 b.md 에 실행 비트가 없다 — synced = u2 로 둔다
        mk = dict(json.loads(fx["marker"]), synced=u2)
        (fx["copy"] / ".upstream.json").write_bytes((json.dumps(mk, indent=2) + "\n").encode())
        _push_upstream(fx, {"skills/foo/a.md": "a2\n"})
        if os.name == "nt":
            assert cu.scan_skillcopy()[0][0]["risk"] == "auto", "Windows has no exec bits to compare"
        with mock.patch.object(cu, "_POSIX", True):
            it = cu.scan_skillcopy()[0][0]
            assert it["risk"] == "hold" and it["hold_reason"] == "사본을 손으로 고침", it
            before = _snap(fx["copy"])
            rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 3 and _snap(fx["copy"]) == before, (rc, out)


test("cu: exec bit differing from the synced mode counts as a hand edit (POSIX)",
     test_exec_bit_differs_from_synced_is_hand_edit)


def _pair_fixture(root, home, pair):
    fx = _skillcopy_fixture(root, home)
    _push_upstream(fx, {"skills/foo/a.md": "a2\n"})
    base = dict(json.loads(fx["marker"]), pairs=pair)
    (fx["copy"] / ".upstream.json").write_bytes((json.dumps(base, indent=2) + "\n").encode())
    return fx, base


def test_marker_any_change_during_pair_refuses():
    with _fake_home() as (root, home), _which_with("uv"):
        fx, base = _pair_fixture(root, home, "uv:earshot")
        c = fx["copy"]
        ear = {"id": "uv:earshot", "kind": "uv", "source": "uv", "name": "earshot",
               "installed": "a" * 12, "latest": "b" * 12, "risk": "auto", "hold_reason": None,
               "upgrade_cmd": "", "can_auto": True, "note": None}
        scans = iter([([dict(ear)], None), ([dict(ear, latest="a" * 12)], None)])

        def pair_upgrade_touching_other_key(tool):
            (c / ".upstream.json").write_bytes(
                (json.dumps(dict(base, note="edited meanwhile"), indent=2) + "\n").encode())
            return 0

        with mock.patch.object(cu, "scan_uv", side_effect=lambda: next(scans)), \
             mock.patch.object(cu, "_upgrade_uv", side_effect=pair_upgrade_touching_other_key):
            rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 3 and "올리는 도중 원본 표시가 바뀜" in out, (rc, out)
        assert (c / "a.md").read_bytes() == b"a1\r\n"


test("cu: any marker change during the pair upgrade (whole object) refuses the write",
     test_marker_any_change_during_pair_refuses)


def test_npm_pair_installed_but_not_runnable_is_held():
    real_run = cu.run
    with _fake_home() as (root, home), _which_with("npm"):
        fx, _base = _pair_fixture(root, home, "npm:@x/tool")

        def npm_ls_installed(cmd, *a, **k):
            if cmd[:2] == ["npm", "ls"]:
                return 0, json.dumps({"dependencies": {cmd[-1]: {}}}), ""
            return real_run(cmd, *a, **k)

        before = _snap(fx["copy"])
        with mock.patch.object(cu, "scan_npm_global", return_value=([], None)), \
             mock.patch.object(cu, "run", side_effect=npm_ls_installed), \
             mock.patch.object(cu, "_npm_bin_works", return_value=False):
            rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 3 and "짝이 실행되지 않음" in out and _snap(fx["copy"]) == before, (rc, out)


test("cu: npm pair installed but not runnable is held (rc 3)", test_npm_pair_installed_but_not_runnable_is_held)


def test_pair_on_deduped_generic_id_is_refused():
    with _fake_home() as (root, home):
        fx, _base = _pair_fixture(root, home, "npm:@anthropic-ai/claude-code")
        before = _snap(fx["copy"])
        with mock.patch.object(cu.subprocess, "call", side_effect=AssertionError("must not run")), \
             mock.patch.object(cu, "scan_npm_global", side_effect=AssertionError("must not scan")):
            rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 3 and "짝은 전용 항목 id 로 지정: cli:claude" in out and _snap(fx["copy"]) == before, (rc, out)


test("cu: pair naming a de-duplicated generic id is refused, pointing at the special id",
     test_pair_on_deduped_generic_id_is_refused)


def test_report_upgraded_but_unknown_is_failed():
    with _fake_home() as (root, home):
        row = {"id": "plugin:p@m", "source": "plugin", "installed": "1.0.0", "latest": "1.1.0",
               "needs_update": True, "risk": "hold", "hold_reason": "x"}
        _write_json(cu.SNAPSHOT_PATH, {"items": [row]})
        _write_json(cu.SNAPSHOT_PATH.with_name("cu-last-run.json"), [{"id": "plugin:p@m", "rc": 0, "at": "t"}])
        after = root / "after.json"
        _write_json(after, {"items": [dict(row, needs_update=None, latest=None)],
                            "source_errors": [], "sources_skipped": []})
        rep = json.loads(_out(cu.cmd_report, str(after))[1])
        assert [(r["id"], r["reason"]) for r in rep["failed"]] == [
            ("plugin:p@m", "올렸지만 재스캔에서 판정하지 못함")], rep


test("cu: report counts rc=0 with an unknown rescan state as failed, whatever the risk",
     test_report_upgraded_but_unknown_is_failed)


def test_interrupt_leaves_no_temp_or_empty_dir():
    with _fake_home() as (root, home):
        fx = _skillcopy_fixture(root, home)
        _push_upstream(fx, {"skills/foo/a.md": "a2\n", "skills/foo/new/e.md": "e\n"})
        copy = fx["copy"]
        before = _snap(copy)
        real_replace = os.replace
        n = []

        def flaky(src, dst):  # 두 번째 바꿔치기(새 폴더 안 파일)에서 Ctrl-C
            n.append(1)
            if len(n) == 2:
                raise KeyboardInterrupt()
            return real_replace(src, dst)

        raised = False
        with mock.patch.object(cu.os, "replace", side_effect=flaky):
            try:
                _out(cu.cmd_upgrade, fx["id"])
            except KeyboardInterrupt:
                raised = True
        assert raised
        assert _snap(copy) == before, "copy restored"
        assert not (copy / "new").exists(), "the new empty folder is removed"
        assert [p.name for p in copy.rglob(".cu-*")] == [], "no temp files left"


test("cu: Ctrl-C mid-write leaves no .cu-*.tmp and no empty new folder", test_interrupt_leaves_no_temp_or_empty_dir)


def test_default_branch_unknown_is_transient():
    real_run = cu.run
    with _fake_home() as (root, home):
        fx = _skillcopy_fixture(root, home)
        _push_upstream(fx, {"skills/foo/a.md": "a2\n"})

        def set_head_fails(cmd, *a, **k):
            if "set-head" in cmd:
                return 1, "", "error: Cannot determine remote HEAD"
            return real_run(cmd, *a, **k)

        with mock.patch.object(cu, "run", side_effect=set_head_fails):
            rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 1 and "원본 기본 가지를 확인하지 못함" in out, (rc, out)


test("cu: unknown upstream default branch is a transient failure (rc 1)", test_default_branch_unknown_is_transient)

def test_report_aggregate_success_is_upgraded():
    with _fake_home() as (root, home):
        row = {"id": "vscode:__all__", "source": "vscode", "installed": None, "latest": None,
               "needs_update": None, "aggregate": True, "risk": "auto", "hold_reason": None}
        _write_json(cu.SNAPSHOT_PATH, {"items": [row]})
        _write_json(cu.SNAPSHOT_PATH.with_name("cu-last-run.json"), [{"id": "vscode:__all__", "rc": 0, "at": "t"}])
        after = root / "after.json"
        _write_json(after, {"items": [dict(row)], "source_errors": [], "sources_skipped": []})
        rep = json.loads(_out(cu.cmd_report, str(after))[1])
        assert [r["id"] for r in rep["upgraded"]] == ["vscode:__all__"] and not rep["failed"], rep


test("cu: report counts a successful aggregate (VS Code) run as upgraded, not failed",
     test_report_aggregate_success_is_upgraded)


def test_pair_cli_claude_is_resolved():
    with _fake_home() as (root, home):
        fx, _base = _pair_fixture(root, home, "cli:claude")
        cli = {"id": "cli:claude", "source": "cli", "installed": "2.1.337", "latest": "2.1.337",
               "needs_update": False, "risk": "auto", "hold_reason": None}
        with mock.patch.object(cu, "scan_claude", return_value=cli):
            rc, out = _out(cu.cmd_upgrade, fx["id"])
        assert rc == 0 and "짝 항목을 찾지 못함" not in out, (rc, out)


test("cu: pair cli:claude is looked up in the cli source (not always held)", test_pair_cli_claude_is_resolved)


# --- 12-05 다른 PC 실측에서 나온 것 ------------------------------------------
def test_brew_runtime_tokens_and_downgrade_hold():
    # brew 런타임은 짧은 이름(node·ruby)으로 나온다 — 부분 일치 목록으로는 auto 로 샜다
    for name in ("node", "node@22", "ruby", "deno"):
        risk, reason = _risk("brew", name, "26.9.0", "26.14.0", True, set())
        assert risk == "hold" and "런타임" in reason, (name, risk, reason)
    # 토큰 일치라 이름에 node 가 들어 있다고 다 잡지 않는다
    assert _risk("brew", "nodenv", "1.0", "1.1", True, set())[0] == "auto"
    # brew 는 낮은 판도 outdated 로 낸다 — 올리면 내려간다
    risk, reason = _risk("brew", "openssl@3", "3.6.4", "3.5.10", True, set())
    assert risk == "hold" and "낮음" in reason, (risk, reason)
    assert _risk("brew", "merve", "1.2.2_3", "1.2.2_6", True, set())[0] == "auto"


test("cu: brew runtimes (node/ruby) and downgrades are hold, not auto",
     test_brew_runtime_tokens_and_downgrade_hold)


def test_unresolvable_skill_link_does_not_kill_scan():
    with _fake_home() as (root, home):
        (home / ".claude/skills/ok").mkdir()
        (home / ".claude/skills/bad").mkdir()
        real = os.path.realpath

        def flaky(p, *a, **k):
            if os.path.basename(str(p)) == "bad":
                raise OSError(448, "untrusted mount point")
            return real(p, *a, **k)

        with mock.patch.object(cu.os.path, "realpath", side_effect=flaky):
            names = [e.name for e, _r in cu._skill_entries()]
            items, err = cu.scan_skillrepo()
        assert names == ["ok"], names
        assert err is None and items == [], (items, err)


test("cu: a skill link Windows refuses to follow (WinError 448) is skipped, scan survives",
     test_unresolvable_skill_link_does_not_kill_scan)


def test_marketplace_refresh_without_json_flag():
    with _fake_home() as (root, home):
        _write_json(cu.PLUGINS_DIR / "known_marketplaces.json", {"m1": {}, "m2": {}, "m3": {}})
        calls = []

        def fake_run(cmd, **kw):
            calls.append(cmd[4:])
            if "--json" in cmd:
                return 1, "", "error: unknown option '--json'"
            return (1, "", "auth expired") if cmd[4] == "m3" else (0, "ok", "")

        with mock.patch.object(cu, "run", side_effect=fake_run):
            failed, errors = cu.refresh_marketplaces()
        # 옛 CLI 는 --json 을 한 번만 시도하고 그 뒤로는 빼고 부른다
        assert calls == [["m1", "--json"], ["m1"], ["m2"], ["m3"]], calls
        assert failed == {"m3"}, failed
        assert [e["source"] for e in errors] == ["marketplace:m3"], errors


test("cu: old Claude Code without --json still refreshes marketplaces (exit code decides)",
     test_marketplace_refresh_without_json_flag)

# =========================================================================
total = passed + failed
print(f"\n{passed}/{total} passed" + (f", {failed} FAILED" if failed else ""))
sys.exit(1 if failed else 0)
