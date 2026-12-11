#!/usr/bin/env python3
"""Descarga y parsea los rankings de Fedequinas a JSON exacto (sin modelo).
Uso: python3 fq_rankings.py SALIDA.json [archivo.html ...]
Sin html: descarga las dos páginas."""
import sys, json, re, html, urllib.request
from html.parser import HTMLParser

URLS = {
 "participacion_nal_2027": "https://fedequinas.org/ranking-participacion-nal-2027/",
 "titulos_especiales_2026": "https://fedequinas.org/ranking-titulos-especiales-2026/",
}

def clean(t):
    return re.sub(r"\s+", " ", html.unescape(t).replace("\xa0", " ")).strip()

class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.tables=[]; s.last_heading=""; s.in_h=False; s.hbuf=""
        s.tbl=None; s.row=None; s.cell=None
    def handle_starttag(s, tag, a):
        if tag in ("h1","h2","h3","h4","h5") and s.tbl is None: s.in_h=True; s.hbuf=""
        elif tag=="table": s.tbl={"heading": clean(s.last_heading), "rows": []}
        elif tag=="tr" and s.tbl is not None: s.row=[]
        elif tag in ("td","th") and s.row is not None: s.cell=""
        elif tag=="br" and s.cell is not None: s.cell+=" "
    def handle_endtag(s, tag):
        if tag in ("h1","h2","h3","h4","h5") and s.in_h:
            s.in_h=False
            if clean(s.hbuf): s.last_heading=s.hbuf
        elif tag in ("td","th") and s.cell is not None: s.row.append(clean(s.cell)); s.cell=None
        elif tag=="tr" and s.row is not None:
            if any(s.row): s.tbl["rows"].append(s.row)
            s.row=None
        elif tag=="table" and s.tbl is not None: s.tables.append(s.tbl); s.tbl=None
    def handle_data(s, d):
        if s.cell is not None: s.cell+=d
        elif s.in_h: s.hbuf+=d

def parse(text):
    p=P(); p.feed(text)
    plain=clean(re.sub(r"<[^>]+>"," ",text))
    m=re.search(r"CORTE\s*\((\d{2}/\d{2}/\d{4})\)", plain) or re.search(r"(?i)actualizado al (\d{1,2} \w+ \d{4})", plain)
    out=[]
    for t in p.tables:
        rows=t["rows"]; title=t["heading"]
        if rows and len([c for c in rows[0] if c])==1:   # titulo dentro de la tabla (Títulos Especiales)
            title=rows[0][0] if not rows[0][0].isdigit() else title; rows=rows[1:]
        out.append({"titulo": title, "filas": rows})
    return {"corte": m.group(1) if m else None, "tablas": out}

def fetch(u):
    req=urllib.request.Request(u, headers={"User-Agent":"Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=60).read().decode("utf-8","replace")

if __name__=="__main__":
    res={}
    if len(sys.argv)>2:
        for f in sys.argv[2:]: res["participacion_nal_2027" if "participacion" in f else "titulos_especiales_2026"]=parse(open(f,encoding="utf-8").read())
    else:
        for k,u in URLS.items(): res[k]=parse(fetch(u)); res[k]["url"]=u
    json.dump(res, open(sys.argv[1],"w",encoding="utf-8"), ensure_ascii=False, indent=1)
    for k,v in res.items(): print(k, "corte", v["corte"], "tablas", len(v["tablas"]))
