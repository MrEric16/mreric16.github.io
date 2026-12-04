#!/bin/bash
# Rebuilds Brain Train from the main app and publishes it to the standalone repo (braintrain16/braintrain16.github.io).
# Run after ANY change that touches Brain Train (games, Study pages, their data, shared css). Needs the repo attached to the session.
set -e
R="$(cd "$(dirname "$0")/.." && pwd)"; cd "$R"
DEPS=/home/claude/.bt-deps
[ -d "$DEPS/node_modules/postcss" ] || (mkdir -p "$DEPS" && cd "$DEPS" && npm init -y >/dev/null 2>&1 && npm i acorn acorn-walk postcss >/dev/null 2>&1)
export NODE_PATH="$DEPS/node_modules:$NODE_PATH"
export BT_OUT=/tmp/bt-build/site; rm -rf "$BT_OUT" /tmp/bt-pkg
python3 scripts/build-braintrain.py >/dev/null
python3 scripts/package-braintrain.py /tmp/bt-pkg >/dev/null
D=/home/claude/braintrain16.github.io
[ -d "$D/.git" ] || git clone -q --depth 1 https://github.com/braintrain16/braintrain16.github.io "$D"
git -C "$D" pull -q --rebase 2>/dev/null || true
find "$D" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +
cp -a /tmp/bt-pkg/. "$D"/
git -C "$D" add -A
if git -C "$D" diff --cached --quiet; then echo "braintrain16: already up to date"; exit 0; fi
git -C "$D" -c user.name="Mr Eric" -c user.email="noreply@users.noreply.github.com" commit -q -m "Sync Brain Train from main app

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01F54F25aVPDHRtmZwng4Ddh"
git -C "$D" -c push.negotiate=true push -q origin HEAD:main
echo "braintrain16: published $(git -C "$D" rev-parse --short HEAD)"
