"""Substitui cada <text> do master por <path> com os contornos reais do GFS Didot.

Uso: python3 outline_glyphs.py master.svg fonte.ttf layout.json saida.svg
As posições vêm do Chromium (layout.json); o restante do SVG é copiado byte a byte.
"""
import json
import re
import sys

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

master_path, font_path, layout_path, output_path = sys.argv[1:5]
font = TTFont(font_path)
glyph_set = font.getGlyphSet()
cmap = font.getBestCmap()
upm = font["head"].unitsPerEm
layout = {item["id"]: item for item in json.load(open(layout_path, encoding="utf-8"))}
svg = open(master_path, encoding="utf-8").read()


def outline(item):
    scale = item["size"] / upm
    pen = SVGPathPen(glyph_set, ntos=lambda v: f"{v:.4f}".rstrip("0").rstrip("."))
    for glyph in item["chars"]:
        name = cmap[ord(glyph["char"])]
        # Fonte em y para cima; SVG em y para baixo.
        glyph_set[name].draw(TransformPen(pen, (scale, 0, 0, -scale, glyph["x"], glyph["y"])))
    return pen.getCommands()


def replace(match):
    block = match.group(0)
    text_id = re.search(r'\bid="([^"]+)"', block).group(1)
    tspan_style = re.search(r'<tspan[^>]*style="([^"]*)"', block, re.S).group(1)
    fill = re.search(r"fill:([^;]+)", tspan_style).group(1)
    return (
        f'<path\n         id="{text_id}-curvas"\n         aria-label="{"".join(c["char"] for c in layout[text_id]["chars"])}"\n'
        f'         style="fill:{fill};fill-opacity:1;fill-rule:nonzero;stroke:none"\n'
        f'         d="{outline(layout[text_id])}" />'
    )


result, count = re.subn(r"<text\b.*?</text>", replace, svg, flags=re.S)
assert count == len(layout), f"esperava {len(layout)} textos, encontrei {count}"
result = result.replace('sodipodi:docname="logo-meu-cabelo-mais.svg"', 'sodipodi:docname="logo-curvas.svg"')
result = result.replace("<!-- Created with Inkscape (http://www.inkscape.org/) -->",
                        "<!-- Derivado do master: wordmark GFS Didot convertido em curvas (scripts/outline-wordmark.mjs). -->")
assert "<text" not in result and "font-family:'GFS Didot'" not in re.sub(r'style="[^"]*"', "", result)
open(output_path, "w", encoding="utf-8").write(result)
print(f"{count} textos convertidos em curvas")
