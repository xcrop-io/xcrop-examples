// Show a tweet's stats and export everyone who reposted it to CSV.
// Usage: node tweet-reposters.mjs <tweet_id> [limit=200]
// Cost: 15 credits for the tweet, then 1 credit per reposter returned.
import { writeFileSync } from 'node:fs';
import { XCrop } from '@xcrop/sdk';
import { requireKey, csvRow } from './util.mjs';

const [tweetId, limitArg = '200'] = process.argv.slice(2);
if (!tweetId) {
  console.error('Usage: node tweet-reposters.mjs <tweet_id> [limit=200]');
  process.exit(1);
}
const limit = Number(limitArg);
const client = new XCrop({ apiKey: requireKey() });

const { data: tweet } = await client.tweets.get(tweetId);
console.log(`@${tweet.author?.username}: ${tweet.text.slice(0, 120)}`);
console.log(`likes ${tweet.metrics?.likes} · reposts ${tweet.metrics?.retweets} · replies ${tweet.metrics?.replies} · quotes ${tweet.metrics?.quotes}`);

const users = [];
let cursor;
while (users.length < limit) {
  const page = await client.tweets.retweeters(tweetId, { count: Math.min(100, limit - users.length), cursor });
  users.push(...page.data);
  cursor = page.meta.next_cursor;
  if (!page.meta.has_next_page || !cursor || page.data.length === 0) break;
}

const header = ['username', 'name', 'followers', 'verified'];
const file = `${tweetId}-reposters.csv`;
writeFileSync(file, [csvRow(header), ...users.map((u) => csvRow(header.map((k) => u[k])))].join('\n') + '\n');
console.log(`wrote ${users.length} reposters to ${file}`);
