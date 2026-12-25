# Contributing to Orbix

## How to help

### Report a reproducible bug

Use the bug issue template when you have personally encountered and reproduced a bug. Search open and closed issues first.

Keep the report factual and roughly one screen long. Include only:

- the current behavior
- the expected behavior
- the shortest exact reproduction
- the effect on your work
- the Orbix version, update channel, operating system, and terminal
- the relevant shell or configuration, when needed
- the smallest useful log excerpt

Do not add root-cause analysis, implementation plans, pseudocode, proposed fixes, full patches, or generated investigation dumps.

Reporting a bug is a real contribution.

If you cannot reproduce the behavior, use a Discussion instead of an issue.

### Start a Discussion

Use GitHub Discussions for feature requests, ideas, questions, contribution proposals, design changes, and product-direction checks.

Keep the proposal short and write it for humans to read. Explain the problem and why it matters, not the implementation your agent already produced. Upvotes and comments show interest, but they do not guarantee implementation, priority, or maintainer attention.

## Pull request guidelines

### Understand your code

You must be able to explain what every change does, how it behaves at the edges, what the tests prove, and how it fits Orbix's existing design. Using AI to write code is fine. Submitting code you do not understand is not.

### Align before changing the product

Focused bug fixes that preserve the existing design are good pull request candidates. Features and larger changes to behavior, UI, interaction patterns, persistence, architecture, or product direction require discussion and maintainer approval first.

Orbix is opinionated. Its interaction patterns, layout, mouse behavior, terminology, and technical boundaries are deliberate. A working implementation is not enough when it moves the product in a direction maintainers did not choose.

### Keep the change focused

One pull request should solve one accepted problem. Do not bundle opportunistic cleanup, unrelated refactors, generated documentation, or speculative fixes. Do not bypass failing checks.

Use a lowercase conventional pull request title such as `fix: handle pane focus`.

When the work relates to an issue, put `refs #<issue-number>` in the commit body:

```text
fix: handle pane focus

refs #128
```

Do not use GitHub closing keywords such as `fixes`, `closes`, or `resolves`. Orbix closes released issues after the release is published, not when unreleased code reaches `master`.

### Test the change

Install the repository hook once:

```bash
just install-hooks
```

Before opening or updating a pull request, run:

```bash
just ci
```

The checks must pass. Make sure the tests exercise the reported failure and would fail without the fix.

Maintainers also run `just check`, which includes Windows cross-compilation on
Linux/macOS. Set up that target once:

```bash
cargo install xwin --locked
just setup-windows-cross
```

`xwin` downloads Microsoft's Windows SDK and CRT directly and prompts for license
acceptance. No Windows machine is needed. For noninteractive setup, pass
`just setup-windows-cross --accept-license` only after accepting that license.
The SDK is stored in `~/.local/share/orbix/windows-cross/` and reused across
worktrees; subsequent `just check` and `just windows-lint` runs use it automatically.
An existing SDK can be selected with `LIBGHOSTTY_VT_WINDOWS_LIBC`, pointing to its
Zig libc configuration file. Ordinary native Linux/macOS builds do not need this
setup. Native Windows builds use the SDK installed with Visual Studio Build Tools.

### Handle documentation correctly

For normal code changes, do not edit the root `README.md`, root `CHANGELOG.md`, `docs/preview/`, `docs/versions/`, or release payloads under `distribution/`.

When a user-facing change needs documentation, update the unreleased draft under `docs/next/` or explain what documentation will be needed. Maintainers prepare the next changelog during release review.

## Questions

Open a GitHub Discussion.
