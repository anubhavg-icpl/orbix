# `orbix-client` (Blood Terminal Companion Client)

Standalone native [Blood](https://github.com/anomalyco/blood) (`v0.0.23`) terminal companion client for Orbix, built using only Blood `std` (zero external packages, zero network calls).

It speaks Orbix's CLI JSON contract (`$ORBIX_BIN_PATH`, defaulting to `orbix`) and supports deterministic offline replay via `--snapshot FILE`.

## Subcommands

```bash
# Bloodhound-Red truecolor ANSI terminal HUD
./build/orbix-client dashboard [--snapshot FILE] [--width COLS]

# Structured Markdown session & blocker handoff report (stdout or --out FILE)
./build/orbix-client report [--snapshot FILE] [--out FILE]

# Highest-priority effectively-blocked pane (tie-broken by pane_id; optional live focus)
./build/orbix-client next-blocked [--snapshot FILE] [--focus]

# Bloodhound-Red usage guide
./build/orbix-client help
```

### Live vs. Offline Input

- **Live mode (default):** Runs `$ORBIX_BIN_PATH agent list --json` and `$ORBIX_BIN_PATH workspace list --json` (and `$ORBIX_BIN_PATH pane focus <pane_id>` when `next-blocked --focus` is passed). Optionally reads `$ORBIX_SESSION` for the session header label.
- **Offline mode (`--snapshot FILE`):** Reads either a full `SessionSnapshot` JSON document, a raw `{"agents": [...]}` envelope, or an Orbix CLI `{"result": {"agents": [...]}}` response.

## Snapshot Schema

```json
{
  "session": "orbix-main",
  "workspaces": [
    {
      "id": "ws-core",
      "name": "core",
      "cwd": "/path/to/orbix",
      "tab_count": 2,
      "pane_count": 5,
      "active": true
    }
  ],
  "agents": [
    {
      "pane_id": "pane-1",
      "workspace": "ws-core",
      "agent": "claude",
      "status": "working",
      "summary": "orchestrating sub-agents",
      "blocked_children": 1
    }
  ]
}
```

Any agent with `blocked_children > 0` is automatically elevated to effective status `blocked` for HUD counters, urgency ordering, Markdown blocker handoff lists, and `next-blocked` selection.

## Test, Check, Lint & Build

```bash
export PATH="$HOME/.blood/bin:$PATH"
cd blood/orbix-client

blood test
blood check
blood lint
mkdir -p build && blood build --release -o build/orbix-client
```
