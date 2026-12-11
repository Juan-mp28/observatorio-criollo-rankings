#!/usr/bin/env python3
"""Compara dos JSON de fq_rankings.py y resume movimientos (datos exactos, sin modelo).
Uso: python3 fq_compare.py ANTERIOR.json ACTUAL.json"""
import sys, json

def num(x):
    try: return float(x.replace(".","").replace(",","."))
    except: return None

def fmt(x):
    if x is None: return "?"
    s=f"{x:,.1f}".replace(",","X").replace(".",",").replace("X",".")
    return s[:-2] if s.endswith(",0") else s

def index(tab, page):
    """Devuelve {nombre: (puesto, puntos, pase_directo)} según el formato de la página."""
    out={}
    for r in tab["filas"][1:]:
        if len(r)<3: continue
        if page.startswith("participacion"):
            pos=r[0].strip(); name=r[1]; pts=num(r[3]) if len(r)>3 else None
            pd=(not pos) or "DIRECTO" in (r[-1] or "").upper()
            out[name]=(int(pos) if pos.isdigit() else None, pts, pd)
        else:
            pos=r[0].strip(); name=r[1].replace("Total ","",1).strip(); pts=num(r[2])
            if pos.isdigit(): out[name]=(int(pos), pts, False)
    return out

def tables(d, page):
    seen={}
    for t in d[page]["tablas"]:
        k=t["titulo"]; n=seen.get(k,0); seen[k]=n+1
        yield (k if n==0 else f"{k} #{n+1}"), t

a=json.load(open(sys.argv[1])); b=json.load(open(sys.argv[2]))
for page in b:
    if page not in a: print(f"== {page}: sin snapshot anterior"); continue
    print(f"== {page} · corte anterior {a[page]['corte']} → actual {b[page]['corte']}")
    if a[page]["corte"]==b[page]["corte"]: print("   Sin cambios de corte."); continue
    old=dict(tables(a,page))
    for k,t in tables(b,page):
        if k not in old: print(f"-- {k}: tabla NUEVA"); continue
        A=index(old[k],page); B=index(t,page); lines=[]
        top = 16 if page.startswith("participacion") else 5
        for n,(pos,pts,pd) in B.items():
            p0=A.get(n)
            if pd:
                if not p0 or not p0[2]: lines.append(f"  + {n}: ahora PASE DIRECTO ({fmt(pts)} pts)")
                continue
            if pos is None or pos>top: continue
            if not p0 or p0[0] is None or p0[0]>top:
                lines.append(f"  ↑ ENTRA {n}: puesto {pos}, {fmt(pts)} pts" + (f" (antes {p0[0]})" if p0 and p0[0] else ""))
            elif p0[0]!=pos or p0[1]!=pts:
                lines.append(f"  {'↑' if pos<p0[0] else '↓' if pos>p0[0] else '='} {n}: {p0[0]}→{pos}, {fmt(p0[1])}→{fmt(pts)} pts")
        for n,(pos,pts,pd) in A.items():
            if not pd and pos and pos<=top:
                q=B.get(n)
                if not q or q[0] is None and not q[2] or (q[0] and q[0]>top):
                    lines.append(f"  ✗ SALE {n} (era {pos})" + (f", ahora {q[0]}" if q and q[0] else ""))
        if lines: print(f"-- {k}"); print("\n".join(lines))
