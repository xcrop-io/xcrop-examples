# XCROP API examples

Small, runnable scripts for the [XCROP](https://xcrop.io) X/Twitter data API, in JavaScript and Python. Each one does a single real job: export followers to CSV, check giveaway entries, watch a keyword, list who reposted a post. Copy one, change the arguments, run it

- API docs: https://xcrop.io/docs
- Pricing: https://xcrop.io/pricing (free plan: 10,000 credits a month, every endpoint)
- SDKs: [`@xcrop/sdk`](https://www.npmjs.com/package/@xcrop/sdk) · [`xcrop`](https://pypi.org/project/xcrop/) · [`xcrop-go`](https://github.com/xcrop-io/xcrop-go)
- MCP server for Claude, Cursor and other AI clients: [mcp/README.md](mcp/README.md)

## Setup

Get a free API key from the [dashboard](https://xcrop.io/dashboard) and export it

```bash
export XCROP_API_KEY=xc_live_...
```

JavaScript (Node 18+):

```bash
cd javascript && npm install
node export-followers-csv.mjs XDevelopers 200
```

Python (3.8+):

```bash
cd python && pip install -r requirements.txt
python export_followers_csv.py XDevelopers 200
```

## Examples

| Task | JavaScript | Python | Credits |
|---|---|---|---|
| Export an account's followers to CSV | [export-followers-csv.mjs](javascript/export-followers-csv.mjs) | [export_followers_csv.py](python/export_followers_csv.py) | 1 per follower |
| Check giveaway entries (reposted the post + follows the host) | [giveaway-check.mjs](javascript/giveaway-check.mjs) | [giveaway_check.py](python/giveaway_check.py) | 15 for the post, 1 per reposter, 50 per follow check |
| Watch a keyword and print new tweets | [keyword-monitor.mjs](javascript/keyword-monitor.mjs) | [keyword_monitor.py](python/keyword_monitor.py) | 15 per tweet returned |
| Post stats + CSV of everyone who reposted it | [tweet-reposters.mjs](javascript/tweet-reposters.mjs) | [tweet_reposters.py](python/tweet_reposters.py) | 15 for the post, 1 per reposter |

Every call has a 10 credit minimum. Your balance is a free call: `client.account.credits()` in either SDK

## Notes

- **Giveaway checks read the reposter list once** and match entrants against it. The per-user `check-retweet` endpoint looks at the account's newest reposts, which fits "verify right after the user clicked" (a task site) better than a giveaway checked days later. X does not list every reposter (protected and removed accounts drop out), so the list can come back slightly shorter than the repost counter
- **Pagination** is cursor based: pass `meta.next_cursor` back as `cursor` while `meta.has_next_page` is true. Both SDKs also have `.paginate()` helpers; the scripts loop by hand so the cost stays visible
- **Errors**: a suspended or unknown account raises a not-found error with a `code` such as `USER_SUSPENDED`. Rate limits (429) and server errors are retried by the SDK with backoff

## License

MIT
