---
name: mobitru-playwright-cli
description: Automate browser interactions and test web pages on Mobitru cloud. Navigate, fill forms, click, read snapshots, capture screenshots, intercept network, and persist state — against remote Chromium, Firefox, or WebKit browsers.
allowed-tools: Bash(mobitru-playwright-cli:*) Bash(npx:*) Bash(npm:*)
---

# Browser Automation with mobitru-playwright-cli

This CLI drives a **Playwright-controlled browser running in Mobitru cloud**.
Every command operates on a remote browser session — there is no local browser.
See [references/cloud-sessions.md](references/cloud-sessions.md) for the
session lifecycle, credentials setup, and cloud-specific commands.

## Quick start

```bash
# Allocate a cloud browser session (assumes credentials are configured —
# see references/cloud-sessions.md for first-time setup).
mobitru-playwright-cli start
# Navigate to a page
mobitru-playwright-cli goto https://playwright.dev
# Interact with the page using refs from the snapshot
mobitru-playwright-cli click e15
mobitru-playwright-cli type "page.click"
mobitru-playwright-cli press Enter
# Take a screenshot (rarely used; snapshot is more common for AI agents)
mobitru-playwright-cli screenshot
# Release the cloud session
mobitru-playwright-cli close
```

## Commands

### Core

```bash
mobitru-playwright-cli start
# Allocate and navigate right away
mobitru-playwright-cli start https://example.com/
mobitru-playwright-cli goto https://playwright.dev
mobitru-playwright-cli type "search query"
mobitru-playwright-cli click e3
mobitru-playwright-cli click e3 right                            # right-click for context menu
mobitru-playwright-cli click e3 --modifiers=Shift                # Shift-click; comma-separate for multiple
mobitru-playwright-cli dblclick e7
# --submit presses Enter after filling the element
mobitru-playwright-cli fill e5 "user@example.com"  --submit
mobitru-playwright-cli drag e2 e8
mobitru-playwright-cli drop e6 --path ./photo.png                # drop a file onto a drop zone (repeat --path for more)
mobitru-playwright-cli drop e6 --data "text/plain=hello"         # drop data instead of a file
mobitru-playwright-cli highlight e4                              # outline an element on screen (e.g. for a recording)
mobitru-playwright-cli highlight --hide                          # remove all highlights
mobitru-playwright-cli generate-locator e4                       # print a Playwright locator, e.g. getByRole('button', …)
mobitru-playwright-cli hover e4
mobitru-playwright-cli select e9 "option-value"
# upload requires an open file-chooser modal — first click the file <input>
# (or a button that opens it), wait for `### Modal state - [File chooser]`
# in output, THEN run upload. The file path must live inside
# PLAYWRIGHT_MCP_OUTPUT_DIR or the daemon's start-time CWD; outside paths
# error with `File access denied: ... outside allowed roots`.
mobitru-playwright-cli click e10                                 # opens file chooser
mobitru-playwright-cli upload ./document.pdf                     # then upload
mobitru-playwright-cli check e12
mobitru-playwright-cli uncheck e12
mobitru-playwright-cli snapshot
mobitru-playwright-cli eval "document.title"
mobitru-playwright-cli eval "el => el.textContent" e5
# get element id, class, or any attribute not visible in the snapshot
mobitru-playwright-cli eval "el => el.id" e5
mobitru-playwright-cli eval "el => el.getAttribute('data-testid')" e5
# Dialogs are REACTIVE only — call after a click/action triggers a dialog,
# not preemptively. Watch for `### Modal state` in command output; if it
# appears, the session is wedged until you handle it via dialog-accept or
# dialog-dismiss. Calling these before a dialog exists errors AND every
# subsequent command then fails until handled.
mobitru-playwright-cli dialog-accept
mobitru-playwright-cli dialog-accept "confirmation text"
mobitru-playwright-cli dialog-dismiss
mobitru-playwright-cli resize 1920 1080
mobitru-playwright-cli close
```

### Navigation

```bash
mobitru-playwright-cli go-back
mobitru-playwright-cli go-forward
mobitru-playwright-cli reload
```

### Keyboard

```bash
mobitru-playwright-cli press Enter
mobitru-playwright-cli press ArrowDown
mobitru-playwright-cli keydown Shift
mobitru-playwright-cli keyup Shift
```

> ⚠️ **Held modifiers don't shift letter keys.** `keydown Shift; press a;
> keyup Shift` produces lowercase `a`, not `A`. For shifted/uppercase
> characters, use `press A` or `type "A"` directly. The modifier is
> dispatched but the layer that interprets it isn't reached.

### Mouse

```bash
mobitru-playwright-cli mousemove 150 300
mobitru-playwright-cli mousedown
mobitru-playwright-cli mousedown right
mobitru-playwright-cli mouseup
mobitru-playwright-cli mouseup right
mobitru-playwright-cli mousewheel 0 100
```

### Save as

```bash
mobitru-playwright-cli screenshot
mobitru-playwright-cli screenshot e5
mobitru-playwright-cli screenshot --filename=page.png
mobitru-playwright-cli screenshot --full-page --filename=long-page.png
mobitru-playwright-cli pdf --filename=page.pdf
```

### Tabs

```bash
mobitru-playwright-cli tab-list                        # indices are 0-based
mobitru-playwright-cli tab-new                         # opens about:blank
mobitru-playwright-cli tab-new && mobitru-playwright-cli goto https://example.com/page
mobitru-playwright-cli tab-close                       # closes current tab
mobitru-playwright-cli tab-close 1                     # closes tab at index 1
mobitru-playwright-cli tab-select 0                    # focuses tab at index 0
```

> ⚠️ **`tab-new <url>` ignores the URL arg** (upstream bug — new tab always
> lands on `about:blank`). Workaround: `tab-new` then `goto <url>` as two
> steps, as shown above.

### Storage

```bash
mobitru-playwright-cli state-save
mobitru-playwright-cli state-save auth.json
mobitru-playwright-cli state-load auth.json

# Cookies
mobitru-playwright-cli cookie-list
mobitru-playwright-cli cookie-list --domain=example.com
mobitru-playwright-cli cookie-get session_id
mobitru-playwright-cli cookie-set session_id abc123
mobitru-playwright-cli cookie-set session_id abc123 --domain=example.com --httpOnly --secure
mobitru-playwright-cli cookie-set session_id abc123 --path=/ --sameSite=Lax --expires=1893456000
mobitru-playwright-cli cookie-delete session_id
mobitru-playwright-cli cookie-clear

# LocalStorage
mobitru-playwright-cli localstorage-list
mobitru-playwright-cli localstorage-get theme
mobitru-playwright-cli localstorage-set theme dark
mobitru-playwright-cli localstorage-delete theme
mobitru-playwright-cli localstorage-clear

# SessionStorage
mobitru-playwright-cli sessionstorage-list
mobitru-playwright-cli sessionstorage-get step
mobitru-playwright-cli sessionstorage-set step 3
mobitru-playwright-cli sessionstorage-delete step
mobitru-playwright-cli sessionstorage-clear
```

### Network

```bash
mobitru-playwright-cli route "**/*.jpg" --status=404
mobitru-playwright-cli route "https://api.example.com/**" --body='{"mock": true}' --content-type=application/json
mobitru-playwright-cli route-list
mobitru-playwright-cli unroute "**/*.jpg"
mobitru-playwright-cli unroute

# Toggle browser network state for offline-mode testing
mobitru-playwright-cli network-state-set offline
mobitru-playwright-cli network-state-set online
```

### DevTools

```bash
mobitru-playwright-cli console
mobitru-playwright-cli console warn
mobitru-playwright-cli console --clear                           # drain the buffer after reading
mobitru-playwright-cli requests                                 # numbered list of requests since page load
mobitru-playwright-cli requests --filter='/api/.*'               # regex on URL — cuts noise
mobitru-playwright-cli requests --clear                          # reset between user actions
mobitru-playwright-cli request 3                                 # full details of request #3 (headers, body, response)
mobitru-playwright-cli request-headers 3                         # only its request headers
mobitru-playwright-cli request-body 3 --filename=body.json       # only its request body, saved to a file
mobitru-playwright-cli response-headers 3                        # the response side of request #3
mobitru-playwright-cli response-body 3                           # response body (binary bodies go to a file)
mobitru-playwright-cli run-code "async page => await page.context().grantPermissions(['geolocation'])"
mobitru-playwright-cli run-code --filename=script.js
mobitru-playwright-cli tracing-start
mobitru-playwright-cli tracing-stop                              # saves .mobitru-playwright-cli/traces/trace-<ts>.zip
mobitru-playwright-cli tracing-stop --filename=trace.zip         # save trace archive to a custom path
mobitru-playwright-cli video-start video.webm
mobitru-playwright-cli video-chapter "Chapter Title" --description="Details" --duration=2000
mobitru-playwright-cli video-stop
```

## Extracting plain values from output

This build does not have a `--raw` flag. Output always includes the
`### Result` / `### Page` / `### Snapshot` sections. To pipe the bare
value into another tool, parse the wrapped output with `grep` / `sed`
or use `eval` (which prints just `### Result` followed by the value):

```bash
# eval prints only `### Result` + the value — easiest to extract
mobitru-playwright-cli eval "JSON.stringify(performance.timing)" \
  | sed -n '/^### Result/,$p' | tail -n +2 \
  | jq '.loadEventEnd - .navigationStart'

# read a cookie value
TOKEN=$(mobitru-playwright-cli cookie-get session_id | sed -n '/^### Result/,$p' | tail -n +2)

# diff two snapshots — extract the file path and read it
mobitru-playwright-cli snapshot
# → ### Snapshot
#   [Snapshot](.mobitru-playwright-cli/page-...yml)   ← read that file directly
```

## Snapshots

After each command, mobitru-playwright-cli provides a snapshot of the current browser state.

```bash
> mobitru-playwright-cli goto https://example.com
### Page
- Page URL: https://example.com/
- Page Title: Example Domain
### Snapshot
[Snapshot](.mobitru-playwright-cli/page-2026-02-14T19-22-42-679Z.yml)
```

You can also take a snapshot on demand using `mobitru-playwright-cli snapshot` command. All the options below can be combined as needed.

```bash
# default - save to a file with timestamp-based name
mobitru-playwright-cli snapshot

# save to file, use when snapshot is a part of the workflow result
mobitru-playwright-cli snapshot --filename=after-click.yaml

# snapshot an element instead of the whole page
mobitru-playwright-cli snapshot "#main"

# limit snapshot depth for efficiency, take a partial snapshot afterwards
mobitru-playwright-cli snapshot --depth=4
mobitru-playwright-cli snapshot e34
```

## Artifact output

All generated files (snapshots, screenshots, PDFs, traces, videos) land under
`<CWD>/.mobitru-playwright-cli/` by default — where `<CWD>` is the directory you
ran `start` from. The daemon stamps that path **once at session-start**;
`cd`ing afterwards does not move new artifacts.

Override with `PLAYWRIGHT_MCP_OUTPUT_DIR`, set **before** `start`:

```bash
PLAYWRIGHT_MCP_OUTPUT_DIR=/srv/artifacts/run-42 mobitru-playwright-cli start
mobitru-playwright-cli snapshot           # → /srv/artifacts/run-42/page-...yml
```

To repoint mid-flow, `close` and `start` again — the env var is only read at
daemon spawn.

**`--filename` is an exception.** Auto-generated names (`page-<timestamp>.yml`,
trace zips, downloads) land in the artifacts dir above. But when *you* pass
`--filename=foo.png` (or `snapshot --filename=foo.yml`, `pdf --filename=foo.pdf`,
`state-save foo.json`, `video-start foo.webm`), the value is resolved
**relative to CWD**, not the artifacts dir. To put a user-named file in the
artifacts dir, either omit `--filename` (auto-name goes there) or pass an
absolute path:

```bash
# CWD-relative — lands next to wherever you ran the command
mobitru-playwright-cli screenshot --filename=login.png

# Absolute — lands exactly there
mobitru-playwright-cli screenshot --filename=/srv/artifacts/run-42/login.png

# Auto-named — lands in PLAYWRIGHT_MCP_OUTPUT_DIR / .mobitru-playwright-cli/
mobitru-playwright-cli screenshot
```

## Targeting elements

By default, use refs from the snapshot to interact with page elements.

```bash
# get snapshot with refs
mobitru-playwright-cli snapshot

# interact using a ref
mobitru-playwright-cli click e15
```

You can also use css selectors or Playwright locators.

```bash
# css selector
mobitru-playwright-cli click "#main > button.submit"

# role locator
mobitru-playwright-cli click "getByRole('button', { name: 'Submit' })"

# test id
mobitru-playwright-cli click "getByTestId('submit-button')"
```

## Sessions

The CLI maintains one active session per process. See
[references/cloud-sessions.md](references/cloud-sessions.md) for the full
lifecycle (allocate, credentials, statistics, recording).

```bash
# Allocate the session (Chromium by default)
mobitru-playwright-cli start
mobitru-playwright-cli start https://example.com           # allocate + navigate

# Pick a different engine: chromium | chrome | firefox | webkit
# (`chrome` is Google's branded build with proprietary codecs / DRM;
#  `chromium` is the open-source build — pick `chrome` only if your test
#  needs H.264, Widevine, or other Chrome-specific features.)
mobitru-playwright-cli start --browser=firefox
mobitru-playwright-cli start --browser=webkit https://example.com
mobitru-playwright-cli start --browser=chrome

# Release the session
mobitru-playwright-cli close

# List active sessions / clean up across processes
mobitru-playwright-cli list
mobitru-playwright-cli close-all                           # graceful close of all
mobitru-playwright-cli kill-all                            # force-kill stale processes
```

> ⚠️ **Sessions can die after several minutes idle** (cloud-side timeout).
> Symptom on the next command:
> ```
> ### Error
> No active session. Run `mobitru-playwright-cli start [url]` first.
> ```
> Recovery: re-`start`, and replay any auth state via `state-load auth.json`
> if the workflow depended on cookies/localStorage. Save state proactively
> with `state-save auth.json` after login so a re-start is cheap.

## Installation

```bash
# Install globally
npm install -g mobitru-playwright-cli

# Or use without installing
npx mobitru-playwright-cli --version
```

First-time credentials setup is required before `start` works — see
[references/cloud-sessions.md](references/cloud-sessions.md).

## Example: Form submission

```bash
mobitru-playwright-cli start https://example.com/form
mobitru-playwright-cli snapshot

mobitru-playwright-cli fill e1 "user@example.com"
mobitru-playwright-cli fill e2 "password123"
mobitru-playwright-cli click e3
mobitru-playwright-cli snapshot
mobitru-playwright-cli close
```

## Example: Multi-tab workflow

```bash
mobitru-playwright-cli start https://example.com
mobitru-playwright-cli tab-new https://example.com/other
mobitru-playwright-cli tab-list
mobitru-playwright-cli tab-select 1
mobitru-playwright-cli snapshot
mobitru-playwright-cli close
```

## Example: Debugging with DevTools

```bash
mobitru-playwright-cli start https://example.com
mobitru-playwright-cli click e4
mobitru-playwright-cli fill e7 "test"
mobitru-playwright-cli console
mobitru-playwright-cli requests
mobitru-playwright-cli close
```

```bash
mobitru-playwright-cli start https://example.com
mobitru-playwright-cli tracing-start
mobitru-playwright-cli click e4
mobitru-playwright-cli fill e7 "test"
mobitru-playwright-cli tracing-stop
mobitru-playwright-cli close
```

## Specific tasks

* **Mobitru cloud sessions (lifecycle, credentials, recording)** [references/cloud-sessions.md](references/cloud-sessions.md)
* **Browser session management** [references/session-management.md](references/session-management.md)
* **Inspecting element attributes** [references/element-attributes.md](references/element-attributes.md)
* **Storage state (cookies, localStorage)** [references/storage-state.md](references/storage-state.md)
* **Request mocking** [references/request-mocking.md](references/request-mocking.md)
* **Running custom Playwright code** [references/running-code.md](references/running-code.md)
* **Tracing** [references/tracing.md](references/tracing.md)
* **Video recording** [references/video-recording.md](references/video-recording.md)
* **Inspecting element attributes** [references/element-attributes.md](references/element-attributes.md)
