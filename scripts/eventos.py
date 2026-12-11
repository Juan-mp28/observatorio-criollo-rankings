#!/usr/bin/env python3
"""Próximos eventos del calendario de Fedequinas (API de The Events Calendar).
Uso: python3 eventos.py [días=21]"""
import sys, json, html, datetime, urllib.request
dias=int(sys.argv[1]) if len(sys.argv)>1 else 21
hoy=datetime.date.today(); fin=hoy+datetime.timedelta(days=dias)
url=f"https://fedequinas.org/wp-json/tribe/events/v1/events?start_date={hoy}&end_date={fin}&per_page=50"
d=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"}),timeout=60))
print(f"Eventos Fedequinas {hoy} → {fin}: {d.get('total',0)}")
for e in d.get("events",[]):
    cat=", ".join(c["name"] for c in e.get("categories",[])) or "-"
    print(f"{e['start_date'][:10]} a {e['end_date'][:10]} · {cat} · {html.unescape(e['title'])}")
