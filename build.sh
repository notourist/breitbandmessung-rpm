#!/usr/bin/env bash
# Build the breitbandmessung-installer RPM. Nothing is downloaded here: the
# vendor's .deb is fetched by the installed package on the target system.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK="$HERE/build"

command -v rpmbuild >/dev/null || { echo "error: rpmbuild is required (package rpm-build)" >&2; exit 1; }

rm -rf "$WORK"
mkdir -p "$WORK"
trap 'rm -rf "$WORK"' EXIT

rpmbuild -bb \
    --define "_topdir $WORK" \
    --define "_sourcedir $HERE/src" \
    --define "_rpmdir $HERE" \
    --define "_build_name_fmt %%{NAME}-%%{VERSION}-%%{RELEASE}.%%{ARCH}.rpm" \
    "$HERE/breitbandmessung-installer.spec"

ls "$HERE"/breitbandmessung-installer-*.rpm
