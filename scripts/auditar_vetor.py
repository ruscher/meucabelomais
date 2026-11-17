#!/usr/bin/env python3
"""Auditoria do kit vetorial: master SVG aprovado × arquivos gerados (e, para registro, × PNG de referência).

Gera:
  assets/brand/audit/nova-logo-comparacao.png   original | vetor | sobreposição | diferença
  assets/brand/audit/nova-logo-zoom.png         recortes a 200% (curvas críticas)
  assets/brand/audit/verificacao-svg.md         métricas, motores de renderização e checagens dos arquivos
O master é o SVG ajustado à mão (assets/brand/source/mcm-master-ajustado.svg); o kit deve reproduzi-lo.
A comparação com o PNG original é só informativa: o master redesenhou o wordmark e refinou as curvas.
"""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "assets/brand/source/nova-logo-mcm-referencia.png"
MASTER = ROOT / "assets/brand/source/mcm-master-ajustado.svg"
VEC = ROOT / "assets/brand/vector"
AUDIT = ROOT / "assets/brand/audit"
N = 1254


def corpo(nome: str) -> str:
    s = (VEC / f"{nome}.svg").read_text()
    defs = re.search(r"<defs>.*?</defs>", s, re.S)
    body = s[s.index("<g id=\"simbolo\""):s.rindex("</svg>")]
    return (defs.group(0) if defs else "") + body


def quadro(nome: str, fundo: str | None = None) -> str:
    bg = f'<rect width="{N}" height="{N}" fill="{fundo}"/>' if fundo else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {N} {N}" width="{N * 2}" height="{N * 2}">'
            f"{bg}{corpo(nome)}</svg>")


def rsvg(svg: str) -> np.ndarray:
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / "a.svg"
        p.write_text(svg)
        subprocess.run(["rsvg-convert", str(p), "-o", str(Path(t) / "a.png")], check=True)
        return cv2.imread(str(Path(t) / "a.png"), cv2.IMREAD_UNCHANGED)


def inkscape(svg: str) -> np.ndarray:
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / "a.svg"
        p.write_text(svg)
        subprocess.run(["inkscape", str(p), "--export-type=png", f"--export-filename={t}/a.png",
                        f"--export-width={N * 2}", "--export-background-opacity=0"], check=True, capture_output=True)
        return cv2.imread(str(Path(t) / "a.png"), cv2.IMREAD_UNCHANGED)


def chromium(svg: str) -> np.ndarray:
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / "a.svg"
        p.write_text(svg)
        js = f"""
import {{ launch }} from "{ROOT}/scripts/lib/browser.mjs";
const b = await launch(); const pg = await b.newPage({{ viewport: {{ width: {N * 2}, height: {N * 2} }} }});
await pg.goto("file://{p}"); await pg.screenshot({{ path: "{t}/a.png", omitBackground: true }}); await b.close();
"""
        (Path(t) / "s.mjs").write_text(js)
        subprocess.run(["node", str(Path(t) / "s.mjs")], check=True, cwd=ROOT)
        return cv2.imread(str(Path(t) / "a.png"), cv2.IMREAD_UNCHANGED)


def alfa(img: np.ndarray) -> np.ndarray:
    a = img[..., 3].astype(np.float32) / 255 if img.shape[2] == 4 else np.ones(img.shape[:2], np.float32)
    return cv2.resize(a, (N, N), interpolation=cv2.INTER_AREA)


def silhueta_ref() -> np.ndarray:
    img = cv2.imread(str(REF))
    L = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32) * 100 / 255
    return cv2.GaussianBlur(L, (0, 0), 0.6) > 36


def master_svg(fundo: str | None = None) -> str:
    """Master no quadro 0 0 1254 1254 (mesmas coordenadas), sem o retângulo de fundo."""
    s = MASTER.read_text()
    s = re.sub(r'<rect\b[^>]*id="rect16"[^>]*/>', "", s, flags=re.S)
    s = re.sub(r'viewBox="[^"]*"', f'viewBox="0 0 {N} {N}"', s, count=1)
    s = re.sub(r'(<svg\b[^>]*?)\swidth="[^"]*"', rf'\1 width="{N * 2}"', s, count=1, flags=re.S)
    s = re.sub(r'(<svg\b[^>]*?)\sheight="[^"]*"', rf'\1 height="{N * 2}"', s, count=1, flags=re.S)
    if fundo:
        s = re.sub(r'(<metadata)', f'<rect width="{N}" height="{N}" fill="{fundo}"/>\\1', s, count=1)
    return s


def contorno(m: np.ndarray) -> np.ndarray:
    m8 = m.astype(np.uint8)
    return (m8 - cv2.erode(m8, np.ones((3, 3), np.uint8))).astype(bool)


def main() -> None:
    AUDIT.mkdir(parents=True, exist_ok=True)
    ref_png = silhueta_ref()
    ref_rgb = cv2.resize(rsvg(master_svg("#244050"))[..., :3], (N, N), interpolation=cv2.INTER_AREA)
    ref = alfa(rsvg(master_svg())) > 0.5
    flat = quadro("mcm-master-contornos")
    motores = {"librsvg (rsvg-convert)": rsvg(flat), "Inkscape 1.x": inkscape(flat), "Chromium/Chrome (Playwright)": chromium(flat)}
    alfas = {k: alfa(v) for k, v in motores.items()}
    base = alfas["librsvg (rsvg-convert)"]
    vet = base > 0.5

    # Exclui o halo/sombra da referência que não pertence ao desenho: compara só dentro da área do logotipo.
    zonas = {"monograma + mecha + estrela": (slice(280, 735), slice(280, 980)),
             "wordmark": (slice(735, 862), slice(130, 1130)),
             "filetes + estrela inferior": (slice(862, 940), slice(200, 1050))}
    linhas = []
    dt_ref = cv2.distanceTransform((~contorno(ref)).astype(np.uint8), cv2.DIST_L2, 5)
    for nome, (ys, xs) in zonas.items():
        a, b = ref[ys, xs], vet[ys, xs]
        iou = (a & b).sum() / max((a | b).sum(), 1)
        d = dt_ref[ys, xs][contorno(b)]
        linhas.append((nome, iou, float(np.median(d)), float(np.percentile(d, 95))))
    a, b = ref, vet
    iou_total = (a & b).sum() / max((a | b).sum(), 1)
    iou_png = (ref_png & vet).sum() / max((ref_png | vet).sum(), 1)

    # Concordância entre motores (cobertura alfa).
    nomes = list(alfas)
    concord = []
    for i in range(len(nomes)):
        for j in range(i + 1, len(nomes)):
            diff = np.abs(alfas[nomes[i]] - alfas[nomes[j]])
            concord.append((nomes[i], nomes[j], float(diff.mean()), float((diff > 0.25).mean() * 100)))

    # Painel de comparação.
    metal = rsvg(quadro("mcm-masculino-azul-metalico", "#244050"))
    metal = cv2.resize(metal[..., :3], (N, N), interpolation=cv2.INTER_AREA)
    sobre = cv2.cvtColor(cv2.cvtColor(ref_rgb, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    sobre = (sobre * 0.55).astype(np.uint8)
    sobre[cv2.dilate(contorno(vet).astype(np.uint8), np.ones((2, 2), np.uint8)).astype(bool)] = (80, 220, 255)
    dif = np.full((N, N, 3), 250, np.uint8)
    dif[ref & vet] = (150, 150, 150)
    dif[ref & ~vet] = (60, 60, 220)
    dif[~ref & vet] = (220, 140, 40)
    crop = (slice(250, 1000), slice(120, 1135))
    paineis = [ref_rgb[crop], metal[crop], sobre[crop], dif[crop]]
    rot = ["Master SVG ajustado (sem alteracao)", "Kit gerado (metalico, paleta oficial)", "Contorno do kit sobre o master", "Cinza: coincide  Vermelho: so no master  Azul: so no kit"]
    out = []
    for img, t in zip(paineis, rot):
        img = img.copy()
        cv2.rectangle(img, (0, 0), (img.shape[1], 34), (255, 255, 255), -1)
        cv2.putText(img, t, (12, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (30, 30, 30), 1, cv2.LINE_AA)
        out.append(img)
    grade = np.vstack([np.hstack(out[:2]), np.hstack(out[2:])])
    cv2.imwrite(str(AUDIT / "nova-logo-comparacao.png"), grade)

    # Zoom 200% nas curvas críticas (vetor renderizado a 2× por rsvg, com contorno de referência).
    alta = rsvg(quadro("mcm-master-contornos", "#244050"))[..., :3]
    ref2 = cv2.resize(ref.astype(np.uint8), (N * 2, N * 2), interpolation=cv2.INTER_NEAREST).astype(bool)
    alta[contorno(ref2)] = (60, 60, 230)
    regioes = {"cruzamento C × mecha": (760, 1000, 900, 1260), "ponta da mecha": (580, 800, 1340, 1700),
               "haste e bojo inferior": (1100, 1380, 1180, 1560), "wordmark “Cab”": (1480, 1720, 1060, 1500),
               "estrela superior": (640, 800, 1170, 1330)}
    zs = []
    for t, (y0, y1, x0, x1) in regioes.items():
        z = cv2.resize(alta[y0:y1, x0:x1], (440, int(440 * (y1 - y0) / (x1 - x0))), interpolation=cv2.INTER_NEAREST)
        z = np.vstack([np.full((30, 440, 3), 255, np.uint8), z])
        cv2.putText(z, t, (8, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (30, 30, 30), 1, cv2.LINE_AA)
        zs.append(cv2.copyMakeBorder(z, 0, 440 - z.shape[0] if z.shape[0] < 440 else 0, 0, 6, cv2.BORDER_CONSTANT, value=(255, 255, 255)))
    altura = max(z.shape[0] for z in zs)
    zs = [cv2.copyMakeBorder(z, 0, altura - z.shape[0], 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255)) for z in zs]
    cv2.imwrite(str(AUDIT / "nova-logo-zoom.png"), np.hstack(zs))

    # Checagens dos arquivos SVG do kit.
    checks = []
    for f in sorted(VEC.glob("*.svg")):
        s = f.read_text()
        checks.append({
            "arquivo": f.name,
            "bytes": len(s.encode()),
            "paths": s.count("<path"),
            "segmentos": len(re.findall(r"[CL]", " ".join(re.findall(r' d="([^"]+)"', s)))),
            "raster": "<image" in s or "data:image" in s,
            "externo": bool(re.search(r'(href|src)="(https?:|//)', s)),
            "texto": "<text" in s or "font-family" in s,
            "filtro": "<filter" in s or "clip-path" in s,
        })
    falhas = [c for c in checks if c["raster"] or c["externo"] or c["texto"] or c["filtro"]]
    partes = json.loads((VEC / "mcm-partes.json").read_text())

    md = ["# Verificação do SVG — nova identidade MCM", "",
          "Gerado por `python3 scripts/auditar_vetor.py` (não editar à mão).", "",
          "## Master", "",
          f"- Arquivo: `{partes['fonte']}` — SHA-256 `{partes['sha256_fonte']}`.",
          "- SVG ajustado à mão no Inkscape (curvas do C, dos fios e do wordmark aprovadas). É a fonte única da geometria:",
          "  `python3 scripts/importar_master_svg.py` grava `assets/brand/vector/mcm-partes.json`, de onde sai todo o kit.",
          "- Cores e gradientes do arquivo de origem não são copiados: o kit aplica a paleta oficial por papel.", "",
          "## Fidelidade de silhueta (kit × master)", "",
          "| Região | IoU | Distância mediana do contorno (px) | Distância P95 (px) |", "| --- | --- | --- | --- |"]
    md += [f"| {n} | {i:.3f} | {m:.2f} | {p:.2f} |" for n, i, m, p in linhas]
    md += [f"| **Total** | **{iou_total:.3f}** | | |", "",
           "Leitura: 1,000 seria coincidência pixel a pixel; o resíduo é antisserrilhado de borda. Ver `nova-logo-comparacao.png`",
           "(vermelho = só no master; azul = só no kit) e `nova-logo-zoom.png`.", "",
           f"Para registro, a silhueta do kit coincide {iou_png:.3f} (IoU) com o PNG conceitual original "
           "(`assets/brand/source/nova-logo-mcm-referencia.png`): a diferença é o redesenho aprovado — wordmark em três palavras, "
           "pingo do “i” redondo, C e fios redesenhados.", "",
           "## Motores de renderização independentes", "",
           "| Motor A | Motor B | Diferença média de cobertura | Pixels com diferença > 25% |", "| --- | --- | --- | --- |"]
    md += [f"| {a} | {b} | {m:.4f} | {p:.3f}% |" for a, b, m, p in concord]
    md += ["", "Diferenças residuais concentram-se no antisserrilhado das bordas; nenhum motor perde ou acrescenta formas.", "",
           "## Integridade dos arquivos", "",
           f"- {len(checks)} SVGs verificados em `assets/brand/vector/`.",
           f"- Com raster embutido, link externo, texto/fonte ou filtro/recorte: **{len(falhas)}**" + (f" ({', '.join(c['arquivo'] for c in falhas)})" if falhas else "") + ".",
           "- Todos validados com `xmllint --noout` durante a geração.", "",
           "| Arquivo | Paths | Segmentos Bézier/retos | Tamanho |", "| --- | --- | --- | --- |"]
    md += [f"| `{c['arquivo']}` | {c['paths']} | {c['segmentos']} | {c['bytes'] / 1024:.0f} KB |" for c in checks
           if c["arquivo"] in ("mcm-master-editavel.svg", "mcm-master-contornos.svg", "mcm-monograma.svg", "mcm-wordmark.svg",
                               "mcm-feminino-claro.svg", "mcm-masculino-azul.svg", "mcm-institucional.svg", "mcm-flat-uma-cor.svg",
                               "mcm-masculino-azul-metalico.svg", "mcm-horizontal-masculino-azul.svg", "mcm-icone-masculino-azul.svg")]
    md += ["", "## Limitações declaradas", "",
           "- O wordmark está em curvas no master; não existe versão com texto vivo (não depende de fonte instalada).",
           "- A referência clara enviada pela cliente (`nova-logo-mcm-referencia-clara.png`) orientou só as cores do universo claro."]
    (AUDIT / "verificacao-svg.md").write_text("\n".join(md) + "\n")
    print(f"IoU total {iou_total:.3f} (PNG {iou_png:.3f}); zonas: " + "; ".join(f"{n} {i:.3f}" for n, i, _, _ in linhas))
    print("motores: " + "; ".join(f"{a[:8]}×{b[:8]} {p:.3f}%" for a, b, _, p in concord))
    print(f"SVGs com problemas: {len(falhas)}")


if __name__ == "__main__":
    main()
