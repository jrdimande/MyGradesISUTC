#!/usr/bin/env bash
set -euo pipefail

python3 -m pip install -r requirements-build.txt
python3 -m PyInstaller --noconfirm --clean MyGradesISUTC.spec
printf 'Build concluído: %s\n' "$PWD/dist/MyGradesISUTC"
