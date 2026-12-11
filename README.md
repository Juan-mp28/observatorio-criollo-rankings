# Observatorio Criollo · Rankings Fedequinas

Copias semanales exactas (leídas del HTML con código, sin resumir) de:
- Ranking Títulos Especiales 2026 — https://fedequinas.org/ranking-titulos-especiales-2026/
- Ranking Participación Nacional 2027 — https://fedequinas.org/ranking-participacion-nal-2027/

`scripts/semanal.sh` descarga, guarda `snapshots/AAAA-MM-DD.json` (fecha de corte) y compara con el anterior.
En Participación Nacional, las filas sin número son pases directos.

`scripts/eventos.py [días]` lista las ferias del calendario de Fedequinas en los próximos días (por defecto 21).
Calendario anual en PDF: https://fedequinas.org/wp-content/uploads/2026/11/CALENDARIO-EXPOSICIONES-EQUINAS-2027.pdf
