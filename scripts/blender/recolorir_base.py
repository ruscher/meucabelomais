#!/usr/bin/env python3
"""Recolore as imagens-base (geradas por IA, sem marca) para o universo claro.

As superfícies azul-ardósia (testeira da fachada, parede da recepção) passam para nude/champagne
da paleta oficial, preservando textura e iluminação (canal L* com ganho), com transição suave
pela "azulidade" de cada pixel. O resto da foto não muda.
Uso: python3 scripts/blender/recolorir_base.py   (gera *-claro.png ao lado das bases)
"""
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DIR = ROOT / "assets/photography/generated"
NUDE = (0xAC, 0x82, 0x65)  # #AC8265 Nude Rosado / Areia (paleta oficial)


def lab_de(rgb):
    px = np.uint8([[rgb[::-1]]])
    return cv2.cvtColor(px, cv2.COLOR_BGR2LAB)[0, 0].astype(np.float32)


def recolorir(src: Path, dst: Path, claro=0.62, ganho=0.42, regiao=None):
    img = cv2.imread(str(src))
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    L, a, b = lab[..., 0], lab[..., 1] - 128, lab[..., 2] - 128
    croma = np.hypot(a, b)
    # azulidade: b* negativo e croma moderado, em regiões médias/escuras
    if regiao is None:
        w = np.clip((-b - 2) / 6, 0, 1) * np.clip((croma - 3) / 5, 0, 1) * np.clip((200 - L) / 60, 0, 1)
    else:
        # superfície cinza-azulada de baixa saturação (ex.: parede mineral): b* frio + escura, só na região
        regioes = regiao if isinstance(regiao[0], tuple) else (regiao,)
        # dentro da região: tudo, exceto vegetação (a* verde) — os focos de luz mantêm o brilho relativo via L*
        w = np.clip((a + 6) / 4, 0, 1).astype(np.float32)
        dentro = np.zeros_like(w)
        for x0, y0, x1, y1 in regioes:
            dentro[y0:y1, x0:x1] = 1
        w *= cv2.GaussianBlur(dentro, (0, 0), 6)
    w = cv2.GaussianBlur(w, (0, 0), 3)
    alvo = lab_de(NUDE)
    novoL = 255 * claro + L * ganho  # clareia preservando a modulação de luz e textura
    na = (alvo[1] - 128) * 0.55
    nb = (alvo[2] - 128) * 0.55
    lab[..., 0] = L * (1 - w) + np.clip(novoL, 0, 255) * w
    lab[..., 1] = (a * (1 - w) + na * w) + 128
    lab[..., 2] = (b * (1 - w) + nb * w) + 128
    out = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    cv2.imwrite(str(dst), out)
    return float(w.mean())


if __name__ == "__main__":
    for nome, kw in (("fachada-base-dia", {}), ("recepcao-base", {"regiao": ((440, 0, 1335, 506), (1290, 0, 1338, 690), (436, 0, 474, 690)), "claro": 0.55, "ganho": 0.55})):
        m = recolorir(DIR / f"{nome}.png", DIR / f"{nome}-claro.png", **kw)
        print(f"{nome}-claro.png (área recolorida média {m:.1%})")
