# Z.ai Discord-to-Local API Bridge

A local, OpenAI-compatible text bridge whose upstream is a Discord bot connected to a Z.ai Agent. **It does not call the Z.ai API or automate chat.z.ai.**

## Architecture

FastAPI authenticates and validates requests, then `DiscordAdapter` owns the request lifecycle. `DiscordClient` is the only Discord implementation. `ResponseMatcher` keeps a pending map, so concurrent requests cannot be matched by arrival order. Conversation/context is isolated behind the adapter boundary; milestone 1 uses one configured channel and is ready for thread/channel context storage later.

## Install and configure

Python 3.11+ is required.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e '.[test]'
cp .env.example .env
# edit .env
set -a; source .env; set +a
python -m bridge.main
```

Required variables: `DISCORD_BOT_TOKEN`, numeric `DISCORD_GUILD_ID`, numeric `DISCORD_CHANNEL_ID`, and independent `LOCAL_API_KEY`. Optional variables in `.env.example` control host, port, timeout, exposed model, concurrency, and logging. Secrets are never logged.

## Discord setup

Create an application and bot at the Discord Developer Portal, enable **Message Content Intent**, invite it to the server with only View Channels, Send Messages, Read Message History, Embed Links, and Attach Files. Configure the Z.ai Agent's Discord connection to the same channel. The bot must be able to read Agent messages; missing channel/access produces a connection error. Do not grant Administrator.

## API

```bash
curl http://127.0.0.1:8000/v1/chat/completions \
 -H 'Authorization: Bearer change-me' -H 'Content-Type: application/json' \
 -d '{"model":"zai-agent","messages":[{"role":"user","content":"Hello"}]}'
```

`GET /v1/models` returns:
```json
{"object":"list","data":[{"id":"zai-agent","object":"model","owned_by":"zai-discord-bridge"}]}
```

Supported request fields are `model`, `messages`, `temperature`, and `max_tokens`; the latter two are accepted for OpenAI compatibility but upstream behavior is controlled by the Agent. Unknown fields are rejected. Streaming, tools, files, artifacts, persistence, and advanced Agent features are intentionally unsupported.

## Correlation and limitations

Each outbound message includes an opaque `[[bridge:<request-id>]]` marker. A response is accepted only when it is in the configured channel and either (1) Discord's reply reference points to the exact outbound message, or (2) the marker is present. Unrelated messages are ignored; arrival order is never used. This is intentionally conservative: if the Agent neither replies to the bot message nor echoes the marker, requests time out rather than being silently mixed. The manual end-to-end test is to configure a real Z.ai Agent Discord connection, run the bridge, and verify it replies to the bot message (and permissions/intents work). Live Discord was not available in this environment.

Next work: thread-per-conversation/context store, stronger Agent-specific response parsing, persistent storage, streaming, health endpoint, and integration tests against a controlled Discord fixture.
