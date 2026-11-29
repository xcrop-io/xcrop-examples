"""Poll X search for a keyword and print each new tweet once.

Usage: python keyword_monitor.py "<query>" [interval_minutes=5]
Cost: 15 credits per tweet returned. Each poll asks for up to 20 tweets,
so keep the interval sensible for busy keywords.
"""
import sys
import time

from util import client

if len(sys.argv) < 2:
    sys.exit('Usage: python keyword_monitor.py "<query>" [interval_minutes=5]')
query = sys.argv[1]
interval = float(sys.argv[2]) if len(sys.argv) > 2 else 5
xc = client()
seen: set = set()
first = True

while True:
    try:
        data = xc.search.tweets(query=query, count=20, sort="latest")["data"]
        fresh = [t for t in reversed(data) if t["id"] not in seen]  # oldest first
        for t in fresh:
            seen.add(t["id"])
            # The first poll only fills the seen set, later polls print what is new
            if not first:
                text = " ".join(t["text"].split())
                print(f"[{t['created_at']}] @{(t.get('author') or {}).get('username')}: {text}\n  {t['url']}")
        if first:
            print(f'watching "{query}", {len(seen)} existing tweets skipped')
        elif data and len(fresh) == len(data):
            print("every tweet in this poll was new, some may have been missed: shorten the interval")
        first = False
    except Exception as err:  # keep watching through a failed poll
        print(f"poll failed: {err}", file=sys.stderr)
    time.sleep(interval * 60)
