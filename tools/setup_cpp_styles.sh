#!/bin/bash
# Installs the code-to-video-cpp skill (petergpt/cpp-3d-styles, MIT), pinned to the commit read on 2026-12-30.
# Free and offline after this download. Run once per fresh session.
set -euo pipefail
COMMIT=21d98c164488e72c8a36d21b4824247d39ea9118
SKILL=code-to-video-cpp DEST="$HOME/.claude/skills/code-to-video-cpp"
for c in git python3 clang++ ffmpeg ffprobe; do command -v "$c" >/dev/null || { echo "Missing: $c"; exit 1; }; done
[ -f "$DEST/SKILL.md" ] && { echo "Already installed: $DEST"; exit 0; }
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
git init -q "$t"
# Git checks the content against the pinned commit, so a changed repository cannot slip in.
git -C "$t" fetch -q --depth 1 https://github.com/petergpt/cpp-3d-styles "$COMMIT"
git -C "$t" checkout -q "$COMMIT" -- "skills/$SKILL" LICENSE
mkdir -p "$(dirname "$DEST")"
cp "$t/LICENSE" "$t/skills/$SKILL/LICENSE"
mv "$t/skills/$SKILL" "$DEST"
python3 "$DEST/scripts/styles.py" show 391 >/dev/null
echo "Installed: $DEST"
