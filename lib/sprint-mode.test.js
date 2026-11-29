#!/usr/bin/env node
/**
 * Lens - sprint-mode record tests (node assert only).
 *
 * Pins: start → join ×2 → end leaves the right record, history line and /ct marker;
 * re-joining a lane replaces its old session instead of adding a row; a record not
 * refreshed for 7 days injects one line, not the block; the block stays ≤ 40 lines;
 * only the owning control starts over, beats or ends; a broken file never throws.
 *
 * Run: node lib/sprint-mode.test.js
 */

'use strict';

const assert = require('assert');
const fs = require('fs');
const os = require('os');
const path = require('path');

const DIR = fs.mkdtempSync(path.join(os.tmpdir(), 'lens-sprint-'));
process.env.LENS_SPRINT_FILE = path.join(DIR, 'sprint.json');
process.env.LENS_CONTROL_FILE = path.join(DIR, 'control.json');
const sp = require('./sprint-mode');
const cm = require('./control-mode');

let passed = 0;
let failed = 0;
function test(name, fn) {
  try {
    for (const f of ['sprint.json', 'control.json', 'sprint-history.jsonl']) fs.rmSync(path.join(DIR, f), { force: true });
    fn();
    passed += 1;
    console.log(`  ok   ${name}`);
  } catch (err) {
    failed += 1;
    console.log(`  FAIL ${name}`);
    console.log(`       ${err.message.split('\n')[0]}`);
  }
}

const BOARD = 'https://www.notion.so/team/board-123';
const DAY = 86400000;
const start = (extra = {}, now) => sp.startSprint({ name: '관제', sessionId: 'C1', board: BOARD, lanes: ['아트', '전투'], ...extra }, now);
const history = () => fs.readFileSync(sp.historyPath(), 'utf-8').trim().split('\n').map(l => JSON.parse(l));

console.log('\n[Lens] sprint-mode tests\n');

test('시작 → 합류 2 → 끝 순서가 기록에 남는다', () => {
  let r = start({ title: '테스트 스프린트' });
  assert.ok(r.ok, JSON.stringify(r));
  assert.strictEqual(r.sprint.checkMinutes, 8, '기본 주기 8분');
  assert.strictEqual(r.sprint.board.kind, 'notion');
  assert.deepStrictEqual(r.sprint.lanes.map(l => l.lane), ['아트', '전투']);
  assert.strictEqual(cm.readControl().sessionId, 'C1', 'start 가 관제 표식을 켠다');

  assert.ok(sp.joinSprint({ lane: '아트', sessionId: 'W1', sessionName: '세션 1', work: '캐릭터' }).ok);
  assert.ok(sp.joinSprint({ lane: '전투', sessionId: 'W2', sessionName: '세션 2' }).ok);
  const s = sp.readSprint();
  assert.deepStrictEqual(s.lanes.map(l => [l.lane, l.sessionId, l.sessionName]), [['아트', 'W1', '세션 1'], ['전투', 'W2', '세션 2']]);
  assert.strictEqual(s.lanes[0].work, '캐릭터');
  assert.deepStrictEqual(cm.readControl().participants.sort(), ['W1', 'W2'], '합류한 세션이 표식 참여자가 된다');
  assert.match(cm.askProblem('W1'), /SendMessage\(to 관제\)/, '참여 세션 질문창은 관제로');

  r = sp.endSprint('C1', { done: 7 });
  assert.ok(r.ok && r.ended, JSON.stringify(r));
  assert.ok(!fs.existsSync(sp.sprintPath()), '기록 파일 삭제');
  assert.strictEqual(cm.readControl(), null, 'control off');
  assert.match(r.cronDelete, /CronDelete/);
  const h = history();
  assert.strictEqual(h.length, 1);
  assert.strictEqual(h[0].name, '테스트 스프린트');
  assert.strictEqual(h[0].done, 7);
  assert.strictEqual(typeof h[0].hours, 'number');
  assert.deepStrictEqual(h[0].lanes, ['아트', '전투']);
  assert.strictEqual(h[0].endedBy, 'end');
  assert.strictEqual(h[0].cronTag, `[Lens 스프린트 ${h[0].id}]`, '끝난 뒤에도 지울 cron 표지를 찾을 수 있다');
});

test('같은 분야 재합류 — 줄 수 그대로, 세션 id 새 값', () => {
  start();
  sp.joinSprint({ lane: '아트', sessionId: 'W1', sessionName: '세션 1' });
  const r = sp.joinSprint({ lane: '아트', sessionId: 'W1b', sessionName: '세션 1(재시작)' });
  assert.ok(r.ok, JSON.stringify(r));
  assert.strictEqual(r.replaced, 'W1');
  const s = sp.readSprint();
  assert.strictEqual(s.lanes.length, 2, '줄 수 그대로');
  assert.strictEqual(s.lanes[0].sessionId, 'W1b');
  assert.strictEqual(s.lanes[0].sessionName, '세션 1(재시작)');
  const p = cm.readControl().participants;
  assert.ok(p.includes('W1b') && !p.includes('W1'), `옛 id 는 참여자에서 빠진다: ${p}`);
  // 같은 세션이 이름 없이 다시 부르면 이름을 지우지 않는다
  sp.joinSprint({ lane: '아트', sessionId: 'W1b' });
  assert.strictEqual(sp.readSprint().lanes[0].sessionName, '세션 1(재시작)');
});

test('7일 갱신 없는 기록 — 블록 없음 + 안내 한 줄', () => {
  const t0 = Date.now() - 8 * DAY;
  start({}, t0);
  sp.joinSprint({ lane: '아트', sessionId: 'W1' }, t0);
  const s = sp.readSprint();
  for (const sid of ['C1', 'W1']) {
    const b = sp.formatBlock(s, sid);
    assert.strictEqual(b.split('\n').length, 1, b);
    assert.match(b, /끝났나요\?/);
    assert.ok(!/## Lens 스프린트|CronCreate/.test(b));
  }
  assert.strictEqual(sp.formatBlock(s, 'X9'), '', '스프린트 밖 세션에는 안내도 없다');
  assert.strictEqual(sp.joinSprint({ lane: '전투', sessionId: 'W2' }).ok, false, '만료된 스프린트에는 합류 못 함');
  // 다시 이어 가면(관제 heartbeat) 블록이 돌아온다
  assert.ok(sp.heartbeat('C1').ok);
  assert.match(sp.formatBlock(sp.readSprint(), 'C1'), /## Lens 스프린트/);
});

test('관제 블록 — 역할 · 보드 · 분야 표 · 규칙 · CronList 먼저 + 프롬프트 전문', () => {
  start({ guide: 'livevil-dev 스킬' });
  sp.joinSprint({ lane: '아트', sessionId: 'W1', sessionName: '세션 1', work: '캐릭터' });
  const s = sp.readSprint();
  const b = sp.formatBlock(s, 'C1');
  assert.match(b, /이 세션은 관제 「관제」/);
  assert.ok(b.includes(BOARD), '보드 주소');
  assert.match(b, /\| 아트 \| 세션 1 \(W1\) \| 캐릭터 \|/);
  assert.match(b, /\| 전투 \| 비어 있음 \|/);
  assert.match(b, /관제는 계획·구현을 직접 하지 않는다/);
  assert.match(b, /자세한 규칙: livevil-dev 스킬/);
  assert.match(b, /CronList 를 먼저 본다/);
  assert.match(b, /아래 프롬프트와 같으면 새로 걸지 않는다\(하나만\)/);
  assert.match(b, /다르거나 둘 이상이면 CronDelete/, '다시 start 로 설정이 바뀌면 옛 cron 을 바꾼다');
  assert.match(b, /CronCreate\(cron "\*\/8 \* \* \* \*", recurring: true\)/);
  const spec = sp.cronSpec(s);
  assert.ok(b.includes(spec.prompt), '프롬프트 전문이 블록에 그대로');
  assert.ok(spec.prompt.startsWith(`[Lens 스프린트 ${s.id}] `), '중복 판별 표지가 앞에');
  assert.ok(spec.prompt.includes(BOARD) && !spec.prompt.includes('<보드>'), '보드 자리 채움');
  assert.match(spec.prompt, /sprint heartbeat --session C1/);
  assert.match(spec.prompt, /「스프린트가 없다」로 실패하면 이 정기 확인.*CronDelete/, '끝난 스프린트의 cron 은 스스로 지운다');
  assert.match(spec.prompt, /\(8분마다\)/, '주기가 글에 있어 주기만 바꿔도 프롬프트가 달라진다');
  assert.ok(!/<!--/.test(spec.prompt), '템플릿 주석 머리는 빠진다');
  assert.ok(b.split('\n').length <= sp.MAX_LINES);
});

test('작업 세션 블록 — 관제로 보고 · 규칙 · 재합류 안내, 정기 확인 지시 없음', () => {
  start();
  sp.joinSprint({ lane: '전투', sessionId: 'W2', work: '빌드' });
  const b = sp.formatBlock(sp.readSprint(), 'W2');
  assert.match(b, /이 세션은 작업 세션 · 분야 전투/);
  assert.match(b, /맡은 일\(전투\): 빌드/);
  assert.match(b, /SendMessage\(to 관제\)/);
  assert.match(b, /대표에게 직접 묻지 않는다/);
  assert.match(b, /\/cm join <분야>/);
  assert.ok(!/CronCreate/.test(b));
});

test('40줄 상한 — 규칙이 아주 길어도 정기 확인 지시는 잘리지 않는다', () => {
  start({ rules: { control: Array.from({ length: 50 }, (_, i) => `규칙 ${i}`) } });
  const b = sp.formatBlock(sp.readSprint(), 'C1');
  assert.ok(b.split('\n').length <= 40, `${b.split('\n').length}줄`);
  assert.match(b, /CronList 를 먼저 본다/);
  assert.match(b, /sprint status --session C1/, '프롬프트는 status 안내로');
  assert.match(b, /나머지는 \/cm 점검$/, '잘린 것은 규칙 꼬리뿐');
  // 줄바꿈이 든 규칙 · 맡은 일도 실제 줄 수로 40줄
  start({ rules: { control: ['한 줄\n두 줄\n세 줄'] } });
  sp.joinSprint({ lane: '아트', sessionId: 'W1', work: Array.from({ length: 50 }, (_, i) => `일 ${i}`).join('\n') });
  assert.ok(sp.readSprint().rules.control[0] === '한 줄 두 줄 세 줄', '규칙 한 항목 = 한 줄');
  for (const sid of ['C1', 'W1']) {
    const b2 = sp.formatBlock(sp.readSprint(), sid);
    assert.ok(b2.split('\n').length <= 40, `${sid}: ${b2.split('\n').length}줄`);
  }
});

test('40줄 상한 — 분야 30개여도 블록은 40줄 이하, 정기 확인 지시는 남는다', () => {
  start({ lanes: Array.from({ length: 30 }, (_, i) => `분야${i}`) });
  const b = sp.formatBlock(sp.readSprint(), 'C1');
  assert.ok(b.split('\n').length <= 40, `${b.split('\n').length}줄`);
  assert.match(b, /분야 30개: /);
  assert.match(b, /CronList 를 먼저 본다/);
  // 프롬프트가 아주 길어도(여러 줄) 40줄 — 전문 대신 status 안내
  start({ lanes: [], prompt: Array.from({ length: 60 }, (_, i) => `줄 ${i}`).join('\n') });
  const b2 = sp.formatBlock(sp.readSprint(), 'C1');
  assert.ok(b2.split('\n').length <= 40, `${b2.split('\n').length}줄`);
  assert.match(b2, /sprint status --session C1/);
});

test('다른 관제가 스프린트 중이면 start 거부 · --takeover 는 같은 관제 이름만, 분야 표 유지', () => {
  start();
  sp.joinSprint({ lane: '아트', sessionId: 'W1' });
  let r = sp.startSprint({ name: '관제', sessionId: 'C2', board: BOARD });
  assert.strictEqual(r.ok, false);
  assert.match(r.reason, /이미 스프린트 중/);
  assert.match(r.reason, /--takeover/);
  r = sp.startSprint({ name: '다른 관제', sessionId: 'C2', board: BOARD, takeover: true });
  assert.strictEqual(r.ok, false);
  const id = sp.readSprint().id;
  r = sp.startSprint({ name: '관제', sessionId: 'C2', takeover: true });
  assert.ok(r.ok, JSON.stringify(r));
  assert.strictEqual(r.sprint.id, id, '같은 스프린트');
  assert.strictEqual(r.sprint.control.sessionId, 'C2');
  assert.strictEqual(r.sprint.lanes[0].sessionId, 'W1', '분야 표 유지');
  assert.strictEqual(r.sprint.board.url, BOARD, '보드 유지');
  assert.strictEqual(cm.readControl().sessionId, 'C2', '옛 나의 표식을 새 id 로');
  assert.deepStrictEqual(cm.readControl().participants, ['W1']);
  // 옛 표식에 /ct 로만 넣은 참여자도 인계 뒤에 남는다 — 표식이 12시간 지나 만료됐어도
  cm.writeControl({ name: '관제', sessionId: 'C2', participants: ['W1', 'X7'] });
  assert.ok(sp.startSprint({ name: '관제', sessionId: 'C3', takeover: true }).ok);
  assert.deepStrictEqual(cm.readControl().participants.sort(), ['W1', 'X7']);
  const expired = { ...cm.readControl(), participants: ['W1', 'X8'], updatedAt: new Date(Date.now() - 13 * 3600000).toISOString() };
  fs.writeFileSync(cm.controlPath(), JSON.stringify(expired));
  assert.ok(sp.startSprint({ name: '관제', sessionId: 'C4', takeover: true }).ok);
  assert.deepStrictEqual(cm.readControl().participants.sort(), ['W1', 'X8']);
  assert.strictEqual(sp.endSprint('C1').ok, false, '옛 id 는 끝낼 수 없다');
});

test('같은 관제가 다시 start — id · 분야 표 · 시작 시각 유지, 주기만 바뀐다', () => {
  const first = start().sprint;
  sp.joinSprint({ lane: '아트', sessionId: 'W1' });
  const r = start({ every: 5 });
  assert.ok(r.ok);
  assert.strictEqual(r.sprint.id, first.id);
  assert.strictEqual(r.sprint.startedAt, first.startedAt);
  assert.strictEqual(r.sprint.lanes[0].sessionId, 'W1');
  assert.strictEqual(r.sprint.checkMinutes, 5);
  assert.strictEqual(r.cron.schedule, '*/5 * * * *');
  assert.notStrictEqual(r.cron.prompt, sp.cronSpec(first).prompt, '주기가 바뀌면 cron 프롬프트도 다르다');
  // 다시 start 로 보드를 바꾸면 /ct 표식의 보드도 따라간다
  assert.strictEqual(start({ board: 'https://www.notion.so/team/board-2' }).ok, true);
  assert.strictEqual(cm.readControl().board, 'https://www.notion.so/team/board-2');
  // --every 를 빼고 다시 start · takeover 해도 저장된 주기를 지킨다
  assert.strictEqual(sp.startSprint({ name: '관제', sessionId: 'C1' }).sprint.checkMinutes, 5);
  assert.strictEqual(sp.startSprint({ name: '관제', sessionId: 'C9', takeover: true }).sprint.checkMinutes, 5);
});

test('같은 관제가 7일 지난 스프린트를 다시 start — 분야 표를 이어 간다', () => {
  const t0 = Date.now() - 8 * DAY;
  const first = start({}, t0).sprint;
  sp.joinSprint({ lane: '아트', sessionId: 'W1' }, t0);
  const r = start();
  assert.ok(r.ok, JSON.stringify(r));
  assert.strictEqual(r.sprint.id, first.id);
  assert.strictEqual(r.sprint.lanes[0].sessionId, 'W1');
});

test('heartbeat --sprint — 끝난 스프린트의 정기 확인은 같은 관제의 새 스프린트에서 통과하지 못한다', () => {
  const old = start().sprint;
  assert.match(sp.cronSpec(old).prompt, new RegExp(`--sprint ${old.id}`));
  assert.ok(sp.heartbeat('C1', { sprintId: old.id }).ok);
  sp.endSprint('C1');
  fs.writeFileSync(sp.sprintPath(), JSON.stringify({ ...old, id: 's-newer', updatedAt: new Date().toISOString() }));
  const r = sp.heartbeat('C1', { sprintId: old.id });
  assert.strictEqual(r.ok, false);
  assert.match(r.reason, /스프린트가 없다/, '정기 확인이 스스로 지우는 문구');
  assert.ok(sp.heartbeat('C1').ok, '/cm 점검(스프린트 id 없이)은 그대로');
  // 끝내고 바로(같은 분) 다시 시작해도 id 가 겹치지 않는다
  sp.endSprint('C1');
  const a = start().sprint.id;
  sp.endSprint('C1');
  assert.notStrictEqual(start().sprint.id, a);
});

test('heartbeat — /ct 재등록으로 빠진 분야 세션을 표식 참여자로 되돌린다', () => {
  start();
  sp.joinSprint({ lane: '아트', sessionId: 'W1' });
  cm.writeControl({ name: '관제', sessionId: 'C1', participants: [] }); // `/ct` 식 재등록
  assert.deepStrictEqual(cm.readControl().participants, []);
  assert.ok(sp.heartbeat('C1').ok);
  assert.deepStrictEqual(cm.readControl().participants, ['W1']);
});

test('end — 기록 줄을 못 쓰면 스프린트를 지우지 않고 실패로 알린다', () => {
  start();
  fs.mkdirSync(sp.historyPath()); // 같은 이름의 폴더 → 이어 쓰기 실패
  try {
    const r = sp.endSprint('C1', { done: 2 });
    assert.strictEqual(r.ok, false, JSON.stringify(r));
    assert.match(r.reason, /지우지 않았다/);
    assert.ok(sp.readSprint(), '스프린트 기록 그대로');
    assert.strictEqual(cm.readControl().sessionId, 'C1', '표식도 그대로');
  } finally {
    fs.rmSync(sp.historyPath(), { recursive: true, force: true });
  }
});

test('확인 주기는 1~59 분 · 이름 · 세션 id 필수', () => {
  for (const every of [0, 60, 'x', 2.5]) assert.strictEqual(start({ every }).ok, false, String(every));
  assert.strictEqual(sp.startSprint({ sessionId: 'C1' }).ok, false);
  assert.strictEqual(sp.startSprint({ name: '관제' }).ok, false);
  assert.strictEqual(fs.existsSync(sp.sprintPath()), false, '거부되면 기록을 쓰지 않는다');
});

test('start 는 이 세션의 /ct 표식에서 이름 · 보드를 채운다', () => {
  cm.writeControl({ name: '기존 관제', sessionId: 'C1', board: 'https://claude.ai/code/artifact/abc', participants: ['W9'] });
  const r = sp.startSprint({ sessionId: 'C1' });
  assert.ok(r.ok, JSON.stringify(r));
  assert.strictEqual(r.sprint.control.name, '기존 관제');
  assert.strictEqual(r.sprint.board.kind, 'ct');
  assert.deepStrictEqual(cm.readControl().participants, ['W9'], '기존 참여자 유지');
});

test('heartbeat — 관제만, 마지막 확인 시각 · 지워진 표식 복구', () => {
  start();
  sp.joinSprint({ lane: '아트', sessionId: 'W1' });
  assert.strictEqual(sp.heartbeat('W1').ok, false);
  fs.rmSync(cm.controlPath(), { force: true });
  const r = sp.heartbeat('C1');
  assert.ok(r.ok, JSON.stringify(r));
  assert.ok(r.sprint.lastCheckAt);
  assert.deepStrictEqual(cm.readControl().participants, ['W1'], '표식이 다시 생긴다');
  assert.match(sp.formatBlock(sp.readSprint(), 'C1'), /마지막 확인 \d{4}-\d{2}-\d{2} \d{2}:\d{2}/);
});

test('관제 세션은 합류 못 함 · 소유 관제만 end · 끝난 뒤 end 는 할 일 없음', () => {
  start();
  assert.strictEqual(sp.joinSprint({ lane: '아트', sessionId: 'C1' }).ok, false);
  assert.strictEqual(sp.endSprint('W1').ok, false);
  assert.ok(sp.endSprint('C1').ended);
  assert.deepStrictEqual(sp.endSprint('C1'), { ok: true, ended: false });
});

test('만료된 옛 스프린트 위에 start — 새 스프린트 + 옛 것은 기록에 stale', () => {
  start({ title: '옛 것' }, Date.now() - 9 * DAY);
  fs.rmSync(cm.controlPath(), { force: true }); // 9일 전 표식은 12시간 만료로 이미 없다
  const r = sp.startSprint({ name: '새 관제', sessionId: 'C3', board: BOARD });
  assert.ok(r.ok, JSON.stringify(r));
  assert.strictEqual(r.sprint.lanes.length, 0);
  const h = history();
  assert.strictEqual(h[0].name, '옛 것');
  assert.strictEqual(h[0].endedBy, 'stale');
});

test('고장 난 파일 · 없는 파일 — 던지지 않고 아무것도 넣지 않는다', () => {
  assert.strictEqual(sp.readSprint(), null);
  fs.writeFileSync(sp.sprintPath(), '{broken');
  assert.strictEqual(sp.readSprint(), null);
  assert.strictEqual(sp.formatBlock(sp.readSprint(), 'C1'), '');
  assert.strictEqual(sp.statusOf('C1').block, '');
  // 손으로 고친 기록(규칙 · 주기 없음)도 블록을 낸다
  fs.writeFileSync(sp.sprintPath(), JSON.stringify({ id: 's-x', name: 'x', updatedAt: new Date().toISOString(), control: { sessionId: 'C1', name: '관제' } }));
  assert.match(sp.formatBlock(sp.readSprint(), 'C1'), /\*\/8 \* \* \* \*/);
});

console.log(`\n  ${passed} passed, ${failed} failed\n`);
process.exit(failed === 0 ? 0 : 1);
