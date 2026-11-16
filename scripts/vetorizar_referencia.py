#!/usr/bin/env python3
"""Reconstrução vetorial da nova marca MCM a partir da referência raster.

Entrada : assets/brand/source/nova-logo-mcm-referencia.png (nunca é alterada)
Saída   : assets/brand/vector/mcm-partes.json  (paths Bézier por peça, em px da referência)
          assets/brand/audit/vetorizacao/*.png (máscaras intermediárias, não versionadas)

Método (semiautomático, reprodutível):
 1. Campo de luminância L* da referência, ampliado K× por interpolação bicúbica
    (o limiar passa a ter precisão de subpixel, sem "escadinha").
 2. Sementes em limiar alto (L* > 55): nesse nível os sulcos escuros entre a mecha,
    o C e os Ms separam cada peça. Cada componente é nomeado pela posição e pela cor.
 3. Silhueta em limiar baixo (L* > 36), sem o halo de brilho; cada pixel vai para a
    semente mais próxima. Entre peças vizinhas fica um sulco de ~1,6 px (como na arte).
 4. Suavização gaussiana leve, remoção de ruído e de furos espúrios.
 5. potrace (curvas Bézier otimizadas) por peça; coordenadas convertidas de volta
    para px da referência com duas casas.
 Estrelas e filetes NÃO são traçados: são construídos geometricamente por ajuste
 (scripts/vetorizar_referencia.py → ajustar_estrela / ajustar_filete), porque o
 traçado de formas tão finas herda o serrilhado do PNG.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets/brand/source/nova-logo-mcm-referencia.png"
OUT = ROOT / "assets/brand/vector/mcm-partes.json"
AUDIT = ROOT / "assets/brand/audit/vetorizacao"
K = 4                # fator de superamostragem
T_SEMENTE = 55.0     # L* (0–100)
T_SILHUETA = 36.0
SULCO = 0.8          # meia largura do sulco entre peças, em px da referência


def luminancia(img: np.ndarray) -> np.ndarray:
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    return lab[..., 0] * 100.0 / 255.0


def croma(img: np.ndarray) -> np.ndarray:
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    return np.hypot(lab[..., 1] - 128, lab[..., 2] - 128)


def ampliar(a: np.ndarray) -> np.ndarray:
    return cv2.resize(a, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC)


# ---------------------------------------------------------------- nomeação
def nomear(st, cen, cro_media) -> dict[int, str]:
    """Atribui um nome estável a cada semente (coordenadas em px da referência)."""
    nomes: dict[int, str] = {}
    letras = []
    for i in range(1, len(st)):
        x, y, w, h = (float(v) / K for v in st[i][:4])
        area = float(st[i][4]) / K / K
        cx, cy = cen[i][0] / K, cen[i][1] / K
        if area < 40:
            continue
        if 720 <= cy <= 860 and h < 130:
            letras.append((cx, i, h))
        elif cy > 860:
            continue  # filetes e estrela inferior: construídos geometricamente
        elif area < 1500 and cy < 400:
            continue  # estrela superior: construída geometricamente
        elif w < 60 and h > 80:
            nomes[i] = "m2-haste"
        elif cx < 480:
            nomes[i] = "m1"
        elif cx > 760 and w < 260:
            nomes[i] = "m2"
        elif cro_media[i] > 34:
            nomes[i] = "c"
        else:
            nomes[i] = "mecha"
    # Wordmark: ordem horizontal; o pingo do i (diamante) é a peça pequena e alta.
    letras.sort()
    seq = ["M", "e", "u", "C", "a", "b", "e", "l", "o", "M", "a", "i", "i-pingo", "s"]
    pingos = [t for t in letras if t[2] < 25]
    corpo = [t for t in letras if t[2] >= 25]
    if len(corpo) != 13 or len(pingos) != 1:
        sys.exit(f"wordmark: esperado 13 letras + 1 pingo, obtido {len(corpo)} + {len(pingos)}")
    ordem = corpo[:12] + pingos + corpo[12:]
    palavras = ["meu"] * 3 + ["cabelo"] * 6 + ["mais"] * 5
    for n, ((_, i, _), letra, palavra) in enumerate(zip(ordem, seq, palavras)):
        nomes[i] = f"wm-{palavra}-{n:02d}-{letra}"
    return nomes


# ---------------------------------------------------------------- potrace
NUM = re.compile(r"-?\d+(?:\.\d+)?")


def potrace_paths(mask: np.ndarray) -> str:
    """Traça uma máscara binária (já em K×) e devolve um path absoluto em px da referência."""
    h, w = mask.shape
    with tempfile.TemporaryDirectory() as tmp:
        pbm = Path(tmp) / "m.pbm"
        svg = Path(tmp) / "m.svg"
        cv2.imwrite(str(pbm), np.where(mask, 0, 255).astype(np.uint8))
        subprocess.run(["potrace", str(pbm), "-b", "svg", "-o", str(svg), "-t", "6", "-a", "1.15",
                        "-O", "0.35", "-u", "10", "--flat"], check=True)
        text = svg.read_text()
    m = re.search(r'scale\(([\d.]+),-([\d.]+)\)', text)
    sx = float(m.group(1)) if m else 0.1
    ds = re.findall(r'<path d="([^"]+)"', text)
    out = []
    for d in ds:
        out.append(converter(d, sx, h))
    return " ".join(out)


def converter(d: str, sx: float, h: int) -> str:
    """Path relativo do potrace (y para cima, unidade 1/10 px) → absoluto em px da referência."""
    toks = re.findall(r"[MmLlCcZz]|-?\d+(?:\.\d+)?", d)
    x = y = 0.0
    sx0 = sy0 = 0.0
    out: list[str] = []
    cmd = None
    i = 0
    P = lambda vx, vy: f"{vx * sx / K:.2f} {(h - vy * sx) / K:.2f}"  # noqa: E731
    # potrace usa translate(0,h) scale(s,-s): Y_svg = h - y*s
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t
            i += 1
            if cmd in "Zz":
                out.append("Z")
                x, y = sx0, sy0
            continue
        nums = lambda n: [float(v) for v in toks[i:i + n]]  # noqa: E731
        if cmd in "Mm":
            a, b = nums(2)
            i += 2
            x, y = (x + a, y + b) if cmd == "m" else (a, b)
            sx0, sy0 = x, y
            out.append("M" + P(x, y))
            cmd = "l" if cmd == "m" else "L"
        elif cmd in "Ll":
            a, b = nums(2)
            i += 2
            x, y = (x + a, y + b) if cmd == "l" else (a, b)
            out.append("L" + P(x, y))
        elif cmd in "Cc":
            v = nums(6)
            i += 6
            if cmd == "c":
                pts = [(x + v[0], y + v[1]), (x + v[2], y + v[3]), (x + v[4], y + v[5])]
            else:
                pts = [(v[0], v[1]), (v[2], v[3]), (v[4], v[5])]
            out.append("C" + " ".join(P(*p) for p in pts))
            x, y = pts[2]
        else:
            raise ValueError(f"comando inesperado {cmd}")
    return "".join(out)


# ---------------------------------------------------------------- geometria
def estrela_path(cx, cy, rx, ry, k) -> str:
    """Estrela de quatro pontas com lados côncavos (quadráticas convertidas em cúbicas)."""
    pts = [(cx, cy - ry), (cx + rx, cy), (cx, cy + ry), (cx - rx, cy)]
    d = f"M{pts[0][0]:.2f} {pts[0][1]:.2f}"
    for a, b in zip(pts, pts[1:] + pts[:1]):
        # ponto de controle puxado para o centro: k=0 → losango, k=1 → centro
        qx = (a[0] + b[0]) / 2 * (1 - k) + cx * k
        qy = (a[1] + b[1]) / 2 * (1 - k) + cy * k
        c1 = (a[0] + 2 / 3 * (qx - a[0]), a[1] + 2 / 3 * (qy - a[1]))
        c2 = (b[0] + 2 / 3 * (qx - b[0]), b[1] + 2 / 3 * (qy - b[1]))
        d += f"C{c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {b[0]:.2f} {b[1]:.2f}"
    return d + "Z"


def rasterizar(d: str, shape) -> np.ndarray:
    """Rasteriza um path simples (M/C/L/Z absolutos) em K× para medir sobreposição."""
    pts = []
    toks = re.findall(r"[MCLZ]|-?\d+(?:\.\d+)?", d)
    cur = None
    i = 0
    cmd = None
    while i < len(toks):
        t = toks[i]
        if t in "MCLZ":
            cmd = t
            i += 1
            continue
        if cmd == "M" or cmd == "L":
            cur = (float(toks[i]), float(toks[i + 1]))
            pts.append(cur)
            i += 2
        elif cmd == "C":
            c = [float(v) for v in toks[i:i + 6]]
            i += 6
            p0 = np.array(cur)
            p1, p2, p3 = np.array(c[0:2]), np.array(c[2:4]), np.array(c[4:6])
            for s in np.linspace(0, 1, 24)[1:]:
                p = (1 - s) ** 3 * p0 + 3 * (1 - s) ** 2 * s * p1 + 3 * (1 - s) * s * s * p2 + s ** 3 * p3
                pts.append(tuple(p))
            cur = tuple(p3)
    m = np.zeros(shape, np.uint8)
    cv2.fillPoly(m, [np.round(np.array(pts) * K).astype(np.int32)], 1)
    return m.astype(bool)


def ajustar_estrela(mask_full: np.ndarray, box) -> dict:
    """Ajusta centro, raios e concavidade por busca local maximizando IoU com a máscara."""
    x0, y0, x1, y1 = box
    sub = np.zeros_like(mask_full)
    sub[y0 * K:y1 * K, x0 * K:x1 * K] = mask_full[y0 * K:y1 * K, x0 * K:x1 * K]
    ys, xs = np.nonzero(sub)
    cx, cy = (xs.min() + xs.max()) / 2 / K, (ys.min() + ys.max()) / 2 / K
    rx, ry = (xs.max() - xs.min()) / 2 / K, (ys.max() - ys.min()) / 2 / K
    best = (-1.0, None)
    for k in np.linspace(0.35, 0.95, 25):
        d = estrela_path(cx, cy, rx, ry, k)
        r = rasterizar(d, sub.shape)
        iou = (r & sub).sum() / max((r | sub).sum(), 1)
        if iou > best[0]:
            best = (iou, k)
    iou, k = best
    return {"d": estrela_path(cx, cy, rx, ry, k), "cx": round(cx, 2), "cy": round(cy, 2),
            "rx": round(rx, 2), "ry": round(ry, 2), "concavidade": round(float(k), 3), "iou": round(float(iou), 3)}


def ajustar_filete(mask_full: np.ndarray, box) -> dict:
    """Filete afilado: mede a espessura por coluna e ajusta um fuso assimétrico (grosso junto à estrela)."""
    x0, y0, x1, y1 = box
    sub = mask_full[y0 * K:y1 * K, x0 * K:x1 * K]
    cols = np.nonzero(sub.any(axis=0))[0]
    a, b = cols.min(), cols.max()
    ys, _ = np.nonzero(sub)
    yc = y0 + float(np.median(ys)) / K
    thick = sub.sum(axis=0)[a:b + 1] / K
    xa, xb = x0 + a / K, x0 + b / K
    tmax = float(np.percentile(thick, 90)) * 0.62  # desconta o brilho/halo do relevo
    # posição do ponto mais grosso (fração do comprimento a partir da extremidade externa)
    lado_estrela = "direita" if xa < 600 else "esquerda"
    return {"x0": round(float(xa), 2), "x1": round(float(xb), 2), "y": round(yc, 2), "espessura": round(tmax, 2),
            "lado_grosso": lado_estrela}


def filete_path(f: dict) -> str:
    """Fuso afilado nas duas pontas, mais espesso a ~85% do comprimento (junto à estrela)."""
    x0, x1, y, t = f["x0"], f["x1"], f["y"], f["espessura"]
    L = x1 - x0
    h = t / 2
    sinal = 1 if f["lado_grosso"] == "direita" else -1
    ext, inn = (x0, x1) if sinal == 1 else (x1, x0)   # ponta externa → ponta junto à estrela
    g = inn - sinal * L * 0.15
    def lado(s):
        return (f"C{ext + sinal * L * 0.5:.2f} {y + s * h * 0.45:.2f} {g - sinal * L * 0.12:.2f} {y + s * h:.2f} {g:.2f} {y + s * h:.2f}"
                f"C{g + sinal * L * 0.07:.2f} {y + s * h:.2f} {inn - sinal * L * 0.03:.2f} {y + s * h * 0.3:.2f} {inn:.2f} {y:.2f}")
    volta = (f"C{inn - sinal * L * 0.03:.2f} {y + h * 0.3:.2f} {g + sinal * L * 0.07:.2f} {y + h:.2f} {g:.2f} {y + h:.2f}"
             f"C{g - sinal * L * 0.12:.2f} {y + h:.2f} {ext + sinal * L * 0.5:.2f} {y + h * 0.45:.2f} {ext:.2f} {y:.2f}")
    return f"M{ext:.2f} {y:.2f}" + lado(-1) + volta + "Z"


# ---------------------------------------------------------------- mecha e C
def faixa_geometrica(m: np.ndarray) -> np.ndarray:
    """Reconstrói um fio da mecha como faixa lisa: eixo central suavizado e largura contínua,
    afinando até zero nas pontas. Remove os sulcos irregulares do relevo da referência."""
    from scipy.ndimage import binary_fill_holes
    from scipy.signal import savgol_filter

    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (4 * K + 1, 4 * K + 1)))
    m = binary_fill_holes(m).astype(np.uint8)
    # mantém só o maior componente
    n, l, s, _ = cv2.connectedComponentsWithStats(m, 8)
    m = (l == 1 + int(np.argmax(s[1:, 4]))).astype(np.uint8)
    esq = cv2.ximgproc.thinning(m * 255) > 0
    pts = np.argwhere(esq)
    # grafo 8-vizinho do esqueleto → caminho mais longo (duas buscas em largura)
    idx = {tuple(p): k for k, p in enumerate(pts)}
    viz = [[idx[(y + dy, x + dx)] for dy in (-1, 0, 1) for dx in (-1, 0, 1)
            if (dy or dx) and (y + dy, x + dx) in idx] for y, x in pts]

    def bfs(a):
        dist = np.full(len(pts), -1)
        pai = np.full(len(pts), -1)
        dist[a] = 0
        fila = [a]
        for u in fila:
            for v in viz[u]:
                if dist[v] < 0:
                    dist[v] = dist[u] + 1
                    pai[v] = u
                    fila.append(v)
        return int(np.argmax(dist)), pai

    a, _ = bfs(0)
    b, pai = bfs(a)
    cam = [b]
    while cam[-1] != a:
        cam.append(int(pai[cam[-1]]))
    c = pts[cam][:, ::-1].astype(float)  # (x, y)
    dt = cv2.distanceTransform(m, cv2.DIST_L2, 5)
    w = dt[pts[cam][:, 0], pts[cam][:, 1]].astype(float)
    # reamostra por comprimento de arco
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    s = np.linspace(0, seg[-1], max(int(seg[-1] / (2 * K)), 40))
    c = np.c_[np.interp(s, seg, c[:, 0]), np.interp(s, seg, c[:, 1])]
    w = np.interp(s, seg, w)
    janela = max(7, (len(s) // 4) | 1)
    janela_w = max(7, (len(s) // 3) | 1)
    c = savgol_filter(c, janela, 3, axis=0)
    w = savgol_filter(w, janela_w, 2)
    # prolonga as pontas além do esqueleto (o afinamento recua ~meia largura) e afina até zero
    def prolongar(c, w, inicio):
        p, q = (c[0], c[3]) if inicio else (c[-1], c[-4])
        t = (p - q) / (np.linalg.norm(p - q) + 1e-9)
        ext = w[0 if inicio else -1] * 1.6
        n_e = max(int(ext / (2 * K)), 3)
        novos = np.array([p + t * ext * (k + 1) / n_e for k in range(n_e)])
        return (np.r_[novos[::-1], c], np.r_[np.zeros(n_e), w]) if inicio else (np.r_[c, novos], np.r_[w, np.zeros(n_e)])
    c, w = prolongar(c, w, True)
    c, w = prolongar(c, w, False)
    # perfil: suaviza novamente e força pontas afinadas (cosseno nos 12% finais)
    w = np.clip(savgol_filter(w, janela_w, 2), 0, None)
    n = len(w)
    rampa = max(int(n * 0.12), 4)
    afina = np.ones(n)
    afina[:rampa] = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, rampa))
    afina[-rampa:] = afina[:rampa][::-1]
    w = w * afina
    tang = np.gradient(c, axis=0)
    tang /= np.linalg.norm(tang, axis=1, keepdims=True) + 1e-9
    nor = np.c_[-tang[:, 1], tang[:, 0]]
    poly = np.r_[c + nor * w[:, None], (c - nor * w[:, None])[::-1]]
    out = np.zeros_like(m)
    cv2.fillPoly(out, [np.round(poly).astype(np.int32)], 1)
    # a ponta não pode ultrapassar a silhueta original dilatada
    return out & cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * K + 1, 2 * K + 1)))


def reconstruir_c(c_mask: np.ndarray, fios: np.ndarray) -> np.ndarray:
    """Reconstrói o C de forma geométrica:
    - bojo (40°→280°, ângulos na imagem: 0° = direita, 90° = baixo) = coroa entre duas elipses
      ajustadas aos trechos limpos do traçado; passa contínuo por baixo da mecha, que depois o recorta;
    - fio acobreado (a ponta que sobe e a tira que desce junto à mecha) = faixa lisa, como os fios champagne;
    - terminal inferior direito (< 40°) = traçado original (já é limpo e afilado)."""
    ys, xs = np.nonzero(c_mask)
    bojo = ys > np.percentile(ys, 18)
    A = np.c_[2 * xs[bojo], 2 * ys[bojo], np.ones(bojo.sum())]
    cx, cy, _ = np.linalg.lstsq(A, xs[bojo] ** 2 + ys[bojo] ** 2, rcond=None)[0]
    ang = np.degrees(np.arctan2(ys - cy, xs - cx)) % 360
    r = np.hypot(xs - cx, ys - cy)
    perto = cv2.dilate(fios, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (24 * K + 1, 24 * K + 1))).astype(bool)
    # pontos de borda interna/externa por setor de 2°, só nos trechos limpos
    p_in, p_out = [], []
    for a0 in np.arange(40, 272, 2):
        limpo = (40 <= a0 < 128) or (192 <= a0 < 270)
        sel = (ang >= a0) & (ang < a0 + 2)
        if not limpo or sel.sum() < 6 * K or perto[ys[sel], xs[sel]].mean() > 0.01:
            continue
        rr = r[sel]
        t = np.radians(a0 + 1)
        for lst, rad in ((p_in, np.percentile(rr, 1.5)), (p_out, np.percentile(rr, 98.5))):
            lst.append((cx + rad * np.cos(t), cy + rad * np.sin(t)))
    e_in = cv2.fitEllipse(np.array(p_in, np.float32))
    e_out = cv2.fitEllipse(np.array(p_out, np.float32))
    H, W = c_mask.shape
    anel_ext = np.zeros((H, W), np.uint8)
    anel_int = np.zeros((H, W), np.uint8)
    cv2.ellipse(anel_ext, e_out, 1, -1)
    cv2.ellipse(anel_int, e_in, 1, -1)
    coroa = anel_ext & (1 - anel_int)
    yy, xx = np.mgrid[0:H, 0:W]
    aa = np.degrees(np.arctan2(yy - cy, xx - cx)) % 360
    # Bojo geométrico de 60° a 275° (inclusive sob a mecha, que o recorta depois). Fora dessa zona — terminal
    # inferior afilado e a junção em “Y” entre o braço do C, a ponta que sobe e a tira acobreada — o traçado
    # original já é limpo e fiel. A tira que corre junto aos fios champagne (dentro do miolo do C) vira faixa lisa.
    zona_bojo = (aa >= 62) & (aa < 286)
    bruto = c_mask.astype(bool)
    miolo = (anel_int > 0) & (aa >= 292) & (aa < 350)
    tira = (bruto & miolo).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(tira, 8)
    tira_lisa = np.zeros_like(tira)
    if n > 1:
        j = 1 + int(np.argmax(st[1:, 4]))
        if st[j, 4] > 150 * K * K:
            tira_lisa = faixa_geometrica((lab == j).astype(np.uint8))
    # no fim do bojo (268–286°) o anel não pode passar do contorno traçado (+2 px): evita degrau na costura
    limite = cv2.dilate(c_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (4 * K + 1, 4 * K + 1))).astype(bool)
    anel_ok = coroa.astype(bool) & zona_bojo & ((aa < 268) | limite)
    fora_do_anel = ~cv2.dilate(coroa, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (6 * K + 1, 6 * K + 1))).astype(bool)
    ponta = bruto & (aa >= 268) & fora_do_anel & (np.hypot(xx - cx, yy - cy) > 150 * K)  # só a ponta que sobe, longe do anel
    novo = (anel_ok | (bruto & ~zona_bojo & ~miolo) | ponta).astype(np.uint8)
    # costuras entre o anel geométrico e o traçado (60° e 275°): suavização só nessas janelas
    perto_anel = cv2.dilate(coroa, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (12 * K + 1, 12 * K + 1))).astype(bool)
    costura = (((aa >= 50) & (aa < 74)) | ((aa >= 256) & (aa < 292))) & perto_anel & (np.hypot(xx - cx, yy - cy) < 150 * K)
    disco = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(r * K) + 1, 2 * int(r * K) + 1))  # noqa: E731
    liso = cv2.morphologyEx(cv2.morphologyEx(novo, cv2.MORPH_CLOSE, disco(6)), cv2.MORPH_OPEN, disco(2))
    novo = np.where(costura, liso, novo).astype(np.uint8)
    return novo, tira_lisa.astype(np.uint8)


# ---------------------------------------------------------------- principal
def main() -> None:
    img = cv2.imread(str(SRC))
    if img is None:
        sys.exit(f"referência ausente: {SRC}")
    AUDIT.mkdir(parents=True, exist_ok=True)
    L = ampliar(cv2.GaussianBlur(luminancia(img), (0, 0), 0.6))
    C = ampliar(cv2.GaussianBlur(croma(img), (0, 0), 1.0))

    sementes = (L > T_SEMENTE).astype(np.uint8)
    n, lbl, st, cen = cv2.connectedComponentsWithStats(sementes, 8)
    cro_media = np.zeros(n)
    for i in range(1, n):
        cro_media[i] = float(C[lbl == i].mean()) if st[i][4] > 0 else 0
    nomes = nomear(st, cen, cro_media)

    # Rótulo de peça por pixel de semente (mesmo nome → mesma peça; ex.: C superior + C inferior).
    pecas = sorted(set(nomes.values()))
    idx = {p: k + 1 for k, p in enumerate(pecas)}
    semente_lbl = np.zeros(lbl.shape, np.int32)
    for i, p in nomes.items():
        semente_lbl[lbl == i] = idx[p]

    silhueta = L > T_SILHUETA
    # Cada pixel da silhueta recebe a semente mais próxima.
    _, viz = cv2.distanceTransformWithLabels((semente_lbl == 0).astype(np.uint8), cv2.DIST_L2, 5,
                                             labelType=cv2.DIST_LABEL_PIXEL)
    zeros = np.argwhere(semente_lbl > 0)  # ordem de varredura = ordem dos rótulos
    mapa = np.zeros(zeros.shape[0] + 1, np.int32)
    mapa[1:] = semente_lbl[zeros[:, 0], zeros[:, 1]]
    atrib = mapa[viz] * silhueta
    # Limita o crescimento: pixels muito longe de qualquer semente (halo, sombra) ficam de fora.
    dist = cv2.distanceTransform((semente_lbl == 0).astype(np.uint8), cv2.DIST_L2, 5)
    atrib[dist > 4.5 * K] = 0

    sulco = int(round(SULCO * K))
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * sulco + 1, 2 * sulco + 1))
    disco = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(r * K) + 1, 2 * int(r * K) + 1))  # noqa: E731

    # --- Mecha: cada fio vira uma faixa geométrica (eixo suavizado + perfil de largura).
    fios = [i for i, p in nomes.items() if p == "mecha"]
    fios.sort(key=lambda i: cen[i][0])
    brutas = {p: (atrib == idx[p]).astype(np.uint8) for p in pecas}
    mecha_bruta = brutas.pop("mecha")
    fio_masks = []
    for n_fio, i in enumerate(fios, 1):
        # pixels da silhueta cuja semente mais próxima é este fio
        semente = (lbl == i).astype(np.uint8)
        d_i = cv2.distanceTransform(1 - semente, cv2.DIST_L2, 5)
        outras_fio = [cv2.distanceTransform(1 - (lbl == j).astype(np.uint8), cv2.DIST_L2, 5) for j in fios if j != i]
        d_o = np.minimum.reduce(outras_fio) if outras_fio else np.full_like(d_i, 1e9)
        m = (mecha_bruta.astype(bool) & (d_i <= d_o)).astype(np.uint8)
        fio_masks.append((f"mecha-{n_fio}", faixa_geometrica(m)))
    uniao_fios = np.zeros_like(mecha_bruta)
    for k_f, (nome, m) in enumerate(fio_masks):
        if k_f:  # fio de cima (1) sobre o de baixo: sulco entre eles
            m &= 1 - cv2.dilate(uniao_fios, ker)
        uniao_fios |= m
        brutas[nome] = m
    pecas = sorted(brutas)

    # --- C: bojo geométrico sob a mecha + junção original; a tira acobreada vira o fio mais externo da mecha,
    #     à frente dos fios champagne (que recebem o sulco).
    brutas["c"], tira = reconstruir_c(brutas["c"], uniao_fios)
    if tira.any():
        brutas["fio-cobre"] = tira
        recorte_tira = cv2.dilate(tira, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (4 * sulco + 1, 4 * sulco + 1)))
        for nome, _ in fio_masks:
            brutas[nome] &= 1 - recorte_tira
    pecas = sorted(brutas)
    # --- M direito e haste: fecha entalhes deixados pela sombra da mecha, só perto dela.
    perto = cv2.dilate(uniao_fios, disco(10))
    for p in ("m2", "m2-haste"):
        fechado = cv2.morphologyEx(brutas[p], cv2.MORPH_CLOSE, disco(5))
        brutas[p] = brutas[p] | (fechado & perto)
    corte = cv2.dilate(uniao_fios, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (4 * sulco + 1, 4 * sulco + 1)))
    for p in ("c", "m2", "m2-haste"):
        brutas[p] &= 1 - corte

    partes = {}
    vis = np.full(L.shape + (3,), 255, np.uint8)
    rng = np.random.default_rng(7)
    for p in pecas:
        m = brutas[p].astype(np.uint8)
        frente = ("mecha", "fio-cobre")
        if not p.startswith("wm-") and not p.startswith(frente):
            outras = np.zeros_like(m)
            for q in pecas:
                if q != p and not q.startswith("wm-") and not q.startswith(frente):
                    outras |= brutas[q]
            m &= 1 - cv2.dilate(outras, ker)
        # suavização: gaussiana + limiar 0,5 (remove serrilhado sem engordar)
        m = (cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.6) > 0.5).astype(np.uint8)
        # descarta ilhas pequenas e furos espúrios (ruído do relevo da referência)
        k2, l2, s2, _ = cv2.connectedComponentsWithStats(m, 8)
        maior = s2[1:, 4].max() if k2 > 1 else 0
        for j in range(1, k2):
            if s2[j, 4] < max(60 * K, maior * 0.02):
                m[l2 == j] = 0
        inv = (1 - m).astype(np.uint8)
        k3, l3, s3, _ = cv2.connectedComponentsWithStats(inv, 4)
        for j in range(1, k3):
            if s3[j, 4] < 30 * K * K and s3[j, 0] > 0 and s3[j, 1] > 0:
                m[l3 == j] = 1
        partes[p] = potrace_paths(m.astype(bool))
        vis[m.astype(bool)] = rng.integers(30, 220, 3)
    cv2.imwrite(str(AUDIT / "pecas.png"), cv2.resize(vis, None, fx=1 / K, fy=1 / K, interpolation=cv2.INTER_AREA))

    # Estrelas e filetes por construção geométrica.
    ink = L > T_SILHUETA
    est_sup = ajustar_estrela(ink, (590, 320, 662, 395))
    est_inf = ajustar_estrela(ink, (590, 862, 662, 935))
    fil_e = ajustar_filete(ink, (220, 893, 590, 912))
    fil_d = ajustar_filete(ink, (665, 893, 1030, 912))

    dados = {
        "fonte": "assets/brand/source/nova-logo-mcm-referencia.png",
        "sha256_fonte": __import__("hashlib").sha256(SRC.read_bytes()).hexdigest(),
        "unidade": "px da referência 1254×1254",
        "metodo": {"superamostragem": K, "limiar_semente_L": T_SEMENTE, "limiar_silhueta_L": T_SILHUETA,
                   "sulco_px": SULCO * 2, "potrace": "-t 6 -a 1.15 -O 0.35"},
        "pecas": partes,
        "estrelas": {"superior": est_sup, "inferior": est_inf},
        "filetes": {"esquerdo": {**fil_e, "d": filete_path(fil_e)}, "direito": {**fil_d, "d": filete_path(fil_d)}},
    }
    OUT.write_text(json.dumps(dados, ensure_ascii=False, indent=1) + "\n")
    nos = {p: len(re.findall(r"[CL]", d)) for p, d in partes.items()}
    print(f"{len(partes)} peças traçadas; segmentos por peça: {nos}")
    print(f"estrelas IoU: sup {est_sup['iou']} inf {est_inf['iou']}; filetes: {fil_e} {fil_d}")


if __name__ == "__main__":
    main()
