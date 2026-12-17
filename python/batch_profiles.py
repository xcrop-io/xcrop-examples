"""Refresh a local SQLite snapshot with one XCROP batch request."""
import argparse
import json
import re
import sqlite3
from contextlib import closing

from util import client


def handles(values):
    if any(not re.fullmatch(r"@?[a-zA-Z0-9_]{1,15}", v) for v in values):
        raise ValueError("Expected X handles with an optional leading @")
    names = list(dict.fromkeys(v.lstrip("@").lower() for v in values))
    if not 1 <= len(names) <= 100:
        raise ValueError("Provide 1 to 100 distinct handles")
    return names


def refresh(db, xc, names):
    db.execute("""CREATE TABLE IF NOT EXISTS xcrop_profiles (
        id TEXT PRIMARY KEY NOT NULL, username TEXT NOT NULL,
        followers INTEGER NOT NULL CHECK(followers >= 0)
    )""")
    page = xc.users.batch(handles(names))
    with db:
        db.executemany("""
            INSERT INTO xcrop_profiles(id, username, followers) VALUES (?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                username = excluded.username, followers = excluded.followers
        """, ((u["id"], u["username"], u["followers"]) for u in page["data"]))
    meta = page.get("meta", {})
    return {"saved": len(page["data"]), "not_found": meta.get("not_found", []),
            "failed": meta.get("failed", [])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database")
    parser.add_argument("names", nargs="+")
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database)) as db, client() as xc:
        print(json.dumps(refresh(db, xc, args.names)))


if __name__ == "__main__":
    main()
