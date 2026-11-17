#!/usr/bin/env python3
"""Importa o master vetorial ajustado à mão (Inkscape) e grava assets/brand/vector/mcm-partes.json.

A geometria passa a vir do SVG aprovado — não mais da vetorização do PNG. Cores e gradientes do
arquivo de origem são ignorados: o kit aplica a paleta oficial por papel (letra, cobre, mecha…).

    python3 scripts/importar_master_svg.py [assets/brand/source/mcm-master-ajustado.svg]

Mapeamento (ids do arquivo de origem → peças do kit):
    path68 → mecha-1 (fio claro)      path69 → mecha-2 (fio escuro)
    path70 → m1, m2, m2-haste         path75 → c (com a ponta que sobe)
    path80 → estrela superior         path94 → estrela inferior
    path93 → filete esquerdo          path92 → filete direito
    text81 → “Meu” e “Mais”           path1  → “Cabelo”
"""
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTE = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "assets/brand/source/mcm-master-ajustado.svg"
SAIDA = ROOT / "assets/brand/vector/mcm-partes.json"
NS = "{http://www.w3.org/2000/svg}"

TOKEN = re.compile(r"[MmLlHhVvCcSsQqZz]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
ARGS = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "Z": 0}


def subpaths(d):
    """Converte um atributo d em subpaths absolutos: listas de ('M'|'L'|'C', pontos)."""
    toks = TOKEN.findall(d)
    i, cmd = 0, None
    x = y = sx = sy = 0.0
    last_c2 = None  # 2º ponto de controle (para S)
    out, cur = [], None
    while i < len(toks):
        if re.fullmatch(r"[A-Za-z]", toks[i]):
            cmd = toks[i]
            i += 1
            if cmd in "Zz":
                if cur:
                    cur.append(("Z", []))
                    out.append(cur)
                    cur = None
                x, y = sx, sy
                last_c2 = None
                continue
        n = ARGS[cmd.upper()]
        v = [float(t) for t in toks[i:i + n]]
        i += n
        rel = cmd.islower()
        up = cmd.upper()
        if up == "M":
            if cur:
                out.append(cur)
            x, y = (x + v[0], y + v[1]) if rel else (v[0], v[1])
            sx, sy = x, y
            cur = [("M", [(x, y)])]
            cmd = "l" if rel else "L"  # pares seguintes são linhas
            last_c2 = None
        elif up in "LHV":
            if up == "L":
                nx, ny = (x + v[0], y + v[1]) if rel else (v[0], v[1])
            elif up == "H":
                nx, ny = (x + v[0] if rel else v[0]), y
            else:
                nx, ny = x, (y + v[0] if rel else v[0])
            cur.append(("L", [(nx, ny)]))
            x, y = nx, ny
            last_c2 = None
        elif up == "C":
            p = [(x + v[k], y + v[k + 1]) if rel else (v[k], v[k + 1]) for k in (0, 2, 4)]
            cur.append(("C", p))
            last_c2 = p[1]
            x, y = p[2]
        elif up == "S":
            c1 = (2 * x - last_c2[0], 2 * y - last_c2[1]) if last_c2 else (x, y)
            p = [(x + v[k], y + v[k + 1]) if rel else (v[k], v[k + 1]) for k in (0, 2)]
            cur.append(("C", [c1, p[0], p[1]]))
            last_c2 = p[0]
            x, y = p[1]
        elif up == "Q":
            q, e = [(x + v[k], y + v[k + 1]) if rel else (v[k], v[k + 1]) for k in (0, 2)]
            c1 = (x + 2 / 3 * (q[0] - x), y + 2 / 3 * (q[1] - y))
            c2 = (e[0] + 2 / 3 * (q[0] - e[0]), e[1] + 2 / 3 * (q[1] - e[1]))
            cur.append(("C", [c1, c2, e]))
            last_c2 = None
            x, y = e
    if cur:
        out.append(cur)
    return out


def fmt(sp_list):
    f = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")
    partes = []
    for sp in sp_list:
        for c, pts in sp:
            partes.append(c + " ".join(f"{f(px)} {f(py)}" for px, py in pts))
    return "".join(partes)


def caixa(sp_list):
    pts = [p for sp in sp_list for _, ps in sp for p in ps]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def main():
    raiz = ET.parse(FONTE).getroot()
    paths = {el.get("id"): el for el in raiz.iter(f"{NS}path")}
    for el in raiz.iter(f"{NS}path"):
        if el.get("transform"):
            sys.exit(f"{el.get('id')}: transform não suportado — aplique (Inkscape: Objeto → Transformar → aplicar)")
    sp = {k: subpaths(paths[k].get("d")) for k in ("path68", "path69", "path70", "path75", "path80", "path94", "path92", "path93", "text81", "path1")}

    # Ms: três subpaths (M esquerdo, M direito, trecho da haste dentro do bojo do C).
    ms = sorted(sp["path70"], key=lambda s: caixa([s])[0])
    m1, haste, m2 = ms[0], ms[1], ms[2]
    if caixa([haste])[2] - caixa([haste])[0] > 60:  # haste é o trecho estreito
        m1, m2, haste = ms[0], ms[2], ms[1]

    # Wordmark: “Meu” e “Mais” num só path; separa por x (M de cada palavra à parte: unidade X do manual).
    wm = sp["text81"]
    meio = (caixa(sp["path1"])[0] + caixa(sp["path1"])[2]) / 2
    meu = [s for s in wm if caixa([s])[0] < meio]
    mais = [s for s in wm if caixa([s])[0] >= meio]
    m_meu = min(meu, key=lambda s: caixa([s])[0])
    m_mais = min(mais, key=lambda s: caixa([s])[0])

    pecas = {
        "m1": fmt([m1]), "m2": fmt([m2]), "m2-haste": fmt([haste]),
        "c": fmt(sp["path75"]),
        "mecha-1": fmt(sp["path68"]), "mecha-2": fmt(sp["path69"]),
        "wm-meu-00-M": fmt([m_meu]), "wm-meu-01-eu": fmt([s for s in meu if s is not m_meu]),
        "wm-cabelo-02-Cabelo": fmt(sp["path1"]),
        "wm-mais-03-M": fmt([m_mais]), "wm-mais-04-ais": fmt([s for s in mais if s is not m_mais]),
    }

    def estrela(k):
        x0, y0, x1, y1 = caixa(sp[k])
        return {"d": fmt(sp[k]), "cx": round((x0 + x1) / 2, 2), "cy": round((y0 + y1) / 2, 2), "rx": round((x1 - x0) / 2, 2), "ry": round((y1 - y0) / 2, 2)}

    def filete(k, lado):
        x0, y0, x1, y1 = caixa(sp[k])
        return {"x0": round(x0, 2), "x1": round(x1, 2), "y": round((y0 + y1) / 2, 2), "espessura": round(y1 - y0, 2), "lado_grosso": lado, "d": fmt(sp[k])}

    dados = {
        "fonte": str(FONTE.relative_to(ROOT)) if FONTE.is_relative_to(ROOT) else str(FONTE),
        "sha256_fonte": hashlib.sha256(FONTE.read_bytes()).hexdigest(),
        "unidade": "px da referência 1254×1254 (mesmo sistema de coordenadas do master)",
        "metodo": {"origem": "master SVG ajustado à mão no Inkscape (curvas aprovadas)", "importacao": "scripts/importar_master_svg.py", "ordem": "mecha atrás das letras, como no master"},
        "estrelas": {"superior": estrela("path80"), "inferior": estrela("path94")},
        "filetes": {"esquerdo": filete("path93", "direita"), "direito": filete("path92", "esquerda")},
        "pecas": pecas,
    }
    SAIDA.write_text(json.dumps(dados, ensure_ascii=False, indent=1) + "\n")
    print(f"{SAIDA.relative_to(ROOT)}: {len(pecas)} peças de {FONTE.name}")


if __name__ == "__main__":
    main()
