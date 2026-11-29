"""Export the followers of an X account to a CSV file.

Usage: python export_followers_csv.py <username> [limit=200]
Cost: 1 credit per follower returned (10 credit minimum per call).
"""
import csv
import sys

from util import client

if len(sys.argv) < 2:
    sys.exit("Usage: python export_followers_csv.py <username> [limit=200]")
username = sys.argv[1]
limit = int(sys.argv[2]) if len(sys.argv) > 2 else 200
xc = client()

rows, cursor = [], None
while len(rows) < limit:
    page = xc.users.followers(username, count=min(100, limit - len(rows)), cursor=cursor)
    rows.extend(page["data"])
    print(f"fetched {len(rows)} followers")
    cursor = page["meta"].get("next_cursor")
    if not page["meta"].get("has_next_page") or not cursor or not page["data"]:
        break

fields = ["username", "name", "followers", "following", "verified", "created_at"]
path = f"{username}-followers.csv"
with open(path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
print(f"wrote {len(rows)} rows to {path}")
