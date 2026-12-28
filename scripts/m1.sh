#!/usr/bin/env bash
# Requer a instalação separada das ferramentas e uma saída M0 local.
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
out=${1:?informe o diretório .local/m0.XXXXXXXX criado por analyze.sh}
py=.local/m1/venv/bin/python
test -x "$py"
test -f "$out/metadata.json"
sha256sum -c research/checksums.sha256
sha256sum -c research/analysis.sha256
"$py" scripts/structure.py "$out"
"$py" scripts/catalog.py
"$py" scripts/bundles.py
"$py" scripts/content.py
"$py" scripts/bootstrap.py
