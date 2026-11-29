"""Check giveaway entries: did each entrant repost the post and follow the host?

Usage: python giveaway_check.py <tweet_id> <host_username> <entrants.txt>
entrants.txt holds one username per line (with or without @).

Reposts are matched against the post's reposter list (read once), not with one
check_retweet call per entrant: check_retweet looks at the account's newest
reposts, which suits "verify right after the user clicked", while a giveaway is
checked days later. The follow is checked per entrant with check_follow.
Cost: 15 credits for the post, 1 credit per reposter read, 50 per follow check.
"""
import sys

from xcrop import XCropError

from util import client

if len(sys.argv) < 4:
    sys.exit("Usage: python giveaway_check.py <tweet_id> <host_username> <entrants.txt>")
tweet_id, host, path = sys.argv[1:4]
xc = client()
with open(path, encoding="utf-8") as f:
    entrants = [line.strip().lstrip("@") for line in f if line.strip()]

# Fails fast on a wrong tweet id, and gives the repost count to compare against
tweet = xc.tweets.get(tweet_id)["data"]
print(f"post {tweet['url']} has {tweet['metrics']['retweets']} reposts")

reposters, cursor = set(), None
while True:
    page = xc.tweets.retweeters(tweet_id, count=100, cursor=cursor)
    reposters.update(u["username"].lower() for u in page["data"])
    cursor = page["meta"].get("next_cursor") if page["meta"].get("has_next_page") else None
    if not cursor or not page["data"]:
        break
# X does not list every reposter (protected and removed accounts drop out), so
# the list can come back a little shorter than the counter
print(f"read {len(reposters)} reposters")

qualified = 0
print(f"{'username':<24}{'reposted':<10}{'follows':<9}qualified")
for username in entrants:
    reposted = username.lower() in reposters
    try:
        follows = xc.users.check_follow(source=username, target=host)["data"]["source_follows_target"] is True
        note = ""
    except XCropError as err:
        # A suspended or unknown account is not a qualified entrant
        follows, note = False, f"  ({err.code})"
    ok = reposted and follows
    qualified += ok
    print(f"{username:<24}{str(reposted):<10}{str(follows):<9}{ok}{note}")
print(f"{qualified} of {len(entrants)} entrants qualified")
