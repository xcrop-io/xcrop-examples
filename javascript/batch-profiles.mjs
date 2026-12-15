// Usage: node batch-profiles.mjs NASA ESA
// One credit per returned user, ten credits minimum per successful batch.
import { XCrop } from '@xcrop/sdk';
import { requireKey } from './util.mjs';

const names = [...new Set(process.argv.slice(2).map(s => s.replace(/^@/, '').toLowerCase()))];
if (!names.length || names.length > 100 || names.some(s => !/^[a-z0-9_]{1,15}$/.test(s))) {
  process.stderr.write('Supply 1 to 100 X handles, separated by spaces.\n');
  process.exit(1);
}
const client = new XCrop({ apiKey: requireKey() });
const { data } = await client.users.batch(names);
const profiles = new Map(data.map(u => [u.username.toLowerCase(), u]));
for (const handle of names) {
  const user = profiles.get(handle);
  const row = user ? { handle, id: user.id, followers: user.followers_count } : { handle, missing: true };
  process.stdout.write(JSON.stringify(row) + '\n');
}
