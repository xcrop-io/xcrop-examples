import test from 'node:test';
import assert from 'node:assert/strict';

test('the batch CLI prints zero followers and matches by handle', async () => {
  const original = { fetch, argv: process.argv, key: process.env.XCROP_API_KEY, write: process.stdout.write };
  let output = '';
  try {
    globalThis.fetch = async () => Response.json({
      data: [{ id: '123', username: 'Example', followers: 0 }],
      meta: { not_found: ['absent'] }
    });
    process.env.XCROP_API_KEY = 'offline-fixture';
    process.argv = ['node', 'batch-profiles.mjs', 'absent', '@Example'];
    process.stdout.write = chunk => { output += chunk; return true; };
    await import('./batch-profiles.mjs');
  } finally {
    process.stdout.write = original.write;
    globalThis.fetch = original.fetch;
    process.argv = original.argv;
    if (original.key === undefined) delete process.env.XCROP_API_KEY;
    else process.env.XCROP_API_KEY = original.key;
  }
  assert.deepEqual(output.trim().split('\n').map(line => JSON.parse(line)), [
    { handle: 'absent', missing: true },
    { handle: 'example', id: '123', followers: 0 }
  ]);
});
