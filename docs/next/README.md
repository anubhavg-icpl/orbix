# orbix


<p align="center">
  <img src="assets/logo.png" alt="orbix" width="100" />
</p>

<p align="center">
  English · <a href="README.zh-CN.md">简体中文</a>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache--2.0-b1060f?labelColor=1a0306" alt="Apache 2.0 license" /></a>
  <a href="assets/orbix-intro.mp4"><img src="https://img.shields.io/badge/watch-intro%20film-ff1a2d?labelColor=1a0306" alt="Watch the Orbix intro film" /></a>
  <a href="assets/orbix-blood-showcase.mp4"><img src="https://img.shields.io/badge/watch-blood%20showcase-d90429?labelColor=1a0306" alt="Watch the Orbix Blood & GPUI showcase" /></a>
  <a href="assets/orbix-launch.mp4"><img src="https://img.shields.io/badge/watch-launch%20film-b1060f?labelColor=1a0306" alt="Watch the Orbix launch film" /></a>
  <a href="assets/orbix-motion.mp4"><img src="https://img.shields.io/badge/watch-motion%20video-7a0210?labelColor=1a0306" alt="Watch the Orbix Nakkash motion video" /></a>
</p>

<p align="center">
  <a href="assets/orbix-intro.mp4">
    <img src="assets/orbix-intro.gif" alt="Watch the Orbix v1.0.0 Bloodhound Red intro film" width="768" />
  </a>
</p>

---

**the runtime your coding agents live on.**

- **detach without stopping work** — orbix keeps terminals running in a background server when you close the client or lose your SSH connection. after a server or machine restart, orbix restores the saved layout and can resume supported agent sessions; the original processes do not survive.
- **several machines, one window** — keep local work and saved ssh machines together, with a combined agent list and independent reconnects.
- **never hunt for the stuck one** — every pane is marked working, blocked, or idle. when an agent stops and needs an answer, orbix says so.
- **agent-native** — agents drive orbix through the cli and socket api: they can spawn panes, prompt each other, and wait until another agent is genuinely blocked.
- **an agent-facing contract** — `orbix api describe <method>` prints any method's contract from the binary, an ambiguous agent name exits 3 with `candidates`, teams survive a server restart, and `orbix shim install` lets tools written for tmux drive orbix (`orbix tmux`). see [cli reference](docs/next/website/src/content/docs/cli-reference.mdx).
- **an approvals inbox** — `prefix+a` lists every blocked agent across machines, `y`/`n` answer with the kind's own keys, and `[approvals.policy]` auto-answers classified dialogs with one journal line each. see [cli reference](docs/next/website/src/content/docs/cli-reference.mdx#agents).
- **mail that reaches a busy agent** — `agent send --mode hook|steer` delivers through a Claude Code recipient's own hooks as fenced, untrusted content; `pane read --since <offset>` polls raw output by byte cursor and `orbix record` captures a pane as an asciicast. see [cli reference](docs/next/website/src/content/docs/cli-reference.mdx).
- **structured drivers** — `agent spawn --driver auto|acp|native|pty` drives an agent over its protocol (ACP adapters for Claude Code, Codex, and Gemini; Claude's native stream-json) through an in-pane bridge, with prompts, `agent interrupt`, approvals answered by the agent's own option (`approvals answer --option`), and session resume; the terminal UI stays the fallback. see [agents](docs/next/website/src/content/docs/agents.mdx#structured-drivers).
- **a cost ledger and budgets** — every cost an agent reports lands in one hash-chained ledger (`orbix ledger list|summary|verify`); `--max-cost` on `orchestrate run`, `agent spawn`, `fanout`, and `night run` closes the task's panes once it is passed and journals `budget.exceeded`; a rate-limited agent parks until `reset_at` (`--park-max`); OpenTelemetry export stays off until `[otel] endpoint` is set (`orbix otel status`). see [cli reference](docs/next/website/src/content/docs/cli-reference.mdx#cost-ledger-and-opentelemetry-export).
- **shared tasks, reservations, and fan-out** — `orbix task add|claim|done`, `orbix reserve <paths>` (a conflict is reported, never blocking), and `orbix fanout --count N --prompt TEXT` start N workers on one prompt as one run that `orchestrate stop` closes exactly. see [agent orchestration](docs/next/website/src/content/docs/orchestration.mdx#claims-and-reservations).
- **explicit isolation** — every agent launch carries a level (`--isolation none|worktree|agent-sandbox|container|microvm`), an untrusted repository forces its required level, and a host that cannot provide a level refuses instead of downgrading; containers come with their pane and are journaled. Orbix sandboxes nothing itself. see [isolation](docs/next/website/src/content/docs/isolation.mdx).
- **a pull request flow through your own gh** — `orbix pr create|checks|diff|route|merge` opens the request, sends the diff and a red check to the agent that owns the branch as fenced web content, and merges once green and the owner has settled; GitHub is reached only through the user's own `gh` login. see [pull requests](docs/next/website/src/content/docs/pull-requests.mdx).
- **a relay for phone approvals** — `orbix relay serve|pair|link|status|revoke`: a self-hosted, end-to-end encrypted fleet view and approve/decline/interrupt from a phone that holds one pairing key and no Orbix credential, every answer journaled as the `relay` actor. see [relay and mobile approvals](docs/next/website/src/content/docs/relay.mdx).
- **measured performance** — render scaling, api latency, and idle cpu published per release with the hardware they were measured on: [performance](docs/next/website/src/content/docs/performance.mdx).
- **runs what you already run** — claude code, codex, cursor, opencode, grok and the rest. orbix doesn't wrap or replace them; it owns their terminals. building an agent? see [add orbix support](docs/next/website/src/content/docs/add-orbix-support.mdx).
- **orchestrate agents** — one agent leads the rest: spawn workers with a model, message them, broadcast to a team, or run a plan file. see [agent orchestration](docs/next/website/src/content/docs/orchestration.mdx).
- **mcp and approvals** — any mcp client can drive orbix through `orbix mcp`, and every blocked agent waits in one queue: `orbix approvals list`, then `answer` with the keys or text it needs. see [cli reference](docs/next/website/src/content/docs/cli-reference.mdx).
- **security you can check** — every spawn, message, and close is written to a hash-chained audit journal (`orbix audit tail`, `orbix audit verify`), each pane and scoped `orbix token` carries only the grants you gave it, and the socket refuses the rest. see [security](docs/next/website/src/content/docs/security.mdx).
- **agents with their own identity** — `agent start --slot <name>` gives an agent a private configuration home, and the allow-listed environment (`--env`, `[agents]`) keeps your shell's keys away from it. see [cli reference](docs/next/website/src/content/docs/cli-reference.mdx#agents).
- **keyboard and mouse, both first-class** — tmux-style prefix keys *and* click, drag, split; defaults that work inside tmux and clean up after full-screen apps. pick per moment, not per tool.
- **plugins** — extend panes and workflows.
- **one rust binary, no electron** — runs in whatever terminal you already use.

---

## motion film

watch the Bloodhound Red film suite (1080p stereo-scored masters with editable source code):

- **hero intro (1080p60, Cinetic Studio v3)**: [`assets/orbix-intro.mp4`](assets/orbix-intro.mp4) — source in [`assets/intro-film/`](assets/intro-film/CREDITS.md)
- **desktop, mesh & blood showcase (1080p60, Cinetic Studio v3)**: [`assets/orbix-blood-showcase.mp4`](assets/orbix-blood-showcase.mp4) — source in [`assets/showcase-film/`](assets/showcase-film/CREDITS.md)
- **launch film (1080p60, Cinetic Studio v3)**: [`assets/orbix-launch.mp4`](assets/orbix-launch.mp4) — source in [`assets/launch-film/`](assets/launch-film/CREDITS.md)
- **json motion video (1080p30, Nakkash v1.1.0)**: [`assets/orbix-motion.mp4`](assets/orbix-motion.mp4) — editable JSON scene in [`assets/motion-film/`](assets/motion-film/README.md)
- **the stuck one (1080p60, silent, Nakkash v1.3.0)**: [`assets/orbix-stuck.mp4`](assets/orbix-stuck.mp4) — TypeScript, JSON scene, and images in [`assets/stuck-film/`](assets/stuck-film/README.md)

## install

download a binary from [GitHub releases](https://github.com/anubhavg-icpl/orbix/releases), or build from source (see [development](#development)). before you run a downloaded binary, [verify it](https://github.com/anubhavg-icpl/orbix/blob/master/docs/next/website/src/content/docs/release-integrity.mdx).

then start it where the work lives:

```bash
orbix
```

run your agents, split panes, walk away. `ctrl+b q` detaches, `orbix` reattaches.

## docs

the documentation sources live in [`docs/next/website/src/content/docs/`](docs/next/website/src/content/docs/).

## repository layout

three independent projects share this repository. each builds from its own directory with its own `Cargo.toml` and `Cargo.lock`; none is part of another's cargo workspace.

| path | project | build |
| --- | --- | --- |
| repo root | **orbix**: the terminal workspace manager (cli and server) | `cargo build --release` |
| [`orbix-core/`](orbix-core/README.md) | **orbix-core**: headless terminal runtime that keeps programs running | `cd orbix-core && cargo build --locked -p orbix-core` |
| [`orbix-app/`](orbix-app/README.md) | **orbix-app**: desktop app for terminals and coding agents | `cd orbix-app && just build` |
| [`blood/`](blood/README.md) | **blood**: formal BFS verifier, SIMD CLI tools, C-ABI kernels, HUD client, and WebAssembly module | `cd blood/<pkg> && blood test && blood check && blood lint` |
| [`plugins/orbix-blood/`](plugins/orbix-blood/orbix-plugin.toml) | **orbix.blood**: native zero-GC Orbix workflow plugin | `cd plugins/orbix-blood && blood test && sh run.sh --build-only` |

read the `AGENTS.md` of the directory you are changing; the root one describes the main project only.

## agent instructions

if you are an ai agent helping with this repository, read [`AGENTS.md`](./AGENTS.md) before making changes and read [`CONTRIBUTING.md`](./CONTRIBUTING.md) before opening issues or PRs.

## night mode

`orbix night` spends leftover coding-agent budget on your own ideas while you sleep: it mines your notes, agent sessions, and repositories for ideas, then runs the installed agents headless on them, each within its usage limits, and writes one morning report. `orbix night status` shows what is installed and left, `orbix night ideas` shows what it would pick from, and `orbix night run --until 07:30` runs the night. see [night mode](https://github.com/anubhavg-icpl/orbix/blob/master/docs/next/website/src/content/docs/night.mdx) for the night's shape, scheduling, configuration, and what is and is not enforced.

## development

building requires [rust](https://rustup.rs) 1.96.1 and [zig](https://ziglang.org/download/) 0.16.0.

```bash
git clone https://github.com/anubhavg-icpl/orbix
cd orbix
cargo build --release

just test        # unit tests
just check       # formatting, tests, and maintenance checks
```

## license

Orbix is licensed under the [Apache License 2.0](LICENSE).
