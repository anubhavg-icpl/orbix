`/usr/bin/codesign -dvv Orbix.app` output for the three signatures the updater and the installer tell apart (`release_signature` in `src/update.rs`, `distribution/install.sh`). All output was on stderr; stdout was empty. The signing identity and team are examples, not a real certificate.

- `developer-id.txt`: a Developer ID-signed bundle, exit 0.
- `adhoc.txt`: after `codesign --force --sign - Orbix.app`, exit 0.
- `unsigned.txt`: after `codesign --remove-signature Orbix.app`, exit 1.
