#!/usr/bin/env bash
set -euo pipefail

show_help() {
  cat <<'USAGE'
Nutzung: bash scripts/bootstrap_and_run.sh "Name" Alter Geschlecht Größe_cm Gewicht_kg Ziel Trainingstage [zusätzliche CLI-Argumente]

Beispiel:
  bash scripts/bootstrap_and_run.sh "Alex" 28 male 180 82 bulk 5 --experience intermediate
USAGE
}

if [[ $# -lt 7 ]]; then
  echo "[ai-coach] Fehler: Zu wenige Argumente übergeben." >&2
  show_help
  exit 1
fi

PYTHON_BIN=${PYTHON_BIN:-python3}
VENV_DIR=${VENV_DIR:-.venv}

if [[ ! -d "$VENV_DIR" ]]; then
  echo "[ai-coach] Erstelle virtuelle Umgebung im Ordner $VENV_DIR"
  "$PYTHON_BIN" -m venv "$VENV_DIR"
fi

# shellcheck disable=SC1090
source "$VENV_DIR"/bin/activate
pip install --upgrade pip >/dev/null
pip install -e . >/dev/null

echo "[ai-coach] Starte Coach mit übergebenen Argumenten..."
ai-coach "$@"
