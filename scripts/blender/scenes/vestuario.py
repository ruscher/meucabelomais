"""Vestuário e têxteis — Meu Cabelo Mais.

Uso: blender -b -P vestuario.py -- <saida.png> <variante>
Variantes: 18-necessaire, 19-uniforme, 20-cracha, 30-bordado-macro.
O bordado é gerado da versão uma-cor do monograma (assets/brand/vector) em mapas de altura e
direção de fio; a malha do tecido é deslocada por esse mapa (relevo real) e o shader aplica fio
contínuo com brilho anisotrópico orientado.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import bmesh
import bpy
from mathutils import Vector

import lib
import lib_ambientes as la

# Tecido e linha por universo (tokens da paleta): tecido de base, linha do bordado, pesponto no tom do tecido.
_U = {"azul": (lib.P["petroleo"], lib.P["champagne"], lib.P["petroleoElevado"]),
      "claro": (lib.P["champagne"], lib.P["terracota"], lib.P["champagneBorda"]),
      "institucional": (lib.P["taupe"], lib.P["champagne"], lib.P["terracota"])}
CHARCOAL, THREAD, CHARCOAL_THREAD = _U.get(lib.UNIVERSO, _U["azul"])
PEARL = THREAD


def wrinkle(obj, strength=0.002, size=0.03, name="rugas", seed=0):
    tex = bpy.data.textures.new(name, "CLOUDS")
    tex.noise_scale = size
    tex.noise_depth = 2
    tex.noise_basis = "IMPROVED_PERLIN"
    mod = obj.modifiers.new(name, "DISPLACE")
    mod.texture = tex
    mod.texture_coords = "GLOBAL" if seed == 0 else "LOCAL"
    mod.strength = strength
    mod.mid_level = 0.5
    return mod


def embroidered_patch(name, width, height, res, maps, logo_center, fabric_color=CHARCOAL, thread=THREAD,
                      pitch=0.00032, kind="twill", relief=0.0007, wrinkles=0.0015, wrinkle_size=0.025):
    """Retalho de tecido (grade densa) com bordado em relevo centrado em logo_center (m, no plano local)."""
    W, H = maps["size_mm"]
    rect = (logo_center[0] + width / 2 - W / 2000, logo_center[1] + height / 2 - H / 2000, W / 1000, H / 1000)
    mat = la.embroidered_textile(f"{name}_mat", fabric_color, thread, maps, rect, pitch=pitch, kind=kind,
                                 thread_bump=0.6, thread_depth=0.00025, fabric_bump=0.4, thread_roughness=0.24)
    obj = la.grid(name, width, height, int(width / res), int(height / res), material=mat)
    la.displace_from_maps(obj, maps, rect, strength=relief)
    if wrinkles:
        wrinkle(obj, strength=wrinkles, size=wrinkle_size)
    return obj, rect


# ---------------------------------------------------------------- 30 · bordado macro

def bordado_macro():
    lib.setup_render(2400, 1600, samples=768)
    maps = la.embroidery_maps("bordado-macro", height_mm=50, px_per_mm=50, thread_mm=0.34)
    patch, rect = embroidered_patch("tecido", 0.2, 0.17, 0.00012, maps, (0.0, -0.015), wrinkles=0.0012, wrinkle_size=0.03)
    patch.location.y = 0.015  # centro do bordado na origem; o tecido se estende mais ao fundo
    # Fundo infinito escuro, longe (só para o caso de a borda aparecer).
    lib.world_hdri("studio", strength=0.06, rotation=30, tint="#dfe3ea")
    # Chave rasante e suave pela esquerda-alto: revela os fios; contraluz fria para o brilho do cetim.
    lib.area_light((-0.25, 0.12, 0.16), (0, 0, 0), 3.0, size=(0.22, 0.22), temperature=5800, name="chave")
    lib.area_light((0.12, 0.3, 0.1), (0, 0, 0), 2.4, size=(0.3, 0.1), temperature=6800, name="contra")
    lib.area_light((0.05, -0.3, 0.25), (0, 0, 0), 0.2, size=(0.4, 0.4), temperature=4800, name="preenchimento")
    # Câmera macro 100 mm, f/2.8, 38° sobre o tecido; foco no cruzamento do M com o C.
    focus = (0.002, 0.004, 0.0006)
    elev = math.radians(38)
    dist = 0.235
    az = math.radians(5)
    loc = (focus[0] + dist * math.cos(elev) * math.sin(az), focus[1] - dist * math.cos(elev) * math.cos(az), focus[2] + dist * math.sin(elev))
    cam = lib.camera(loc, (focus[0] + 0.001, focus[1] - 0.003, focus[2]), lens=100, fstop=4.0, focus=focus)
    return cam


def calm_zone(obj, rect, falloff=0.008, name="calmo"):
    """Grupo de vértices: 0 dentro de rect (x0, y0, x1, y1 no plano local), 1 longe dele.
    Usado para que as rugas não atravessem objetos rígidos apoiados no tecido."""
    import numpy as np
    me = obj.data
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    dx = np.maximum(np.maximum(rect[0] - co[:, 0], co[:, 0] - rect[2]), 0)
    dy = np.maximum(np.maximum(rect[1] - co[:, 1], co[:, 1] - rect[3]), 0)
    t = np.clip(np.hypot(dx, dy) / falloff, 0, 1)
    w = t * t * (3 - 2 * t)
    vg = obj.vertex_groups.new(name=name)
    q = np.round(w * 20).astype(int)
    for level in range(21):
        idx = np.nonzero(q == level)[0].tolist()
        if idx:
            vg.add(idx, level / 20, "REPLACE")
    return vg


# ---------------------------------------------------------------- 20 · crachá

def cracha():
    lib.setup_render(2400, 1600, samples=768)
    PW, PH = 150, 170   # retalho de tecido (mm)
    seams = la.seam_maps("cracha-pesponto", PW, PH, px_per_mm=24, seams=(38.5, 35.0), fold_y_mm=41.5)
    rect = (0, 0, PW / 1000, PH / 1000)
    fab = la.embroidered_textile("sarja_uniforme", CHARCOAL, CHARCOAL_THREAD, seams, rect, pitch=0.00032, kind="twill",
                                 thread_bump=0.5, thread_depth=0.0002, fabric_bump=0.4, thread_roughness=0.5)
    cloth = la.grid("tecido", PW / 1000, PH / 1000, PW * 8, PH * 8, material=fab, location=(0, 0.035, 0))
    la.displace_from_maps(cloth, seams, rect, strength=0.00106)
    # Crachá 75 × 25 mm sobre o peito, acima do bolso.
    bw, bh = 0.075, 0.025
    bx, by = 0.004, 0.012
    oy = 0.035  # deslocamento do retalho: calm_zone trabalha no espaço local
    vg = calm_zone(cloth, (bx - bw / 2 - 0.001, by - oy - bh / 2 - 0.001, bx + bw / 2 + 0.001, by - oy + bh / 2 + 0.001), falloff=0.012)
    rug = wrinkle(cloth, strength=0.0016, size=0.022)
    rug.vertex_group = vg.name

    size = 6.2
    art = (la.logo("mcm-monograma-uma-cor-preto", 12.5, 12.5, 16)
           + '<rect x="24.6" y="5.5" width="0.25" height="14" fill="#000"/>'
           + la.svg_text("NOME", 30.5, 12.2, size, weight=400, tracking=0.26, anchor="start")
           + la.svg_text("ATENDIMENTO", 30.6, 18.6, 2.6, weight=400, tracking=0.34, anchor="start"))
    mask = la.art_png("cracha-gravacao", 75, 25, art, px_per_mm=60)
    soft = lib.blur_mask(mask, 2)
    steel = la.brushed("inox_cracha", color="#d2d5d9", roughness=0.2, anisotropy=0.8, fine=16000, bump=0.04,
                       mask=mask, mask_blur=soft, fill="#1f2227", fill_roughness=0.7, depth=0.00004)
    edge = la.brushed("inox_cracha_borda", color="#dcdfe3", roughness=0.1, anisotropy=0.2, fine=16000)
    back = lib.principled("ima", "#16181c", roughness=0.6)
    base_z = 0.00005
    la.rounded_plate("ima", bw - 0.0012, bh - 0.0012, 0.0022, 0.0028, back, location=(bx, by, base_z + 0.0022), chamfer=0.0003)
    la.rounded_plate("cracha", bw, bh, 0.0008, 0.003, steel, edge_material=edge, location=(bx, by, base_z + 0.0022 + 0.0008), chamfer=0.0003)

    lib.world_hdri("studio", strength=0.05, rotation=30, tint="#dfe3ea")
    lib.area_light((-0.28, 0.1, 0.22), (bx, by, 0), 3.2, size=(0.22, 0.22), temperature=5800, name="chave")
    lib.area_light((0.25, 0.25, 0.12), (bx, by, 0), 1.4, size=(0.3, 0.1), temperature=6800, name="contra")
    lib.area_light((0.05, -0.3, 0.25), (bx, by, 0), 0.2, size=(0.4, 0.4), temperature=4800, name="preenchimento")
    # Reflexo do aço: o espelho do olhar da câmera sobe para trás.
    la.gradient_card((bx + 0.03, by + 0.3, 0.3), (bx, by, 0), size=(0.5, 0.4), top="#eeece7", bottom="#3a3936", strength=1.2, split=0.42, softness=0.2)

    focus = (bx - 0.006, by - 0.001, base_z + 0.003)
    elev, az, dist = math.radians(42), math.radians(6), 0.27
    loc = (focus[0] + dist * math.cos(elev) * math.sin(az), focus[1] - dist * math.cos(elev) * math.cos(az), focus[2] + dist * math.sin(elev))
    cam = lib.camera(loc, (bx + 0.002, by - 0.004, 0), lens=100, fstop=7.1, focus=focus)
    return cam


# ---------------------------------------------------------------- 18 · nécessaire

def box_uv(obj, back_offset=1.0):
    """UV métrica por projeção cúbica (eixos perpendiculares à normal de cada face). A face frontal (-Y)
    recebe (x, z) em metros; as demais são deslocadas para não repetirem o bordado."""
    import numpy as np
    me = obj.data
    uv = me.uv_layers.new(name="UVMap") if not me.uv_layers else me.uv_layers[0]
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if ax == 1:
                u, v = co.x, co.z
                if n.y > 0:
                    u += back_offset
            elif ax == 0:
                u, v = co.y + 2 * back_offset, co.z
            else:
                u, v = co.x, co.y + 3 * back_offset
            uv.data[li].uv = (u, v)


def pouch_mesh(name, w=0.24, d=0.095, h=0.15, top_d=0.022, step=0.006):
    """Caixa trapezoidal (fundo largo, topo estreito onde fica o zíper), subdividida para simulação."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= w
        v.co.y *= d
        v.co.z = (v.co.z + 0.5) * h
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
    # Subdivisão regular: repete cortes até ~step.
    while True:
        longest = max(e.calc_length() for e in bm.edges)
        if longest <= step * 1.5:
            break
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
    for v in bm.verts:
        t = v.co.z / h
        v.co.y *= 1 - (1 - top_d / d) * t ** 1.6
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def simulate_cloth(obj, frames=45, pressure=3.0, mass=0.3, stiffness=25, bending=4.0, shrink=0.0, floor=None, pin_group=None, rest_key=None):
    scene = bpy.context.scene
    mod = obj.modifiers.new("tecido", "CLOTH")
    st = mod.settings
    st.quality = 10
    st.mass = mass
    st.tension_stiffness = st.compression_stiffness = stiffness
    st.shear_stiffness = stiffness * 0.5
    st.bending_stiffness = bending
    st.air_damping = 2.0
    st.use_pressure = pressure > 0
    st.uniform_pressure_force = pressure
    st.shrink_min = shrink
    if pin_group:
        st.vertex_group_mass = pin_group
        st.pin_stiffness = 1.0
    if rest_key:
        st.rest_shape_key = obj.data.shape_keys.key_blocks[rest_key]
    mod.collision_settings.distance_min = 0.0015
    mod.collision_settings.use_self_collision = False
    if floor is not None:
        col = floor.modifiers.new("colisao", "COLLISION")
        floor.collision.thickness_outer = 0.001
    mod.point_cache.frame_start = 1
    mod.point_cache.frame_end = frames
    scene.frame_start, scene.frame_end = 1, frames
    for f in range(1, frames + 1):
        scene.frame_set(f)
    # Congela o resultado em malha nova (modifier_apply não aceita malha com shape keys).
    dg = bpy.context.evaluated_depsgraph_get()
    baked = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    old = obj.data
    obj.modifiers.remove(mod)
    obj.data = baked
    if old.users == 0:
        bpy.data.meshes.remove(old)
    scene.frame_set(1)
    return obj


def necessaire():
    lib.setup_render(2000, 2500, samples=640)
    W, D, H = 0.24, 0.095, 0.15
    pouch = pouch_mesh("necessaire", W, D, H)
    box_uv(pouch)
    floor_mat = la.travertine("travertino_mesa", base="#d3cbbd", band="#bcae98", pore="#9a8d79", band_scale=9, pores=0.45, roughness=0.5)
    table = lib.box("mesa", (1.6, 1.0, 0.03), location=(0, 0.1, -0.015), material=floor_mat)
    simulate_cloth(pouch, frames=40, pressure=3.5, mass=0.01, stiffness=30, bending=3.0, shrink=0.0, floor=table)
    # Suaviza e adensa a malha para o relevo do bordado.
    sub = pouch.modifiers.new("subdiv", "SUBSURF")
    sub.levels = sub.render_levels = 3
    bpy.context.view_layer.objects.active = pouch
    bpy.ops.object.modifier_apply(modifier="subdiv")
    for p in pouch.data.polygons:
        p.use_smooth = True

    maps = la.embroidery_maps("bordado-necessaire", height_mm=58, px_per_mm=36, thread_mm=0.36)
    Wm, Hm = maps["size_mm"]
    lc = (0.0, 0.074)  # centro do monograma na face frontal (x, z em metros)
    rect = (lc[0] - Wm / 2000, lc[1] - Hm / 2000, Wm / 1000, Hm / 1000)
    mat = la.embroidered_textile("linho_azul", "azul_original", PEARL, maps, rect, pitch=0.0006, kind="plain",
                                 thread_bump=0.6, thread_depth=0.0003, fabric_bump=0.8, thread_roughness=0.26, sheen=0.3,
                                 fabric_roughness=0.95, heather=0.1, slub=0.4)
    pouch.data.materials.append(mat)
    la.displace_from_maps(pouch, maps, rect, strength=0.0006)
    rug = wrinkle(pouch, strength=0.0022, size=0.035)
    curve, pts = ridge_curve(pouch, W)
    # A curva é definida em coordenadas do mundo; objetos com curve modifier partem de x = pts[0].x.
    curve.location = (0, 0, 0)
    metal = lib.principled("niquel", "#cfd2d6", roughness=0.22, metallic=1.0)
    tape = la.textile("fita_ziper", "#1a1d22", pitch=0.0003, kind="twill", bump=0.4, sheen=0.2)
    zipper(curve, pts, metal, tape)
    return pouch, table


def ridge_curve(obj, w, bins=60, band=0.004, lift=0.0006, name="crista"):
    """Linha superior (zíper) extraída da malha simulada: ponto mais alto por faixa de x, suavizado."""
    import numpy as np
    me = obj.data
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    pts = []
    edges = np.linspace(-w / 2 * 0.93, w / 2 * 0.93, bins + 1)
    for a, b in zip(edges[:-1], edges[1:]):
        sel = co[(co[:, 0] >= a) & (co[:, 0] < b)]
        if not len(sel):
            continue
        top = sel[np.argmax(sel[:, 2])]
        near = sel[np.abs(sel[:, 2] - top[2]) < band]
        pts.append(((a + b) / 2, float(np.median(near[:, 1])), float(top[2]) + lift))
    pts = np.array(pts)
    for _ in range(6):
        pts[1:-1, 1:] = 0.25 * pts[:-2, 1:] + 0.5 * pts[1:-1, 1:] + 0.25 * pts[2:, 1:]
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    sp = curve.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (*c, 1)
    obj_c = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj_c)
    return obj_c, pts


def along_curve(obj, curve_obj, start_x):
    obj.location.x = start_x
    mod = obj.modifiers.new("curva", "CURVE")
    mod.object = curve_obj
    mod.deform_axis = "POS_X"
    return obj


def zipper(curve_obj, pts, metal, tape_mat, slider_t=0.22):
    """Zíper metálico nº 5: fita 2 × 12 mm, dentes alternados (passo 3 mm), cursor e puxador."""
    x0, x1 = pts[0][0], pts[-1][0]
    length = x1 - x0
    # A curva começa em x0: os objetos são modelados a partir de x=0 e deslocados ao longo dela.
    tape = la.grid("fita", length, 0.015, int(length / 0.002), 8, material=tape_mat)
    tape.location = (length / 2 - (x0 - pts[0][0]), 0, -0.0007)
    for v in tape.data.vertices:
        v.co.x += length / 2
        v.co.z -= 0.0024 * (abs(v.co.y) / 0.0075) ** 2
    mod = tape.modifiers.new("curva", "CURVE"); mod.object = curve_obj
    tape.location = (0, 0, -0.0006)
    pitch = 0.003
    n = int(length / pitch)
    for side, off in ((-1, 0.0), (1, pitch / 2)):
        tooth = lib.box("dente", (0.0022, 0.0032, 0.0014), location=(off + 0.0011, side * 0.0011, 0.0003), bevel=0.0003, segments=2, material=metal)
        arr = tooth.modifiers.new("serie", "ARRAY")
        arr.count = n
        arr.use_relative_offset = False
        arr.use_constant_offset = True
        arr.constant_offset_displace = (pitch, 0, 0)
        cm = tooth.modifiers.new("curva", "CURVE"); cm.object = curve_obj
    # Cursor (12 × 9 × 5 mm) e puxador deitado sobre os dentes.
    sx = slider_t * length
    slider = lib.box("cursor", (0.013, 0.0095, 0.0048), location=(sx, 0, 0.0026), bevel=0.0018, segments=4, material=metal)
    sc = slider.modifiers.new("curva", "CURVE"); sc.object = curve_obj
    tab = la.rounded_plate("puxador", 0.026, 0.008, 0.0013, 0.0035, metal, chamfer=0.0003)
    tab.location = (sx + 0.006 + 0.013, 0, 0.0034)
    tab.rotation_euler = (0, math.radians(5.5), 0)
    bpy.context.view_layer.objects.active = tab
    tab.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    tc = tab.modifiers.new("curva", "CURVE"); tc.object = curve_obj
    return slider


def necessaire_scene():
    pouch, table = necessaire()
    lib.world_hdri("studio", strength=0.15, rotation=60, tint="#e5e6e6")
    lib.area_light((-0.7, -0.5, 0.75), (0, 0, 0.06), 26, size=(0.7, 0.9), temperature=5600, name="janela")
    lib.area_light((0.6, 0.5, 0.4), (0, 0, 0.08), 8, size=(0.5, 0.3), temperature=6500, name="contra")
    lib.area_light((0.5, -0.8, 0.3), (0, 0, 0.06), 5, size=(0.8, 0.8), temperature=5000, name="preenchimento")
    backdrop = lib.plaster("fundo_perola", "perola", scale=2, variation=0.04)
    lib.box("fundo", (1.6, 0.02, 0.9), location=(0, 0.45, 0.45), material=backdrop)
    focus = (0.0, -0.05, 0.075)
    cam = lib.camera((0.3, -0.92, 0.42), (0.0, 0.0, 0.095), lens=85, fstop=6.3, focus=focus)
    return cam


# ---------------------------------------------------------------- 19 · uniforme (avental)

def apron_mesh(name, top_w=0.26, skirt_w=0.60, bib_h=0.27, length=0.84, step=0.008):
    """Molde de avental de peito (plano XY, UV métrica com origem no canto inferior esquerdo da caixa)."""
    import numpy as np
    W = skirt_w + 0.02
    obj = la.grid(name, W, length, int(W / step), int(length / step))
    me = obj.data

    def half(d):
        if d < 0.04:
            return top_w / 2
        if d < bib_h:
            t = (d - 0.04) / (bib_h - 0.04)
            return top_w / 2 + (skirt_w / 2 - top_w / 2) * t ** 2.2
        return skirt_w / 2 + 0.01 * (d - bib_h) / (length - bib_h)

    bm = bmesh.new()
    bm.from_mesh(me)
    dead = []
    for f in bm.faces:
        c = f.calc_center_median()
        d = length / 2 - c.y
        if abs(c.x) > half(d):
            dead.append(f)
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    # Borda lisa: vértices do contorno lateral vão exatamente para a curva do molde.
    for v in bm.verts:
        if v.is_boundary:
            d = length / 2 - v.co.y
            if abs(v.co.x) > top_w / 2 - 0.004 and d > 0.002:
                v.co.x = math.copysign(half(d), v.co.x)
    # Vértices que caíram no mesmo ponto viram um só (molas de comprimento zero travam o solver).
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0025)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=0.0005)
    bm.to_mesh(me)
    bm.free()
    # UV métrica refeita após o ajuste da borda.
    uv = me.uv_layers[0]
    for poly in me.polygons:
        for li in poly.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (c.x + W / 2, c.y + length / 2)
    return obj


def ribbon(name, pts, width, normals, material, thickness=0.0015):
    """Fita (alça) ao longo de pts, com a largura no vetor lateral dado por ponto (permite torção)."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rows = []
    for p, side in zip(pts, normals):
        side = Vector(side).normalized() * width / 2
        rows.append((bm.verts.new(Vector(p) - side), bm.verts.new(Vector(p) + side)))
    for (a, b), (c, d) in zip(rows[:-1], rows[1:]):
        bm.faces.new((a, b, d, c))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    uv = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            vi = mesh.loops[li].vertex_index
            uv.data[li].uv = ((vi // 2) * 0.01, (vi % 2) * width)
    sol = obj.modifiers.new("espessura", "SOLIDIFY")
    sol.thickness = thickness
    sub = obj.modifiers.new("suave", "SUBSURF")
    sub.levels = sub.render_levels = 2
    for p in mesh.polygons:
        p.use_smooth = True
    mesh.materials.append(material)
    return obj


def uniforme():
    lib.setup_render(2000, 2500, samples=640)
    wall_y = 0.0
    wall = lib.plaster("reboco_perola", "#d6d3cb", scale=4.5, variation=0.05, bump=0.5, roughness=0.9, fine=260)
    wall_obj = lib.box("parede", (3, 0.1, 3), location=(0, wall_y + 0.05, 1.5), material=wall)
    # Cabideiro de pinos em carvalho: régua 90 × 20 mm, pinos Ø22 × 75 mm a cada 30 cm.
    oak = la.wood_grain("carvalho_regua", light="#c2b39c", dark="#9c8a71", axis="X", scale=50, roughness=0.45)
    oak_peg = la.wood_grain("carvalho_pino", light="#c2b39c", dark="#9c8a71", axis="Y", scale=50, roughness=0.4)
    rail_z = 1.80
    lib.box("regua", (2.4, 0.02, 0.09), location=(0, wall_y - 0.01, rail_z), bevel=0.002, segments=3, material=oak)
    for x in (-0.6, -0.3, 0.0, 0.3, 0.6):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.011, depth=0.075, location=(x, wall_y - 0.02 - 0.0375, rail_z), rotation=(math.radians(90), 0, 0))
        peg = bpy.context.object
        bev = peg.modifiers.new("ponta", "BEVEL"); bev.width = 0.004; bev.segments = 5; bev.limit_method = "ANGLE"
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
        peg.data.materials.append(oak_peg)

    # Avental em sarja carvão, pendurado pela alça no pino central.
    L, BIB = 0.84, 0.27
    apron = apron_mesh("avental", length=L, bib_h=BIB)
    bib_top = 1.52
    hang_y = wall_y - 0.05
    apron.rotation_euler = (math.radians(90), 0, 0)
    apron.location = (0, hang_y - 0.0, bib_top - L / 2)
    bpy.context.view_layer.objects.active = apron
    apron.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    pins = apron.vertex_groups.new(name="pinos")
    corners = [v.index for v in apron.data.vertices if v.co.z > bib_top - 0.012 and abs(abs(v.co.x) - 0.12) < 0.016]
    pins.add(corners, 1.0, "REPLACE")
    # Forma de repouso = molde plano (Basis). Forma inicial (shape key): a alça puxa os cantos do peito
    # para dentro e o pano parte inclinado para fora; ao assentar, o tecido forma dobras diagonais.
    apron.shape_key_add(name="Basis")
    key = apron.shape_key_add(name="pendurado")
    for i, v in enumerate(apron.data.vertices):
        d = bib_top - v.co.z
        gather = 0.3 * max(0.0, 1 - d / 0.3) ** 1.3
        key.data[i].co.x = v.co.x * (1 - gather)
        key.data[i].co.y = hang_y - 0.10 * (d / L) ** 1.2 - 0.012 * math.sin(v.co.x * 23)
        key.data[i].co.z = v.co.z
    key.value = 1.0
    wall_obj.modifiers.new("colisao", "COLLISION")
    wall_obj.collision.thickness_outer = 0.002
    simulate_cloth(apron, frames=90, pressure=0.0, mass=0.012, stiffness=40, bending=1.2, floor=None, pin_group="pinos", rest_key="Basis")
    sub = apron.modifiers.new("subdiv", "SUBSURF")
    sub.levels = sub.render_levels = 3
    bpy.context.view_layer.objects.active = apron
    bpy.ops.object.modifier_apply(modifier="subdiv")
    sol = apron.modifiers.new("espessura", "SOLIDIFY")
    sol.thickness = 0.0009
    sol.offset = 1.0

    maps = la.embroidery_maps("bordado-avental", height_mm=90, px_per_mm=30, thread_mm=0.36)
    Wm, Hm = maps["size_mm"]
    W_uv = 0.62
    lc = (W_uv / 2, L - 0.12)
    rect = (lc[0] - Wm / 2000, lc[1] - Hm / 2000, Wm / 1000, Hm / 1000)
    mat = la.embroidered_textile("sarja_avental", CHARCOAL, "#c9c5bc", maps, rect, pitch=0.0004, kind="twill",
                                 thread_bump=0.8, thread_depth=0.0003, fabric_bump=0.7, thread_roughness=0.17, sheen=0.25,
                                 fabric_roughness=0.95, heather=0.08, slub=0.3)
    apron.data.materials.append(mat)
    la.displace_from_maps(apron, maps, rect, strength=0.0008)
    apron.modifiers.move(len(apron.modifiers) - 1, 0)

    # Alça de pescoço (25 mm): dos cantos do peito até o pino, passando por cima dele (torce 90°).
    me = apron.data
    import numpy as np
    co = np.array([v.co[:] for v in me.vertices])
    strap_mat = la.textile("sarja_alca", CHARCOAL, pitch=0.0004, kind="twill", bump=0.5, heather=0.06)
    peg_c = Vector((0.0, wall_y - 0.02 - 0.05, rail_z))
    r = 0.011 + 0.0012
    for side in (-1, 1):
        cand = co[(side * co[:, 0] > 0) & (co[:, 2] > co[:, 2].max() - 0.015)]
        corner = Vector(cand[np.argmax(side * cand[:, 0])]) + Vector((-side * 0.006, -0.001, -0.004))
        top = peg_c + Vector((side * r, 0, 0.0))
        pts, nrm = [], []
        n = 24
        for i in range(n + 1):
            t = i / n
            p = corner.lerp(top, t)
            pts.append(p)
            d = (top - corner).normalized()
            inplane = Vector((-d.z, 0, d.x)) * side
            nrm.append(inplane.lerp(Vector((0, 1, 0)), t ** 1.5))
        # Meia-volta sobre o pino.
        arc = []
        for i in range(1, 9):
            a = math.pi * i / 16
            arc.append(peg_c + Vector((side * r * math.cos(a), 0, r * math.sin(a))))
        pts += arc
        nrm += [Vector((0, 1, 0))] * len(arc)
        ribbon(f"alca_{side}", pts, 0.025, nrm, strap_mat)

    # Amarras da cintura (25 × 450 mm) pendendo junto às laterais da saia.
    for side in (-1, 1):
        sx = side * co[:, 0]
        edge = co[sx > sx.max() - 0.01]
        start = Vector(edge[np.argmax(edge[:, 2])]) + Vector((-side * 0.012, 0.007, -0.01))
        pts, nrm = [], []
        for i in range(40):
            t = i / 39
            pts.append(start + Vector((side * (0.03 * math.sin(min(t * 6, 1.57)) + 0.006 * math.sin(t * 5)), 0.004 * math.sin(t * 4.0), -0.45 * t)))
            nrm.append(Vector((1, 0, 0)).lerp(Vector((0.9, 0.4 * side, 0)), math.sin(t * 3.1) ** 2))
        ribbon(f"amarra_{side}", pts, 0.025, nrm, strap_mat)

    lib.world_hdri("interior", strength=0.25, tint="#e4e5e3")
    lib.area_light((-2.0, -0.9, 2.0), (0, 0, 1.4), 300, size=(0.9, 1.6), temperature=5800, name="janela")
    la.spot((0.15, -0.45, 2.75), (0.0, 0.0, 1.5), 70, size_deg=60, blend=0.7, radius=0.05, temperature=4000, name="spot")
    lib.area_light((1.2, -1.6, 1.4), (0, 0, 1.4), 40, size=(1.2, 1.2), temperature=5000, name="preenchimento", visible_glossy=False)
    cam = la.horizontal_camera((0.16, -1.25, 1.52), look_dir_deg=-7, lens=50, target_z=1.5, frame_h=1.2, fstop=4.0, focus=(0.0, -0.05, 1.4))
    return cam


def main():
    output, variant = lib.args()[:2]
    lib.reset()
    {"30-bordado-macro": bordado_macro, "20-cracha": cracha, "18-necessaire": necessaire_scene, "19-uniforme": uniforme}[variant]()
    lib.render(output)


main()
