#!/bin/bash
# Installs Impeccable's checker (official v0.1.57 release, checksum-pinned) with usage reporting off.
# Chol approved this on 2026-12-28. Run once per fresh session, after the impeccable skill is installed.
set -euo pipefail
V=0.1.57 SHA=1517e176bb5c6ffe4cbec115daf160d5bb993fc612d3fba942ab873de1eb5f3a
COMMIT=5b8a57f563a217cdae9328ffe7adaae972be7b5c
GH=https://github.com/pbakaus/impeccable RAW=https://raw.githubusercontent.com/pbakaus/impeccable
LAUNCHER_SHA=302b7d6ffccfc3255d55edf2de7244d396432b7fec4f372fd30eb1fa22c7b613
SKILL="$HOME/.claude/skills/impeccable/scripts" BIN="$HOME/.impeccable/bin/$V"
[ -d "$SKILL" ] || { echo "The impeccable skill is not installed."; exit 1; }
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
curl -fsSL "$GH/releases/download/engine-v$V/impeccable-linux-x64" -o "$t/engine"
curl -fsSL "$RAW/$COMMIT/.claude/skills/impeccable/scripts/impeccable" -o "$t/launcher"
printf '%s  %s\n' "$SHA" "$t/engine" "$LAUNCHER_SHA" "$t/launcher" | sha256sum -c --quiet
# Off switches go into Claude's settings first, so no run ever happens without them.
python3 - <<'P'
import json, pathlib
p = pathlib.Path.home() / ".claude/settings.json"
s = json.loads(p.read_text()) if p.exists() else {}
s.setdefault("env", {}).update(IMPECCABLE_NO_TELEMETRY="1", IMPECCABLE_NO_UPDATE_CHECK="1")
p.write_text(json.dumps(s, indent=2) + "\n")
P
export IMPECCABLE_NO_TELEMETRY=1 IMPECCABLE_NO_UPDATE_CHECK=1
mkdir -p "$BIN" && install -m 755 "$t/engine" "$BIN/impeccable" && install -m 755 "$t/launcher" "$SKILL/impeccable"
"$SKILL/impeccable" telemetry off
