#!/usr/bin/env node
// Lens — which subscription reviews next (v3.59).
// Reads what is left on Codex and AGY right now and prints one line per usable
// engine, most room first: `agy 31`, `codex 4`. "Left" is the tightest window
// (weekly or 5-hour), since the tightest one is what stops a run.
// An unreadable engine prints `?` and goes last. An engine at 0 is dropped:
// running Codex past its limit spends paid credits.
const { spawn, spawnSync } = require('child_process');

// A login stored as a file (ssh, servers, some Windows PCs) is only read with this set.
const login = require('path').join(require('os').homedir(), '.gemini/antigravity-cli/antigravity-oauth-token-unified');
if (require('fs').existsSync(login)) process.env.AGY_CLI_FORCE_FILE_TOKEN_STORAGE = '1';

const WIN = process.platform === 'win32';
const LIMIT_MS = Number(process.env.LENS_PICK_LIMIT_MS) || 20000;

function run(cmd, args, input, done) {
  return new Promise((resolve) => {
    // shell on Windows: npm installs codex as codex.cmd. The arguments are constants.
    const p = WIN ? spawn([cmd, ...args].join(' '), { shell: true, stdio: ['pipe', 'pipe', 'ignore'] })
                  : spawn(cmd, args, { stdio: ['pipe', 'pipe', 'ignore'] });
    let out = '';
    let over = false;
    const finish = (v) => {
      if (over) return;
      over = true;
      clearTimeout(t);
      // On Windows p is the shell; kill what it started too.
      if (p.pid && p.exitCode === null) {
        if (WIN) spawnSync('taskkill', ['/pid', String(p.pid), '/T', '/F'], { stdio: 'ignore' });
        else p.kill('SIGKILL');
      }
      resolve(v);
    };
    const t = setTimeout(() => finish(null), LIMIT_MS);
    p.on('error', () => finish(null));
    p.stdin.on('error', () => {});
    p.stdout.on('data', (d) => { out += d; const v = done(out, false); if (v !== undefined) finish(v); });
    p.on('close', () => { const v = done(out, true); finish(v === undefined ? null : v); });
    if (input) p.stdin.write(input); else p.stdin.end();
  });
}

function codexLeft(result) {
  const rl = result && result.rateLimits;
  const used = [rl && rl.primary, rl && rl.secondary].filter(Boolean).map((w) => w.usedPercent).filter(Number.isFinite);
  if (!used.length) return null;
  return rl.rateLimitReachedType ? 0 : Math.max(0, Math.round(100 - Math.max(...used)));
}

function agyLeft(usage) {
  const groups = (((usage || {}).command || {}).data || {}).groups || [];
  const left = groups.flatMap((g) => g.buckets || []).filter((b) => /^gemini/.test(b.id || ''))
    .map((b) => b.remaining_fraction).filter(Number.isFinite);
  return left.length ? Math.max(0, Math.round(Math.min(...left) * 100)) : null;
}

function rank(left) {
  return Object.entries(left).filter(([, v]) => v !== 0)
    .sort((a, b) => (b[1] === null ? -1 : b[1]) - (a[1] === null ? -1 : a[1]));
}

const parse = (s) => { try { return JSON.parse(s); } catch { return undefined; } };

async function main() {
  const rpc = [
    { id: 1, method: 'initialize', params: { clientInfo: { name: 'lens', version: '1' } } },
    { method: 'initialized' },
    { id: 2, method: 'account/rateLimits/read' },
  ].map((m) => JSON.stringify(m) + '\n').join('');
  const [codex, agy] = await Promise.all([
    run('codex', ['app-server'], rpc, (o) => {
      const m = o.split('\n').map(parse).find((x) => x && x.id === 2);
      return m ? codexLeft(m.result) : undefined;
    }),
    run('agy', ['usage', '--json'], '', (o, end) => (end ? agyLeft(parse(o)) : undefined)),
  ]);
  const left = { codex, agy };
  for (const [k, v] of Object.entries(left)) if (v === 0) console.error(`${k} has nothing left — skipped`);
  const text = rank(left).map(([k, v]) => `${k} ${v === null ? '?' : v}\n`).join('');
  process.stdout.write(text, () => process.exit(0));
}

module.exports = { codexLeft, agyLeft, rank };
if (require.main === module) main();
