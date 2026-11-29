// Poll X search for a keyword and print each new tweet once.
// Usage: node keyword-monitor.mjs "<query>" [interval_minutes=5]
// Cost: 15 credits per tweet returned. Each poll asks for up to 20 tweets,
// so keep the interval sensible for busy keywords.
import { XCrop } from '@xcrop/sdk';
import { requireKey } from './util.mjs';

const [query, minutesArg = '5'] = process.argv.slice(2);
if (!query) {
  console.error('Usage: node keyword-monitor.mjs "<query>" [interval_minutes=5]');
  process.exit(1);
}
const client = new XCrop({ apiKey: requireKey() });
const seen = new Set();
let first = true;

async function poll() {
  const { data } = await client.search.tweets({ query, count: 20, sort: 'latest' });
  const fresh = data.filter((t) => !seen.has(t.id)).reverse(); // oldest first
  for (const t of fresh) {
    seen.add(t.id);
    // The first poll only fills the seen set, later polls print what is new
    if (!first) console.log(`[${t.created_at}] @${t.author?.username}: ${t.text.replace(/\s+/g, ' ')}\n  ${t.url}`);
  }
  if (first) console.log(`watching "${query}", ${seen.size} existing tweets skipped`);
  else if (fresh.length === data.length && data.length > 0) console.log('every tweet in this poll was new, some may have been missed: shorten the interval');
  first = false;
}

await poll();
setInterval(() => poll().catch((err) => console.error('poll failed:', err.message)), Number(minutesArg) * 60_000);
