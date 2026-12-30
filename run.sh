#!/bin/sh
# Terminal screensavers launcher: Linux, Termux (Android), iSH (iOS), macOS.
#   sh run.sh                        ask which one to start
#   sh run.sh newyear --scene tree   start it right away, extra options are passed on
cd "$(dirname "$0")" || exit 1

PY=
for p in python3 python; do
    if command -v "$p" >/dev/null 2>&1; then PY=$p; break; fi
done
if [ -z "$PY" ]; then
    echo "Python 3 not found. Install it:"
    echo "  Termux:        pkg install python"
    echo "  iSH (iOS):     apk add python3"
    echo "  Debian/Ubuntu: sudo apt install python3"
    exit 1
fi

name=$1
[ $# -gt 0 ] && shift
if [ -z "$name" ] || [ "${name#-}" != "$name" ]; then
    [ -n "$name" ] && set -- "$name" "$@"
    echo "1) landscapes   2) planets   3) New Year"
    printf "Choose [1]: "
    read -r name
fi

case $name in
    ""|1|landscape|screensaver) script=screensaver.py ;;
    2|planet)                   script=planet.py ;;
    3|newyear)                  script=newyear.py ;;
    *) echo "Usage: sh run.sh [landscape|planet|newyear] [options]"; exit 2 ;;
esac

# iSH emulates x86 and is slow: fewer frames unless --fps is given
case "$(uname -r)" in
    *-ish*) set -- --fps 4 "$@" ;;
esac

# Android may suspend Termux; keep the CPU awake while the screensaver runs
if command -v termux-wake-lock >/dev/null 2>&1; then
    termux-wake-lock
    trap 'termux-wake-unlock' EXIT
    trap 'exit 130' INT TERM HUP
    "$PY" "$script" "$@"
else
    exec "$PY" "$script" "$@"
fi
