#!/bin/bash
# Runs every offline check. Usage (Git Bash / macOS / Linux, from anywhere):
#   bash tools/check_all.sh
# Needs the Rokit tools on PATH (run `rokit install` once in the project root).
set -u
cd "$(dirname "$0")/.." || exit 1
fail=0
step() { echo; echo "== $1"; }

step "rojo build (does the project tree build into a place?)"
mkdir -p build
rojo build default.project.json -o build/test.rbxlx || fail=1

step "selene (lint)"
selene src || fail=1

step "stylua (format check)"
stylua --check src tools || fail=1

step "lune unit tests"
lune run tools/lune/run_tests || fail=1

echo
if [ $fail -eq 0 ]; then echo "ALL CHECKS PASSED"; else echo "SOME CHECKS FAILED"; fi
exit $fail
