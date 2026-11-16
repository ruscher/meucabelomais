"""Helpers da frente de papelaria (artes 2D, materiais de impressão e geometria de papel).

Complementa lib.py sem alterá-lo. Toda arte usa os SVGs do kit (assets/brand/vector);
nada do logotipo é redesenhado aqui.
"""
import math
import random
from xml.sax.saxutils import escape

import bmesh
import bpy
from mathutils import Matrix, Vector

import lib

PPMM = 22  # resolução das artes (px por mm)


# ---------------------------------------------------------------- arte 2D

def hexa(cor):
    return lib.PALETTE.get(cor, cor)


def txt(x, y, s, size, family=lib.SERIF, fill="carvao", anchor="start", spacing=0.0, weight=400, style="normal", opacity=1.0):
    return (f'<text x="{x:.3f}" y="{y:.3f}" font-family="{family if family.startswith(chr(39)) else chr(39) + family + chr(39)}" font-size="{size:.3f}" font-weight="{weight}" '
            f'font-style="{style}" letter-spacing="{spacing:.3f}" text-anchor="{anchor}" fill="{hexa(fill)}" '
            f'opacity="{opacity}">{escape(s)}</text>')


def linha(x1, y1, x2, y2, cor="prata", w=0.18, opacity=1.0):
    return f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" stroke="{hexa(cor)}" stroke-width="{w}" opacity="{opacity}"/>'


def logo(variant, x, y, width=None, height=None, cor=None, anchor="center", opacity=1.0):
    """Variante do kit posicionada (mm). cor recolore as versões uma-cor (#000000)."""
    svg, _ = lib.place_logo(variant, x, y, width=width, height=height, anchor=anchor, opacity=opacity)
    if cor:
        svg = svg.replace("#000000", hexa(cor))
    return svg


def espelhar(w_mm, conteudo):
    """Espelha horizontalmente: usado no verso de peças viradas (UV do verso é espelhada)."""
    return f'<g transform="translate({w_mm},0) scale(-1,1)">{conteudo}</g>'


def arte(nome, w_mm, h_mm, conteudo, fundo=None, ppmm=PPMM):
    return lib.rsvg(lib.art_svg(w_mm, h_mm, conteudo, fundo), f"pap-{nome}", int(round(w_mm * ppmm)))


def borrar(png, raio_px):
    return lib.blur_mask(png, raio_px)


LOREM = ("Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et "
         "dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex "
         "ea commodo consequat. Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu "
         "fugiat nulla pariatur. Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt "
         "mollit anim id est laborum. Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium "
         "doloremque laudantium, totam rem aperiam, eaque ipsa quae ab illo inventore veritatis et quasi architecto "
         "beatae vitae dicta sunt explicabo. Nemo enim ipsam voluptatem quia voluptas sit aspernatur aut odit aut "
         "fugit, sed quia consequuntur magni dolores eos qui ratione voluptatem sequi nesciunt.").split()


def bloco_lorem(x, y, largura, size, entrelinha, linhas, seed=0, fill="#4a4f58", family=lib.SERIF_TEXT):
    """Parágrafo de lorem ipsum (texto de enchimento, sem conteúdo real) com quebra aproximada."""
    rnd = random.Random(seed)
    starts = [i + 1 for i, wd in enumerate(LOREM[:-1]) if wd.endswith(".")] + [0]
    start = rnd.choice(starts)
    words = LOREM[start:] + LOREM + LOREM
    max_chars = largura / (size * 0.405)
    out, i = [], 0
    for n in range(linhas):
        cur = ""
        while i < len(words) and len(cur) + len(words[i]) + 1 <= max_chars * (0.985 if n < linhas - 1 else 0.5):
            cur = (cur + " " + words[i]).strip()
            i += 1
        out.append(txt(x, y + n * entrelinha, cur, size, family=family, fill=fill))
    return "".join(out)


# ---------------------------------------------------------------- artes das peças (mm)

CARTAO = (90, 50)
A4 = (210, 297)
DL = (220, 110)
PASTA = (230, 310)


def cartao_frente():
    """Frente: papel pérola, logotipo completo em hot stamping prata (máscara = versão uma cor)."""
    w, h = CARTAO
    foil = arte("cartao-frente-foil", w, h, logo("mcm-uma-cor-preto", w / 2, h / 2, height=30))
    return dict(foil=foil, sink=borrar(foil, 3))


def cartao_verso(espelhado=True):
    w, h = CARTAO
    padrao = lib.pattern(w, h, cell=11, color="#252931", opacity=1.0)
    verniz = arte("cartao-verso-verniz", w, h, lib.pattern(w, h, cell=11, color="#000000", opacity=1.0))
    texto = (txt(9, 26.5, "Nome Completo", 4.6, family=lib.SERIF, fill="perola")
             + linha(9.2, 30.2, 19, 30.2, cor="prata", w=0.16)
             + txt(9.2, 35.4, "Função · contato a confirmar", 2.4, family=lib.SANS, fill="#c3c6cc", spacing=0.12, weight=400))
    conteudo = padrao + texto
    verniz_mask = verniz
    if espelhado:
        conteudo = espelhar(w, conteudo)
        verniz_mask = arte("cartao-verso-verniz-esp", w, h, espelhar(w, lib.pattern(w, h, cell=11, color="#000000", opacity=1.0)))
    cor = arte("cartao-verso" + ("-esp" if espelhado else ""), w, h, conteudo, fundo="carvao")
    return dict(art=cor, verniz=verniz_mask)


def cartao_agendamento():
    w, h = CARTAO
    foil = arte("agenda-foil", w, h, logo("mcm-monograma-uma-cor-preto", w / 2, 9.5, height=8.5))
    conteudo = (txt(w / 2, 22.5, "Próximo encontro", 4.3, fill="carvao", anchor="middle")
                + txt(14, 33.5, "DATA", 2.0, family=lib.SANS, fill="#3f444d", spacing=0.45, weight=400)
                + linha(30, 33.8, 76, 33.8, cor="#6f747d", w=0.16)
                + txt(14, 42.0, "HORÁRIO", 2.0, family=lib.SANS, fill="#3f444d", spacing=0.45, weight=400)
                + linha(30, 42.3, 76, 42.3, cor="#6f747d", w=0.16))
    art = arte("agenda-arte", w, h, conteudo)
    return dict(art=art, foil=foil, sink=borrar(foil, 3))


def timbrado():
    w, h = A4
    m = 24
    c = logo("mcm-horizontal-uma-cor-preto", m, 16, width=50, anchor="topleft")
    c += txt(m, 66, "Carta", 8.0, fill="carvao")
    c += linha(m + 0.3, 71.5, m + 14, 71.5, cor="prata", w=0.22)
    y = 86
    for k, n in enumerate((6, 5, 7, 4)):
        c += bloco_lorem(m, y, w - 2 * m, 3.1, 5.4, n, seed=k * 7 + 3)
        y += n * 5.4 + 4.6
    y += 8
    c += linha(m, y + 10, m + 52, y + 10, cor="#8d919b", w=0.15)
    c += txt(m, y + 15.5, "Nome Completo", 3.3, fill="carvao")
    c += txt(m, y + 20.5, "FUNÇÃO", 1.7, family=lib.SANS, fill="#6b707a", spacing=0.4)
    c += linha(m, 276, w - m, 276, cor="prata", w=0.25)
    c += logo("mcm-monograma-uma-cor-preto", w / 2, 285, height=7)
    return arte("timbrado", w, h, c, ppmm=12)


def envelope_frente(cor="gelo"):
    w, h = DL
    c = logo("mcm-horizontal-uma-cor-preto", 12, 10, width=44, anchor="topleft")
    return arte(f"envelope-frente-{cor}", w, h, c, fundo=cor, ppmm=12)


def pasta_capa():
    w, h = PASTA
    foil = arte("pasta-capa-foil", w, h, logo("mcm-monograma-uma-cor-preto", w / 2, h * 0.44, height=74), ppmm=10)
    return dict(foil=foil, sink=borrar(foil, 3))


def pasta_interna():
    """Interior da pasta: padrão oficial tom sobre tom em verniz localizado."""
    w, h = PASTA
    pad = lib.pattern(w, h, cell=26, color="#252931", opacity=1.0)
    art = arte("pasta-interna", w, h, pad, fundo="carvao", ppmm=6)
    verniz = arte("pasta-interna-verniz", w, h, lib.pattern(w, h, cell=26, color="#000000", opacity=1.0), ppmm=6)
    return dict(art=art, verniz=verniz)


def pasta_bolso(w=230, h=105, h_esq=85):
    """Bolso: corte inclinado, encaixe para cartão (4 cantos) e monograma pequeno em foil."""
    foil = arte("pasta-bolso-foil", w, h, logo("mcm-monograma-uma-cor-preto", 26, h - 38, height=17), ppmm=12)
    return dict(foil=foil, sink=borrar(foil, 3))


def tenda_frente(nome, frase, w, h, mono_h=13, frase_size=6.2, foil=False, sub=None, peso=400, familia=None):
    """Cartão em tenda (arte da face externa desdobrada, w × 2h): a face frontal ocupa a metade inferior.

    Monograma em relevo seco (deboss) ou foil + frase em Bodoni Moda 28pt.
    """
    cy = h + h * 0.40
    mono = logo("mcm-monograma-uma-cor-preto", w / 2, cy - mono_h * 0.15, height=mono_h)
    ty = cy + mono_h / 2 + frase_size * 1.9
    art_c = txt(w / 2, ty, frase, frase_size, family=familia or lib.SERIF, fill="carvao", anchor="middle", weight=peso)
    art_c += linha(w / 2 - 5, ty + frase_size * 1.25, w / 2 + 5, ty + frase_size * 1.25, cor="prata", w=0.22)
    if sub:
        art_c += txt(w / 2, ty + frase_size * 2.6, sub, 1.9, family=lib.SANS, fill="#6b707a", anchor="middle", spacing=0.5)
    mask = arte(f"{nome}-mono", w, 2 * h, mono)
    out = dict(art=arte(f"{nome}-arte", w, 2 * h, art_c), mono=mask, mono_blur=borrar(mask, 5))
    return out


# ---------------------------------------------------------------- materiais

def _tex_coord(nodes):
    return nodes.new("ShaderNodeTexCoord")


def _img(nodes, links, path, uv, non_color=False):
    n = lib.image_node(nodes, path, non_color=non_color)
    links.new(uv, n.inputs["Vector"])
    return n


def impresso(nome, base="perola", art=None, foil=None, sink=None, deboss=None, emboss=None, verniz=None,
             rugosidade=0.82, foil_cor="#cfd3d9", foil_rug=0.17, profundidade=0.00028, fibra=0.06,
             sheen=0.25, verniz_rug=0.32, art_rug=None, relevo_forca=1.0):
    """Papel algodão com impressão, hot stamping, relevo seco e verniz localizado.

    art: PNG RGBA (cor sobre base); foil/verniz: máscara pela alpha; sink: máscara borrada do foil
    (afundamento); deboss/emboss: máscara borrada para relevo.
    """
    mat = bpy.data.materials.new(nome)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    out = nodes["Material Output"]
    bsdf.inputs["Base Color"].default_value = lib.srgb(base)
    bsdf.inputs["Roughness"].default_value = rugosidade
    bsdf.inputs["Specular IOR Level"].default_value = 0.32
    bsdf.inputs["Sheen Weight"].default_value = sheen
    bsdf.inputs["Sheen Roughness"].default_value = 0.6
    bsdf.inputs["Subsurface Weight"].default_value = 0.04
    bsdf.inputs["Subsurface Radius"].default_value = (0.001, 0.001, 0.001)
    coord = _tex_coord(nodes)
    uv = coord.outputs["UV"]
    # Variação tonal do algodão (manchas muito suaves) e fibra.
    mott = nodes.new("ShaderNodeTexNoise")
    mott.inputs["Scale"].default_value = 160
    mott.inputs["Detail"].default_value = 4
    links.new(coord.outputs["Object"], mott.inputs["Vector"])
    hsv = nodes.new("ShaderNodeHueSaturation")
    vr = nodes.new("ShaderNodeMapRange")
    vr.inputs["To Min"].default_value = 0.975
    vr.inputs["To Max"].default_value = 1.025
    links.new(mott.outputs["Fac"], vr.inputs["Value"])
    links.new(vr.outputs["Result"], hsv.inputs["Value"])
    color = None
    if art:
        a = _img(nodes, links, art, uv)
        mix = nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs["A"].default_value = lib.srgb(base)
        links.new(a.outputs["Alpha"], mix.inputs["Factor"])
        links.new(a.outputs["Color"], mix.inputs["B"])
        color = mix.outputs["Result"]
        if art_rug is not None:
            r = nodes.new("ShaderNodeMapRange")
            r.inputs["To Min"].default_value = rugosidade
            r.inputs["To Max"].default_value = art_rug
            links.new(a.outputs["Alpha"], r.inputs["Value"])
            links.new(r.outputs["Result"], bsdf.inputs["Roughness"])
    if color is not None:
        links.new(color, hsv.inputs["Color"])
    else:
        hsv.inputs["Color"].default_value = lib.srgb(base)
    links.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])
    if verniz:
        v = _img(nodes, links, verniz, uv, non_color=True)
        r = nodes.new("ShaderNodeMapRange")
        r.inputs["To Min"].default_value = rugosidade
        r.inputs["To Max"].default_value = verniz_rug
        links.new(v.outputs["Alpha"], r.inputs["Value"])
        links.new(r.outputs["Result"], bsdf.inputs["Roughness"])
        cw = nodes.new("ShaderNodeMath")
        cw.operation = "MULTIPLY"
        cw.inputs[1].default_value = 0.18
        links.new(v.outputs["Alpha"], cw.inputs[0])
        links.new(cw.outputs["Value"], bsdf.inputs["Coat Weight"])
        bsdf.inputs["Coat Roughness"].default_value = verniz_rug
    # Fibra.
    fib = nodes.new("ShaderNodeTexNoise")
    fib.inputs["Scale"].default_value = 1400
    fib.inputs["Detail"].default_value = 6
    fib.inputs["Roughness"].default_value = 0.65
    links.new(coord.outputs["Object"], fib.inputs["Vector"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = fibra
    bump.inputs["Distance"].default_value = 0.0002
    links.new(fib.outputs["Fac"], bump.inputs["Height"])
    normal = bump.outputs["Normal"]
    relief = deboss or emboss
    if relief:
        m = _img(nodes, links, relief, uv, non_color=True)
        m.interpolation = "Cubic"
        s = nodes.new("ShaderNodeMath")
        s.operation = "MULTIPLY"
        s.inputs[1].default_value = -1.0 if deboss else 1.0
        links.new(m.outputs["Alpha"], s.inputs[0])
        rb = nodes.new("ShaderNodeBump")
        rb.inputs["Strength"].default_value = relevo_forca
        rb.inputs["Distance"].default_value = profundidade
        links.new(s.outputs["Value"], rb.inputs["Height"])
        links.new(normal, rb.inputs["Normal"])
        normal = rb.outputs["Normal"]
    links.new(normal, bsdf.inputs["Normal"])
    if foil:
        fm = _img(nodes, links, foil, uv, non_color=True)
        metal = nodes.new("ShaderNodeBsdfPrincipled")
        metal.inputs["Base Color"].default_value = lib.srgb(foil_cor)
        metal.inputs["Metallic"].default_value = 1.0
        metal.inputs["Roughness"].default_value = foil_rug
        fn = nodes.new("ShaderNodeTexNoise")
        fn.inputs["Scale"].default_value = 700
        fn.inputs["Detail"].default_value = 3
        links.new(coord.outputs["Object"], fn.inputs["Vector"])
        fb = nodes.new("ShaderNodeBump")
        fb.inputs["Strength"].default_value = 0.07
        fb.inputs["Distance"].default_value = 0.0001
        links.new(fn.outputs["Fac"], fb.inputs["Height"])
        fnormal = fb.outputs["Normal"]
        if sink:
            sm = _img(nodes, links, sink, uv, non_color=True)
            inv = nodes.new("ShaderNodeMath")
            inv.operation = "MULTIPLY"
            inv.inputs[1].default_value = -1.0
            links.new(sm.outputs["Alpha"], inv.inputs[0])
            sb = nodes.new("ShaderNodeBump")
            sb.inputs["Strength"].default_value = 0.6
            sb.inputs["Distance"].default_value = 0.00008
            links.new(inv.outputs["Value"], sb.inputs["Height"])
            sb2 = nodes.new("ShaderNodeBump")
            sb2.inputs["Strength"].default_value = 0.6
            sb2.inputs["Distance"].default_value = 0.00008
            links.new(inv.outputs["Value"], sb2.inputs["Height"])
            links.new(fnormal, sb.inputs["Normal"])
            fnormal = sb.outputs["Normal"]
            # O papel em volta também afunda levemente na borda do foil.
            links.new(normal, sb2.inputs["Normal"])
            links.new(sb2.outputs["Normal"], bsdf.inputs["Normal"])
        links.new(fnormal, metal.inputs["Normal"])
        mixs = nodes.new("ShaderNodeMixShader")
        links.new(fm.outputs["Alpha"], mixs.inputs["Fac"])
        links.new(bsdf.outputs["BSDF"], mixs.inputs[1])
        links.new(metal.outputs["BSDF"], mixs.inputs[2])
        links.new(mixs.outputs["Shader"], out.inputs["Surface"])
    return mat


def borda(nome, cor="carvao", rug=0.9):
    return lib.principled(nome, cor, roughness=rug, specular=0.3)


def cera(nome="cera", cor="azul_original"):
    mat = lib.principled(nome, cor, roughness=0.24, specular=0.55, coat=0.45)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Subsurface Weight"].default_value = 0.15
    bsdf.inputs["Subsurface Radius"].default_value = (0.0006, 0.0006, 0.0008)
    bsdf.inputs["Coat Roughness"].default_value = 0.12
    lib._noise_bump(nodes, links, bsdf, scale=900, strength=0.04, distance=0.0002, roughness_mix=(0.2, 0.36))
    return mat


def ceramica(nome="ceramica", cor="#d9d6ce", rug=0.55):
    mat = lib.principled(nome, cor, roughness=rug, specular=0.5, coat=0.1)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    lib._noise_bump(nodes, links, bsdf, scale=180, strength=0.08, distance=0.0006, roughness_mix=(rug * 0.85, rug * 1.15))
    return mat


def linho(nome="linho", cor="#d6d1c6", escala=2600):
    return lib.fabric(nome, cor, scale=escala, sheen=0.35, roughness=0.92)


# ---------------------------------------------------------------- geometria

def _link(obj):
    bpy.context.collection.objects.link(obj)
    return obj


def _smooth(mesh):
    for p in mesh.polygons:
        p.use_smooth = True


def folha_perfil(nome, largura, perfil, espessura, mats, uv_v=None, segs_x=1):
    """Folha cuja seção transversal segue `perfil` [(y, z)] e é extrudada em X (centrada).

    UV: u = x/largura, v = comprimento de arco normalizado (ou uv_v=(v0, v1)). Faces: frente(0), borda(1), verso(2).
    """
    mesh = bpy.data.meshes.new(nome)
    bm = bmesh.new()
    arc = [0.0]
    for i in range(1, len(perfil)):
        arc.append(arc[-1] + (Vector(perfil[i]) - Vector(perfil[i - 1])).length)
    total = arc[-1]
    v0, v1 = uv_v or (0.0, 1.0)
    cols = []
    for i in range(segs_x + 1):
        x = -largura / 2 + largura * i / segs_x
        cols.append([bm.verts.new((x, y, z)) for y, z in perfil])
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for i in range(segs_x):
        for j in range(len(perfil) - 1):
            f = bm.faces.new((cols[i][j], cols[i + 1][j], cols[i + 1][j + 1], cols[i][j + 1]))
            for loop in f.loops:
                co = loop.vert.co
                jj = j if loop.vert in (cols[i][j], cols[i + 1][j]) else j + 1
                loop[uv_layer].uv = ((co.x + largura / 2) / largura, v0 + (v1 - v0) * arc[jj] / total)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = _link(bpy.data.objects.new(nome, mesh))
    for m in mats:
        mesh.materials.append(m)
    _smooth(mesh)
    sol = obj.modifiers.new("espessura", "SOLIDIFY")
    sol.thickness = espessura
    sol.offset = -1
    sol.use_even_offset = True
    sol.material_offset_rim = 1 if len(mats) > 1 else 0
    sol.material_offset = 2 if len(mats) > 2 else 0
    return obj


def folha(nome, w, h, espessura, mats, levanta=None, res=(24, 32)):
    """Folha plana (w×h, centrada, face superior em z=0) com deformação opcional levanta(x, y)->dz."""
    mesh = bpy.data.meshes.new(nome)
    bm = bmesh.new()
    nx, ny = res
    grid = [[bm.verts.new((-w / 2 + w * i / nx, -h / 2 + h * j / ny, 0)) for j in range(ny + 1)] for i in range(nx + 1)]
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for i in range(nx):
        for j in range(ny):
            f = bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
            for loop in f.loops:
                co = loop.vert.co
                loop[uv_layer].uv = (co.x / w + 0.5, co.y / h + 0.5)
    if levanta:
        for v in bm.verts:
            v.co.z += levanta(v.co.x, v.co.y)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = _link(bpy.data.objects.new(nome, mesh))
    for m in mats:
        mesh.materials.append(m)
    _smooth(mesh)
    sol = obj.modifiers.new("espessura", "SOLIDIFY")
    sol.thickness = espessura
    sol.offset = -1
    sol.use_even_offset = True
    sol.material_offset_rim = 1 if len(mats) > 1 else 0
    sol.material_offset = 2 if len(mats) > 2 else 0
    return obj


def cartao(nome, w, h, t, frente, verso=None, aresta=None, x=0.0, y=0.0, z=0.0, rz=0.0, virado=False, canto=0.0):
    """Cartão apoiado em z (face visível para cima). virado=True mostra o verso (arte do verso deve ser espelhada)."""
    rot = (0, math.pi, math.radians(rz)) if virado else (0, 0, math.radians(rz))
    obj = lib.card(nome, w, h, t, frente, edge_material=aresta, back_material=verso, corner=canto,
                   location=(x, y, z if virado else z + t), rotation=rot)
    return obj


def poligono(nome, pts, espessura, mats, z=0.0, caixa=None, chanfro=0.0):
    """Peça plana a partir de contorno (m). UV planar em `caixa` (x0, y0, w, h)."""
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    if area < 0:
        pts = list(reversed(pts))
    mesh = bpy.data.meshes.new(nome)
    bm = bmesh.new()
    vs = [bm.verts.new((px, py, 0)) for px, py in pts]
    f = bm.faces.new(vs)
    if caixa is None:
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        caixa = (min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for loop in f.loops:
        co = loop.vert.co
        loop[uv_layer].uv = ((co.x - caixa[0]) / caixa[2], (co.y - caixa[1]) / caixa[3])
    bmesh.ops.triangulate(bm, faces=[f])
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = _link(bpy.data.objects.new(nome, mesh))
    for m in mats:
        mesh.materials.append(m)
    if chanfro:
        bev = obj.modifiers.new("cantos", "BEVEL")
        bev.affect = "VERTICES"
        bev.width = chanfro
        bev.segments = 5
    sol = obj.modifiers.new("espessura", "SOLIDIFY")
    sol.thickness = espessura
    sol.offset = -1
    sol.material_offset_rim = 1 if len(mats) > 1 else 0
    obj.location.z = z + espessura
    return obj


def torno(nome, perfil, segs=96, raio_fn=None, tampa_baixo=True, tampa_cima=False):
    """Sólido de revolução em Z a partir de perfil [(r, z)]. raio_fn(ang, i) -> fator para irregularidade."""
    mesh = bpy.data.meshes.new(nome)
    bm = bmesh.new()
    rings = []
    for i, (r, z) in enumerate(perfil):
        ring = []
        for k in range(segs):
            a = math.tau * k / segs
            f = raio_fn(a, i) if raio_fn else 1.0
            ring.append(bm.verts.new((r * f * math.cos(a), r * f * math.sin(a), z)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(segs):
            k2 = (k + 1) % segs
            bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
    if tampa_baixo and perfil[0][0] > 0:
        bm.faces.new(list(reversed(rings[0])))
    if tampa_cima and perfil[-1][0] > 0:
        bm.faces.new(rings[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = _link(bpy.data.objects.new(nome, mesh))
    _smooth(mesh)
    lib.planar_uv(obj, axes=(0, 2))
    return obj


def lacre(nome="lacre", raio=0.0135, altura=0.0026, mat=None, seed=3, x=0, y=0, z=0, rz=0):
    """Selo de cera: poça irregular + medalhão rebaixado + monograma em alto-relevo (kit, curvas)."""
    rnd = random.Random(seed)
    harm = [(rnd.uniform(0.02, 0.045), rnd.randint(2, 6), rnd.uniform(0, math.tau)) for _ in range(4)] + [(0.012, 13, rnd.uniform(0, math.tau))]

    def irregular(a, i):
        if i < 4:
            return 1.0
        k = (i - 3) / (len(perfil) - 4)
        return 1.0 + k * sum(amp * math.sin(n * a + ph) for amp, n, ph in harm)

    rm = raio * 0.66
    perfil = [(0.0, altura - 0.00045), (rm * 0.5, altura - 0.00045), (rm, altura - 0.00045), (rm * 1.04, altura - 0.0002),
              (rm * 1.10, altura), (rm * 1.2, altura * 0.98), (raio * 0.9, altura * 0.8), (raio * 0.97, altura * 0.5),
              (raio, altura * 0.18), (raio * 1.005, 0.0)]
    base = torno(nome, perfil, segs=128, raio_fn=irregular)
    sub = base.modifiers.new("sub", "SUBSURF")
    sub.levels = 2
    sub.render_levels = 2
    alvo_d = rm * 2 * 0.80
    prova = lib.import_logo("mcm-monograma-uma-cor-preto", height=1.0, depth=0.01, bevel=0.0, name=nome + "_prova")
    ratio = max(prova.dimensions.x, prova.dimensions.y)
    bpy.data.objects.remove(prova)
    mono = lib.import_logo("mcm-monograma-uma-cor-preto", height=alvo_d / ratio, depth=0.0007, bevel=0.00015, name=nome + "_mono")
    mono.location = (0, 0, altura - 0.00045 + 0.00012)
    mono.parent = base
    if mat:
        base.data.materials.append(mat)
        mono.data.materials.append(mat)
    base.location = (x, y, z)
    base.rotation_euler.z = math.radians(rz)
    return base


def caneta(nome="caneta", comprimento=0.140, raio=0.0043, corpo=None, detalhe=None, x=0, y=0, z=0, rz=0):
    """Caneta metálica (eixo em X), apoiada sobre z com o clipe para cima."""
    L, r = comprimento, raio
    perfil = [(0.0, 0.0), (r * 0.18, 0.0002), (r * 0.35, 0.004), (r * 0.62, 0.012), (r * 0.86, 0.02),
              (r * 0.95, 0.024), (r, 0.028), (r, L * 0.52), (r * 1.02, L * 0.52), (r * 1.02, L * 0.535),
              (r, L * 0.535), (r, L - 0.004), (r * 0.9, L - 0.0012), (r * 0.6, L - 0.0002), (0.0, L)]
    body = torno(nome, perfil, segs=72, tampa_baixo=False)
    if corpo:
        body.data.materials.append(corpo)
    # Clipe.
    clip = lib.box(nome + "_clipe", (0.0026, 0.0012, 0.05), location=(0, r + 0.0011, L - 0.03), bevel=0.0004, material=detalhe or corpo)
    clip.parent = body
    tip = lib.box(nome + "_pe", (0.0024, 0.0016, 0.004), location=(0, r + 0.0004, L - 0.0545), bevel=0.0005, material=detalhe or corpo)
    tip.parent = body
    # Deita: eixo Z -> -X; clipe (+Y local) para cima (+Z); a ponta fica na origem.
    body.rotation_euler = (Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(-90), 4, "Y") @ Matrix.Rotation(math.radians(-90), 4, "Z")).to_euler()
    body.location = (x, y, z + r)
    return body


def retangulo_arredondado(w, h, r, n=10):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a), math.cos(a), math.sin(a)))
    return pts


def bandeja(nome="bandeja", w=0.30, h=0.20, r=0.03, mat=None, x=0, y=0, z=0, rz=0):
    """Bandeja de metal: fundo plano, parede curva e borda enrolada."""
    contorno = retangulo_arredondado(w, h, r, n=12)
    perfil = [(0.0, 0.0), (0.004, 0.0004), (0.008, 0.0025), (0.0105, 0.007), (0.012, 0.0125), (0.0128, 0.0145), (0.0138, 0.0155), (0.0148, 0.0148)]
    mesh = bpy.data.meshes.new(nome)
    bm = bmesh.new()
    rings = []
    for ox, oz in perfil:
        rings.append([bm.verts.new((px + nx * ox, py + ny * ox, oz)) for px, py, nx, ny in contorno])
    n = len(contorno)
    for i in range(len(rings) - 1):
        for k in range(n):
            k2 = (k + 1) % n
            bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
    bm.faces.new(rings[0])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = _link(bpy.data.objects.new(nome, mesh))
    # Normais para dentro/cima: solidify para baixo.
    if obj.data.polygons[-1].normal.z < 0:
        for p in obj.data.polygons:
            p.flip()
    _smooth(obj.data)
    lib.planar_uv(obj)
    sol = obj.modifiers.new("espessura", "SOLIDIFY")
    sol.thickness = 0.0012
    sol.offset = -1
    if mat:
        obj.data.materials.append(mat)
    obj.location = (x, y, z + 0.0012)
    obj.rotation_euler.z = math.radians(rz)
    return obj


def vaso(nome="vaso", mat=None, x=0, y=0, z=0, escala=1.0):
    s = escala
    perfil = [(0.0, 0.0), (0.028 * s, 0.0), (0.031 * s, 0.002 * s), (0.036 * s, 0.02 * s), (0.039 * s, 0.045 * s),
              (0.037 * s, 0.07 * s), (0.029 * s, 0.092 * s), (0.017 * s, 0.108 * s), (0.0135 * s, 0.118 * s),
              (0.0142 * s, 0.128 * s), (0.0155 * s, 0.131 * s), (0.0148 * s, 0.1325 * s), (0.0118 * s, 0.13 * s),
              (0.0108 * s, 0.11 * s), (0.0, 0.10 * s)]
    obj = torno(nome, perfil, segs=96)
    sub = obj.modifiers.new("sub", "SUBSURF")
    sub.levels = 2
    sub.render_levels = 2
    if mat:
        obj.data.materials.append(mat)
    obj.location = (x, y, z)
    return obj, (x, y, z + 0.128 * s)


def folha_planta(nome, comp, larg, mat, dobra=0.25, curva=0.15):
    """Folha estreita (oliveira) com nervura central dobrada e leve curvatura."""
    mesh = bpy.data.meshes.new(nome)
    bm = bmesh.new()
    n = 14
    rows = []
    for i in range(n + 1):
        t = i / n
        wdt = larg * (math.sin(math.pi * t) ** 0.75) * (1 - 0.25 * t) / 2
        yy = t * comp
        zz = curva * comp * (t ** 2) * -1
        rows.append([bm.verts.new((-wdt, yy, zz + wdt * dobra)), bm.verts.new((0, yy, zz)), bm.verts.new((wdt, yy, zz + wdt * dobra))])
    for i in range(n):
        for k in range(2):
            bm.faces.new((rows[i][k], rows[i][k + 1], rows[i + 1][k + 1], rows[i + 1][k]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bm.to_mesh(mesh)
    bm.free()
    obj = _link(bpy.data.objects.new(nome, mesh))
    _smooth(mesh)
    mesh.materials.append(mat)
    sol = obj.modifiers.new("e", "SOLIDIFY")
    sol.thickness = 0.0003
    return obj


def galho(nome, base, pontos, mat_caule, mat_folha, seed=5, folhas=22, comp=(0.045, 0.06), larg=(0.008, 0.011)):
    """Galho de oliveira: curva com espessura e folhas alternadas ao longo do caule (pontos relativos a base)."""
    rnd = random.Random(seed)
    curve = bpy.data.curves.new(nome, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = 0.0013
    curve.bevel_resolution = 3
    sp = curve.splines.new("NURBS")
    sp.points.add(len(pontos) - 1)
    for p, co in zip(sp.points, pontos):
        p.co = (co[0], co[1], co[2], 1)
    sp.use_endpoint_u = True
    sp.order_u = 4
    obj = _link(bpy.data.objects.new(nome, curve))
    obj.location = base
    curve.materials.append(mat_caule)
    # Taper: mais fino na ponta.
    pts = [Vector(p) for p in pontos]
    seg = []
    for i in range(len(pts) - 1):
        seg.append((pts[i], pts[i + 1]))
    total = sum((b - a).length for a, b in seg)
    leaves = []
    for j in range(folhas):
        t = 0.12 + 0.88 * j / folhas
        d = t * total
        for a, b in seg:
            L = (b - a).length
            if d <= L:
                p = a + (b - a) * (d / L)
                tang = (b - a).normalized()
                break
            d -= L
        side = 1 if j % 2 else -1
        lf = folha_planta(f"{nome}_f{j}", rnd.uniform(*comp) * (1 - 0.35 * t), rnd.uniform(*larg), mat_folha, dobra=0.3, curva=rnd.uniform(0.05, 0.25))
        # Orienta: eixo Y da folha sai do caule, inclinado para a ponta.
        up = Vector((0, 0, 1))
        side_dir = tang.cross(up)
        if side_dir.length < 1e-4:
            side_dir = Vector((1, 0, 0))
        side_dir.normalize()
        direction = (tang * rnd.uniform(0.6, 1.0) + side_dir * side * rnd.uniform(0.6, 1.0) + up * rnd.uniform(-0.2, 0.35)).normalized()
        rot = direction.to_track_quat("Y", "Z")
        lf.rotation_mode = "QUATERNION"
        lf.rotation_quaternion = rot @ __import__("mathutils").Quaternion((0, 1, 0), rnd.uniform(-0.6, 0.6))
        lf.location = Vector(base) + p
        leaves.append(lf)
    return obj, leaves


def mat_folha_oliveira():
    mat = lib.principled("folha_oliveira", "#5c6a4b", roughness=0.5, specular=0.4, sheen=0.3)
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Subsurface Weight"].default_value = 0.2
    bsdf.inputs["Subsurface Radius"].default_value = (0.001, 0.002, 0.0008)
    bsdf.inputs["Sheen Tint"].default_value = (0.8, 0.85, 0.8, 1)
    return mat


def softbox_gradiente(location, target, size=(1.0, 0.6), cor="#eef2f6", forca=(0.2, 3.0), eixo="Y", nome="softbox"):
    """Painel visível só em reflexos com degradê de intensidade (foil/metal ganham transição real)."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = nome
    obj.scale = (size[0], size[1], 1)
    obj.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("Z", "Y").to_euler()
    mat = bpy.data.materials.new(nome)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.remove(nodes["Principled BSDF"])
    em = nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = lib.srgb(cor)
    coord = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coord.outputs["Generated"], sep.inputs["Vector"])
    rng = nodes.new("ShaderNodeMapRange")
    rng.interpolation_type = "SMOOTHSTEP"
    rng.inputs["To Min"].default_value = forca[0]
    rng.inputs["To Max"].default_value = forca[1]
    links.new(sep.outputs[eixo], rng.inputs["Value"])
    links.new(rng.outputs["Result"], em.inputs["Strength"])
    links.new(em.outputs["Emission"], nodes["Material Output"].inputs["Surface"])
    obj.data.materials.append(mat)
    obj.visible_camera = False
    obj.visible_diffuse = False
    obj.visible_shadow = False
    obj.visible_transmission = False
    obj.visible_volume_scatter = False
    return obj


def tecido_linho(nome="linho", cor="#8e9a9f", fio=0.0007, variacao=0.12, bump=0.6):
    """Linho: trama ortogonal com fios irregulares (slub) — tom e relevo via ruído estirado."""
    mat = lib.principled(nome, cor, roughness=0.88, sheen=0.5, specular=0.25)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Sheen Roughness"].default_value = 0.45
    coord = nodes.new("ShaderNodeTexCoord")
    freq = 1.0 / fio
    hs = []
    for eixo, st in (("X", (freq * 0.02, freq, 1)), ("Y", (freq, freq * 0.02, 1))):
        mp = nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = st
        links.new(coord.outputs["Object"], mp.inputs["Vector"])
        n = nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 1.0
        n.inputs["Detail"].default_value = 3
        n.inputs["Distortion"].default_value = 0.3
        links.new(mp.outputs["Vector"], n.inputs["Vector"])
        # Fios: seno sobre a coordenada perpendicular, com espessura variando (slub).
        sep = nodes.new("ShaderNodeSeparateXYZ")
        links.new(coord.outputs["Object"], sep.inputs["Vector"])
        mul = nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = freq * math.pi
        links.new(sep.outputs["Y" if eixo == "X" else "X"], mul.inputs[0])
        amp = nodes.new("ShaderNodeMath")
        amp.operation = "MULTIPLY"
        amp.inputs[1].default_value = 3.0
        links.new(n.outputs["Fac"], amp.inputs[0])
        add = nodes.new("ShaderNodeMath")
        add.operation = "ADD"
        links.new(mul.outputs["Value"], add.inputs[0])
        links.new(amp.outputs["Value"], add.inputs[1])
        sn = nodes.new("ShaderNodeMath")
        sn.operation = "SINE"
        links.new(add.outputs["Value"], sn.inputs[0])
        ab = nodes.new("ShaderNodeMath")
        ab.operation = "ABSOLUTE"
        links.new(sn.outputs["Value"], ab.inputs[0])
        hs.append((ab, n))
    mx = nodes.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    links.new(hs[0][0].outputs["Value"], mx.inputs[0])
    links.new(hs[1][0].outputs["Value"], mx.inputs[1])
    b = nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = bump
    b.inputs["Distance"].default_value = fio * 0.5
    links.new(mx.outputs["Value"], b.inputs["Height"])
    links.new(b.outputs["Normal"], bsdf.inputs["Normal"])
    # Variação tonal por fio.
    mixn = nodes.new("ShaderNodeMath")
    mixn.operation = "ADD"
    links.new(hs[0][1].outputs["Fac"], mixn.inputs[0])
    links.new(hs[1][1].outputs["Fac"], mixn.inputs[1])
    vr = nodes.new("ShaderNodeMapRange")
    vr.inputs["From Min"].default_value = 0.6
    vr.inputs["From Max"].default_value = 1.4
    vr.inputs["To Min"].default_value = 1 - variacao
    vr.inputs["To Max"].default_value = 1 + variacao
    links.new(mixn.outputs["Value"], vr.inputs["Value"])
    hsv = nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Color"].default_value = lib.srgb(cor)
    links.new(vr.outputs["Result"], hsv.inputs["Value"])
    links.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


# ---------------------------------------------------------------- envelope

def envelope_costas(nome, papel, borda_mat, w=0.220, h=0.110, aba=0.067, x=0, y=0, z=0, rz=0.0, aba_aberta=False):
    """Envelope com o verso para cima: corpo, abas laterais, aba inferior e aba superior em bico.

    Retorna (raiz, ponto do bico em coordenadas do mundo, altura do topo).
    """
    t0, tf, gap = 0.0003, 0.00016, 0.00002
    W, H = w / 2, h / 2
    raiz = bpy.data.objects.new(nome, None)
    _link(raiz)
    corpo = cartao(nome + "_corpo", w, h, t0, papel, aresta=borda_mat, canto=0.0006)
    corpo.parent = raiz
    zc = t0 + gap
    # Abas laterais (triângulos truncados).
    for s in (-1, 1):
        pts = [(s * (W - 0.0008), H - 0.002), (s * (W - 0.0008), -H + 0.002), (s * (W - 0.078), -0.004), (s * (W - 0.080), 0.006)]
        p = poligono(f"{nome}_lat{s}", pts, tf, [papel, borda_mat], z=zc, chanfro=0.0012)
        p.parent = raiz
    zc += tf + gap
    pts = [(-W + 0.0008, -H + 0.0008), (W - 0.0008, -H + 0.0008), (W - 0.003, -H + 0.016), (0.03, 0.012), (-0.03, 0.012), (-W + 0.003, -H + 0.016)]
    inf = poligono(f"{nome}_inf", pts, tf, [papel, borda_mat], z=zc, chanfro=0.0015)
    inf.parent = raiz
    zc += tf + gap
    bico = None
    if not aba_aberta:
        tip = H - aba
        pts = [(-W + 0.0004, H - 0.0004), (-W + 0.004, H - 0.006), (-0.006, tip + 0.002), (0.0, tip), (0.006, tip + 0.002), (W - 0.004, H - 0.006), (W - 0.0004, H - 0.0004)]
        # A aba superior desce sobre a inferior: eleva o polígono acima de tudo.
        sup = poligono(f"{nome}_sup", pts, tf, [papel, borda_mat], z=zc, chanfro=0.0025)
        sup.parent = raiz
        zc += tf
        bico = (0.0, tip + 0.012)
    raiz.location = (x, y, z)
    raiz.rotation_euler.z = math.radians(rz)
    bpy.context.view_layer.update()
    bico_w = raiz.matrix_world @ Vector((bico[0], bico[1], zc)) if bico else None
    return raiz, bico_w, z + zc


def sobre_retangulo(folha_pos, folha_rz, ret_pos, ret_rz, ret_wh, altura, queda=0.012):
    """Função levanta(x, y) para uma folha que passa por cima de um objeto retangular (drapeado suave)."""
    cf, sf = math.cos(math.radians(folha_rz)), math.sin(math.radians(folha_rz))
    cr, sr = math.cos(math.radians(-ret_rz)), math.sin(math.radians(-ret_rz))

    def f(x, y):
        wx = folha_pos[0] + cf * x - sf * y - ret_pos[0]
        wy = folha_pos[1] + sf * x + cf * y - ret_pos[1]
        lx, ly = cr * wx - sr * wy, sr * wx + cr * wy
        dx = max(abs(lx) - ret_wh[0] / 2, 0.0)
        dy = max(abs(ly) - ret_wh[1] / 2, 0.0)
        d = math.hypot(dx, dy)
        if d >= queda:
            return 0.0
        t = 1 - d / queda
        return altura * t * t * (3 - 2 * t)
    return f


def tenda(nome, largura, altura_face, espessura, mats, abertura=22.0, raio=0.0012):
    """Cartão dobrado em pé (tenda). abertura = ângulo de cada face com a vertical (graus)."""
    th = math.radians(abertura)
    L = altura_face
    a, hgt = L * math.sin(th), L * math.cos(th)
    pts = []
    n = 24
    for i in range(n + 1):
        t = i / n
        pts.append((-a + a * t, hgt * t))
    # Dobra arredondada no topo.
    k = 6
    for i in range(1, k):
        ang = -th + 2 * th * i / k
        pts.append((math.sin(ang) * raio * 0.5, hgt + raio * 0.2 * math.cos(ang)))
    for i in range(n + 1):
        t = i / n
        pts.append((a * t, hgt * (1 - t)))
    # Remove pontos quase coincidentes.
    clean = [pts[0]]
    for p in pts[1:]:
        if (Vector(p) - Vector(clean[-1])).length > 1e-5:
            clean.append(p)
    obj = folha_perfil(nome, largura, clean, espessura, mats)
    return obj


def madeira_clara(nome="madeira_clara", cor="#c3b4a0", veio="#ad9c86", rug=0.5):
    """Carvalho claro acetinado: veios finos estirados ao longo de X, sem bandas largas."""
    mat = lib.principled(nome, cor, roughness=rug, specular=0.45, coat=0.12)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    coord = nodes.new("ShaderNodeTexCoord")
    outs = []
    for esc, det in (((2.0, 90.0, 2.0), 6), ((6.0, 700.0, 6.0), 3)):
        mp = nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = esc
        links.new(coord.outputs["Object"], mp.inputs["Vector"])
        n = nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 1.0
        n.inputs["Detail"].default_value = det
        n.inputs["Distortion"].default_value = 0.4
        links.new(mp.outputs["Vector"], n.inputs["Vector"])
        outs.append(n)
    mix = nodes.new("ShaderNodeMath")
    mix.operation = "MULTIPLY_ADD"
    mix.inputs[1].default_value = 0.35
    links.new(outs[1].outputs["Fac"], mix.inputs[0])
    links.new(outs[0].outputs["Fac"], mix.inputs[2])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.55
    ramp.color_ramp.elements[0].color = lib.srgb(cor)
    ramp.color_ramp.elements[1].position = 0.95
    ramp.color_ramp.elements[1].color = lib.srgb(veio)
    links.new(mix.outputs["Value"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    b = nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = 0.08
    b.inputs["Distance"].default_value = 0.0003
    links.new(outs[1].outputs["Fac"], b.inputs["Height"])
    links.new(b.outputs["Normal"], bsdf.inputs["Normal"])
    return mat
