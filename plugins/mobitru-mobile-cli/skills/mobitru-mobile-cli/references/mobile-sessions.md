# Mobitru Mobile Sessions

This CLI leases real devices from Mobitru cloud — one per session, with
multiple sessions running in parallel if you need to drive several devices
at once. Every command runs against a remote phone or tablet — there is no
local emulator. Session state (active booking, Appium session) persists
across short-lived CLI invocations until you `stop` or `device-release`.

## Booking lifecycle

```bash
# Find devices available now for a platform
mobitru-mobile-cli device-list android
mobitru-mobile-cli device-list ios

# Book a specific device by its serial (default lease: 180 minutes)
mobitru-mobile-cli device-use <serial>
mobitru-mobile-cli device-use <serial> --duration=30

# Any number of interaction commands here…
mobitru-mobile-cli snapshot
mobitru-mobile-cli tap e3

# Release the device — frees the cloud slot
mobitru-mobile-cli device-release
```

`device-use` is the entry point. Without an active booking, interaction
commands fail with `no active device — run device-use first`.

## One device per session

A session holds **one active booking at a time**. Trying to book a different
device in the same session without releasing the current one fails:

```
device "<serial>" is currently in use. Run device-release first, then device-use <new-serial>.
```

This is deliberate. Refs from `snapshot` describe screen coordinates on the
booked device; if the booking silently switched, `tap e3` would land on a
different phone. Releasing first makes the switch explicit.

## Parallel sessions

To drive multiple devices simultaneously, name each session with
`-s/--session`. Each session has its own daemon under
`~/.mobitru-cli/mobile/sessions/<name>/` and its own active booking; commands
target the right session by name.

```bash
# Terminal 1
mobitru-mobile-cli -s android device-use <serial-a>
mobitru-mobile-cli -s android snapshot

# Terminal 2 — runs in parallel
mobitru-mobile-cli -s ios device-use <serial-b>
mobitru-mobile-cli -s ios snapshot
```

Set `MOBITRU_CLI_SESSION` as a per-shell default to skip the flag on every
command; `-s` still overrides the env for a single invocation. Without
either, commands resolve to the `default` session.

Session names match `[a-zA-Z0-9_-]+`, max 32 chars. The `-s` flag goes
**before** the subcommand (Commander convention):
`mobitru-mobile-cli -s ios device-use SERIAL`.

### Managing sessions

```bash
mobitru-mobile-cli session-list      # all sessions on this machine + their state
mobitru-mobile-cli session-current   # the session this shell resolves to
mobitru-mobile-cli stop              # stop the current session: release device + clean up
mobitru-mobile-cli stop --all        # stop every session: release every device
```

`session-list` flags directories whose daemon is dead/absent as `stale`.
A subsequent `stop` (with the right `-s` selector) cleans them up.

## Cleanup window

After `device-release`, the cloud puts the device through a cleanup phase —
typically **30 to 60 seconds** during which the same serial returns
`Failed to take device: 404` on `device-use`. Two options:

- Wait, then retry the same serial.
- Pick a different serial from `device-list` and book that one.

The CLI is not stuck — the cloud is. Other devices remain bookable
throughout.

## Device locale

Mobitru routes devices across regional data centers (e.g. EU, CIS). The
device's locale follows the DC, so geolocated services may serve UI in the
local language — a EU device commonly hits **Hungarian** Google consent
dialogs, **German** Play Store strings, etc. Identify elements by
accessibility label and rect from `snapshot` rather than expecting English
text. The labels are still localized, but their structure (button vs link,
EditText vs TextView) and position remain stable.

## Credentials

Credentials are read from `~/.mobitru-cli/config.json` first, then
overridden by environment variables (env vars win). Three values are
required for mobile: `baseUrl`, `apiKey`, `slug`.

### Via environment variables

```bash
export DEVICE_FARM_BASE_URL=app.mobitru.com
export DEVICE_FARM_API_KEY=mobitru_ak_...
export DEVICE_FARM_SLUG=your-workspace-slug
```

### Or via the config file

Edit `~/.mobitru-cli/config.json` directly:

```json
{
  "baseUrl": "app.mobitru.com",
  "apiKey": "mobitru_ak_...",
  "slug": "your-workspace-slug"
}
```

### Or via `config --set`

```bash
mobitru-mobile-cli config --set baseUrl=app.mobitru.com
mobitru-mobile-cli config --set apiKey=mobitru_ak_...
mobitru-mobile-cli config --set slug=your-workspace-slug
```

Repeatable; writes atomically to `~/.mobitru-cli/config.json` with mode
`0600`. Allowed keys: `baseUrl`, `browserHubBaseUrl`, `apiKey`, `slug`,
`wid`.

### Inspect the merged view

```bash
mobitru-mobile-cli config
```

Prints the resolved credentials (config file plus env overrides, with the
API key redacted) so you can verify what the next `device-use` will use.

## Sequential calls only

Within a session, commands are serialized — only one runs at a time.
Parallel calls to the same session fail-fast with:

```
another command is in flight; CLI calls must be sequential
```

Serialize from the caller side. The cloud Appium server takes hundreds of
milliseconds per command and is not designed for concurrent traffic from a
single device session anyway.

## Cleanup

```bash
# Release the current device but keep the daemon alive
mobitru-mobile-cli device-release

# Stop the current session: release device + shut down daemon + remove session dir
mobitru-mobile-cli stop

# Stop every session at once (e.g. end of a CI job)
mobitru-mobile-cli stop --all
```

> ⚠️ **Always release when done.** A leaked booking holds the device until
> the lease expires (default 180 minutes). `stop` (or `stop --all`) at the
> end of any workflow is the safe default.
