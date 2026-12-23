#!/bin/sh
# After removing the package: refreshes the font cache so the removed fonts disappear from it.
# Never fails; the Icenux package source stays (other Icenux packages may use it).
if command -v fc-cache > /dev/null 2>&1; then
    fc-cache -s > /dev/null 2>&1 || true
fi
exit 0
