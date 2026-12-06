#!/usr/bin/env bash
# The world Creator, from a shell: Git Bash on Windows, or WSL.
# It runs the same Windows Creator as creator.bat (the AI and the game are
# Windows programs), so the project must be on a Windows drive (C:, D: ...).
#   ./creator.sh                    the menu
#   ./creator.sh --new --name x     straight to the Creator (see README.md)
#   ./creator.sh --setup            run the setup again
here="$(cd "$(dirname "$0")" && pwd)"
if command -v wslpath >/dev/null 2>&1; then
    script="$(wslpath -w "$here/scripts/creator.ps1")" || exit 1
    case "$script" in
        '\\'*) echo "The project is inside WSL's own disk. Put it on a Windows drive (for example /mnt/c/...) and try again."; exit 1 ;;
    esac
elif command -v cygpath >/dev/null 2>&1; then
    script="$(cygpath -w "$here/scripts/creator.ps1")"
else
    echo "This runs on Windows only: from Git Bash or WSL. Elsewhere, see README.md."
    exit 1
fi
exec powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$script" "$@"
