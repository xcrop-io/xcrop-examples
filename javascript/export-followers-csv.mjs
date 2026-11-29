// Export the followers of an X account to a CSV file.
// Usage: node export-followers-csv.mjs <username> [limit=200]
// Cost: 1 credit per follower returned (10 credit minimum per call).
import { writeFileSync } from 'node:fs';
import { XCrop } from '@xcrop/sdk';
import { requireKey, csvRow } from './util.mjs';

const [username, limitArg = '200'] = process.argv.slice(2);
if (!username) {
  console.error('Usage: node export-followers-csv.mjs <username> [limit=200]');
  process.exit(1);
}
const limit = Number(limitArg);
const client = new XCrop({ apiKey: requireKey() });

const rows = [];
let cursor;
while (rows.length < limit) {
  const page = await client.users.followers(username, {
    count: Math.min(100, limit - rows.length),
    cursor,
  });
  rows.push(...page.data);
  console.log(`fetched ${rows.length} followers`);
  cursor = page.meta.next_cursor;
  if (!page.meta.has_next_page || !cursor || page.data.length === 0) break;
}

const header = ['username', 'name', 'followers', 'following', 'verified', 'created_at'];
const lines = [csvRow(header), ...rows.map((u) => csvRow(header.map((k) => u[k])))];
const file = `${username}-followers.csv`;
writeFileSync(file, lines.join('\n') + '\n');
console.log(`wrote ${rows.length} rows to ${file}`);
