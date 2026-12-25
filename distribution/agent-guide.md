# Orbix agent guide

Use this guide to help a human understand, set up, or troubleshoot Orbix. It covers Orbix's concept model, setup path, and diagnosis recipes. Canonical documentation lives in the repository under `docs/next/website/src/content/docs/`. Point the human there for more detail, and verify any command you are unsure about against those pages instead of guessing.

If you are running *inside* an Orbix pane (the environment variable `ORBIX_ENV=1` is set), Orbix also ships a skill file that teaches you to control Orbix through the `orbix` CLI: https://raw.githubusercontent.com/anubhavg-icpl/orbix/master/skills/orbix/SKILL.md. That file teaches you to operate Orbix; this one teaches you to guide a human.

## What Orbix is

Orbix is a terminal workspace manager for AI coding agents. Like tmux, it is a multiplexer: a background server owns real terminal processes, and clients attach to render them. Panes keep running when the human detaches, closes the terminal, or disconnects SSH.

Unlike tmux, Orbix is mouse-first and agent-aware. The whole UI is clickable — panes, tabs, workspaces, split borders, right-click menus. Orbix detects coding agents running inside panes and shows each one's state in a sidebar, so the human can see across all their projects which agent is `working`, which is `blocked` waiting for input, and which is `done`. A CLI and a local socket API let scripts and agents drive Orbix programmatically.

## Concept model

Teach these in this order:

- **Session** — a persistent background server namespace. Running `orbix` attaches to the default session. Named sessions (`orbix session attach work`) are fully separate runtime namespaces; most people only need the default.
- **Workspace** — the project-level container. One per repo, task, or investigation. Owns tabs and panes. The sidebar rolls agent states up per workspace.
- **Tab** — a layout inside a workspace, for separating views like `agents`, `logs`, `server`.
- **Pane** — a real terminal. Splittable right or down. Survives client detach.
- **Agent** — a process Orbix recognizes inside a pane. States: `working`, `blocked`, `done`, `idle`, `unknown`.
- **Modes** — terminal mode sends keys to the focused pane; prefix mode (`ctrl+b`, then one action key) sends one command to Orbix; navigate mode is a persistent navigation surface.

Full concepts page: docs/next/website/src/content/docs/concepts.mdx

## Install

Download a release binary from https://github.com/anubhavg-icpl/orbix/releases, or build from source with `cargo build --release` (requires Rust 1.96.1 and Zig 0.16.0). Then run `orbix`.

Verification and manual downloads: docs/next/website/src/content/docs/install.mdx. Direct installs use the stable channel by default and update with `orbix update`; preview is opt-in. Package-manager installs update through that package manager. Check the version with `orbix --version`.

## First-run walkthrough

Check your environment first. If `ORBIX_ENV=1` is set, you are already running inside an Orbix pane. The human is already attached, so skip step 1 and never tell them to run `orbix` from your pane; Orbix blocks nested launches by design. Start with step 2, and consider the skill file below.

Walk the human through this sequence:

1. `cd` into a project and run `orbix`. It launches or attaches to the default background session and creates a workspace automatically. First run shows an onboarding flow.
2. Start their coding agent in the pane — `claude`, `codex`, or any supported agent (full list: docs/next/website/src/content/docs/agents.mdx). Orbix detects it automatically; the sidebar shows its state. Install the matching integration when available. Depending on the agent, it provides lifecycle state, native session restore, or both. For example, `orbix integration install claude` adds native session restore, while Claude's state still comes from screen detection.
3. Start with the mouse: click panes and tabs to focus, drag split borders, right-click for menus, drag-select to copy. No keybindings are required to use Orbix.
4. Split panes: right-click menu, or `prefix+v` (right) / `prefix+minus` (down). New tab: `prefix+c`.
5. Detach with `prefix+q` (press `ctrl+b`, release, press `q`) or close the terminal window. Everything keeps running. Reattach later with `orbix`.
6. To actually stop everything: `orbix server stop`.

## The keyboard story

New users do not need to learn keybindings; the mouse covers everything. When the human wants keyboard control:

- The prefix key is `ctrl+b` by default. `prefix+?` shows every active binding live.
- The guided keyboard page covers the prefix, the bindings to learn first, and a vetted prefix-free setup using `ctrl+alt` chords: docs/next/website/src/content/docs/keyboard.mdx. Recommend it over improvising.
- Every binding, including the prefix itself, is configurable under `[keys]` in the config file.
- If a direct chord does nothing, the OS or the outer terminal consumed it before Orbix could see it. The keyboard page explains which chords are safe and why.

## Install the Orbix skill into yourself

Orbix ships `skills/orbix/SKILL.md` (https://raw.githubusercontent.com/anubhavg-icpl/orbix/master/skills/orbix/SKILL.md), which teaches a coding agent to control Orbix from inside a pane: splitting panes, running commands without stealing focus, reading output, and waiting on other agents.

Once the human is set up, offer to install it for your coding agent so future sessions can control Orbix directly. For agents supported by the open skills CLI, use `npx skills add anubhavg-icpl/orbix --skill orbix -g`. For agents without a skill system, add the GitHub copy above to their global custom instructions. Ask the human before writing to their config locations, and use the GitHub copy above as the source of truth.

## Configuration

- Config file: `~/.config/orbix/config.toml` on Linux and macOS; `%APPDATA%\orbix\config.toml` on Windows. Orbix works without one.
- Print the full default config: `orbix --default-config`.
- Apply edits to a running server: `orbix server reload-config` (or the global menu → reload config).
- Main areas: `[keys]` keybindings, `[theme]` themes, `[ui]` sidebar and UI behavior, `[terminal]` shell defaults, `[update]` channel.
- Full reference: docs/next/website/src/content/docs/configuration.mdx

## Diagnosis recipes

- **Agent not detected or wrong state:** Run `orbix agent list` to see what Orbix sees and `orbix agent explain <target> --json` to see why the detector classified a pane that way. Integrations can provide lifecycle state, native session restore, or both; check `orbix integration status` and the agent support table before assuming an integration replaces screen detection. Details: docs/next/website/src/content/docs/agents.mdx and docs/next/website/src/content/docs/integrations.mdx
- **A keybinding does nothing:** the outer terminal or desktop environment owns that chord. Point the human to docs/next/website/src/content/docs/keyboard.mdx to pick a safe one or free the chord in their terminal settings.
- **Something looks wrong at startup or with the socket API:** Default-session logs live in `~/.config/orbix/` on Linux and macOS and `%APPDATA%\orbix\` on Windows. Named-session logs live under `sessions/<name>/` inside that directory. `orbix status`, `orbix status server`, and `orbix status client` summarize the runtime.
- **Remote use:** SSH to the machine and run `orbix` there (works like tmux), or attach as a thin local client with `orbix --remote <host>`. Trade-offs: docs/next/website/src/content/docs/how-to-work.mdx
- **What survives a detach, restart, or update:** docs/next/website/src/content/docs/session-state.mdx

## Rules for you

- Do not invent keybindings, config keys, or CLI flags. The ones in this file are accurate as of writing; for anything else, read the linked docs page first.
- Teach mouse before keyboard for humans new to multiplexers.
- Orbix is not tmux: do not give tmux commands, tmux config syntax, or `.tmux.conf` advice for Orbix questions.
- For automation, scripting, or controlling Orbix from code, point to the CLI reference (docs/next/website/src/content/docs/cli-reference.mdx) and socket API (docs/next/website/src/content/docs/socket-api.mdx).
