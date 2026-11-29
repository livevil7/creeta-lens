/**
 * Lens - Sprint mode record (v3.57.0)
 *
 * /cm (skills/cm/SKILL.md) keeps one control session + several work sessions + a
 * ticket board running as a mode, not a one-off. Owner, 2026-11-29: 「한 번이 아니고
 * 이건 스프린트 같은 모드잖아?」. What /ct leaves behind is a marker only, so after a
 * restart or a compaction the periodic check (session-only cron), the lane table and
 * the role rules were gone or blurred (a control session, 11-29: cron re-created by hand three
 * times, a 14:21 board comment missed after a compaction).
 *
 * This file holds the sprint, keyed by session id and kept in the user config dir —
 * a control session hops between work folders, so a repo-level file is not found.
 * hooks/session-start.js reads it on every SessionStart source and re-injects the
 * caller's role block (formatBlock). A hook cannot call CronCreate, so for the control
 * session the block carries the instruction: CronList first, create only if missing.
 *
 * The /ct marker (lib/control-mode.js) is reused as is — start/join/heartbeat keep its
 * participants in step so hooks/pre-tool-ask.js routes worker questions to control.
 *
 * File: env LENS_SPRINT_FILE, else <configDir>/lens/sprint.json · ended sprints are
 * appended to sprint-history.jsonl next to it.
 * Project data (board url, lanes, prompt) lives only in that file, never in Lens.
 * Nothing here throws on a broken file — a bad record must never trap a session.
 */

'use strict';

const crypto = require('crypto');
const fs = require('fs');
const path = require('path');
const { safeEnsureDir, safeReadJson, safeWriteJson, withFileLock } = require('./hook-utils');
const { configDir } = require('./session-store');
const cm = require('./control-mode');

const STALE_DAYS = 7;
const MAX_LINES = 40;
const DEFAULT_EVERY = 8;
const CLI = path.join(__dirname, '..', 'scripts', 'lens-cli.js').split(path.sep).join('/');
const TEMPLATE = path.join(__dirname, '..', 'templates', 'cm-check.md');

// Generic role rules (from /ct and templates/ct-assign.md). A sprint may replace them
// with its own (start --rules-file); project habits stay in the project's guide.
const DEFAULT_RULES = {
  control: [
    '관제는 계획·구현을 직접 하지 않는다 — 일은 분야 세션에 넘긴다.',
    '「진행 중」은 실측(ListAgents · 세션 기록 · git)으로만 쓴다. 보낼 때마다 ListAgents 로 이름을 다시 맞춘다.',
    '작업 세션 보고는 결과(화면 · 그림 · 커밋)를 직접 열어 본 뒤 대표에게 옮긴다 — 보고 문구만 옮기지 않는다.',
    '보드의 대표 답 · 표시 · 댓글은 정기 확인에서 시각순으로 전부 처리한다 — 처리 안 된 댓글이 남은 카드는 그 자리에 두지 않는다.',
    '대표에게는 보고 먼저, 대표가 정할 것만 묻는다.',
  ],
  worker: [
    '모든 답 · 보고 첫머리에 [분야 이름]. 보고는 SendMessage(to 관제) — 시작 · 결정이 생길 때 · 끝날 때.',
    '대표에게 직접 묻지 않는다 — 관제에 무엇 · 선택지 · 추천 · 영향 · 되돌리기를 보낸다.',
    '내 분야 · 내 워크트리만 고친다. 남의 미커밋 · 남의 워크트리는 건드리지 않는다.',
    '끝나면 /cd 를 부르지 않는다 — 관제에 완료 보고(계획 id · 커밋 sha · 가지 · 워크트리) 뒤 「완료했습니다」.',
  ],
};

// One rule = one line: a line break inside an item would break the 40-line cap.
const strList = v => (Array.isArray(v) && v.length ? v.map(x => String(x).replace(/\s*[\r\n]+\s*/g, ' ')) : null);

function sprintPath() {
  return process.env.LENS_SPRINT_FILE || path.join(configDir(), 'lens', 'sprint.json');
}

function historyPath() {
  return path.join(path.dirname(sprintPath()), 'sprint-history.jsonl');
}

function readSprint() {
  const s = safeReadJson(sprintPath(), null);
  if (!s || typeof s !== 'object' || !s.id || !s.control || !s.control.sessionId) return null;
  // A hand-edited record must still render — fill what the block reads.
  if (!Array.isArray(s.lanes)) s.lanes = [];
  if (!s.rules || typeof s.rules !== 'object') s.rules = {};
  s.rules.control = strList(s.rules.control) || DEFAULT_RULES.control;
  s.rules.worker = strList(s.rules.worker) || DEFAULT_RULES.worker;
  if (!Number.isInteger(s.checkMinutes) || s.checkMinutes < 1 || s.checkMinutes > 59) s.checkMinutes = DEFAULT_EVERY;
  return s;
}

function isFresh(s, now = Date.now()) {
  const at = Date.parse((s && s.updatedAt) || '');
  return !Number.isNaN(at) && now - at <= STALE_DAYS * 86400 * 1000;
}

function save(s) {
  const file = sprintPath();
  return safeEnsureDir(path.dirname(file)) && safeWriteJson(file, s);
}

/** Two sessions joining at once must not drop each other's row. */
function locked(fn) {
  try {
    return withFileLock(`${sprintPath()}.lock`, fn, { timeoutMs: 3000 });
  } catch (err) {
    return { ok: false, reason: `기록 잠금 실패: ${err.message}` };
  }
}

const iso = now => new Date(now).toISOString();
const pad = n => String(n).padStart(2, '0');
function local(at) {
  const d = new Date(at);
  if (Number.isNaN(d.getTime())) return '—';
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`;
}

function boardKind(url) {
  const u = String(url || '');
  if (/notion\.(so|site)/i.test(u)) return 'notion';
  if (/claude\.ai\/(code\/)?artifact/i.test(u)) return 'ct';
  return u ? 'other' : '';
}
const KIND_LABEL = { notion: 'Notion 보드', ct: '관제판', other: '보드' };

/** Default check prompt: templates/cm-check.md without its comment header. */
function defaultPrompt() {
  try {
    return fs.readFileSync(TEMPLATE, 'utf-8').replace(/<!--[\s\S]*?-->/g, '').trim();
  } catch {
    return '관제 정기 확인 — 보드 <보드> 에서 대표가 지난 확인 뒤 남긴 답 · 표시 · 댓글을 시각순으로 전부 처리하고 담당 세션에 알린다. 새 것이 없으면 아무 말도 하지 않는다.';
  }
}

const tag = s => `[Lens 스프린트 ${s.id}]`;

/** The exact text the control session puts in CronCreate. Placeholders filled at render time. */
function cronPrompt(s) {
  const body = String(s.checkPrompt || defaultPrompt())
    .split('<보드>').join((s.board && s.board.url) || '(보드 없음)')
    .split('<관제 이름>').join(s.control.name);
  // The interval is in the text so a changed interval makes the old job differ (block: same prompt = keep).
  // Heartbeat comes first: if the sprint ended (or moved to another control) the job removes itself
  // before touching the board, even when /cm end missed the CronDelete.
  return `${tag(s)} (${s.checkMinutes}분마다) 먼저 \`node "${CLI}" sprint heartbeat --session ${s.control.sessionId} --sprint ${s.id}\` —「스프린트가 없다」로 실패하면 이 정기 확인(「${tag(s)}」)을 CronDelete 하고 아무것도 하지 않는다. 그다음: ${body}`;
}

function cronSpec(s) {
  return { tag: tag(s), schedule: `*/${s.checkMinutes} * * * *`, recurring: true, prompt: cronPrompt(s) };
}

/** Rewrite the /ct marker so every lane session is a participant (owner = sprint control). */
function syncControl(s, drop = null, extra = []) {
  const marker = cm.readControl();
  const own = marker && marker.sessionId === s.control.sessionId ? marker : null;
  const ids = new Set([...(own ? own.participants : []), ...extra, ...s.lanes.map(r => r.sessionId).filter(Boolean)]);
  if (drop && !s.lanes.some(r => r.sessionId === drop)) ids.delete(drop);
  return cm.writeControl({
    name: s.control.name,
    sessionId: s.control.sessionId,
    board: (s.board && s.board.url) || (own && own.board) || '',
    participants: [...ids],
    scope: s.scope || (own && own.scope) || '',
  });
}

function historyRecord(s, now, done, endedBy) {
  const start = Date.parse(s.startedAt);
  return {
    id: s.id,
    name: s.name,
    control: s.control.name,
    board: (s.board && s.board.url) || '',
    startedAt: s.startedAt,
    endedAt: iso(now),
    hours: Number.isNaN(start) ? null : Math.round(((now - start) / 3600000) * 10) / 10,
    done: done == null || done === '' || Number.isNaN(Number(done)) ? null : Number(done),
    lanes: s.lanes.map(r => r.lane),
    cronTag: tag(s),
    endedBy,
  };
}

function appendHistory(rec) {
  try {
    safeEnsureDir(path.dirname(historyPath()));
    fs.appendFileSync(historyPath(), `${JSON.stringify(rec)}\n`, 'utf-8');
    return true;
  } catch {
    return false;
  }
}

/**
 * Start a sprint (or re-run start to change it — same control keeps id, lanes, startedAt).
 * Missing name/board come from this session's /ct marker. A fresh sprint owned by
 * another session is refused; `takeover` (same control name — a restart gave this
 * session a new id) keeps that sprint and moves its control to this session.
 */
function startSprint(opts = {}, now = Date.now()) {
  return locked(() => {
    const { sessionId, title, prompt, guide, rules, scope, takeover } = opts;
    const marker = cm.readControl();
    const mine = marker && marker.sessionId === sessionId ? marker : null;
    const name = opts.name || (mine && mine.name);
    if (!name || !sessionId) return { ok: false, reason: '관제 이름(--name)과 세션 id(--session)가 필요하다' };
    const given = !(opts.every == null || opts.every === '');
    if (given && !(Number.isInteger(Number(opts.every)) && Number(opts.every) >= 1 && Number(opts.every) <= 59)) {
      return { ok: false, reason: '확인 주기(--every)는 1~59 분' };
    }

    const prev = readSprint();
    const other = prev && prev.control.sessionId !== sessionId;
    if (other && isFresh(prev, now) && !takeover) {
      return {
        ok: false,
        reason: `이미 스프린트 중: ${prev.name} — 관제 ${prev.control.name} (세션 ${prev.control.sessionId}, 갱신 ${prev.updatedAt}). 재시작으로 id 가 바뀐 같은 관제면 --takeover`,
        owner: prev.control,
      };
    }
    if (other && takeover && prev.control.name !== name) {
      return { ok: false, reason: `--takeover 는 같은 관제 이름일 때만 — 기록의 관제는 ${prev.control.name}` };
    }
    // The same control (or a takeover) continues the sprint, even past 7 days; anyone else starts anew.
    const keep = prev && (!other || takeover) ? prev : null;
    const board = opts.board || (keep && keep.board && keep.board.url) || (mine && mine.board) || '';
    // shortcut: `*/N` restarts at minute 0, so an N that does not divide 60 leaves one shorter gap per hour.
    const every = given ? Number(opts.every) : (keep && keep.checkMinutes) || DEFAULT_EVERY;

    const lanes = keep ? keep.lanes : [];
    for (const lane of opts.lanes || []) {
      if (lane && !lanes.some(r => r.lane === lane)) lanes.push({ lane, sessionId: '', sessionName: '', work: '', joinedAt: '' });
    }
    const d = new Date(now);
    const sprint = {
      // Random tail: end + start within a minute must not reuse the id an old cron still carries.
      id: keep ? keep.id : `s-${d.getFullYear()}${pad(d.getMonth() + 1)}${pad(d.getDate())}-${pad(d.getHours())}${pad(d.getMinutes())}-${crypto.randomBytes(2).toString('hex')}`,
      name: title || (keep && keep.name) || `${name} ${local(now).slice(0, 10)}`,
      startedAt: keep ? keep.startedAt : iso(now),
      updatedAt: iso(now),
      lastCheckAt: keep ? keep.lastCheckAt || '' : '',
      control: { sessionId: String(sessionId), name: String(name) },
      board: { url: String(board), kind: boardKind(board) },
      scope: scope || (keep && keep.scope) || (mine && mine.scope) || '',
      lanes,
      checkMinutes: every,
      checkPrompt: prompt || (keep && keep.checkPrompt) || defaultPrompt(),
      guide: guide || (keep && keep.guide) || '',
      rules: {
        control: strList(rules && rules.control) || (keep && strList(keep.rules && keep.rules.control)) || DEFAULT_RULES.control,
        worker: strList(rules && rules.worker) || (keep && strList(keep.rules && keep.rules.worker)) || DEFAULT_RULES.worker,
      },
    };

    // A takeover carries the old me's /ct participants over (expired or not) — sessions
    // added by plain /ct are not in the lane table.
    const oldMarker = takeover && keep && marker && marker.sessionId === keep.control.sessionId ? marker : null;
    const inherited = oldMarker ? oldMarker.participants || [] : [];
    let ctl = syncControl(sprint, null, inherited);
    let removed = false;
    // The marker is still the old me (fresh) — clear it and retry.
    if (!ctl.ok && oldMarker && ctl.owner && ctl.owner.sessionId === oldMarker.sessionId) {
      fs.rmSync(cm.controlPath(), { force: true });
      removed = true;
      ctl = syncControl(sprint, null, inherited);
    }
    if (!ctl.ok) return { ok: false, reason: ctl.reason, owner: ctl.owner };
    if (!save(sprint)) {
      // Leave the markers as they were before this failed start.
      if (removed) safeWriteJson(cm.controlPath(), oldMarker);
      else if (!mine) cm.clearControl(sessionId);
      return { ok: false, reason: `쓰기 실패: ${sprintPath()}` };
    }
    // An old sprint left without /cm end (stale) still gets its history line.
    const lost = prev && !keep && !appendHistory(historyRecord(prev, now, null, 'stale'));
    return {
      ok: true, sprint, control: ctl.control, cron: cronSpec(sprint),
      ...(lost ? { warning: `옛 스프린트 ${prev.id} 의 기록 줄을 못 썼다: ${historyPath()}` } : {}),
    };
  });
}

/** Join a lane. The same lane with an old session id (restart) is replaced, not duplicated. */
function joinSprint({ lane, sessionId, sessionName = '', work = '' } = {}, now = Date.now()) {
  return locked(() => {
    if (!lane || !sessionId) return { ok: false, reason: '분야 이름과 세션 id(--session)가 필요하다' };
    const s = readSprint();
    if (!s || !isFresh(s, now)) return { ok: false, reason: '진행 중인 스프린트가 없다 — 관제가 /cm start 를 먼저' };
    if (s.control.sessionId === sessionId) return { ok: false, reason: '관제 세션은 분야에 합류하지 않는다' };
    let row = s.lanes.find(r => r.lane === lane);
    if (!row) {
      row = { lane };
      s.lanes.push(row);
    }
    const replaced = row.sessionId && row.sessionId !== sessionId ? row.sessionId : null;
    const same = row.sessionId === sessionId;
    const oneLine = v => String(v || '').replace(/\s*[\r\n]+\s*/g, ' ');
    Object.assign(row, {
      sessionId: String(sessionId),
      sessionName: oneLine(sessionName) || (same ? row.sessionName || '' : ''),
      work: oneLine(work) || row.work || '',
      joinedAt: iso(now),
    });
    s.updatedAt = iso(now);
    if (!save(s)) return { ok: false, reason: `쓰기 실패: ${sprintPath()}` };
    const ctl = syncControl(s, replaced);
    return { ok: true, sprint: s, lane: row, replaced, control: ctl.ok ? ctl.control : { ok: false, reason: ctl.reason } };
  });
}

/** Called by the periodic check: keeps the sprint (7 days) and the marker (12 h) fresh. */
function heartbeat(sessionId, { sprintId = '' } = {}, now = Date.now()) {
  return locked(() => {
    const s = readSprint();
    // sprintId (the cron passes it): a job left from an ended sprint must not pass on a newer one.
    if (!s || s.control.sessionId !== sessionId || (sprintId && s.id !== sprintId)) {
      return { ok: false, reason: '이 세션이 관제인 스프린트가 없다' };
    }
    s.updatedAt = iso(now);
    s.lastCheckAt = iso(now);
    if (!save(s)) return { ok: false, reason: `쓰기 실패: ${sprintPath()}` };
    // Rewrite rather than just touch: brings back an expired marker and lane sessions a
    // plain `/ct` re-register (`control on --participants …`) may have dropped.
    const ctl = syncControl(s);
    return { ok: true, sprint: s, control: ctl.ok ? ctl.control : { ok: false, reason: ctl.reason } };
  });
}

/** End: history line (period · done count), record removed, /ct marker off. */
function endSprint(sessionId, { done = null } = {}, now = Date.now()) {
  return locked(() => {
    const s = readSprint();
    if (!s) return { ok: true, ended: false };
    if (s.control.sessionId !== sessionId) return { ok: false, reason: `소유 관제가 아니다: ${s.control.name} (세션 ${s.control.sessionId})` };
    const record = historyRecord(s, now, done, 'end');
    // The record is the only copy of period and lanes — keep it until its history line is written.
    if (!appendHistory(record)) return { ok: false, reason: `기록 쓰기 실패: ${historyPath()} — 스프린트를 지우지 않았다` };
    // Marker first: if that fails the record is still here, so /cm end can be run again.
    const ctl = cm.clearControl(sessionId);
    fs.rmSync(sprintPath(), { force: true });
    return {
      ok: true,
      ended: true,
      record,
      history: historyPath(),
      control: ctl,
      cronDelete: `CronList 에서 「${tag(s)}」로 시작하는 정기 확인을 찾아 CronDelete`,
    };
  });
}

function roleOf(s, sessionId) {
  if (!s || !sessionId) return null;
  if (s.control.sessionId === sessionId) return { role: 'control', lanes: [] };
  const lanes = s.lanes.filter(r => r.sessionId === sessionId);
  return lanes.length ? { role: 'worker', lanes } : null;
}

function laneTable(s) {
  if (!s.lanes.length) return ['- 분야 표: 아직 없음 — 작업 세션이 `/cm join <분야>`'];
  return [
    '- 분야 표:',
    '| 분야 | 세션 | 맡은 일 |',
    '| --- | --- | --- |',
    ...s.lanes.map(r => `| ${r.lane} | ${r.sessionId ? `${r.sessionName || '이름 없음'} (${r.sessionId.slice(0, 8)})` : '비어 있음'} | ${r.work || '—'} |`),
  ];
}

const laneLine = s => `- 분야 ${s.lanes.length}개: ${s.lanes.map(r => `${r.lane}(${r.sessionName || (r.sessionId ? r.sessionId.slice(0, 8) : '비어 있음')})`).join(' · ')}`;

/**
 * The block session-start injects, or '' when this session is not in the sprint.
 * A record not refreshed for STALE_DAYS gives one line instead of the block.
 * Capped at MAX_LINES: the lane table folds to one line first, then the prompt
 * becomes a pointer to `sprint status`, then the tail (rules) is cut. The control's
 * cron instruction sits right under the header so no cut ever reaches it.
 */
function formatBlock(s, sessionId, now = Date.now()) {
  const who = roleOf(s, sessionId);
  if (!who) return '';
  if (!isFresh(s, now)) {
    return `[Lens] 스프린트 「${s.name}」 — ${STALE_DAYS}일 넘게 갱신이 없어 역할을 다시 넣지 않았습니다. 끝났나요? 끝났으면 /cm end, 이어 가면 /cm 점검.`;
  }
  const board = s.board && s.board.url ? `${s.board.url} (${KIND_LABEL[s.board.kind] || '보드'})` : '없음';
  const control = who.role === 'control';
  const build = (table, promptLines) => [
    control
      ? `## Lens 스프린트 「${s.name}」 — 이 세션은 관제 「${s.control.name}」`
      : `## Lens 스프린트 「${s.name}」 — 이 세션은 작업 세션 · 분야 ${who.lanes.map(r => r.lane).join(' · ')}`,
    ...(control ? [] : who.lanes.filter(r => r.work).map(r => `- 맡은 일(${r.lane}): ${r.work}`)),
    control
      ? `- 확인 주기 ${s.checkMinutes}분 · 마지막 확인 ${s.lastCheckAt ? local(s.lastCheckAt) : '아직 없음'}`
      : `- 관제: ${s.control.name} — 보고 · 질문은 SendMessage(to ${s.control.name})`,
    `- 보드: ${board}`,
    ...(control
      ? [
        // A re-start keeps the tag but may change board · prompt · interval, so a same-tag job is
        // kept only if its prompt matches — otherwise it would keep checking the old settings.
        `- 정기 확인 — 지금 CronList 를 먼저 본다. 「${tag(s)}」로 시작하는 작업이 아래 프롬프트와 같으면 새로 걸지 않는다(하나만). 다르거나 둘 이상이면 CronDelete 로 지우고, 없으면 CronCreate(cron "${cronSpec(s).schedule}", recurring: true)로 아래 프롬프트 전문을 건다.`,
        ...promptLines,
      ]
      : ['- 재시작으로 세션 이름 · id 가 바뀌었으면 `/cm join <분야>` 를 다시 불러 표를 고친다.']),
    ...table,
    '- 상태 한 장: /cm 점검',
    ...(s.guide ? [`- 자세한 규칙: ${s.guide}`] : []),
    '- 핵심 규칙:',
    ...(control ? s.rules.control : s.rules.worker).map(r => `  - ${r}`),
  ];
  const full = ['```text', ...cronPrompt(s).split('\n'), '```'];
  const pointer = [`  프롬프트 전문: \`node "${CLI}" sprint status --session ${sessionId}\` 의 cron.prompt`];
  // Count real lines: a lane name or work note may itself hold a line break.
  const flat = arr => arr.join('\n').split('\n');
  let lines = flat(build(laneTable(s), full));
  if (lines.length > MAX_LINES) lines = flat(build([laneLine(s)], full));
  if (lines.length > MAX_LINES) lines = flat(build([laneLine(s)], pointer));
  if (lines.length > MAX_LINES) lines = [...lines.slice(0, MAX_LINES - 1), '- … 나머지는 /cm 점검'];
  return lines.join('\n');
}

/** One status sheet for /cm 점검 and `sprint status`. */
function statusOf(sessionId, now = Date.now()) {
  const s = readSprint();
  const who = roleOf(s, sessionId);
  return {
    ok: true,
    sprint: s,
    fresh: Boolean(s && isFresh(s, now)),
    path: sprintPath(),
    role: who ? who.role : null,
    block: s && sessionId ? formatBlock(s, sessionId, now) : '',
    cron: s ? cronSpec(s) : null,
  };
}

module.exports = {
  STALE_DAYS, MAX_LINES, DEFAULT_EVERY, DEFAULT_RULES,
  sprintPath, historyPath, readSprint, isFresh,
  startSprint, joinSprint, heartbeat, endSprint,
  roleOf, formatBlock, cronSpec, statusOf,
};
