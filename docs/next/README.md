# orbix


<p align="center">
  <img src="assets/logo.png" alt="orbix" width="100" />
</p>

<p align="center">
  English · <a href="README.zh-CN.md">简体中文</a>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache--2.0-b1060f?labelColor=1a0306" alt="Apache 2.0 license" /></a>
  <a href="assets/orbix-launch.mp4"><img src="https://img.shields.io/badge/watch-launch%20film-d90429?labelColor=1a0306" alt="Watch the Orbix launch film" /></a>
</p>

---

**the runtime your coding agents live on.**

- **detach without stopping work** — orbix keeps terminals running in a background server when you close the client or lose your SSH connection. after a server or machine restart, orbix restores the saved layout and can resume supported agent sessions; the original processes do not survive.
- **several machines, one window** — keep local work and saved ssh machines together, with a combined agent list and independent reconnects.
- **never hunt for the stuck one** — every pane is marked working, blocked, or idle. when an agent stops and needs an answer, orbix says so.
- **agent-native** — agents drive orbix through the cli and socket api: they can spawn panes, prompt each other, and wait until another agent is genuinely blocked.
- **runs what you already run** — claude code, codex, cursor, opencode, grok and the rest. orbix doesn't wrap or replace them; it owns their terminals. building an agent? see [add orbix support](docs/next/website/src/content/docs/add-orbix-support.mdx).
- **keyboard and mouse, both first-class** — tmux-style prefix keys *and* click, drag, split. pick per moment, not per tool.
- **plugins** — extend panes and workflows.
- **one rust binary, no electron** — runs in whatever terminal you already use.

---

## install

download a binary from [GitHub releases](https://github.com/anubhavg-icpl/orbix/releases), or build from source (see [development](#development)).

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

read the `AGENTS.md` of the directory you are changing; the root one describes the main project only.

## agent instructions

if you are an ai agent helping with this repository, read [`AGENTS.md`](./AGENTS.md) before making changes and read [`CONTRIBUTING.md`](./CONTRIBUTING.md) before opening issues or PRs.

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
