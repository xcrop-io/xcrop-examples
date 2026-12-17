# XCROP API examples

Run JavaScript and Python examples for the [XCROP X (Twitter) data API](https://xcrop.io). Export followers, match a batch of handles to profiles, check giveaway entries or fetch trends for a country

Check [service status](https://xcrop.io/status) before running post search examples. During maintenance, `/v2/search` returns `503 SEARCH_MAINTENANCE`

- API docs: https://xcrop.io/docs
- Pricing: https://xcrop.io/pricing (free plan: 10,000 credits a month)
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
| Look up profiles by handle | [batch-profiles.mjs](javascript/batch-profiles.mjs) | [batch_profiles.py](python/batch_profiles.py) | 1 per returned user, minimum 10 per successful batch |
| Get trends for one country | | [country_trends.py](python/country_trends.py) | 100 per lookup |
| Watch a keyword and print new tweets | [keyword-monitor.mjs](javascript/keyword-monitor.mjs) | [keyword_monitor.py](python/keyword_monitor.py) | 15 per tweet returned |
| Post stats + CSV of everyone who reposted it | [tweet-reposters.mjs](javascript/tweet-reposters.mjs) | [tweet_reposters.py](python/tweet_reposters.py) | 15 for the post, 1 per reposter |

Every call has a 10 credit minimum. Your balance is a free call: `client.account.credits()` in either SDK

## Notes

- Run `python python/batch_profiles.py profiles.sqlite NASA ESA` to update a local SQLite table by user ID. The output separates failed lookups from unavailable accounts. Rows from earlier runs stay in the table until a successful lookup updates them
- Run `node javascript/batch-profiles.mjs NASA ESA` from the repository root after installing the JS dependencies. It matches profiles by handle and flags missing rows. [Batch pricing and REST example](https://xcrop.io/answers/bulk-twitter-profile-lookup)
- Run `python python/country_trends.py JP` to read Japan's current trends with the standard library. One successful lookup costs 100 credits. [Country codes and hourly sampling](https://xcrop.io/answers/twitter-trends-by-country)

- **Giveaway checks read the reposter list once** and match entrants against it. The per-user `check-retweet` endpoint looks at the account's newest reposts, which fits "verify right after the user clicked" (a task site) better than a giveaway checked days later. X does not list every reposter (protected and removed accounts drop out), so the list can come back slightly shorter than the repost counter
- **Pagination** is cursor based: pass `meta.next_cursor` back as `cursor` while `meta.has_next_page` is true. Both SDKs also have `.paginate()` helpers; the scripts loop by hand so the cost stays visible
- **Errors**: a suspended or unknown account raises a not-found error with a `code` such as `USER_SUSPENDED`. Rate limits (429) and server errors are retried by the SDK with backoff

## License

MIT
