#!/usr/bin/env bash
# Install the vendored SkillSpector scanner into its own isolated venv so its
# heavy LangGraph/LangChain dependency tree never enters the Odysseus env.
# Run once:  bash scripts/setup_skillspector.sh
set -euo pipefail

DIR="$(cd "$(dirname "$0")/.." && pwd)/integrations/skillspector"
VENV="$DIR/.venv"

if [ ! -d "$DIR" ]; then
  echo "SkillSpector not found at $DIR. Clone it into integrations/skillspector first." >&2
  exit 1
fi

PYBIN="${PYTHON:-python3}"
command -v "$PYBIN" >/dev/null 2>&1 || PYBIN="python"

echo "Creating isolated venv at $VENV ..."
"$PYBIN" -m venv "$VENV"

# venv layout differs between POSIX (bin) and Git-Bash-on-Windows (Scripts)
if [ -f "$VENV/bin/python" ]; then
  PY="$VENV/bin/python"
else
  PY="$VENV/Scripts/python.exe"
fi

echo "Upgrading pip ..."
"$PY" -m pip install --upgrade pip

echo "Installing skillspector (editable) ..."
"$PY" -m pip install -e "$DIR"

echo "Verifying ..."
"$PY" -m skillspector.cli --version

echo
echo "Done. SkillSpector is installed in its own venv."
echo "Odysseus will auto-detect it via services/security/skillspector_service.py."
