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

## Transport hardening (milestone 2)

**Verified locally:** pending requests are registered before `send()` and the matcher rejects wrong authors, channels, references, and markers. A marker response arriving during `send()` is covered by a regression test. The default `MAX_CONCURRENT_REQUESTS` is now `1`, because shared Agent context has not been proven isolated.

**Required:** `ZAI_AGENT_USER_ID` is the numeric Discord user ID of the configured Z.ai Agent. It is checked exactly; generic bot messages are never accepted. Obtain it from a controlled Discord message event (enable Developer Mode and copy the Agent user ID, or run the diagnostic below). `DISCORD_CHANNEL_ID` remains a strict context boundary.

Run the controlled diagnostic with the bridge environment loaded:

```bash
python -m bridge.diagnose
```

This prints only Discord metadata and content length (not message text or credentials). It is intended for one controlled Agent interaction. The matcher accepts only an Agent message in the configured channel that replies to the exact outbound message or contains that request's marker. Ambiguous messages remain pending and time out. Multiple-message/final-answer semantics are not yet supported; the current implementation treats one correlated Discord message as the final answer.

**Live status:** no real Discord/Z.ai Agent credentials or configured server were available in this development environment, so the Agent's actual reply/thread/edit/marker behavior remains unverified. Do not treat marker preservation or reply references as verified until the diagnostic and one real `/v1/chat/completions` request are performed. Before increasing concurrency, establish conversation isolation (separate threads/contexts) and test interleaved replies.

## Manual Z.ai Agent Protocol Test

This workflow is for protocol discovery only. It does not claim the candidate correlation rules are verified.

### Procedure

1. Create and activate the virtual environment, install the project, and fill `.env` with the real Discord values, including `ZAI_AGENT_USER_ID`. Never commit `.env`.
2. Ensure the bot has View Channels, Send Messages, Read Message History, Embed Links, and Attach Files, and that Message Content Intent is enabled.
3. Start the diagnostic listener:

   ```bash
   set -a; source .env; set +a
   python -m bridge.diagnose
   ```

   It sends exactly one controlled message: `Reply with exactly: BRIDGE_TEST_OK`, then prints safe metadata for every relevant event. It prints content length and marker detection, not complete content. Allow it to wait, then press Ctrl-C.
4. Record the outbound message ID and every Agent event. In particular record Agent author ID, response ID, guild/channel/thread IDs, reference ID, whether edits occur, whether there are multiple messages, embeds/attachments, and whether `[[bridge:diagnostic]]` survives.
5. Run the same semantic test through the local API:

   ```bash
   curl http://127.0.0.1:8000/v1/chat/completions \
     -H "Authorization: Bearer $LOCAL_API_KEY" -H 'Content-Type: application/json' \
     -d '{"model":"zai-agent","messages":[{"role":"user","content":"Reply with exactly: BRIDGE_TEST_OK"}]}'
   ```

   The expected semantic response is `BRIDGE_TEST_OK` if the Agent answers exactly as requested. This step is not performed by the development environment.

### Manual-test worksheet

```text
Outbound message ID:
Agent user ID:
Agent response message ID:
Guild ID:
Channel ID:
Thread ID:
Response references outbound message? YES/NO
Request marker preserved? YES/NO
Response edited after creation? YES/NO
Multiple messages generated? YES/NO
Embeds involved? YES/NO
Attachments involved? YES/NO
Other relevant behavior:
```

Return the filled worksheet and copied `=== DISCORD EVENT ===` plus `Correlation analysis` blocks for the next implementation iteration. These fields determine whether reply references, markers, edits, or another Agent-specific rule can safely be used. The current mechanisms are candidate mechanisms, not verified Z.ai behavior. Multi-message final-answer handling is not implemented.
