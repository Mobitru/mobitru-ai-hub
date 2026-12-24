# Tracing

Capture detailed execution traces for debugging and analysis. Traces include DOM snapshots, screenshots, network activity, and console logs, saved locally as a Playwright `.zip` archive when you run `tracing-stop`.

## Basic Usage

Start the browser session first, then start tracing before the actions you want to record:

```bash
# Start a browser session (omit URL if you want to trace the initial navigation too)
mobitru-playwright-cli start

# Start trace recording
mobitru-playwright-cli tracing-start

# Perform actions
mobitru-playwright-cli goto https://example.com
mobitru-playwright-cli click e1
mobitru-playwright-cli fill e2 "test"

# Stop trace recording and download the .zip archive locally
mobitru-playwright-cli tracing-stop

# Or save to a specific path
mobitru-playwright-cli tracing-stop --filename=checkout-trace.zip
```

## Trace Output File

`tracing-stop` downloads a single Playwright trace archive to `.mobitru-playwright-cli/traces/trace-{timestamp}.zip` (or the `--filename` path you passed) and prints a link to it.

Inside the `.zip` archive:
- `trace.trace` — action log (clicks, fills, navigations, DOM snapshots, screenshots, timing, console messages)
- `trace.network` — network log (HTTP requests/responses, headers, bodies, timing, failed requests)
- `trace.stacks` — client call stacks
- `resources/` — cached page assets (images, fonts, stylesheets, scripts) needed to replay snapshots

### Viewing a Trace

```bash
npx playwright show-trace .mobitru-playwright-cli/traces/trace-1700000000000.zip
```

Or drag and drop the `.zip` file into https://trace.playwright.dev/.

## What Traces Capture

| Category | Details |
|----------|---------|
| **Actions** | Clicks, fills, hovers, keyboard input, navigations |
| **DOM** | Full DOM snapshot before/after each action |
| **Screenshots** | Visual state at each step |
| **Network** | All requests, responses, headers, bodies, timing |
| **Console** | All console.log, warn, error messages |
| **Timing** | Precise timing for each operation |

## Use Cases

### Debugging Failed Actions

```bash
mobitru-playwright-cli start
mobitru-playwright-cli tracing-start
mobitru-playwright-cli goto https://app.example.com

# This click fails - why?
mobitru-playwright-cli click e5

mobitru-playwright-cli tracing-stop
# Open the saved .zip trace to see DOM state when click was attempted
```

### Analyzing Performance

```bash
mobitru-playwright-cli start
mobitru-playwright-cli tracing-start
mobitru-playwright-cli goto https://slow-site.com
mobitru-playwright-cli tracing-stop

# Open the saved .zip trace to inspect the network waterfall
```

### Capturing Evidence

```bash
# Record a complete user flow for documentation
mobitru-playwright-cli start
mobitru-playwright-cli tracing-start

mobitru-playwright-cli goto https://app.example.com/checkout
mobitru-playwright-cli fill e1 "4111111111111111"
mobitru-playwright-cli fill e2 "12/25"
mobitru-playwright-cli fill e3 "123"
mobitru-playwright-cli click e4

mobitru-playwright-cli tracing-stop --filename=checkout.zip
# Trace archive captures the exact sequence of events
```

## Trace vs Video vs Screenshot

| Feature | Trace | Video | Screenshot |
|---------|-------|-------|------------|
| **Format** | .zip archive | .webm video | .png/.jpeg image |
| **DOM inspection** | Yes | No | No |
| **Network details** | Yes | No | No |
| **Step-by-step replay** | Yes | Continuous | Single frame |
| **File size** | Medium | Large | Small |
| **Best for** | Debugging | Demos | Quick capture |

## Best Practices

### 1. Start Tracing Before the Problem

```bash
# Trace the entire flow, not just the failing step
mobitru-playwright-cli start
mobitru-playwright-cli tracing-start
mobitru-playwright-cli goto https://example.com
# ... all steps leading to the issue ...
mobitru-playwright-cli tracing-stop
```

### 2. Clean Up Old Traces

Traces can consume significant disk space:

```bash
# Remove traces older than 7 days
find .mobitru-playwright-cli/traces -mtime +7 -delete
```

## Limitations

- Traces add overhead to automation
- Large traces can consume significant disk space
- Some dynamic content may not replay perfectly
- Always call `tracing-stop` before `close` — traces are only downloaded on `tracing-stop`
