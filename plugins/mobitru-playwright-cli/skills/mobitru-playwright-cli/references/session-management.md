# Browser Session Management

This CLI uses a **single hardcoded session** per process. For session
allocation, credentials, and Mobitru-specific commands, see
[cloud-sessions.md](cloud-sessions.md).

This file covers state isolation, cleanup behavior, and common patterns.

## Single-session model

```bash
# Allocate the session
mobitru-playwright-cli start

# Every subsequent command targets that one session
mobitru-playwright-cli goto https://example.com
mobitru-playwright-cli snapshot

# Release the session
mobitru-playwright-cli close
```

There is **no `-s=<name>` flag** — the session name is fixed. Running
multiple `start` calls in the same process is undefined; run multiple parallel
processes if you need parallel browsers.

## What the session isolates

The cloud-allocated browser is a fresh, isolated instance:

- Cookies (per-domain)
- LocalStorage / SessionStorage
- IndexedDB
- Cache
- Browsing history
- Open tabs

When `close` runs, the browser is destroyed and all of the above is wiped.
Mobitru cloud sessions are always ephemeral.

To **save state across runs**, use `state-save` and `state-load` (which
serialize cookies + storage to a JSON file). See
[storage-state.md](storage-state.md).

## Cleanup commands

```bash
# Graceful close of the current session (releases cloud slot immediately)
mobitru-playwright-cli close

# Graceful close of all sessions started by this account
mobitru-playwright-cli close-all

# Forcefully kill stale daemon processes (only use if `close` hangs)
mobitru-playwright-cli kill-all

# List active sessions
mobitru-playwright-cli list
```

> ⚠️ **Always `close` when done.** 
> Workflows that fork or background processes should `close-all` at exit.

## Common patterns

### Sequential per-target workflows

```bash
mobitru-playwright-cli start
for url in https://site1.com https://site2.com https://site3.com; do
    mobitru-playwright-cli goto "$url"
    mobitru-playwright-cli snapshot --filename="$(basename $url).yml"
done
mobitru-playwright-cli close
```

One session, multiple targets. Cookies/state carry over between `goto` calls
unless you explicitly clear them.

### Reusing authenticated state

Capture state once, replay it on later runs:

```bash
# Run 1: log in, save state
mobitru-playwright-cli start https://app.example.com/login
mobitru-playwright-cli fill e1 "user@example.com"
mobitru-playwright-cli fill e2 "password"
mobitru-playwright-cli click e3
mobitru-playwright-cli state-save auth.json
mobitru-playwright-cli close

# Run 2 (later): replay the auth state
mobitru-playwright-cli start
mobitru-playwright-cli state-load auth.json
mobitru-playwright-cli goto https://app.example.com/dashboard
# already logged in
mobitru-playwright-cli close
```

See [storage-state.md](storage-state.md) for full state-save/state-load details.
