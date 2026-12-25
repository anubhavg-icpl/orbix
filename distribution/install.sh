#!/bin/sh
# Installs orbix-core (oc), or updates it, from the release service that
# ORBIX_RELEASES_URL names (none is built in):
#
#   ORBIX_RELEASES_URL=https://<release service> sh install.sh
#
# Into ~/.local/bin/orbix-core, with `oc` beside it only if no `oc` exists
# (some window managers ship one). An oc that is already there is swapped
# the planned way (oc update --from): running terminals keep running. One
# from a package manager is left to it. OC_VERSION=0.2.0 picks a version.
set -eu

releases=${ORBIX_RELEASES_URL:-}
bin=${OC_INSTALL_DIR:-$HOME/.local/bin}

say() { printf '%s\n' "$*"; }
fail() { say "oc: $*" >&2; exit 1; }
[ -n "$releases" ] || fail "no release service: set ORBIX_RELEASES_URL to the service that publishes orbix-core releases"
need() { command -v "$1" >/dev/null 2>&1 || fail "needs $1"; }
need curl
need tar

case "$(uname -s)" in
  Linux) os=linux ;;
  Darwin) os=macos ;;
  *) fail "oc runs on Linux and macOS for now" ;;
esac
case "$(uname -m)" in
  x86_64 | amd64) arch=x86_64 ;;
  arm64 | aarch64) arch=aarch64 ;;
  *) fail "no build for $(uname -m)" ;;
esac
target="$os-$arch"

sha256() {
  if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | cut -d' ' -f1
  else shasum -a 256 "$1" | cut -d' ' -f1; fi
}

tmp=$(mktemp -d)
trap 'rm -rf "$tmp" "$bin/orbix-core.staged"' EXIT

manifest="$releases/core/latest.json"
[ -n "${OC_VERSION:-}" ] && manifest="$releases/core/$OC_VERSION/manifest.json"
curl -fsSL "$manifest" -o "$tmp/manifest.json" || fail "cannot reach $manifest"
# Read without jq: the manifest is flat enough for sed once spaces are gone.
flat=$(tr -d '\n ' < "$tmp/manifest.json")
entry=$(printf '%s' "$flat" | sed -n "s/.*\"$target\":{\([^}]*\)}.*/\1/p")
url=$(printf '%s' "$entry" | sed -n 's/.*"url":"\([^"]*\)".*/\1/p')
want=$(printf '%s' "$entry" | sed -n 's/.*"sha256":"\([^"]*\)".*/\1/p')
version=$(printf '%s' "$flat" | sed -n 's/^{"version":"\([^"]*\)".*/\1/p')
[ -n "$url" ] && [ -n "$want" ] || fail "no build for $target in $manifest"

# Tells the release server's download counter a new install from an update;
# the file is the same either way. Only plain URLs on the release server in
# use are marked: one with a query or fragment (a mirror's signed URL) is
# fetched exactly as the manifest gives it.
src=install
if [ -x "$bin/orbix-core" ]; then src=update; fi
case $url in
  *[?#]*) download=$url ;;
  "$releases"/*) download="$url?src=$src" ;;
  *) download=$url ;;
esac
curl -fsSL "$download" -o "$tmp/oc.tar.gz" || fail "download failed: $url"
[ "$(sha256 "$tmp/oc.tar.gz")" = "$want" ] || fail "the download is damaged (checksum mismatch); try again"
tar -xzf "$tmp/oc.tar.gz" -C "$tmp"
core=$tmp/orbix-core
if ! "$core" --version >/dev/null 2>&1; then
  # A noexec mount under the temp dir fails the check with EACCES, which is
  # not "cannot run here": stage on the destination filesystem and re-check.
  mkdir -p "$bin"
  core=$bin/orbix-core.staged
  cp "$tmp/orbix-core" "$core" && chmod 755 "$core" || fail "cannot stage oc in $bin"
  "$core" --version >/dev/null 2>&1 || fail "the downloaded oc does not run on this machine"
fi
# App completion must converge even before the first bundled release exists.
if [ "${OC_BUNDLE_ONLY:-0}" = 1 ] && [ ! -x "$tmp/Orbix Core.app/Contents/MacOS/orbix-core" ]; then
  exit 0
fi
mkdir -p "$bin"

bundle=0
if [ "$os" = macos ] && [ "$(id -u)" != 0 ]; then
  case "$bin" in "$HOME"/*) bundle=1 ;; esac
fi
if [ "$bundle" = 1 ] && [ -x "$tmp/Orbix Core.app/Contents/MacOS/orbix-core" ]; then
  action=installed
  [ ! -x "$bin/orbix-core" ] || action=updated
  bundled="$tmp/Orbix Core.app/Contents/MacOS/orbix-core"
  if [ "$action" = updated ]; then
    installed=$("$bin/orbix-core" --version)
    candidate=$("$bundled" --version)
    awk -v old="$installed" -v new="$candidate" 'BEGIN {
      sub(/^oc /, "", old); sub(/^oc /, "", new)
      split(old, a, /[.-]/); split(new, b, /[.-]/)
      for (i=1; i<=3; i++) { if (a[i]+0 > b[i]+0) exit 1; if (a[i]+0 < b[i]+0) exit 0 }
    }' || fail "$candidate is older than $installed; use oc update --from with --force to downgrade"
  fi
  case "$releases" in
    https://releases.herdr.dev | https://releases.herdr.dev/)
      /usr/bin/codesign --verify --strict -R '=identifier "dev.orbix.core" and anchor apple generic and certificate leaf[subject.OU] = "2W9652Q7QR"' "$tmp/Orbix Core.app" || fail "not a signed Orbix release" ;;
  esac
  "$bundled" --oc-install-bundle "$bundled" "$bin/orbix-core" || fail "installing Orbix Core.app failed"
  # A fresh install must not start a core (especially not a system/root core).
  if [ "$action" = updated ]; then
    "$bin/orbix-core" server restart >/dev/null || fail "restarting the core failed"
  fi
  say "oc $version $action as Orbix Core.app. Recreate pre-update terminals if macOS privacy access is broken; running terminals were kept."
elif [ -x "$bin/orbix-core" ]; then
  # Swapped the planned way, so its terminals keep running.
  "$bin/orbix-core" update --from "$core" >/dev/null || fail "updating $bin/orbix-core failed (see above)"
  say "oc updated to $version."
else
  cp "$core" "$bin/orbix-core.new"
  chmod 755 "$bin/orbix-core.new"
  mv -f "$bin/orbix-core.new" "$bin/orbix-core"
  say "oc $version installed into $bin/orbix-core."
fi
if ! command -v oc >/dev/null 2>&1 && [ ! -e "$bin/oc" ]; then
  ln -s orbix-core "$bin/oc"
fi

case ":$PATH:" in
  *":$bin:"*) ;;
  *) say "Add $bin to your PATH to use oc." ;;
esac
say "Agents: oc --skill. People: oc --help."
