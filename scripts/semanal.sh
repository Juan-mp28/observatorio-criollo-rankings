#!/usr/bin/env bash
# Descarga los rankings, guarda el snapshot por fecha de corte y compara con el anterior.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/fq_rankings.py /tmp/actual.json
CORTE=$(python3 -c "import json,re,datetime;d=json.load(open('/tmp/actual.json'));c=d['titulos_especiales_2026']['corte'];print(datetime.datetime.strptime(c,'%d/%m/%Y').strftime('%Y-%m-%d') if c else 'sin-corte')")
PREV=$(ls snapshots/*.json | grep -v "snapshots/$CORTE.json" | sort | tail -1 || true)
if [ ! -f "snapshots/$CORTE.json" ]; then cp /tmp/actual.json "snapshots/$CORTE.json"; echo "NUEVO SNAPSHOT: $CORTE"; else echo "Corte sin cambios: $CORTE"; fi
[ -n "$PREV" ] && python3 scripts/fq_compare.py "$PREV" /tmp/actual.json || echo "Sin snapshot anterior para comparar."
