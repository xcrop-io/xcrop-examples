# Use XCROP from Claude, Cursor and other AI clients (MCP)

XCROP runs a remote [Model Context Protocol](https://modelcontextprotocol.io) server, so an AI assistant can read X data and verify follows, reposts, replies and quotes by calling tools. Each tool call is a normal API request on your own key: same credits, same rate limits as the REST API

Server URL (Streamable HTTP):

```
https://xcrop.io/api/mcp
```

Full guide: https://xcrop.io/docs/mcp-server

## Claude Code

```bash
claude mcp add --transport http xcrop https://xcrop.io/api/mcp \
  --header "Authorization: Bearer xc_live_YOUR_KEY"
```

## Cursor, VS Code and other clients (mcp.json)

```json
{
  "mcpServers": {
    "xcrop": {
      "url": "https://xcrop.io/api/mcp",
      "headers": { "Authorization": "Bearer xc_live_YOUR_KEY" }
    }
  }
}
```

## Claude on the web

Settings, then Plugins, Add, Add custom connector. Paste `https://xcrop.io/api/mcp/oauth`, click Connect, sign in to XCROP and press Allow. No key to copy: XCROP creates a key that can only call the MCP tools, and deleting it in your dashboard disconnects Claude

## Local stdio server

Clients that only run local servers can use the npm package [`@xcrop/mcp`](https://github.com/xcrop-io/xcrop-mcp):

```json
{
  "mcpServers": {
    "xcrop": {
      "command": "npx",
      "args": ["-y", "@xcrop/mcp"],
      "env": { "XCROP_API_KEY": "xc_live_YOUR_KEY" }
    }
  }
}
```

## Tools

`get_user`, `get_user_tweets`, `search_tweets`, `search_users`, `get_tweet`, `get_tweet_replies`, `get_tweet_quotes`, `get_tweet_retweeters`, `get_followers`, `get_following`, `check_follow`, `check_interaction`, `get_trending`, `get_credits`

## Prompts to try

- "Who are the 10 most followed accounts that reposted this post: <link>?"
- "Did @alice follow @bob and reply to <link>?"
- "Summarise what people said about <keyword> on X in the last few hours"
- "How many credits do I have left?"
