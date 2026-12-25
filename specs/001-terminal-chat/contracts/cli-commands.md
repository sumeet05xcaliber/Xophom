# Contract: Terminal Commands and Output

**Feature**: [../spec.md](../spec.md)

Start with `python -m xophom`. Each line the owner types is either a command (starts with `/`) or a chat
message. Exact wording may be polished, but tests check the parts marked **must contain**.

## Start-up

| Situation | Output | Then |
|---|---|---|
| Settings valid | banner with provider and model, plus "type /help" | prompt `you> ` |
| API key missing | must contain `GEMINI_API_KEY` and "missing" | exit code 1, no stack trace |
| Other invalid setting | names the setting and the problem | exit code 1 |

## Chat message

```text
you> What is a token?
xophom> A token is a chunk of text...
        [tokens in: 152 | out: 48 | cost: $0.000000]
```

- If a count is unknown, it shows `?` and the cost shows `?`.
- Empty or whitespace-only line: nothing is sent; prompt again.

## Commands

| Command | Effect | Output must contain |
|---|---|---|
| `/help` | none | every command name |
| `/reset` | clears history | "cleared" |
| `/temp` | none | current value, or "default" |
| `/temp 0.7` | sets temperature | "0.7" |
| `/temp abc`, `/temp 3` | no change | "0" and "2" (the allowed range) |
| `/models` | none | each model ID on its own line; current model marked with `*` |
| `/quit` | exits with code 0 | "bye" |
| `/anything-else` | none | "unknown command" and "/help" |

Ctrl+C or end of input behaves like `/quit`.

## Error messages during chat

The chat keeps running after each of these, and history is unchanged.

| Error | Output must contain |
|---|---|
| `AuthError` | "key" and "GEMINI_API_KEY" |
| `ModelNotFoundError` | the model ID and "/models" |
| `RateLimitError` per day | "daily limit" and "wait" |
| `RateLimitError` per minute | "per-minute limit" and "wait" |
| `RateLimitError` unknown | "rate limit" and "wait" |
| `ProviderNetworkError` | "network" and "try again" |
| `ProviderError` | "provider error" and the safe message |
| `EmptyReplyError` | "empty reply" |
