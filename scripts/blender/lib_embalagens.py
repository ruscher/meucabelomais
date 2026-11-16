"""Helpers de embalagem (Meu Cabelo Mais): arte de foil, papéis, fitas, sacola, caixas,
papel de seda e frasco conceitual. Complementa lib.py sem alterá-lo.

Convenções: metros; arte 2D em mm; UV de fitas = (comprimento em m, 0–1 na largura).
"""
import math
import random
import re

import bpy
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

import lib

# ---------------------------------------------------------------- arte 2D


def logo_body(variant, color=None):
    """Corpo do SVG do kit; com `color`, todo preenchimento vira essa cor (máscaras de foil)."""
    vb, body = lib.logo_inner(variant)
    if color:
        head, sep, tail = body.partition("</defs>")
        if not sep:
            head, tail = "", body
        tail = re.sub(r'fill="[^"]*"', f'fill="{lib.PALETTE.get(color, color)}"', tail)
        body = head + sep + tail
    return vb, body


def logo_at(variant, x, y, width=None, height=None, color=None, anchor="center", rotate=0.0):
    vb, body = logo_body(variant, color)
    aspect = vb[2] / vb[3]
    if width is None:
        width = height * aspect
    if height is None:
        height = width / aspect
    cx, cy = x, y
    if anchor == "center":
        x -= width / 2
        y -= height / 2
    svg = f'<svg x="{x:.3f}" y="{y:.3f}" width="{width:.3f}" height="{height:.3f}" viewBox="{" ".join(map(str, vb))}">{body}</svg>'
    if rotate:
        svg = f'<g transform="rotate({rotate} {cx} {cy})">{svg}</g>'
    return svg


def text(x, y, s, size, family=None, weight=400, color="#000000", spacing=0.0, anchor="middle", style="normal"):
    family = family or lib.SANS
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'font-style="{style}" letter-spacing="{spacing}" text-anchor="{anchor}" '
            f'fill="{lib.PALETTE.get(color, color)}">{s}</text>')


def raster(name, w_mm, h_mm, content, px_per_mm=12, background=None):
    return lib.rsvg(lib.art_svg(w_mm, h_mm, content, background=background), f"emb-{name}", int(w_mm * px_per_mm))


# ---------------------------------------------------------------- materiais


def _new(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    return mat, nt.nodes, nt.links, nt.nodes["Principled BSDF"]


def _bump(nodes, links, height_socket, strength, distance, normal=None):
    b = nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = strength
    b.inputs["Distance"].default_value = distance
    links.new(height_socket, b.inputs["Height"])
    if normal is not None:
        links.new(normal, b.inputs["Normal"])
    return b.outputs["Normal"]


def _noise(nodes, links, vector, scale, detail=6, rough=0.6):
    n = nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    links.new(vector, n.inputs["Vector"])
    return n.outputs["Fac"]


def _linen(nodes, links, vector, scale):
    """Gofragem tipo linho: tramas X/Y/Z irregulares (soma máxima)."""
    out = None
    for axis in ("X", "Y", "Z"):
        w = nodes.new("ShaderNodeTexWave")
        w.bands_direction = axis
        w.inputs["Scale"].default_value = scale
        w.inputs["Distortion"].default_value = 2.5
        w.inputs["Detail"].default_value = 3
        w.inputs["Detail Scale"].default_value = 3
        links.new(vector, w.inputs["Vector"])
        if out is None:
            out = w.outputs["Fac"]
        else:
            m = nodes.new("ShaderNodeMath")
            m.operation = "MAXIMUM"
            links.new(out, m.inputs[0])
            links.new(w.outputs["Fac"], m.inputs[1])
            out = m.outputs["Value"]
    return out


def pkg_paper(name, base, art=None, foil=None, deboss=None, foil_color="#d3d6db", foil_roughness=0.13,
              roughness=0.62, specular=0.4, linen=0.0, linen_scale=1100, tooth=0.04, sheen=0.12, coat=0.0,
              uv="UV", deboss_depth=0.5, edge_darken=None):
    """Papel de embalagem: base (cor ou arte RGBA), foil metálico e relevo seco por máscaras alpha."""
    mat, nodes, links, bsdf = _new(name)
    bsdf.inputs["Base Color"].default_value = lib.srgb(base)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular IOR Level"].default_value = specular
    bsdf.inputs["Sheen Weight"].default_value = sheen
    bsdf.inputs["Coat Weight"].default_value = coat
    bsdf.inputs["Coat Roughness"].default_value = 0.35
    coord = nodes.new("ShaderNodeTexCoord")
    uvs = coord.outputs[uv]
    obj = coord.outputs["Object"]
    normal = _bump(nodes, links, _noise(nodes, links, obj, 900, 8), tooth, 0.0003)
    if linen:
        normal = _bump(nodes, links, _linen(nodes, links, obj, linen_scale), linen, 0.0003, normal)
    if art:
        a = lib.image_node(nodes, art)
        links.new(uvs, a.inputs["Vector"])
        mix = nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs["A"].default_value = lib.srgb(base)
        links.new(a.outputs["Alpha"], mix.inputs["Factor"])
        links.new(a.outputs["Color"], mix.inputs["B"])
        links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    if deboss:
        d = lib.image_node(nodes, deboss, non_color=True)
        links.new(uvs, d.inputs["Vector"])
        inv = nodes.new("ShaderNodeMath")
        inv.operation = "MULTIPLY"
        inv.inputs[1].default_value = -1
        links.new(d.outputs["Alpha"], inv.inputs[0])
        normal = _bump(nodes, links, inv.outputs["Value"], deboss_depth, 0.0005, normal)
    links.new(normal, bsdf.inputs["Normal"])
    if foil:
        f = lib.image_node(nodes, foil, non_color=True)
        links.new(uvs, f.inputs["Vector"])
        metal = nodes.new("ShaderNodeBsdfPrincipled")
        metal.inputs["Base Color"].default_value = lib.srgb(foil_color)
        metal.inputs["Metallic"].default_value = 1.0
        metal.inputs["Roughness"].default_value = foil_roughness
        inv = nodes.new("ShaderNodeMath")
        inv.operation = "MULTIPLY"
        inv.inputs[1].default_value = -1
        links.new(f.outputs["Alpha"], inv.inputs[0])
        fn = _bump(nodes, links, _noise(nodes, links, obj, 3000, 2), 0.05, 0.0001)
        fn = _bump(nodes, links, inv.outputs["Value"], 0.3, 0.0003, fn)
        links.new(fn, metal.inputs["Normal"])
        mixs = nodes.new("ShaderNodeMixShader")
        links.new(f.outputs["Alpha"], mixs.inputs["Fac"])
        links.new(bsdf.outputs["BSDF"], mixs.inputs[1])
        links.new(metal.outputs["BSDF"], mixs.inputs[2])
        links.new(mixs.outputs["Shader"], nodes["Material Output"].inputs["Surface"])
    return mat


def tissue(name, base="papel", art=None, translucency=0.3, uv="UV", crinkle=0.25):
    """Papel de seda: folha fina translúcida (Thin Wall) com fibras e microvincos."""
    mat, nodes, links, bsdf = _new(name)
    bsdf.inputs["Base Color"].default_value = lib.srgb(base)
    bsdf.inputs["Roughness"].default_value = 0.72
    bsdf.inputs["Specular IOR Level"].default_value = 0.3
    bsdf.inputs["Sheen Weight"].default_value = 0.25
    bsdf.inputs["Thin Wall"].default_value = True
    bsdf.inputs["Transmission Weight"].default_value = 0.0
    coord = nodes.new("ShaderNodeTexCoord")
    color = None
    if art:
        a = lib.image_node(nodes, art, extension="REPEAT")
        links.new(coord.outputs[uv], a.inputs["Vector"])
        mix = nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs["A"].default_value = lib.srgb(base)
        links.new(a.outputs["Alpha"], mix.inputs["Factor"])
        links.new(a.outputs["Color"], mix.inputs["B"])
        color = mix.outputs["Result"]
        links.new(color, bsdf.inputs["Base Color"])
    vor = nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 160
    vor.inputs["Randomness"].default_value = 1.0
    links.new(coord.outputs["Object"], vor.inputs["Vector"])
    n = _bump(nodes, links, vor.outputs["Distance"], crinkle, 0.0004)
    n = _bump(nodes, links, _noise(nodes, links, coord.outputs["Object"], 2500, 4), 0.08, 0.0001, n)
    links.new(n, bsdf.inputs["Normal"])
    tr = nodes.new("ShaderNodeBsdfTranslucent")
    if color is not None:
        links.new(color, tr.inputs["Color"])
    else:
        tr.inputs["Color"].default_value = lib.srgb(base)
    links.new(n, tr.inputs["Normal"])
    mixs = nodes.new("ShaderNodeMixShader")
    mixs.inputs["Fac"].default_value = translucency
    links.new(bsdf.outputs["BSDF"], mixs.inputs[1])
    links.new(tr.outputs["BSDF"], mixs.inputs[2])
    links.new(mixs.outputs["Shader"], nodes["Material Output"].inputs["Surface"])
    return mat


def ribbon_mat(name, color, kind="grosgrain", ink_tile=None, tile_len=0.08, ink_color="#cfd2d8", ink_roughness=0.22):
    """Fita: gorgorão (nervuras transversais) ou cetim (brilho anisotrópico no comprimento).

    ink_tile: PNG cuja alpha é a impressão metálica repetida a cada tile_len metros.
    """
    mat, nodes, links, bsdf = _new(name)
    bsdf.inputs["Base Color"].default_value = lib.srgb(color)
    coord = nodes.new("ShaderNodeTexCoord")
    uvs = coord.outputs["UV"]
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(uvs, sep.inputs["Vector"])
    tangent = nodes.new("ShaderNodeTangent")
    tangent.direction_type = "UV_MAP"
    links.new(tangent.outputs["Tangent"], bsdf.inputs["Tangent"])
    if kind == "grosgrain":
        bsdf.inputs["Roughness"].default_value = 0.55
        bsdf.inputs["Sheen Weight"].default_value = 0.5
        bsdf.inputs["Sheen Tint"].default_value = (0.85, 0.88, 0.95, 1)
        bsdf.inputs["Specular IOR Level"].default_value = 0.35
        w = nodes.new("ShaderNodeTexWave")
        w.bands_direction = "X"
        w.inputs["Scale"].default_value = 1300  # nervura ~0,5 mm
        w.inputs["Distortion"].default_value = 0.3
        links.new(uvs, w.inputs["Vector"])
        n = _bump(nodes, links, w.outputs["Fac"], 0.45, 0.00025)
        fib = nodes.new("ShaderNodeMapping")
        fib.inputs["Scale"].default_value = (4000, 60, 1)
        links.new(uvs, fib.inputs["Vector"])
        n = _bump(nodes, links, _noise(nodes, links, fib.outputs["Vector"], 1, 4), 0.12, 0.0001, n)
    else:
        bsdf.inputs["Roughness"].default_value = 0.34
        bsdf.inputs["Anisotropic"].default_value = 0.75
        bsdf.inputs["Sheen Weight"].default_value = 0.1
        bsdf.inputs["Specular IOR Level"].default_value = 0.3
        fib = nodes.new("ShaderNodeMapping")
        fib.inputs["Scale"].default_value = (300, 9000, 1)
        links.new(uvs, fib.inputs["Vector"])
        n = _bump(nodes, links, _noise(nodes, links, fib.outputs["Vector"], 1, 3), 0.05, 0.0001)
    links.new(n, bsdf.inputs["Normal"])
    if ink_tile:
        m = nodes.new("ShaderNodeMapping")
        m.inputs["Scale"].default_value = (1 / tile_len, 1, 1)
        links.new(uvs, m.inputs["Vector"])
        img = lib.image_node(nodes, ink_tile, non_color=True, extension="REPEAT")
        links.new(m.outputs["Vector"], img.inputs["Vector"])
        ink = nodes.new("ShaderNodeBsdfPrincipled")
        ink.inputs["Base Color"].default_value = lib.srgb(ink_color)
        ink.inputs["Metallic"].default_value = 1.0
        ink.inputs["Roughness"].default_value = ink_roughness
        links.new(n, ink.inputs["Normal"])
        mixs = nodes.new("ShaderNodeMixShader")
        links.new(img.outputs["Alpha"], mixs.inputs["Fac"])
        links.new(bsdf.outputs["BSDF"], mixs.inputs[1])
        links.new(ink.outputs["BSDF"], mixs.inputs[2])
        links.new(mixs.outputs["Shader"], nodes["Material Output"].inputs["Surface"])
    return mat


def turned_metal(name="aco_torneado", color="#cfd2d6", roughness=0.22, anisotropy=0.8):
    """Metal escovado em torno: riscos seguem o U do mapa UV (circunferência)."""
    mat, nodes, links, bsdf = _new(name)
    bsdf.inputs["Base Color"].default_value = lib.srgb(color)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Anisotropic"].default_value = anisotropy
    coord = nodes.new("ShaderNodeTexCoord")
    m = nodes.new("ShaderNodeMapping")
    m.inputs["Scale"].default_value = (3, 900, 1)
    links.new(coord.outputs["UV"], m.inputs["Vector"])
    fac = _noise(nodes, links, m.outputs["Vector"], 1, 6)
    links.new(_bump(nodes, links, fac, 0.1, 0.0001), bsdf.inputs["Normal"])
    r = nodes.new("ShaderNodeMapRange")
    r.inputs["To Min"].default_value = roughness * 0.8
    r.inputs["To Max"].default_value = roughness * 1.2
    links.new(fac, r.inputs["Value"])
    links.new(r.outputs["Result"], bsdf.inputs["Roughness"])
    t = nodes.new("ShaderNodeTangent")
    t.direction_type = "UV_MAP"
    links.new(t.outputs["Tangent"], bsdf.inputs["Tangent"])
    return mat


def frosted_glass(name="vidro_jateado", color="#dfe9ec", roughness=0.32, ior=1.5, milky=0.0):
    """Vidro jateado; milky > 0 mistura difusão (vidro opalino/leitoso)."""
    mat, nodes, links, bsdf = _new(name)
    bsdf.inputs["Base Color"].default_value = lib.srgb(color)
    bsdf.inputs["Transmission Weight"].default_value = 1.0 - milky
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["IOR"].default_value = ior
    coord = nodes.new("ShaderNodeTexCoord")
    links.new(_bump(nodes, links, _noise(nodes, links, coord.outputs["Object"], 1800, 4), 0.06, 0.0001), bsdf.inputs["Normal"])
    return mat


def interior_band(name, outer, liner, z_cut, roughness=0.75):
    """Forro interno de caixa rígida: faixa do papel externo virado sobre a borda acima de z_cut."""
    mat, nodes, links, bsdf = _new(name)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Sheen Weight"].default_value = 0.12
    coord = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coord.outputs["Object"], sep.inputs["Vector"])
    cmp = nodes.new("ShaderNodeMath")
    cmp.operation = "GREATER_THAN"
    cmp.inputs[1].default_value = z_cut
    links.new(sep.outputs["Z"], cmp.inputs[0])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = lib.srgb(liner)
    mix.inputs["B"].default_value = lib.srgb(outer)
    links.new(cmp.outputs["Value"], mix.inputs["Factor"])
    links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    links.new(_bump(nodes, links, _noise(nodes, links, coord.outputs["Object"], 900, 8), 0.04, 0.0003), bsdf.inputs["Normal"])
    return mat


def water(name="agua", color="#eef5f6", ripple=0.25, scale=9.0):
    mat, nodes, links, bsdf = _new(name)
    bsdf.inputs["Base Color"].default_value = lib.srgb(color)
    bsdf.inputs["Transmission Weight"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.01
    bsdf.inputs["IOR"].default_value = 1.333
    coord = nodes.new("ShaderNodeTexCoord")
    links.new(_bump(nodes, links, _noise(nodes, links, coord.outputs["Object"], scale, 3, 0.45), ripple, 0.002), bsdf.inputs["Normal"])
    return mat


# ---------------------------------------------------------------- malha


def mesh_obj(name, verts, faces, uvs=None, mats=(), mat_index=None, smooth=True, link=True):
    """uvs: lista por vértice (u, v) ou por face-canto (lista de listas)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    if uvs is not None:
        layer = me.uv_layers.new(name="UVMap")
        per_corner = isinstance(uvs, dict)
        for poly in me.polygons:
            for k, li in enumerate(poly.loop_indices):
                if per_corner:
                    layer.data[li].uv = uvs[poly.index][k]
                else:
                    layer.data[li].uv = uvs[me.loops[li].vertex_index]
    for m in mats:
        me.materials.append(m)
    if mat_index is not None:
        me.polygons.foreach_set("material_index", mat_index)
    me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons))
    obj = bpy.data.objects.new(name, me)
    if link:
        bpy.context.scene.collection.objects.link(obj)
    return obj


def smooth_by_angle(obj, angle=30):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))


def solidify(obj, thickness, offset=-1.0, material_offset=0, rim_offset=0, even=True):
    s = obj.modifiers.new("espessura", "SOLIDIFY")
    s.thickness = thickness
    s.offset = offset
    s.use_even_offset = even
    s.material_offset = material_offset
    s.material_offset_rim = rim_offset
    return s


def bevel(obj, width, segments=2, angle=30):
    b = obj.modifiers.new("chanfro", "BEVEL")
    b.width = width
    b.segments = segments
    b.limit_method = "ANGLE"
    b.angle_limit = math.radians(angle)
    return b


def grid(name, nu, nv, func, uvfunc=None, mats=(), closed_u=False, smooth=True):
    """Superfície paramétrica: func(u, v) -> (x, y, z) para u, v em [0, 1]."""
    verts, uvs, faces = [], [], []
    cols = nu if closed_u else nu + 1
    for j in range(nv + 1):
        v = j / nv
        for i in range(cols):
            u = i / nu
            verts.append(Vector(func(u, v)))
            uvs.append(uvfunc(u, v) if uvfunc else (u, v))
    for j in range(nv):
        for i in range(nu):
            i2 = (i + 1) % cols if closed_u else i + 1
            faces.append((j * cols + i, j * cols + i2, (j + 1) * cols + i2, (j + 1) * cols + i))
    return mesh_obj(name, verts, faces, uvs=uvs, mats=mats, smooth=smooth)


# ---------------------------------------------------------------- caminhos e fitas


def catmull(points, steps=12):
    pts = [Vector(p) for p in points]
    ext = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for s in range(steps):
            t = s / steps
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(pts[-1])
    return out


def fillet(points, radius=0.002, steps=8):
    """Polilinha com cantos arredondados (Bezier quadrática nos cantos)."""
    pts = [Vector(p) for p in points]
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        r = radius if not isinstance(radius, (list, tuple)) else radius[i - 1]
        d1 = min(r, (b - a).length * 0.49)
        d2 = min(r, (c - b).length * 0.49)
        p0 = b + (a - b).normalized() * d1
        p2 = b + (c - b).normalized() * d2
        for s in range(steps + 1):
            t = s / steps
            out.append((1 - t) ** 2 * p0 + 2 * (1 - t) * t * b + t * t * p2)
    out.append(pts[-1])
    rmin = min(radius) if isinstance(radius, (list, tuple)) else radius
    return resample(out, min(0.001, rmin / 2 if rmin else 0.001))


def resample(points, step):
    pts = [Vector(p) for p in points]
    total = [0.0]
    for i in range(1, len(pts)):
        total.append(total[-1] + (pts[i] - pts[i - 1]).length)
    n = max(2, int(total[-1] / step) + 1)
    out, k = [], 0
    for i in range(n):
        s = total[-1] * i / (n - 1)
        while k < len(pts) - 2 and total[k + 1] < s:
            k += 1
        seg = total[k + 1] - total[k]
        t = 0 if seg == 0 else (s - total[k]) / seg
        out.append(pts[k].lerp(pts[k + 1], t))
    return out


def resample_n(points, n):
    """Reamostra uma polilinha em exatamente n pontos igualmente espaçados."""
    pts = [Vector(p) for p in points]
    total = [0.0]
    for i in range(1, len(pts)):
        total.append(total[-1] + (pts[i] - pts[i - 1]).length)
    out, k = [], 0
    for i in range(n):
        s = total[-1] * i / (n - 1)
        while k < len(pts) - 2 and total[k + 1] < s:
            k += 1
        seg = total[k + 1] - total[k]
        t = 0 if seg == 0 else (s - total[k]) / seg
        out.append(pts[k].lerp(pts[k + 1], t))
    return out


def strip(name, path, width, hint, material, thickness=0.0004, segs=4, width_scale=None, vcut=(0.0, 0.0), offset=0.0,
          back_material=None):
    """Fita como faixa ao longo de `path`.

    hint: Vector fixo ou função(índice, ponto, fração) -> Vector com a direção da largura.
    width_scale: função(fração) -> fator (franzido no nó do laço).
    vcut: profundidade do corte em V (rabo de andorinha) no início/fim.
    offset: deslocamento da espessura (-1 para dentro, 0 centrado, 1 para fora).
    back_material: verso (fita impressa só de um lado). A face impressa é a da normal t × w.
    """
    path = [Vector(p) for p in path]
    n = len(path)
    s_acc = [0.0]
    for i in range(1, n):
        s_acc.append(s_acc[-1] + (path[i] - path[i - 1]).length)
    verts, uvs, faces = [], [], []
    prev_w = None
    for i, p in enumerate(path):
        t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        f = i / (n - 1)
        h = hint(i, p, f) if callable(hint) else Vector(hint)
        w = (h - t * h.dot(t))
        if w.length < 1e-6:
            w = prev_w
        w.normalize()
        if prev_w is not None and w.dot(prev_w) < 0:
            w = -w
        prev_w = w
        ws = width * (width_scale(f) if width_scale else 1.0)
        for k in range(segs + 1):
            v = k / segs
            q = p + w * (v - 0.5) * ws
            edge = abs(v - 0.5) * 2
            if i == 0 and vcut[0]:
                q = q + t * vcut[0] * (1 - edge)
            if i == n - 1 and vcut[1]:
                q = q - t * vcut[1] * (1 - edge)
            verts.append(q)
            uvs.append((s_acc[i], v))
    for i in range(n - 1):
        for k in range(segs):
            a = i * (segs + 1) + k
            faces.append((a, a + segs + 1, a + segs + 2, a + 1))
    obj = mesh_obj(name, verts, faces, uvs=uvs, mats=[material] + ([back_material] if back_material else []))
    # Espessura simples: o modo "even" cria espetos em dobras agudas de fitas finas.
    sol = solidify(obj, thickness, offset=offset, even=False, material_offset=1 if back_material else 0)
    sol.material_offset_rim = 1 if back_material else 0
    return obj


# ---------------------------------------------------------------- caixas


def tray(name, L, W, H, wall, mats, open_side="top", bevel_w=0.0006):
    """Caixa rígida aberta (fundo ou tampa). mats = [face_decorada, frente(-y), demais, interno].

    open_side="top" → fundo (base) com a face decorada embaixo; "bottom" → tampa (face decorada em cima).
    UV 0–1 por face: decorada (x, y); frente/trás (x, z); laterais (y, z).
    Origem: centro da base (z=0 no apoio).
    """
    x0, x1, y0, y1, z0, z1 = -L / 2, L / 2, -W / 2, W / 2, 0.0, H
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    faces = {
        "bottom": (0, 3, 2, 1), "top": (4, 5, 6, 7), "front": (0, 1, 5, 4),
        "back": (2, 3, 7, 6), "right": (1, 2, 6, 5), "left": (3, 0, 4, 7),
    }
    keep = [k for k in faces if k != open_side]
    flist, uvs, idx = [], {}, []
    for fi, k in enumerate(keep):
        f = faces[k]
        flist.append(f)
        corner = []
        for vi in f:
            x, y, z = v[vi]
            if k in ("top", "bottom"):
                corner.append(((x - x0) / L, (y - y0) / W))
            elif k in ("front", "back"):
                corner.append(((x - x0) / L, (z - z0) / H))
            else:
                corner.append(((y - y0) / W, (z - z0) / H))
        uvs[fi] = corner
        decorated = (k == "bottom" and open_side == "top") or (k == "top" and open_side == "bottom")
        idx.append(0 if decorated else (1 if k == "front" else 2))
    obj = mesh_obj(name, v, flist, uvs=uvs, mats=list(mats[:3]) + [mats[3]] * 3, mat_index=idx, smooth=False)
    s = solidify(obj, wall, offset=-1, material_offset=3)
    s.use_rim = True
    bevel(obj, bevel_w, segments=3)
    return obj


# ---------------------------------------------------------------- sacola


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def shopping_bag(name, W, D, H, mats, t=0.0011, res=0.004, pinch=0.008, bulge=0.0025):
    """Sacola de papel rígido aberta, com vinco central nas sanfonas e vincos diagonais do fundo.

    mats = [frente (arte/foil; UV 0–1), papel liso, interno]. Origem: centro do fundo.
    """
    nx = int(W / res)
    ns = max(10, int(D / res))
    nz = int(H / res)

    def side_in(s, z):
        ins = (0.0015 + pinch * (z / H) ** 3) * (1 - abs(s))
        if z < D / 2:
            d = abs(abs(s) * D / 2 - z)
            ins += 0.0012 * max(0.0, 1 - d / 0.004)
            ins *= smoothstep(0, D / 2, z) * 0.6 + 0.4
        return ins

    def ring(z):
        pts, tags, us = [], [], []
        b_z = math.sin(math.pi * min(1.0, z / H * 1.02)) ** 0.6
        for i in range(nx):
            x = -W / 2 + W * i / nx
            b = bulge * (1 - (2 * x / W) ** 2) * b_z
            pts.append((x, -D / 2 - b, z)); tags.append(0); us.append(i / nx)
        for i in range(ns):
            s = -1 + 2 * i / ns
            pts.append((W / 2 - side_in(s, z), s * D / 2, z)); tags.append(1); us.append(0)
        for i in range(nx):
            x = W / 2 - W * i / nx
            b = bulge * (1 - (2 * x / W) ** 2) * b_z
            pts.append((x, D / 2 + b, z)); tags.append(1); us.append(0)
        for i in range(ns):
            s = 1 - 2 * i / ns
            pts.append((-W / 2 + side_in(s, z), s * D / 2, z)); tags.append(1); us.append(0)
        return pts, tags, us

    verts, faces, idx, uvs = [], [], [], {}
    M = None
    for k in range(nz + 1):
        z = H * k / nz
        pts, tags, us = ring(z)
        M = len(pts)
        verts.extend(pts)
    for k in range(nz):
        for j in range(M):
            j2 = (j + 1) % M
            a, b, c, d = k * M + j, k * M + j2, (k + 1) * M + j2, (k + 1) * M + j
            fi = len(faces)
            faces.append((a, b, c, d))
            idx.append(tags[j])
            if tags[j] == 0:
                u1, u2 = j / nx, (j + 1) / nx
                uvs[fi] = [(u1, k / nz), (u2, k / nz), (u2, (k + 1) / nz), (u1, (k + 1) / nz)]
            else:
                uvs[fi] = [(0, 0)] * 4
    faces.append(tuple(reversed(range(M))))
    idx.append(1)
    uvs[len(faces) - 1] = [(0, 0)] * M
    obj = mesh_obj(name, verts, faces, uvs=uvs, mats=[mats[0], mats[1], mats[2], mats[2]], mat_index=idx, smooth=True)
    s = solidify(obj, t, offset=-1, material_offset=2)
    s.use_rim = True
    bevel(obj, t * 0.45, segments=2, angle=60)
    smooth_by_angle(obj, 40)
    return obj


def tissue_puff(name, half_x, half_y, z_bottom, z_rim, heights, flare=(0.05, 0.012), petals=5, seed=1, res=150,
                material=None, margin=0.004, crinkle=0.0025, folds=0.005, phase=0.0, ymax=None, scale_xy=1.0, xlim=None,
                tile=0.252):
    """Folha de papel de seda empurrada para dentro da boca da sacola, com pontas para cima.

    heights: altura (acima da borda) das 4 pontas da folha.
    ymax(x, z) -> limite suave de |y| (afasta a folha das alças sem criar paredes planas).
    """
    rnd = random.Random(seed)
    off = Vector((rnd.uniform(-50, 50), rnd.uniform(-50, 50), rnd.uniform(-50, 50)))
    ph = [rnd.uniform(0, math.tau) for _ in range(3)]

    def sq(c, n=5):
        return math.copysign(abs(c) ** (2 / n), c)

    def f(u, v):
        a, b = 2 * u - 1, 2 * v - 1
        r = min(1.0, math.sqrt(a * a + b * b) / math.sqrt(2))
        th = math.atan2(b, a) + phase
        q = (th - math.pi / 4) / (math.pi / 2)
        i0 = math.floor(q)
        fr = q - i0
        fr = fr * fr * (3 - 2 * fr)
        hpk = heights[i0 % 4] * (1 - fr) + heights[(i0 + 1) % 4] * fr
        hpk *= 0.7 + 0.3 * abs(math.cos(2 * (th - phase)))
        hpk *= 1 + 0.1 * math.sin(petals * th + ph[0])
        top = z_rim + hpk
        z = z_bottom + (top - z_bottom) * r ** 1.25
        hx, hy = (half_x - margin) * scale_xy, (half_y - margin) * scale_xy
        if z <= z_rim:
            k = min(1.0, r / 0.42) ** 0.8
            rx, ry = hx * k, hy * k
        else:
            e = (max(0.0, z - z_rim - 0.012) / max(1e-4, top - z_rim - 0.012)) ** 1.6
            rx = hx + flare[0] * e * (1 + 0.25 * math.sin(petals * th + ph[1]))
            ry = hy + flare[1] * e * (1 + 0.25 * math.sin(petals * th + ph[2]))
        return (rx * sq(math.cos(th)), ry * sq(math.sin(th)), z)

    obj = grid(name, res, res, f, uvfunc=lambda u, v: (u * 2.0, v * 2.0), mats=[material] if material else [])
    me = obj.data
    me.update()
    normals = [v.normal.copy() for v in me.vertices]
    for vtx, nrm in zip(me.vertices, normals):
        p = vtx.co.copy()
        w = smoothstep(z_bottom + 0.03, z_rim - 0.01, p.z)
        broad = noise.noise(p * 11 + off) * folds
        ridge = (noise.ridged_multi_fractal(p * 26 + off, 1.0, 2.0, 3, 1.0, 2.0) - 0.8) * crinkle
        q = p + nrm * (broad + ridge) * w
        if q.z < z_rim + 0.014:
            lim_x, lim_y = half_x - margin * 0.4, half_y - margin * 0.4
            if xlim:
                lim_x = min(lim_x, xlim(q.y, q.z))
            q.x = max(-lim_x, min(lim_x, q.x))
            q.y = max(-lim_y, min(lim_y, q.y))
        if ymax:
            lim = ymax(q.x, q.z)
            if abs(q.y) > lim - 0.006:
                # compressão suave: aproxima assintoticamente do limite
                over = abs(q.y) - (lim - 0.006)
                q.y = math.copysign(lim - 0.006 + 0.006 * math.tanh(over / 0.006), q.y)
        vtx.co = q
    me.update()
    unwrap_uniform(obj, tile)
    return obj


def unwrap_uniform(obj, tile):
    """UV de mínimo estiramento (folha sem costura) escalado para 1 UV = `tile` metros."""
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    try:
        bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", margin=0.0)
    except TypeError:
        bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0.0)
    bpy.ops.object.mode_set(mode="OBJECT")
    me = obj.data
    layer = me.uv_layers.active
    area3d = sum(p.area for p in me.polygons)
    area_uv = 0.0
    for p in me.polygons:
        uv = [layer.data[li].uv for li in p.loop_indices]
        for k in range(1, len(uv) - 1):
            a, b, c = uv[0], uv[k], uv[k + 1]
            area_uv += abs((b.x - a.x) * (c.y - a.y) - (c.x - a.x) * (b.y - a.y)) / 2
    k = math.sqrt(area3d / max(area_uv, 1e-12)) / tile
    for d in layer.data:
        d.uv = d.uv * k


# ---------------------------------------------------------------- superfícies de seda e apoio


def heightfield(name, x0, x1, y0, y1, nx, ny, hfunc, material=None, uv_scale=(1.0, 1.0)):
    def f(u, v):
        x = x0 + (x1 - x0) * u
        y = y0 + (y1 - y0) * v
        return (x, y, hfunc(x, y))
    return grid(name, nx, ny, f, uvfunc=lambda u, v: (u * uv_scale[0], v * uv_scale[1]), mats=[material] if material else [])


def crinkle_field(seed=3, scale=30.0, amp=0.0015, ridge=0.6):
    rnd = random.Random(seed)
    off = Vector((rnd.uniform(-90, 90), rnd.uniform(-90, 90), 0))

    def h(x, y):
        p = Vector((x, y, 0)) * scale + off
        r = noise.ridged_multi_fractal(p, 0.9, 2.1, 4, 1.0, 2.0)
        n = noise.noise(p * 0.35)
        return amp * (n + ridge * (r - 1.0))
    return h


def smin(a, b, k):
    h = max(k - abs(a - b), 0.0) / k
    return min(a, b) - h * h * k * 0.25


def project_down(obj_points, targets, lift=0.0001, start=1.0):
    """Projeta pontos (x, y) na superfície mais alta dos alvos (BVH), retornando z."""
    trees = []
    deps = bpy.context.evaluated_depsgraph_get()
    for t in targets:
        trees.append(BVHTree.FromObject(t, deps))
    out = []
    for p in obj_points:
        best = None
        for tr in trees:
            hit = tr.ray_cast(Vector((p[0], p[1], start)), Vector((0, 0, -1)))
            if hit[0] is not None and (best is None or hit[0].z > best):
                best = hit[0].z
        out.append((best if best is not None else 0.0) + lift)
    return out


# ---------------------------------------------------------------- revolução (frasco)


def revolve(name, profile, segments=128, material=None, uv_v=None):
    """Sólido de revolução em torno de Z. profile: [(r, z), ...] em ordem; r=0 nas pontas fecha o polo."""
    verts, faces, uvs = [], [], []
    rings = []
    total = [0.0]
    for i in range(1, len(profile)):
        total.append(total[-1] + math.dist(profile[i], profile[i - 1]))
    for i, (r, z) in enumerate(profile):
        ring = []
        for s in range(segments + 1):
            a = math.tau * s / segments
            ring.append(len(verts))
            verts.append((r * math.cos(a), r * math.sin(a), z))
            uvs.append((s / segments, total[i] / total[-1] if uv_v is None else uv_v[i]))
        rings.append(ring)
    for i in range(len(profile) - 1):
        for s in range(segments):
            a, b = rings[i][s], rings[i][s + 1]
            c, d = rings[i + 1][s + 1], rings[i + 1][s]
            faces.append((a, b, c, d))
    obj = mesh_obj(name, verts, faces, uvs=uvs, mats=[material] if material else [])
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=1e-6)
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    smooth_by_angle(obj, 50)
    return obj


def arc_profile(points, radius=0.003, steps=6):
    """Perfil 2D (r, z) com cantos arredondados."""
    pts = [Vector((p[0], p[1], 0)) for p in points]
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        r = radius[i - 1] if isinstance(radius, (list, tuple)) else radius
        if r <= 0:
            out.append(b)
            continue
        d1 = min(r, (b - a).length * 0.49)
        d2 = min(r, (c - b).length * 0.49)
        p0 = b + (a - b).normalized() * d1
        p2 = b + (c - b).normalized() * d2
        for s in range(steps + 1):
            t = s / steps
            out.append((1 - t) ** 2 * p0 + 2 * (1 - t) * t * b + t * t * p2)
    out.append(pts[-1])
    return [(p.x, p.y) for p in out]


def bottle(name, glass_mat, metal_mat, R=0.024, H=0.118, wall=0.0032, base=0.009, neck_r=0.0085, segments=160,
           tube_mat=None, liquid_mat=None, fill=0.0):
    """Frasco conceitual com válvula pump em metal escovado. Origem no apoio; Z para cima.

    Retorna (objetos, altura total, função raio(z) externo para encaixes).
    """
    sh = 0.014  # altura do ombro
    neck_h = 0.011
    outer = arc_profile([(0, 0), (R - 0.001, 0), (R, 0.0015), (R, H - sh), (neck_r + 0.002, H - 0.002), (neck_r, H), (neck_r, H + neck_h)],
                        radius=[0.001, 0.0015, 0.010, 0.003, 0.0015], steps=8)
    ri = R - wall
    inner = arc_profile([(neck_r - 0.0025, H + neck_h), (neck_r - 0.0025, H - 0.001), (ri, H - sh - 0.001), (ri, base + 0.004), (ri - 0.004, base), (0, base)],
                        radius=[0.0015, 0.008, 0.003, 0.003], steps=8)
    prof = outer + [(neck_r - 0.0012, H + neck_h + 0.0004)] + inner
    objs = [revolve(name, prof, segments, glass_mat)]
    if liquid_mat and fill > 0:
        zl = base + 0.0003 + (H - sh - base) * fill
        lp = arc_profile([(0, base + 0.0003), (ri - 0.004 - 0.0002, base + 0.0003), (ri - 0.0002, base + 0.0043), (ri - 0.0002, zl), (0, zl)],
                         radius=[0.003, 0.0, 0.0], steps=6)
        objs.append(revolve(name + "_liquido", lp, segments, liquid_mat))
    # Válvula: colar rosqueado, haste, atuador com bico.
    zc = H + 0.0005
    collar = arc_profile([(0.0055, zc + 0.0165), (0.0125, zc + 0.0165), (0.0128, zc + 0.016), (0.0128, zc), (0.0110, zc - 0.0003), (neck_r + 0.0003, zc - 0.0003), (neck_r + 0.0003, zc + 0.002), (0.0055, zc + 0.0165)],
                         radius=[0.0, 0.0006, 0.0006, 0.0006, 0.0, 0.0], steps=4)
    objs.append(revolve(name + "_colar", collar, segments, metal_mat))
    stem = arc_profile([(0, zc + 0.0165), (0.0032, zc + 0.0165), (0.0032, zc + 0.026), (0, zc + 0.026)], radius=0.0, steps=1)
    objs.append(revolve(name + "_haste", stem, 64, metal_mat))
    za = zc + 0.024
    act = arc_profile([(0, za), (0.0105, za), (0.0108, za + 0.0005), (0.0108, za + 0.019), (0.0098, za + 0.0205), (0, za + 0.0205)],
                      radius=[0.0, 0.0004, 0.0012, 0.0015, 0.0], steps=6)
    objs.append(revolve(name + "_atuador", act, segments, metal_mat))
    noz = arc_profile([(0, 0), (0.0026, 0), (0.0026, 0.016), (0.0018, 0.0168), (0, 0.0168)], radius=[0.0, 0.0004, 0.0004, 0.0], steps=4)
    n = revolve(name + "_bico", noz, 48, metal_mat)
    n.rotation_euler = (0, math.radians(-90), 0)
    n.location = (0, 0, za + 0.0145)
    objs.append(n)
    if tube_mat:
        t = revolve(name + "_tubo", [(0, base + 0.002), (0.0018, base + 0.002), (0.0018, H + neck_h), (0, H + neck_h)], 32, tube_mat)
        t.location.x = 0.004
        objs.append(t)
    total_h = za + 0.0205
    return objs, total_h


def parent_all(objs, name="grupo", location=(0, 0, 0), rotation=(0, 0, 0)):
    empty = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(empty)
    for o in objs:
        o.parent = empty
    empty.location = location
    empty.rotation_euler = rotation
    return empty


def cyl_label(name, R, z0, z1, arc_deg, material, center_deg=-90, thickness=0.00012, nu=96, nv=24):
    """Rótulo de papel em cilindro; UV 0–1, u cresce da esquerda para a direita vista de frente."""
    a0 = math.radians(center_deg - arc_deg / 2)
    a1 = math.radians(center_deg + arc_deg / 2)

    def f(u, v):
        a = a0 + (a1 - a0) * u
        return (R * math.cos(a), R * math.sin(a), z0 + (z1 - z0) * v)
    obj = grid(name, nu, nv, f, mats=[material])
    # Ordem garante normal para fora (u anti-horário + v para cima).
    solidify(obj, thickness, offset=1)
    bevel(obj, thickness * 0.4, segments=1, angle=60)
    return obj


# ---------------------------------------------------------------- luz


def mullions(target, sun_deg, distance=1.5, size=(1.4, 1.2), panes=(3, 2), bar=0.03, frame=0.06, roll=0.0):
    """Caixilho de janela (barras invisíveis à câmera) entre o sol e a cena: sombra de janela nítida."""
    d = lib.sun_vector(sun_deg)
    center = Vector(target) - d * distance
    basis = d.to_track_quat("-Z", "Y").to_matrix()
    rot = basis.to_euler()
    mat = lib.principled("caixilho", "#000000", roughness=1)
    bars = []
    w, h = size
    cols, rows = panes
    specs = []
    for c in range(cols + 1):
        x = -w / 2 + w * c / cols
        specs.append(((x, 0), (frame if c in (0, cols) else bar, h + frame)))
    for r in range(rows + 1):
        y = -h / 2 + h * r / rows
        specs.append(((0, y), (w + frame, frame if r in (0, rows) else bar)))
    for (x, y), (sx, sy) in specs:
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object
        o.scale = (sx, sy, 0.01)
        cr, sr = math.cos(roll), math.sin(roll)
        o.location = center + basis @ Vector((x * cr - y * sr, x * sr + y * cr, 0))
        o.rotation_euler = (basis @ Matrix.Rotation(roll, 3, "Z")).to_euler()
        o.visible_camera = False
        o.visible_glossy = False
        o.visible_transmission = False
        o.data.materials.append(mat)
        bars.append(o)
    return bars


def travertine(name="travertino", color="#ddd6c9", band="#cfc5b4", pore="#b3a690", scale=1.0, roughness=0.6):
    """Travertino claro: bandas suaves e onduladas + poros alongados característicos."""
    mat, nodes, links, bsdf = _new(name)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular IOR Level"].default_value = 0.4
    coord = nodes.new("ShaderNodeTexCoord")
    m = nodes.new("ShaderNodeMapping")
    m.inputs["Scale"].default_value = (1 * scale, 9 * scale, 1 * scale)
    links.new(coord.outputs["Object"], m.inputs["Vector"])
    bands = _noise(nodes, links, m.outputs["Vector"], 3.0, 8, 0.55)
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = lib.srgb(color)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = lib.srgb(band)
    links.new(bands, ramp.inputs["Fac"])
    # Poros: voronoi alongado, limiar baixo.
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (90 * scale, 380 * scale, 90 * scale)
    links.new(coord.outputs["Object"], mp.inputs["Vector"])
    vor = nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 1.0
    links.new(mp.outputs["Vector"], vor.inputs["Vector"])
    holes = nodes.new("ShaderNodeMapRange")
    holes.inputs["From Min"].default_value = 0.05
    holes.inputs["From Max"].default_value = 0.16
    holes.inputs["To Min"].default_value = 1.0
    holes.inputs["To Max"].default_value = 0.0
    links.new(vor.outputs["Distance"], holes.inputs["Value"])
    mask = nodes.new("ShaderNodeMath")
    mask.operation = "MULTIPLY"
    links.new(holes.outputs["Result"], mask.inputs[0])
    gate = _noise(nodes, links, m.outputs["Vector"], 7.0, 2)
    gr = nodes.new("ShaderNodeMapRange")
    gr.inputs["From Min"].default_value = 0.5
    gr.inputs["From Max"].default_value = 0.62
    links.new(gate, gr.inputs["Value"])
    links.new(gr.outputs["Result"], mask.inputs[1])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["B"].default_value = lib.srgb(pore)
    links.new(mask.outputs["Value"], mix.inputs["Factor"])
    links.new(ramp.outputs["Color"], mix.inputs["A"])
    links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    inv = nodes.new("ShaderNodeMath")
    inv.operation = "MULTIPLY"
    inv.inputs[1].default_value = -1
    links.new(mask.outputs["Value"], inv.inputs[0])
    n = _bump(nodes, links, inv.outputs["Value"], 0.5, 0.0008)
    n = _bump(nodes, links, _noise(nodes, links, coord.outputs["Object"], 300, 6), 0.06, 0.0004, n)
    links.new(n, bsdf.inputs["Normal"])
    return mat


def reflection_edge(point, camera, plane_normal, distance=0.6, size=(1.2, 0.5), edge_offset=0.0, color="#000000",
                    strength=0.0, side=-1, name="bandeira"):
    """Bandeira (ou softbox) só em reflexos, com a borda exatamente na linha de reflexo do ponto.

    side=-1 coloca o card abaixo da linha (no plano vertical do reflexo); +1 acima.
    edge_offset desloca a borda (m) ao longo do card.
    """
    p = Vector(point)
    n = Vector(plane_normal).normalized()
    v = (Vector(camera) - p).normalized()
    r = (2 * n.dot(v) * n - v).normalized()
    up = Vector((0, 0, 1))
    perp = (up - r * r.dot(up))
    if perp.length < 1e-4:
        perp = Vector((0, 1, 0)) - r * r.y
    perp.normalize()
    center = p + r * distance + perp * side * (size[1] / 2 + edge_offset)
    card = lib.reflection_card(tuple(center), tuple(p), size=size, color=color, strength=strength, name=name)
    return card


def branch_shadow(target, sun_deg, distance=1.0, branches=4, leaves=14, leaf=(0.045, 0.011), spread=(0.35, 0.3),
                  seed=3, stem=0.0025, droop=0.4):
    """Ramos (tipo oliveira) invisíveis à câmera entre o sol e a cena: sombra botânica nítida.

    Folhas lanceoladas alternadas ao longo de hastes curvas; tudo num plano ~perpendicular ao sol.
    """
    rnd = random.Random(seed)
    d = lib.sun_vector(sun_deg)
    center = Vector(target) - d * distance
    basis = d.to_track_quat("-Z", "Y").to_matrix()
    mat = lib.principled("ramo_sombra", "#000000", roughness=1)
    verts, faces = [], []

    def add_leaf(base, direction, length, width, normal_jitter):
        # Lanceolada: polígono de 10 pontos.
        side = Vector((-direction.y, direction.x, 0))
        prof = [0.0, 0.35, 0.75, 0.95, 1.0, 0.92, 0.75, 0.5, 0.25, 0.0]
        n = len(prof)
        idx0 = len(verts)
        verts.append(base)
        for k in range(1, n):
            t = k / (n - 1)
            verts.append(base + direction * length * t + side * width * 0.5 * prof[k] * math.sin(math.pi * t) ** 0.3 + Vector((0, 0, normal_jitter * t)))
        for k in range(1, n - 1):
            faces.append((idx0, idx0 + k, idx0 + k + 1))
        idx1 = len(verts)
        for k in range(1, n - 1):
            t = k / (n - 1)
            verts.append(base + direction * length * t - side * width * 0.5 * prof[k] * math.sin(math.pi * t) ** 0.3 + Vector((0, 0, normal_jitter * t)))
        tip = idx0 + n - 1
        ring = [idx0] + list(range(idx1, idx1 + n - 2)) + [tip]
        for k in range(len(ring) - 2):
            faces.append((ring[0], ring[k + 2], ring[k + 1]))

    for b in range(branches):
        p = Vector((rnd.uniform(-1, 1) * spread[0], rnd.uniform(-1, 1) * spread[1], rnd.uniform(-0.05, 0.05)))
        heading = rnd.uniform(0, math.tau)
        bend = rnd.uniform(-0.12, 0.12)
        for i in range(leaves):
            heading += bend + rnd.uniform(-0.08, 0.08)
            dirv = Vector((math.cos(heading), math.sin(heading), 0))
            nxt = p + dirv * leaf[0] * 0.55
            # haste
            side = Vector((-dirv.y, dirv.x, 0)) * stem * 0.5
            k = len(verts)
            verts.extend([p - side, p + side, nxt + side, nxt - side])
            faces.append((k, k + 1, k + 2, k + 3))
            s = 1 if i % 2 else -1
            ang = heading + s * rnd.uniform(0.45, 0.85)
            ldir = Vector((math.cos(ang), math.sin(ang), 0))
            L = leaf[0] * rnd.uniform(0.75, 1.2) * (0.6 + 0.4 * min(1, (leaves - i) / 4))
            add_leaf(p.copy(), ldir, L, leaf[1] * rnd.uniform(0.8, 1.2), rnd.uniform(-0.01, 0.01) * droop)
            p = nxt
    world = [center + basis @ v for v in verts]
    obj = mesh_obj("ramos_sombra", world, faces, mats=[mat], smooth=False)
    obj.visible_camera = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    return obj
