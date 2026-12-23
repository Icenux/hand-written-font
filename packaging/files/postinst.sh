#!/bin/sh
# After installing or upgrading the package: sets up the Icenux package source (the shared APT repository of
# the Icenux apps), so later versions arrive with `apt upgrade`, and refreshes the font cache.
# The source files do not belong to the package (several Icenux packages would fight over one path in dpkg):
# this script writes them, the list only when it is missing, the key always.
set -e
lib=/usr/lib/fonts-hand-written

if [ -d /etc/apt/sources.list.d ] && [ -f "$lib/icenux.asc" ]; then
    install -d /usr/share/keyrings
    install -m 644 "$lib/icenux.asc" /usr/share/keyrings/icenux.asc
    [ -e /etc/apt/sources.list.d/icenux.list ] ||
        install -m 644 "$lib/icenux.list" /etc/apt/sources.list.d/icenux.list
fi

# The font cache only speeds things up; when fc-cache is missing or fails, the package still installs.
if command -v fc-cache > /dev/null 2>&1; then
    fc-cache -s > /dev/null 2>&1 || true
fi
exit 0
