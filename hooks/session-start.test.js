#!/usr/bin/env node
/**
 * Lens - SessionStart dashboard-continuity tests (node assert only, no deps).
 *
 * Why this file exists. hooks/post-tool-task.js only withholds the sentence
 * "All N agents complete" while summary.launched > 0 — that counter is the sole
 * evidence that a background spawn was never observed finishing. session-start.js
 * called initSession() unconditionally, and the `once: true` in hooks/hooks.json
 * does NOT make the hook startup-only (the harness puts `once` on a hook entry,
 * not on the matcher group where this repo has it — 실측, see the note above
 * NEW_CONVERSATION_SOURCES). So every auto-compact and fork re-ran the hook and
 * wrote a fresh dashboard, resetting launched to 0 mid-run. Compact lands during
 * exactly the long multi-agent waits the guard is for. Measured across ~3,000
 * transcripts before the fix: "All N agents complete" 238 vs the guard firing 1.
 *
 * The invariants pinned here:
 *   1. a genuinely new conversation (startup/resume/clear) starts a fresh board;
 *   2. every other source (compact/fork/unknown/absent) keeps the live board —
 *      an allowlist, not a denylist, so an unknown source never wipes state;
 *   3. an in-flight `launched` agent survives a continuation, which is the whole
 *      point: the guard must still fire after a compact;
 *   4. a continuation with no readable board still yields one (fail-soft).
 *
 * The hook is exercised as a subprocess because the source gate reads stdin, and
 * stdin is one-shot — the in-process seam cannot reproduce the double-read that
 * silently defeated the earlier gate.
 *
 * Run: node hooks/session-start.test.js  → prints results, exit 0 iff all pass.
 */

'use strict';

const assert = require('assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFileSync } = require('child_process');

const PLUGIN_ROOT = path.resolve(__dirname, '..');
const HOOK = path.join(PLUGIN_ROOT, 'hooks', 'session-start.js');
const tracker = require(path.join(PLUGIN_ROOT, 'lib', 'agent-tracker'));

let passed = 0;
let failed = 0;

function test(name, fn) {
  try {
    fn();
    passed += 1;
    console.log(`  ok   ${name}`);
  } catch (err) {
    failed += 1;
    console.log(`  FAIL ${name}`);
    console.log(`       ${err.message.split('\n')[0]}`);
  }
}

/**
 * v3.48: the board is the session's own file in the session store (keyed by
 * session_id), so these run with a session id and a scratch store. Added:
 *   5. two sessions start → two folders; one session's start never touches the
 *      other's board (C3 — a second session's startup wiped the first's);
 *   6. without a session id the shared legacy board is never reset;
 *   7. startup sweeps session folders untouched for 7 days;
 *   8. compact/fork re-inject the answer-language line; startup does not (F6).
 */
const STORE = fs.mkdtempSync(path.join(os.tmpdir(), 'lens-sessionstart-store-'));
// v3.57: the sprint record and the /ct marker live in the user config dir — point both
// at scratch files so no test ever reads (or injects) this machine's real sprint.
process.env.LENS_SPRINT_FILE = path.join(STORE, 'sprint.json');
process.env.LENS_CONTROL_FILE = path.join(STORE, 'control.json');
let seq = 0;

/** Fresh project dir + session id so tests never touch the real workspace or store. */
function newProject() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'lens-sessionstart-'));
  seq += 1;
  return { dir, sid: `sess-test-${process.pid}-${seq}` };
}

const boardPath = sid => path.join(STORE, sid, 'dashboard.json');
const readBoard = sid => JSON.parse(fs.readFileSync(boardPath(sid), 'utf-8'));

/** Write a board that looks like a run already in flight. */
function seedInFlightBoard(file, sessionId = 'sess_seeded_0001') {
  const board = tracker.createDefaultDashboard();
  board.session.id = sessionId;
  board.agents = [
    { ...tracker.createAgentEntry('background worker'), status: tracker.LAUNCHED_STATUS },
  ];
  tracker.recalculateSummary(board);
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, JSON.stringify(board, null, 2));
  return board;
}

/** Run the hook exactly as the harness does: payload on stdin, own project dir. */
function runHook(project, payload) {
  const env = {
    ...process.env, CLAUDE_PROJECT_DIR: project.dir, CLAUDE_PLUGIN_ROOT: PLUGIN_ROOT, CLAUDE_HOOK_INPUT: '',
    LENS_SESSION_STORE: STORE, CLAUDE_HOME: project.dir,
  };
  delete env.CLAUDE_CODE_SESSION_ID;
  const out = execFileSync(process.execPath, [HOOK], {
    input: payload === undefined ? '' : JSON.stringify(payload),
    env,
    cwd: project.dir,
    stdio: ['pipe', 'pipe', 'ignore'],
  }).toString().trim();
  try { return JSON.parse(out); } catch { return {}; }
}

const payload = (p, source) => ({ session_id: p.sid, cwd: p.dir, hook_event_name: 'SessionStart', ...(source === undefined ? {} : { source }) });
const context = out => String((out.hookSpecificOutput && out.hookSpecificOutput.additionalContext) || '');

console.log('\n== new conversation → fresh board ==');

for (const source of ['startup', 'resume', 'clear']) {
  test(`source "${source}" starts a new session`, () => {
    const p = newProject();
    seedInFlightBoard(boardPath(p.sid));
    runHook(p, payload(p, source));
    const after = readBoard(p.sid);
    assert.notStrictEqual(after.session.id, 'sess_seeded_0001', 'seeded session should be replaced');
    assert.strictEqual(after.summary.launched, 0);
    assert.strictEqual(after.agents.length, 0);
  });
}

console.log('\n== continuation → live board survives (the 238:1 regression) ==');

for (const source of ['compact', 'fork', 'sometotallynewsource']) {
  test(`source "${source}" keeps the in-flight board`, () => {
    const p = newProject();
    seedInFlightBoard(boardPath(p.sid));
    runHook(p, payload(p, source));
    const after = readBoard(p.sid);
    assert.strictEqual(after.session.id, 'sess_seeded_0001', 'continuation must not reset the session');
    assert.strictEqual(after.summary.launched, 1, 'launched counter is the guard — it must survive');
  });
}

test('absent source is treated as a continuation, not a new conversation', () => {
  const p = newProject();
  seedInFlightBoard(boardPath(p.sid));
  runHook(p, payload(p, undefined));
  assert.strictEqual(readBoard(p.sid).summary.launched, 1);
});

test('empty stdin does not wipe any board', () => {
  const p = newProject();
  seedInFlightBoard(boardPath(p.sid));
  const legacy = path.join(p.dir, '.lens', 'agent-dashboard.json');
  seedInFlightBoard(legacy);
  runHook(p, undefined);
  assert.strictEqual(readBoard(p.sid).summary.launched, 1);
  assert.strictEqual(JSON.parse(fs.readFileSync(legacy, 'utf-8')).summary.launched, 1);
});

test('repeated compacts leave the launched agent untouched', () => {
  const p = newProject();
  seedInFlightBoard(boardPath(p.sid));
  for (let i = 0; i < 3; i += 1) runHook(p, payload(p, 'compact'));
  const after = readBoard(p.sid);
  assert.strictEqual(after.session.id, 'sess_seeded_0001');
  assert.strictEqual(after.summary.launched, 1);
});

console.log('\n== sessions are separate (v3.48) ==');

test('two sessions start → two folders; the first board is untouched by the second start', () => {
  const a = newProject();
  const b = { dir: a.dir, sid: `${a.sid}-b` };
  seedInFlightBoard(boardPath(a.sid));
  const before = fs.readFileSync(boardPath(a.sid), 'utf-8');
  runHook(b, payload(b, 'startup'));
  assert.strictEqual(fs.readFileSync(boardPath(a.sid), 'utf-8'), before, 'session A board changed');
  assert.ok(fs.existsSync(boardPath(b.sid)), 'session B got its own board');
  assert.notStrictEqual(path.dirname(boardPath(a.sid)), path.dirname(boardPath(b.sid)));
});

test('no session id: startup does not reset the shared legacy board', () => {
  const p = newProject();
  const legacy = path.join(p.dir, '.lens', 'agent-dashboard.json');
  seedInFlightBoard(legacy);
  runHook(p, { cwd: p.dir, hook_event_name: 'SessionStart', source: 'startup' });
  assert.strictEqual(JSON.parse(fs.readFileSync(legacy, 'utf-8')).summary.launched, 1);
});

test('resume clears this session\'s progress clock only', () => {
  const a = newProject();
  const b = { dir: a.dir, sid: `${a.sid}-other` };
  for (const sid of [a.sid, b.sid]) {
    fs.mkdirSync(path.join(STORE, sid), { recursive: true });
    fs.writeFileSync(path.join(STORE, sid, 'progress.json'), JSON.stringify({ armedAt: '2026-09-22T00:00:00.000Z' }));
  }
  runHook(a, payload(a, 'resume'));
  assert.ok(!fs.existsSync(path.join(STORE, a.sid, 'progress.json')));
  assert.ok(fs.existsSync(path.join(STORE, b.sid, 'progress.json')));
});

test('startup sweeps session folders untouched for 7 days, keeps fresh ones', () => {
  const p = newProject();
  const old = path.join(STORE, 'sess-stale-old');
  const fresh = path.join(STORE, 'sess-stale-fresh');
  for (const d of [old, fresh]) fs.mkdirSync(d, { recursive: true });
  const eightDaysAgo = new Date(Date.now() - 8 * 86400000);
  fs.utimesSync(old, eightDaysAgo, eightDaysAgo);
  runHook(p, payload(p, 'startup'));
  assert.ok(!fs.existsSync(old), 'stale folder kept');
  assert.ok(fs.existsSync(fresh), 'fresh folder removed');
});

console.log('\n== answer language after compaction (F6) ==');

for (const source of ['compact', 'fork']) {
  test(`source "${source}" re-injects the answer-language line`, () => {
    const p = newProject();
    assert.match(context(runHook(p, payload(p, source))), /사용자 언어로 답한다/);
  });
}

test('startup output is unchanged (no language line)', () => {
  const p = newProject();
  const out = runHook(p, payload(p, 'startup'));
  assert.ok(!/사용자 언어로 답한다/.test(context(out)));
  assert.match(String(out.systemMessage || ''), /activated/);
});

console.log('\n== fail-soft ==');

test('continuation with no board still produces one', () => {
  const p = newProject();
  runHook(p, payload(p, 'compact'));
  assert.ok(fs.existsSync(boardPath(p.sid)), 'hook must leave a usable dashboard');
  assert.strictEqual(readBoard(p.sid).summary.launched, 0);
});

test('continuation with a corrupt board recovers instead of throwing', () => {
  const p = newProject();
  fs.mkdirSync(path.dirname(boardPath(p.sid)), { recursive: true });
  fs.writeFileSync(boardPath(p.sid), '{ not json');
  runHook(p, payload(p, 'compact'));
  assert.ok(fs.existsSync(boardPath(p.sid)));
});

console.log('\n== stalled-plan line from the plan-scan cache only (v3.53 A4) ==');

/** A cache as `lens-cli plan scan` writes it. */
function seedScanCache(dir, stalled, scannedAt = '2026-10-23T05:07:00.000Z') {
  fs.mkdirSync(path.join(dir, '.lens'), { recursive: true });
  const item = id => ({ id, title: `${id} 제목`, path: `docs/tasks/${id}.md`, status: 'executing', where: '체크 1/3', why: '맡은 세션 없음' });
  fs.writeFileSync(path.join(dir, '.lens', 'plan-scan.json'), JSON.stringify({
    root: dir, scannedAt, firstLine: '', stalled: stalled.map(item), waiting: [], parked: [], approved: [item('2026-10-20-live')], done: [], unknown: [],
  }));
}
const hhmm = iso => { const d = new Date(iso); return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`; };

test('cache with 1 stalled plan → one line with the scan time, and Recent Plans from the cache', () => {
  const p = newProject();
  seedScanCache(p.dir, ['2026-10-21-a']);
  const out = runHook(p, payload(p, 'startup'));
  const line = `[Lens] 멈춘 계획 1건 (스캔 ${hhmm('2026-10-23T05:07:00.000Z')} 기준) — /cp 로 보기`;
  assert.ok(context(out).startsWith(line), context(out).slice(0, 120));
  assert.ok(String(out.systemMessage).includes(line));
  assert.match(context(out), /## Recent Plans[\s\S]*\| 2026-10-21 \| 2026-10-21-a 제목 \| executing \(멈춤\) \|/);
  assert.match(context(out), /\| 2026-10-20 \| 2026-10-20-live 제목 \| executing \|/);
});

test('no cache → no line and no Recent Plans (plan-state.json is no longer read)', () => {
  const p = newProject();
  fs.mkdirSync(path.join(p.dir, '.lens'), { recursive: true });
  fs.writeFileSync(path.join(p.dir, '.lens', 'plan-state.json'), JSON.stringify({ x: { id: 'x', task: 'old', status: 'approved', createdAt: '2026-10-01' } }));
  const out = runHook(p, payload(p, 'startup'));
  assert.ok(!/멈춘 계획/.test(context(out)));
  assert.ok(!/Recent Plans/.test(context(out)));
});

test('compact → no stalled line even with a cache', () => {
  const p = newProject();
  seedScanCache(p.dir, ['2026-10-21-a']);
  assert.ok(!/멈춘 계획/.test(context(runHook(p, payload(p, 'compact')))));
});

test('workspace folder → caches one level down are summed', () => {
  const p = newProject();
  seedScanCache(path.join(p.dir, 'repo-a'), ['2026-10-21-a']);
  seedScanCache(path.join(p.dir, 'repo-b'), ['2026-10-22-b', '2026-10-22-c']);
  assert.match(context(runHook(p, payload(p, 'startup'))), /^\[Lens\] 멈춘 계획 3건 /);
});

test('the hook finishes within 1 s with a cache present (budget 5 s covers everything)', () => {
  const p = newProject();
  seedScanCache(p.dir, ['2026-10-21-a']);
  const t0 = Date.now();
  runHook(p, payload(p, 'startup'));
  const ms = Date.now() - t0;
  assert.ok(ms < 1000, `${ms}ms`);
});

console.log('\n== /cm sprint role block (v3.57) ==');

const sprint = require(path.join(PLUGIN_ROOT, 'lib', 'sprint-mode'));
const blockOf = ctx => {
  const i = ctx.indexOf('## Lens 스프린트');
  if (i < 0) return '';
  const end = ctx.indexOf('\n\n# Lens v', i);
  return ctx.slice(i, end < 0 ? undefined : end).trimEnd();
};
function seedSprint(controlSid, lanes = []) {
  for (const f of [process.env.LENS_SPRINT_FILE, process.env.LENS_CONTROL_FILE]) fs.rmSync(f, { force: true });
  const r = sprint.startSprint({ name: '관제', sessionId: controlSid, board: 'https://www.notion.so/t/board-1', lanes: lanes.map(l => l.lane) });
  assert.ok(r.ok, JSON.stringify(r));
  for (const l of lanes) assert.ok(sprint.joinSprint({ lane: l.lane, sessionId: l.sid, sessionName: l.name }).ok);
  return r.sprint;
}

test('스프린트 관제 — source 4종 모두 블록 + 정기 확인 지시, 40줄 이하', () => {
  const p = newProject();
  const s = seedSprint(p.sid, [{ lane: '아트', sid: `${p.sid}-w1`, name: '세션 1' }, { lane: '전투', sid: `${p.sid}-w2`, name: '세션 2' }]);
  for (const source of ['startup', 'resume', 'compact', 'fork']) {
    const out = runHook(p, payload(p, source));
    const b = blockOf(context(out));
    assert.ok(b, `${source}: 블록 없음`);
    assert.match(b, /이 세션은 관제 「관제」/, source);
    assert.ok(b.includes('https://www.notion.so/t/board-1'), `${source}: 보드`);
    assert.match(b, /\| 아트 \| 세션 1 /, `${source}: 분야 표`);
    assert.match(b, /CronList 를 먼저 본다/, `${source}: CronList 먼저`);
    assert.ok(b.includes(sprint.cronSpec(s).prompt), `${source}: 프롬프트 전문`);
    assert.ok(b.split('\n').length <= 40, `${source}: ${b.split('\n').length}줄`);
    const sys = String(out.systemMessage || '');
    if (source === 'startup' || source === 'resume') assert.match(sys, /\[Lens 스프린트 「.+」 — 이 세션은 관제/, `${source}: 대표 화면 한 줄`);
    else assert.strictEqual(sys, '', `${source}: compact · fork 는 배너를 다시 찍지 않는다`);
  }
});

test('스프린트 작업 세션 — 자기 분야 블록, 정기 확인 지시 없음', () => {
  const p = newProject();
  const w = { dir: p.dir, sid: `${p.sid}-w` };
  seedSprint(p.sid, [{ lane: '이펙트', sid: w.sid, name: '세션 3' }]);
  const b = blockOf(context(runHook(w, payload(w, 'compact'))));
  assert.match(b, /이 세션은 작업 세션 · 분야 이펙트/);
  assert.match(b, /SendMessage\(to 관제\)/);
  assert.ok(!/CronCreate/.test(b));
});

test('스프린트에 없는 세션 — 블록 없음', () => {
  const p = newProject();
  seedSprint(`${p.sid}-ctl`, [{ lane: '아트', sid: `${p.sid}-w1`, name: '세션 1' }]);
  for (const source of ['startup', 'compact']) {
    const out = runHook(p, payload(p, source));
    assert.ok(!/Lens 스프린트/.test(context(out)), `${source}: ${context(out).slice(0, 80)}`);
    assert.ok(!/스프린트/.test(String(out.systemMessage || '')));
  }
});

test('스프린트 기록이 고장 나도 세션 시작은 그대로', () => {
  const p = newProject();
  fs.writeFileSync(process.env.LENS_SPRINT_FILE, '{broken');
  const out = runHook(p, payload(p, 'startup'));
  assert.match(String(out.systemMessage || ''), /activated - /);
  assert.ok(!/Lens 스프린트/.test(context(out)));
});

console.log(`\n${passed} passed, ${failed} failed\n`);
process.exit(failed === 0 ? 0 : 1);
