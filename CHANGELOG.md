# Changelog

## Unreleased

## [1.0.0] - 2026-12-25

Initial stable release of **Orbix** — terminal workspace runtime and native GPUI desktop environment for AI coding agents.

### Added
- **Terminal agent workspace runtime (`orbix`)**: persistent server/client multiplexer powered by `libghostty-vt` with workspace, tab, BSP split, and popup pane management, mouse-first TUI controls, Kitty graphics pass-through, and JSON CLI/socket automation.
- **Agent state detection and hooks**: decoupled bottom-buffer screen detection and lifecycle integration hooks for coding agents (`working`, `blocked`, `idle`), sub-agent blocker tracking, and instant blocked-pane jump navigation.
- **Bloodhound Red brand and theme system**: visceral Bloodhound Red (`bloodhound` / `bloodhound-light`) default themes across the TUI, native desktop app, icons, macOS DMG installer, Windows resources, and Unix installer, plus the 1080p60 Cinetic Studio launch film (`assets/orbix-launch.mp4`).
- **Native GPUI desktop app (`orbix-app`) & remote mesh (`orbix-core`)**: scriptable QuickJS mod runtime, multi-machine SSH/relay terminal sessions, worktree management, file and git diff panels, and first-class `.blood` / `blood` / `bgrep` program recognition.
- **Blood (`anomalyco/blood`) verification & native plugin (`orbix.blood`)**: formal exhaustive BFS state-machine verification and shrinking property tests in `blood/orbix-verify/`, plus the native zero-GC `plugins/orbix-blood/` workflow plugin (`triage`, `focus-blocked`, `scan-logs`, `pulse`, and `worktree.created` event journaling).
