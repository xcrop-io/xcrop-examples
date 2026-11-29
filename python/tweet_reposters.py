"""Show a tweet's stats and export everyone who reposted it to CSV.

Usage: python tweet_reposters.py <tweet_id> [limit=200]
Cost: 15 credits for the tweet, then 1 credit per reposter returned.
"""
import csv
import sys

from util import client

if len(sys.argv) < 2:
    sys.exit("Usage: python tweet_reposters.py <tweet_id> [limit=200]")
tweet_id = sys.argv[1]
limit = int(sys.argv[2]) if len(sys.argv) > 2 else 200
xc = client()

tweet = xc.tweets.get(tweet_id)["data"]
m = tweet.get("metrics") or {}
print(f"@{(tweet.get('author') or {}).get('username')}: {tweet['text'][:120]}")
print(f"likes {m.get('likes')} · reposts {m.get('retweets')} · replies {m.get('replies')} · quotes {m.get('quotes')}")

users, cursor = [], None
while len(users) < limit:
    page = xc.tweets.retweeters(tweet_id, count=min(100, limit - len(users)), cursor=cursor)
    users.extend(page["data"])
    cursor = page["meta"].get("next_cursor")
    if not page["meta"].get("has_next_page") or not cursor or not page["data"]:
        break

path = f"{tweet_id}-reposters.csv"
with open(path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["username", "name", "followers", "verified"], extrasaction="ignore")
    writer.writeheader()
    writer.writerows(users)
print(f"wrote {len(users)} reposters to {path}")
