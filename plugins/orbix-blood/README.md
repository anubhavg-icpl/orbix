# Orbix Blood Plugin (`orbix.blood`)

Native [Blood](https://blood-lang.org) v0.0.23 workflow plugin for [Orbix](https://github.com/anubhavg-icpl/orbix), built with zero external dependencies using only Blood `std`.

## What It Provides

### Actions
- **`triage` ("Blood Triage")**: Ranks active Orbix agents by urgency (`blocked > working > done > idle`, tie-broken deterministically by `pane_id`) and renders a Bloodhound-Red ANSI table or structured `--json` report.
- **`focus-blocked` ("Focus First Blocked Agent")**: Selects the highest-priority blocked agent pane and focuses it via `$ORBIX_BIN_PATH pane focus <pane_id>` (supports `--input FILE` and `--dry-run`).
- **`scan-logs` ("Scan Logs (Blood Fast Scan)")**: Fast native byte/line scanner over a file or directory for errors, panics, blockers, and failures (or a custom case-insensitive pattern).

### Panes
- **`pulse` ("Orbix Blood Pulse")**: Bloodhound-Red popup dashboard (`76%` × `22`) displaying ranked agent counts, top agents, and recent worktree events persisted in `$ORBIX_PLUGIN_STATE_DIR/events.jsonl`.

### Events
- **`worktree.created`**: Appends each incoming `$ORBIX_PLUGIN_EVENT_JSON` payload as a normalized single-line JSON record in `$ORBIX_PLUGIN_STATE_DIR/events.jsonl`.

## Link Into Orbix

```bash
orbix plugin link ./plugins/orbix-blood
```

Orbix runs `sh run.sh --build-only` during build/install to compile `bin/orbix-blood` in release mode, and `run.sh` automatically rebuilds the binary if `main.blood` or `package.blood` changes.

## Local Development

Ensure Blood v0.0.23 is on `PATH` (for example `export PATH="$HOME/.blood/bin:$PATH"`), then from `plugins/orbix-blood/`:

```bash
blood check
blood test
blood lint
sh run.sh --build-only
```

### Direct CLI Usage

```bash
sh run.sh triage [--input FILE] [--json]
sh run.sh focus-blocked [--input FILE] [--dry-run]
sh run.sh scan-logs [PATH] [PATTERN]
sh run.sh pulse [--input FILE]
sh run.sh on-worktree-created [--event JSON]
sh run.sh help
```
