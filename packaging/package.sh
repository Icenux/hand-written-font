#!/usr/bin/env bash
# Makes the release files in dist/release/: hand-written-fonts_all.deb, the Arch package
# hand-written-fonts-VERSION-1-any.pkg.tar.zst and SHA256SUMS. SHA256SUMS is signed later, locally by the
# maintainer (the signing key never goes to GitHub).
#
# Usage: packaging/package.sh VERSION      (nfpm in PATH; VERSION must match pyproject.toml, with or without "v")
set -euo pipefail
umask 022
cd "$(dirname "$0")/.."

VERSION=${1:?usage: packaging/package.sh VERSION}
VERSION=${VERSION#v}
export VERSION
declared=$(sed -n 's/^version = "\(.*\)"$/\1/p' pyproject.toml | head -1)
[ "$declared" = "$VERSION" ] || { echo "The version in pyproject.toml ($declared) is not $VERSION" >&2; exit 1; }
fonts=(fonts/HandWritten-Regular.ttf fonts/HandWritten-Bold.ttf
       fonts/HandWrittenUnderline-Regular.ttf fonts/HandWrittenUnderline-Bold.ttf)
for f in "${fonts[@]}"; do
    [ -f "$f" ] || { echo "Missing $f (python src/build.py)" >&2; exit 1; }
done
# the packages take over the file modes; group-writable sources (664) do not belong in the system
chmod go-w "${fonts[@]}" packaging/files/* LICENSE-MIT
out=dist/release
rm -rf "$out" && mkdir -p "$out"

nfpm package --config packaging/nfpm.yaml --packager deb --target "$out/hand-written-fonts_all.deb"
nfpm package --config packaging/nfpm.yaml --packager archlinux --target "$out/"
(cd "$out" && sha256sum hand-written-fonts_all.deb hand-written-fonts-*.pkg.tar.zst > SHA256SUMS)
ls -l "$out"
