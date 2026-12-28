#!/usr/bin/env bash
# Chapter 6 lab: is this computer ready for Part 2?
#
#     bash check_workstation.sh
#
# Prints one PASS, WARN or FAIL line for each check. A WARN is advice.
# Exits with 0 if nothing failed and 1 otherwise (section 6.9).

set -u
failures=0

pass() { printf 'PASS  %s\n' "$1"; }
warn() { printf 'WARN  %s\n' "$1"; }
fail() { printf 'FAIL  %s\n' "$1"; failures=$((failures + 1)); }

# 1. Which system is this? WSL says "microsoft" in the name of its kernel.
kernel="$(uname -s)"
case "$kernel" in
    Linux)
        if grep -qi microsoft /proc/version 2>/dev/null; then
            pass "system: Linux inside Windows (WSL)"
        else
            pass "system: Linux"
        fi ;;
    Darwin)        pass "system: macOS" ;;
    MINGW*|MSYS*)  warn "system: Git Bash. Enough for Chapter 6; set up WSL before Chapter 11" ;;
    *)             fail "system: $kernel is not one this book knows; on Windows, use WSL" ;;
esac

# 2. The shell. A Mac has version 3.2, which is old and still good enough here.
if [ "${BASH_VERSINFO[0]}" -ge 4 ]; then
    pass "bash $BASH_VERSION"
else
    warn "bash $BASH_VERSION is old, and works for this chapter"
fi

# 3. The tools this chapter uses.
missing=""
for tool in cat head tail wc cut sort uniq grep tr od iconv file cmp diff gzip nano; do
    command -v "$tool" >/dev/null 2>&1 || missing="$missing $tool"
done
if ! command -v sha256sum >/dev/null 2>&1 && ! command -v shasum >/dev/null 2>&1; then
    missing="$missing sha256sum"
fi
if [ -z "$missing" ]; then
    pass "the chapter's tools are all here"
else
    fail "not found:$missing"
fi

# 4. Git is for Chapter 7, and Python for Chapter 8.
if command -v git >/dev/null 2>&1; then
    pass "$(git --version)"
else
    warn "git not found; you need it in Chapter 7"
fi
if ! command -v python3 >/dev/null 2>&1; then
    warn "python3 not found; you need it in Chapter 8"
elif python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null; then
    pass "$(python3 --version)"
else
    warn "$(python3 --version 2>&1) is older than 3.11, which Chapter 8 needs"
fi

# 5. Room to work. Docker, in Chapter 11, takes most of it.
free_gb="$(df -Pk "$HOME" | awk 'NR == 2 { printf "%d", $4 / 1048576 }')"
if [ "$free_gb" -ge 30 ]; then
    pass "free disk space: ${free_gb} GB"
else
    warn "free disk space: ${free_gb} GB; the whole book needs about 30 GB"
fi

if [ "$failures" -eq 0 ]; then
    printf '\nReady: no failures.\n'
    exit 0
fi
printf '\nNot ready: %d to fix. Fix each FAIL line, then run this again.\n' "$failures"
exit 1
