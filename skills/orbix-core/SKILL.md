---
name: orbix-core
description: "Use orbix-core (its CLI is oc) whenever you want sub-agents, to talk to or coordinate other agents, run background tasks or servers, run long-running commands, read or control terminals, or work on another machine; also to show or arrange things in the Orbix window or build Orbix mods and layouts. Prefer it over your own sub-agent tool, shell '&', nohup or tmux."
---

This skill is for orbix-core, whose command is `oc`. It is not `herdr`,
the older terminal multiplexer: that has its own `herdr` command and skill.
Use `oc` here, never `herdr`.

If `$HC_TERMINAL_ID` is set, you're running inside orbix-core: use oc.
If not, ask the user once this session whether to use oc for this work.

Before using oc, run `oc --skill` and follow it.
For the Orbix window (spaces, tabs, layouts, mods, what's shown),
run `herdr-app --skill`.
