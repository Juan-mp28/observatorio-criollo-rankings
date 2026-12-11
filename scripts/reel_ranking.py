#!/usr/bin/env python3
"""Reel 1080x1920 "cómo se movió el ranking" entre dos snapshots (datos exactos de fq_rankings.py).
Uso:
  python3 reel_ranking.py ANTES.json DESPUES.json SALIDA.mp4 [--evento "Copa Costa Norte"] [--n 3] [--cats "TITULO1|TITULO2"]
  python3 reel_ranking.py --demo SALIDA.mp4      (nombres y puntos ficticios, con marca de agua)
Elige solo Títulos Especiales. Sin --cats, toma las N tablas con más movimiento en el top 5.
Requiere Node + playwright (Chromium) y ffmpeg. Sin audio: el audio se agrega en Instagram."""
import sys, json, re, argparse, subprocess, tempfile, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))

PAGE = "titulos_especiales_2026"
FPS = 30
HERE = pathlib.Path(__file__).resolve().parent.parent / "reel" / "plantilla.html"

def num(x):
    try: return float(x.replace(".", "").replace(",", "."))
    except Exception: return None

def idx(tab):
    out = {}
    for r in tab["filas"][1:]:
        if len(r) < 3 or not r[0].strip().isdigit(): continue
        out[r[1].replace("Total ", "", 1).strip()] = (int(r[0]), num(r[2]))
    return out

def tablas(d):
    seen = {}
    for t in d[PAGE]["tablas"]:
        k = t["titulo"]; n = seen.get(k, 0); seen[k] = n + 1
        if k.startswith("REPRODUCTORES"): continue   # no son puntos
        yield (k if n == 0 else f"{k} #{n+1}"), t

def corto(t):
    t = t.title()
    for a, b in [("Colombianos", ""), ("Colombiana", ""), ("Colombiano", ""), (" Del Año", " del año"),
                 ("Trote Y Galope", "Trote y Galope"), ("Trocha Y Galope", "Trocha y Galope"), (" De ", " de "), (" En ", " en ")]:
        t = t.replace(a, b)
    return re.sub(r"\s+", " ", t).strip()

def escena(titulo, A, B, top=5):
    nombres = [n for n, (p, _) in sorted(B.items(), key=lambda x: x[1][0]) if p <= top]
    salen = [n for n, (p, _) in A.items() if p <= top and n not in nombres]
    filas = []
    for n in nombres + salen:
        a = A.get(n); b = B.get(n)
        filas.append({"nombre": n,
                      "p0": a[0] if a and a[0] <= top else None, "v0": a[1] if a else None,
                      "p1": b[0] if b and b[0] <= top else None, "v1": b[1] if b else None})
    mov = sum(abs((f["v1"] or 0) - (f["v0"] or 0)) for f in filas if f["p1"]) + 50 * sum(1 for f in filas if f["p0"] != f["p1"])
    return {"titulo": corto(titulo), "filas": filas, "mov": mov}

def demo():
    nm = ["EJEMPLAR A", "EJEMPLAR B", "EJEMPLAR C", "EJEMPLAR D", "EJEMPLAR E", "EJEMPLAR F"]
    def sc(t, v0, v1):
        f = []
        r0 = sorted(range(6), key=lambda i: -v0[i]); r1 = sorted(range(6), key=lambda i: -v1[i])
        for i in range(6):
            p0 = r0.index(i) + 1; p1 = r1.index(i) + 1
            f.append({"nombre": nm[i], "p0": p0 if p0 <= 5 else None, "v0": v0[i], "p1": p1 if p1 <= 5 else None, "v1": v1[i]})
        return {"titulo": t, "filas": [x for x in f if x["p0"] or x["p1"]]}
    return {"evento": "Copa Costa Norte", "antes": "4 dic.", "despues": "XX dic.", "demo": True,
            "escenas": [sc("Categoría de ejemplo 1", [412, 300, 280, 250, 230, 200], [412, 380, 280, 250, 230, 300]),
                        sc("Categoría de ejemplo 2", [520, 430, 380, 270, 250, 240], [560, 430, 470, 270, 250, 240])]}

def render(data, out):
    dur = 2.5 + 5.0 * len(data["escenas"]) + 3.0
    with tempfile.TemporaryDirectory() as tmp:
        json.dump(data, open(f"{tmp}/data.json", "w"), ensure_ascii=False)
        subprocess.run(["node", str(HERE.parent / "render.js"), f"{tmp}/data.json", tmp, str(FPS), str(dur)], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/f%05d.png",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", out], check=True)
    print(f"OK {out} · {dur:.1f} s · {len(data['escenas'])} categorías")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("args", nargs="+"); ap.add_argument("--demo", action="store_true")
    ap.add_argument("--evento", default="Copa Costa Norte"); ap.add_argument("--n", type=int, default=3); ap.add_argument("--cats", default="")
    a = ap.parse_args()
    if a.demo: render(demo(), a.args[0]); sys.exit()
    A = json.load(open(a.args[0])); B = json.load(open(a.args[1]))
    if A[PAGE]["corte"] == B[PAGE]["corte"]: sys.exit(f"Mismo corte ({B[PAGE]['corte']}): no hay movimiento que mostrar.")
    old = dict(tablas(A))
    sc = [escena(k, idx(old[k]), idx(t)) for k, t in tablas(B) if k in old]
    if a.cats: want = a.cats.split("|"); sc = [s for s in sc if any(w.lower() in s["titulo"].lower() for w in want)]
    else: sc = sorted([s for s in sc if s["mov"] > 0], key=lambda s: -s["mov"])[:a.n]
    for s in sc: print("-", s["titulo"], "· movimiento", s["mov"])
    f = lambda c: c.replace("/12/2026", " dic.").lstrip("0")
    render({"evento": a.evento, "antes": f(A[PAGE]["corte"]), "despues": f(B[PAGE]["corte"]), "escenas": sc}, a.args[2])
