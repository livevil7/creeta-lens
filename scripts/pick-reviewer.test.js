const assert = require('assert');
const { codexLeft, agyLeft, rank } = require('./pick-reviewer.js');
const names = (l) => rank(l).map(([k]) => k).join(' ');
const agy = (...f) => ({ command: { data: { groups: [
  { buckets: f.map((x, i) => ({ id: `gemini-${i}`, remaining_fraction: x })) },
  { buckets: [{ id: '3p-weekly', remaining_fraction: 0.01 }] }] } } });

assert.strictEqual(codexLeft({ rateLimits: { primary: { usedPercent: 96 }, secondary: null } }), 4);
assert.strictEqual(codexLeft({ rateLimits: { primary: { usedPercent: 10 }, secondary: { usedPercent: 70 } } }), 30);
assert.strictEqual(codexLeft({ rateLimits: { primary: { usedPercent: 50 }, rateLimitReachedType: 'x' } }), 0);
assert.strictEqual(codexLeft(undefined), null);
assert.strictEqual(agyLeft(agy(0.32, 0.94)), 32);
assert.strictEqual(agyLeft(agy(0.9, 0)), 0);
assert.strictEqual(agyLeft(undefined), null);
assert.strictEqual(names({ codex: 4, agy: 32 }), 'agy codex');
assert.strictEqual(names({ codex: 80, agy: 32 }), 'codex agy');
assert.strictEqual(names({ codex: 50, agy: 50 }), 'codex agy');
assert.strictEqual(names({ codex: null, agy: 1 }), 'agy codex');
assert.strictEqual(names({ codex: 0, agy: null }), 'agy');
assert.strictEqual(names({ codex: 0, agy: 0 }), '');
console.log('pick-reviewer 13/13');
