#!/bin/bash
# Close the lab safely when you are done for the day.
#
# How to run it (from the repo folder):
#
#     bash scripts/close_lab.sh
#
# It looks for forgotten secrets, unsaved work and unsafe packages, then signs
# this Mac out of Claude. It never deletes, commits or pushes your work.
# To start again another day: ant auth login

cd "$(dirname "$0")/.." || exit 1
problems=0

ok()   { echo "  OK     $1"; }
look() { echo "  LOOK   $1"; problems=$((problems + 1)); }

echo
echo "1. Secrets left in the project"
# Shows only the file and line number, never the secret. The AKIA... value
# skipped here is the made-up one that our own tests use.
secrets=$(git grep --untracked -nIE \
    -e 'sk-ant-[A-Za-z0-9_-]{20,}' \
    -e 'AKIA[0-9A-Z]{16}' \
    -e 'gh[pousr]_[A-Za-z0-9]{36,}' \
    -e 'github_pat_[A-Za-z0-9_]{20,}' \
    -e '-----BEGIN [A-Z ]*PRIVATE KEY-----' \
    | grep -v 'AKIAABCDEFGHIJKLMNOP' | cut -d: -f1,2)
if [ -z "$secrets" ]; then
    ok "none found (this catches common types, not every secret)"
else
    look "possible secrets here. Do not commit these files:"
    echo "$secrets" | sed 's/^/           /'
fi

echo
echo "2. Unsaved work"
changes=$(git status --short)
if [ -z "$changes" ]; then
    ok "everything is committed"
else
    look "these files are only on this Mac, not committed:"
    echo "$changes" | sed 's/^/           /'
fi
unpushed=$(git log --branches --not --remotes --oneline)
if [ -z "$unpushed" ]; then
    ok "every commit is on GitHub"
else
    look "these commits are not on GitHub yet:"
    echo "$unpushed" | sed 's/^/           /'
fi

echo
echo "3. Known security problems in packages"
if [ ! -x .venv/bin/pip-audit ]; then
    look "pip-audit is not installed, so packages were not checked"
elif audit=$(.venv/bin/pip-audit --skip-editable 2>&1); then
    ok "none found"
else
    look "pip-audit found a problem, or could not finish:"
    echo "$audit" | sed 's/^/           /'
fi

echo
echo "4. Sign out of Claude"
saved_sign_ins() { ls "$HOME"/.config/anthropic/credentials/*.json 2>/dev/null; }
signed_out=yes
if [ -z "$(saved_sign_ins)" ]; then
    ok "already signed out"
elif ant auth logout >/dev/null 2>&1 && [ -z "$(saved_sign_ins)" ]; then
    ok "signed out, and the saved sign-in is gone from this Mac"
else
    look "STILL SIGNED IN. Run this yourself: ant auth logout"
    signed_out=no
fi
if [ -n "$ANTHROPIC_API_KEY$ANTHROPIC_AUTH_TOKEN" ]; then
    look "this terminal holds a Claude key. Close this tab to clear it"
fi

echo
if [ "$problems" -eq 0 ]; then
    echo "The lab is closed. Nothing needs your attention."
elif [ "$signed_out" = yes ]; then
    echo "You are signed out. Please read the lines marked LOOK ($problems)."
else
    echo "THE LAB IS NOT CLOSED. Please read the lines marked LOOK ($problems)."
fi
echo "Last step: close your terminal tabs."

[ "$signed_out" = yes ]
