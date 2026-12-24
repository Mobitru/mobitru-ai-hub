# Mobitru Cloud Sessions

This CLI allocates a **single browser session on Mobitru cloud** per process.
Every command runs against a remote browser leased from Mobitru's device farm
— there is no local browser.

## Session lifecycle

```bash
# Allocate a cloud browser session. Returns when the browser is ready.
# Optionally takes a URL to navigate to immediately after allocation.
mobitru-playwright-cli start
mobitru-playwright-cli start https://example.com

# Run any browser commands against the allocated session
mobitru-playwright-cli goto https://example.com
mobitru-playwright-cli snapshot
mobitru-playwright-cli click e5

# Release the cloud session when done (frees the slot in Mobitru)
mobitru-playwright-cli close
```

`start` is the Mobitru-specific entry point. Without it, all browser commands
fail with "no active session" — there's no implicit allocation.

## Credentials

Credentials are read from `~/.mobitru-cli/config.json` first, then overridden
by environment variables (env vars win). At minimum, four values are required.

### One-time setup via the `config` command

```bash
mobitru-playwright-cli config --set baseUrl=app.mobitru.com
mobitru-playwright-cli config --set apiKey=mobitru_ak_...
mobitru-playwright-cli config --set slug=epm-tstf
mobitru-playwright-cli config --set browserHubBaseUrl=browserhub-us.mobitru.com
```

### Or via environment variables

```bash
export DEVICE_FARM_BASE_URL=app.mobitru.com
export DEVICE_FARM_API_KEY=mobitru_ak_...
export DEVICE_FARM_SLUG=epm-tstf
export DEVICE_FARM_BROWSER_HUB_BASE_URL=browserhub-us.mobitru.com
```

### Inspect current resolved credentials

```bash
mobitru-playwright-cli config
```

Prints the merged view (config file + env overrides) so you can verify what
the next `start` will use.

## Diagnostics

```bash
# Browser-hub capacity (total / free / used / active_sessions across the hub).
# Useful to check whether a slot is available before calling `start`.
mobitru-playwright-cli stats

# Download the cloud-side video recording for a session by its sessionId.
# `start` prints { sessionName, sessionId } — pass that sessionId here.
# Run after `close` so the recording is finalized.
mobitru-playwright-cli download-recording <sessionId>
mobitru-playwright-cli download-recording <sessionId> --output=./recordings/
```

> ⚠️ Recording is decided at `start` time, not download time. By default
> `start` tells Mobitru to record the whole session; `--no-video` opts out
> (then `download-recording` 404s). For per-segment control or chapter
> markers instead of whole-session, see `video-start` / `video-stop` in
> [video-recording.md](video-recording.md) — that's a different mechanism
> (local WebM via Playwright's `page.screencast`, not the cloud MP4).

## Named sessions

The default session name is `mobitru`. Use `-s <name>` (root-level flag) to
run multiple independent cloud browsers simultaneously — each gets its own
daemon, cloud slot, and browser context:

```bash
mobitru-playwright-cli -s run-1 start https://site-a.com
mobitru-playwright-cli -s run-2 start https://site-b.com

mobitru-playwright-cli -s run-1 snapshot
mobitru-playwright-cli -s run-2 snapshot

mobitru-playwright-cli -s run-1 close
mobitru-playwright-cli -s run-2 close
```

Different `-s` names are sufficient — each session gets its own daemon socket
named `<workspaceHash>-<sessionName>.sock`, so `run-1` and `run-2` never
collide regardless of working directory.

## Browser engine

Four engines are supported: **chromium** (default), **chrome**, **firefox**, **webkit**.
Choose one with the `--browser` flag at session start:

```bash
mobitru-playwright-cli start                            # chromium (default)
mobitru-playwright-cli start --browser=chrome
mobitru-playwright-cli start --browser=firefox
mobitru-playwright-cli start --browser=webkit https://example.com
```

`chromium` vs `chrome`:
- **chromium** — open-source build, no proprietary codecs (no H.264, no Widevine DRM)
- **chrome** — Google's branded build with proprietary codecs and DRM. Use only when the page under test depends on H.264 / Widevine / Chrome-specific channel behavior.

The engine is fixed for the lifetime of the session — switching engines means
`close` and `start --browser=<other>` again.

## Cleanup

```bash
# Close the current session (graceful — releases the cloud slot immediately)
mobitru-playwright-cli close

# Close all CLI sessions started by your account (graceful)
mobitru-playwright-cli close-all

# Forcefully kill stale daemon processes (use only if `close` hangs)
mobitru-playwright-cli kill-all

# List active sessions (debugging)
mobitru-playwright-cli list
```

> ⚠️ **Always close sessions when done.** Leaked sessions hold a cloud slot
> until Moon's idle timeout (default 5 min) and may incur billing. `close-all`
> is a safe sweep at the end of a workflow.

## Region / endpoint configuration

`baseUrl` is the Mobitru REST API host (used for session allocation,
statistics, and recording downloads). `browserHubBaseUrl` is the Aerokube
Moon endpoint (the Selenium-protocol gateway the browser connects through).

These are independent — different Mobitru deployments may use different
combinations. Ask your Mobitru admin if unsure.
