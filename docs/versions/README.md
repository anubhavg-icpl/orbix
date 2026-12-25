# Versioned documentation

This directory contains the published documentation for stable Orbix releases.

Release CI creates each version from the tagged `docs/next` tree after the GitHub Release succeeds. Maintainers can make corrections and improvements in a published version directory afterward, without another Orbix release. Keep those edits accurate for that version; do not add unreleased behavior. When a change also applies to future releases, make the same focused change under `docs/next`; do not replace a published tree with the current draft.

Validate every published version with:

```bash
node scripts/docs/versions.mjs check
```

Each maintained version directory is a self-contained documentation tree. `manifest.json` selects the version documented as current, and `docs/preview/` holds the active preview snapshot. The source snapshots in this directory are the public release evidence.

The `tag`, `commit`, and `source` fields in `manifest.json` record where release CI initially published a version. Git history records later documentation corrections.

The historical backfill starts at v0.5.11, the first release that included the Astro/Starlight documentation site.
