// Check giveaway entries: did each entrant repost the post and follow the host?
// Usage: node giveaway-check.mjs <tweet_id> <host_username> <entrants.txt>
// entrants.txt holds one username per line (with or without @).
//
// Reposts are matched against the post's reposter list (read once), not with one
// check-retweet call per entrant: check-retweet looks at the account's newest
// reposts, which suits "verify right after the user clicked", while a giveaway is
// checked days later. The follow is checked per entrant with check-follow.
// Cost: 15 credits for the post, 1 credit per reposter read, 50 per follow check.
import { readFileSync } from 'node:fs';
import { XCrop } from '@xcrop/sdk';
import { requireKey } from './util.mjs';

const [tweetId, host, file] = process.argv.slice(2);
if (!tweetId || !host || !file) {
  console.error('Usage: node giveaway-check.mjs <tweet_id> <host_username> <entrants.txt>');
  process.exit(1);
}
const client = new XCrop({ apiKey: requireKey() });
const entrants = readFileSync(file, 'utf8')
  .split(/\r?\n/)
  .map((s) => s.trim().replace(/^@/, ''))
  .filter(Boolean);

// Fails fast on a wrong tweet id, and gives the repost count to compare against
const { data: tweet } = await client.tweets.get(tweetId);
console.log(`post ${tweet.url} has ${tweet.metrics?.retweets} reposts`);

const reposters = new Set();
let cursor;
do {
  const page = await client.tweets.retweeters(tweetId, { count: 100, cursor });
  for (const u of page.data) reposters.add(u.username.toLowerCase());
  cursor = page.meta.has_next_page ? page.meta.next_cursor : undefined;
  if (page.data.length === 0) break;
} while (cursor);
// X does not list every reposter (protected and removed accounts drop out), so
// the list can come back a little shorter than the counter
console.log(`read ${reposters.size} reposters`);

const results = [];
for (const username of entrants) {
  const reposted = reposters.has(username.toLowerCase());
  try {
    const { data } = await client.users.checkFollow(username, host);
    const follows = data.source_follows_target === true;
    results.push({ username, reposted, follows, qualified: reposted && follows });
  } catch (err) {
    // A suspended or unknown account is not a qualified entrant
    results.push({ username, reposted, follows: false, qualified: false, error: err.code || err.message });
  }
}

console.table(results);
console.log(`${results.filter((r) => r.qualified).length} of ${results.length} entrants qualified`);
