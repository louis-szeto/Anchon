#!/usr/bin/env bash
set -euo pipefail

ARCHON_HOME="${ARCHON_HOME:-$HOME/.archon}"
ARCHON_REPO="${ARCHON_REPO:-}"
BIN_DIR="${HOME}/.local/bin"

mkdir -p "$ARCHON_HOME" "$BIN_DIR"

SCRIPT_PATH="${BASH_SOURCE[0]:-}"
if [ -n "$SCRIPT_PATH" ] && [ -f "$SCRIPT_PATH" ]; then
  SRC_DIR="$(cd "$(dirname "$SCRIPT_PATH")" && pwd)"
  if [ "$SRC_DIR" != "$ARCHON_HOME" ]; then
    # Clear replaced skill/command/playbook trees so upgrades (e.g. 13 -> 6 skills) never leave stale files.
    rm -rf "$ARCHON_HOME/skills" "$ARCHON_HOME/commands" "$ARCHON_HOME/playbooks"
    cp -R "$SRC_DIR"/. "$ARCHON_HOME"/
  fi
elif [ -n "$ARCHON_REPO" ]; then
  if [ -d "$ARCHON_HOME/.git" ]; then
    git -C "$ARCHON_HOME" pull --ff-only
  else
    rm -rf "$ARCHON_HOME"
    git clone --depth 1 "$ARCHON_REPO" "$ARCHON_HOME"
  fi
else
  echo "[archon] Set ARCHON_REPO=https://github.com/<you>/archon.git when piping via curl, or run ./install.sh from a cloned/unzipped directory." >&2
  exit 1
fi

chmod +x "$ARCHON_HOME/archon" "$ARCHON_HOME/install.sh" "$ARCHON_HOME"/hooks/scripts/*.sh "$ARCHON_HOME"/scripts/*.py
ln -sfn "$ARCHON_HOME/archon" "$BIN_DIR/archon"

for rc in "$HOME/.zshrc" "$HOME/.bashrc"; do
  if [ -f "$rc" ] && ! grep -q 'HOME/.local/bin' "$rc"; then
    printf '\nexport PATH="$HOME/.local/bin:$PATH"\n' >> "$rc"
  fi
done

echo "[archon] Installed to ${ARCHON_HOME} and linked ${BIN_DIR}/archon."
echo "[archon] Inside any project directory, run:"
echo "  archon on --mode brownfield   # half-finished giant SaaS (diff-only ratchet)"
echo "  archon on --mode greenfield   # new SaaS from scratch (strict full-repo gates)"
