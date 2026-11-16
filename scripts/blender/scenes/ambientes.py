"""Ambientes internos e sinalização — Meu Cabelo Mais.

Uso: blender -b -P ambientes.py -- <saida.png> <variante>
Variantes: 04-balcao-recepcao, 06-vidro-jateado, 07-sinalizacao-interna, 26-placa-de-porta.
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


# ---------------------------------------------------------------- peças comuns

def lathe(name, profile, material, location=(0, 0, 0), segments=64):
    """Sólido de revolução a partir de um perfil [(raio, z), ...] (de baixo para cima)."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    verts = [bm.verts.new((r, 0, z)) for r, z in profile]
    edges = [bm.edges.new((verts[i], verts[i + 1])) for i in range(len(verts) - 1)]
    bmesh.ops.spin(bm, geom=verts + edges, cent=(0, 0, 0), axis=(0, 0, 1), steps=segments, angle=math.tau, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    for p in mesh.polygons:
        p.use_smooth = True
    mesh.materials.append(material)
    sub = obj.modifiers.new("suave", "SUBSURF")
    sub.levels = sub.render_levels = 1
    return obj


def branch(base, height, material, seed=5, leaves=22, leaf=(0.022, 0.05), lean=(0.0, 0.0), stem_material=None, stem_radius=0.0018):
    """Galho simples (haste curva + folhas lanceoladas), tipo oliveira/eucalipto."""
    rnd = random.Random(seed)
    base = Vector(base)
    pts = []
    for i in range(9):
        t = i / 8
        pts.append(base + Vector((lean[0] * t * t * height, lean[1] * t * t * height, t * height)))
    curve = bpy.data.curves.new("haste", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = stem_radius
    curve.bevel_resolution = 2
    sp = curve.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts):
        p.co = (*co, 1)
    stem = bpy.data.objects.new("haste", curve)
    bpy.context.collection.objects.link(stem)
    curve.materials.append(stem_material or material)
    for i in range(leaves):
        t = 0.25 + 0.75 * i / leaves
        idx = t * 8
        a, b = pts[int(idx)], pts[min(int(idx) + 1, 8)]
        p = a.lerp(b, idx - int(idx))
        tangent = (b - a).normalized()
        side = math.tau * rnd.random()
        out = Vector((math.cos(side), math.sin(side), 0))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=12, ring_count=8)
        lf = bpy.context.object
        size = 1 - 0.45 * t
        lf.scale = (leaf[0] * 0.5 * size, leaf[1] * 0.5 * size, 0.0012)
        bpy.ops.object.transform_apply(scale=True)
        # Folha nasce na haste e aponta para fora e para cima.
        d = (out * 0.8 + tangent * 0.9).normalized()
        lf.rotation_euler = d.to_track_quat("Y", "Z").to_euler()
        lf.rotation_euler.rotate_axis("Y", rnd.uniform(-0.6, 0.6))
        lf.location = p + d * leaf[1] * 0.5 * size
        lf.data.materials.append(material)
        bpy.ops.object.shade_smooth()
    return stem


def leaf_material(name="folha", color="#5f6c5c"):
    mat = lib.principled(name, color, roughness=0.55, sheen=0.2)
    nodes, links = lib._nodes(mat)
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Subsurface Weight"].default_value = 0.15
    bsdf.inputs["Subsurface Radius"].default_value = (0.002, 0.003, 0.001)
    return mat


def ceramic(name="ceramica", color="#e4e0d6", roughness=0.62):
    mat = lib.principled(name, color, roughness=roughness, specular=0.4)
    nodes, links = lib._nodes(mat)
    lib._noise_bump(nodes, links, nodes["Principled BSDF"], scale=180, strength=0.06, distance=0.0006)
    return mat


# ---------------------------------------------------------------- 04 · balcão de recepção

def balcao():
    lib.setup_render(2000, 2500, samples=512)
    wall_mat = lib.plaster("microcimento_azul", "azul_original", scale=2.6, variation=0.1, bump=0.22, roughness=0.78, fine=900)
    floor_mat = lib.stone("piso_pedra", color="#cfc9be", vein="#bdb5a7", scale=0.7, roughness=0.42, vein_strength=0.25, stretch=(1, 3, 1))
    ceil_mat = lib.principled("forro", "#ece9e3", roughness=0.9)
    trav = la.travertine("travertino", base="#c6bcaa", band="#a29179", pore="#7d705d", band_scale=30, pores=0.85)
    wood = la.wood_grain("carvalho", light="#b8a387", dark="#8a7660", axis="Z", scale=40, roughness=0.55)
    dark = lib.principled("fundo_ripado", "#1d2027", roughness=0.8)
    steel = la.brushed("inox_monograma", color="#d7dade", roughness=0.18, anisotropy=0.75, fine=2500)

    # Arquitetura: parede em y=0 (frente para -Y), piso z=0, forro 2,80 m com sanca de 22 cm junto à parede.
    lib.box("parede", (7, 0.1, 3.2), location=(0, 0.05, 1.6), material=wall_mat)
    lib.box("piso", (7, 7, 0.02), location=(0, -3.5, -0.01), material=floor_mat)
    lib.box("forro", (7, 6.6, 0.05), location=(0, -0.22 - 3.3, 2.825), material=ceil_mat)
    lib.box("sanca_fundo", (7, 0.6, 0.05), location=(0, -0.1, 3.08), material=ceil_mat)
    lib.box("sanca_aba", (7, 0.02, 0.18), location=(0, -0.23, 2.76), material=ceil_mat)
    # Fita LED oculta na sanca: lava a parede de cima para baixo.
    lib.area_light((0, -0.16, 3.0), (0, -0.16, 0), 260, size=(6.5, 0.02), temperature=3000, name="sanca", visible_glossy=False)

    # Balcão: 2,20 × 0,60 m, altura 1,05 m; ripado de carvalho 30×30 mm, vão 12 mm; tampo travertino 40 mm.
    cx, front, depth, h = -0.15, -1.5, 0.6, 1.05
    lib.box("rodape", (2.1, depth - 0.12, 0.08), location=(cx, front + depth / 2 + 0.04, 0.04), material=dark)
    lib.box("corpo", (2.2, depth - 0.04, h - 0.08), location=(cx, front + depth / 2 + 0.02, 0.08 + (h - 0.08) / 2), material=dark)
    slat_w, gap = 0.03, 0.012
    n = int(2.2 / (slat_w + gap))
    x0 = cx - (n * (slat_w + gap) - gap) / 2 + slat_w / 2
    for i in range(n):
        s = lib.box(f"ripa_{i}", (slat_w, 0.03, h - 0.085), location=(x0 + i * (slat_w + gap), front + 0.015, 0.08 + (h - 0.085) / 2), bevel=0.0015, segments=2, material=wood)
        s.location.z += 0.0
    # Ripas também na lateral visível (x+).
    for i in range(int((depth - 0.04) / (slat_w + gap))):
        lib.box(f"ripa_lat_{i}", (0.03, slat_w, h - 0.085), location=(cx + 1.1 + 0.015, front + 0.03 + slat_w / 2 + i * (slat_w + gap), 0.08 + (h - 0.085) / 2), bevel=0.0015, segments=2, material=wood)
    top = lib.box("tampo", (2.3, depth + 0.03, 0.04), location=(cx, front + depth / 2 - 0.015, h + 0.02), bevel=0.002, segments=3, material=trav)

    # Monograma em aço inox escovado: 0,72 m de altura, chapa 15 mm, afastado 25 mm da parede.
    mono = lib.import_logo("mcm-monograma-uma-cor-preto", height=0.8, depth=0.015, bevel=0.0012, name="monograma")
    mono.rotation_euler = (math.radians(90), 0, 0)
    mono.location = (cx, -(0.025 + 0.0075), 1.93)
    mono.data.materials.append(steel)

    # Objetos sobre o tampo: vaso cerâmico fosco com galho, porta-cartões em travertino.
    top_z = h + 0.04
    vase = lathe("vaso", [(0.0, 0), (0.05, 0.0), (0.062, 0.03), (0.07, 0.11), (0.06, 0.2), (0.032, 0.25), (0.026, 0.27), (0.03, 0.285), (0.024, 0.285), (0.02, 0.26), (0.0, 0.25)], ceramic("ceramica", "#d3cdc1", 0.7), location=(cx - 0.42, front + 0.3, top_z))
    leaf = leaf_material()
    stem = lib.principled("haste_mat", "#5a5246", roughness=0.7)
    branch((cx - 0.42, front + 0.3, top_z + 0.2), 0.62, leaf, seed=4, leaves=34, leaf=(0.018, 0.065), lean=(0.45, 0.08), stem_material=stem)
    branch((cx - 0.415, front + 0.305, top_z + 0.2), 0.48, leaf, seed=9, leaves=24, leaf=(0.018, 0.06), lean=(-0.4, -0.1), stem_material=stem)
    branch((cx - 0.42, front + 0.31, top_z + 0.2), 0.36, leaf, seed=13, leaves=16, leaf=(0.017, 0.055), lean=(0.15, -0.3), stem_material=stem)
    holder = lib.box("porta_cartoes", (0.1, 0.06, 0.025), location=(cx + 0.5, front + 0.17, top_z + 0.0125), bevel=0.002, segments=2, material=trav)
    card_mat = lib.paper("cartao", "papel")
    for i in range(4):
        lib.box(f"cartao_{i}", (0.09, 0.0006, 0.05), location=(cx + 0.5, front + 0.17 + 0.006 - i * 0.0009, top_z + 0.008 + 0.0245), rotation=(math.radians(-10), 0, 0), material=card_mat)

    # Luz: janela à esquerda (fora de quadro), downlights quentes sobre o balcão, ambiente baixo.
    lib.world_hdri("interior", strength=0.25, rotation=90, tint="#e8e4dc")
    win = (-3.6, -2.4, 2.0)
    lib.area_light(win, (0.0, -0.6, 1.5), 750, size=(1.4, 2.0), temperature=5600, name="janela", visible_glossy=False)
    la.spot((cx - 0.5, -1.15, 2.79), (cx - 0.5, -1.2, 1.0), 90, size_deg=50, blend=0.7, radius=0.03, temperature=3000, name="down_1")
    la.spot((cx + 0.55, -1.15, 2.79), (cx + 0.55, -1.2, 1.0), 90, size_deg=50, blend=0.7, radius=0.03, temperature=3000, name="down_2")
    # Reflexos do aço: sala clara atrás da câmera (janela e parede), mais escura embaixo.
    la.gradient_card((-1.2, -5.6, 2.2), (cx, 0, 1.98), size=(5, 3.2), top="#f3f0ea", bottom="#4a4743", strength=2.0, split=0.55, softness=0.18)

    cam = la.horizontal_camera((0.45, -3.9, 1.5), look_dir_deg=-10, lens=50, target_z=1.56, frame_h=3.85, fstop=8, focus=(cx, -0.03, 1.8))
    return cam


def plant(base, height, material, seed=3, leaves=40, leaf=(0.12, 0.22), spread=0.45, stem_material=None):
    """Planta de folhas largas (tipo ficus-lyrata), só para fundo desfocado."""
    rnd = random.Random(seed)
    base = Vector(base)
    for k in range(3):
        top = base + Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), height * rnd.uniform(0.75, 1.0)))
        curve = bpy.data.curves.new("tronco", "CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = 0.012
        sp = curve.splines.new("POLY")
        sp.points.add(1)
        sp.points[0].co = (*base, 1)
        sp.points[1].co = (*top, 1)
        st = bpy.data.objects.new("tronco", curve)
        bpy.context.collection.objects.link(st)
        curve.materials.append(stem_material or material)
        for i in range(leaves // 3):
            t = 0.35 + 0.65 * rnd.random()
            p = base.lerp(top, t)
            ang = rnd.uniform(0, math.tau)
            d = Vector((math.cos(ang), math.sin(ang), rnd.uniform(0.2, 0.9))).normalized()
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=16, ring_count=10)
            lf = bpy.context.object
            sz = rnd.uniform(0.7, 1.15)
            lf.scale = (leaf[0] * 0.5 * sz, leaf[1] * 0.5 * sz, 0.004)
            bpy.ops.object.transform_apply(scale=True)
            lf.rotation_euler = d.to_track_quat("Y", "Z").to_euler()
            lf.rotation_euler.rotate_axis("Y", rnd.uniform(-0.8, 0.8))
            lf.location = p + d * leaf[1] * 0.5 * sz
            lf.data.materials.append(material)
            bpy.ops.object.shade_smooth()


# ---------------------------------------------------------------- 06 · vidro jateado

def vidro():
    lib.setup_render(2000, 2500, samples=640)
    # Arte da película: logotipo completo (uma cor) com 42 cm de largura.
    logo_w = 0.42
    vb, _ = lib.logo_inner("mcm-uma-cor-preto")
    logo_h = logo_w * vb[3] / vb[2]
    mw, mh = logo_w * 1000 + 20, logo_h * 1000 + 20
    mask = la.art_png("vidro-jateado-logo", mw, mh, la.logo("mcm-uma-cor-preto", mw / 2, mh / 2, logo_h * 1000), px_per_mm=8)

    door_w, door_h, glass_t = 0.9, 2.1, 0.010
    cx_logo, cz_logo = 0.0, 1.5
    # Rect da máscara em fração da face da porta (UV 0-1; origem no canto inferior esquerdo).
    rect = ((cx_logo - mw / 2000 + door_w / 2) / door_w, (cz_logo - mh / 2000) / door_h, mw / 1000 / door_w, mh / 1000 / door_h)
    gmat = la.frosted_glass("vidro_porta", mask, mask_rect=rect, frost_roughness=0.55, film_weight=0.22, film="#eef0ee")
    clear = lib.principled("vidro_fixo", "#eef3f2", roughness=0.0, transmission=1.0, ior=1.5)
    door = lib.card("porta_vidro", door_w, door_h, glass_t, gmat, edge_material=lib.principled("borda_vidro", "#c9ddd6", roughness=0.05, transmission=1.0, ior=1.5))
    door.rotation_euler = (math.radians(90), 0, 0)
    door.location = (0, 0, door_h / 2)
    side = lib.card("vidro_fixo", 1.0, door_h, glass_t, clear)
    side.rotation_euler = (math.radians(90), 0, 0)
    side.location = (-door_w / 2 - 0.035 - 0.5, 0, door_h / 2)
    side2 = lib.card("vidro_fixo2", 1.0, door_h, glass_t, clear)
    side2.rotation_euler = (math.radians(90), 0, 0)
    side2.location = (door_w / 2 + 0.035 + 0.5, 0, door_h / 2)

    # Perfis em alumínio anodizado grafite, 35 × 45 mm; travessa superior e bandeira.
    prof = lib.principled("perfil_grafite", "#2b2e34", roughness=0.35, metallic=0.85)
    for x in (-door_w / 2 - 0.0175, door_w / 2 + 0.0175, -door_w / 2 - 0.035 - 1.0 - 0.0175, door_w / 2 + 0.035 + 1.0 + 0.0175):
        lib.box("montante", (0.035, 0.045, door_h), location=(x, -0.005, door_h / 2), bevel=0.001, segments=2, material=prof)
    lib.box("travessa", (4, 0.045, 0.05), location=(0, -0.005, door_h + 0.025), bevel=0.001, segments=2, material=prof)
    lib.box("piso_trilho", (4, 0.045, 0.012), location=(0, -0.005, 0.006), bevel=0.001, segments=2, material=prof)
    bandeira = lib.card("bandeira", 4, 0.6, glass_t, clear)
    bandeira.rotation_euler = (math.radians(90), 0, 0)
    bandeira.location = (0, 0, door_h + 0.05 + 0.3)

    # Puxador: barra inox Ø25 mm × 600 mm, com dois afastadores de 50 mm.
    steel = la.brushed("inox_puxador", color="#d5d8dc", roughness=0.16, axis="Z", fine=6000)
    hx = door_w / 2 - 0.09
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.0125, depth=0.6, location=(hx, -glass_t - 0.05 - 0.0125, 1.05))
    bar = bpy.context.object
    lib.planar_uv(bar, axes=(2, 0))
    bar.data.materials.append(steel)
    bev = bar.modifiers.new("b", "BEVEL"); bev.width = 0.003; bev.segments = 4
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    for z in (0.85, 1.25):
        la.standoff((hx, -glass_t, z), normal=(0, -1, 0), diameter=0.014, length=0.05, material=steel)

    # Sala de cá (corredor): piso em pedra, parede lateral fora de quadro.
    floor_mat = la.travertine("piso_travertino", base="#cbc3b5", band="#b3a690", pore="#8f8371", band_scale=8, pores=0.4, roughness=0.5)
    lib.box("piso", (8, 10, 0.02), location=(0, 0, -0.01), material=floor_mat)
    # Sala de lá (desfocada): parede em microcimento azul atrás do logo, reboco pérola nas laterais,
    # aparador de madeira, planta, arandela quente e janela clara à direita.
    back_blue = lib.plaster("parede_azul", "azul_original", scale=2, variation=0.08)
    back_perola = lib.plaster("parede_perola", "perola", scale=2, variation=0.05)
    lib.box("parede_fundo", (2.6, 0.1, 3.0), location=(-0.75, 4.05, 1.5), material=back_blue)
    lib.box("parede_fundo_e", (3, 0.1, 3.0), location=(-3.55, 4.05, 1.5), material=back_perola)
    lib.box("parede_fundo_d", (3, 0.1, 3.0), location=(2.05, 4.05, 1.5), material=back_perola)
    lib.box("forro", (8, 8, 0.05), location=(0, 2, 2.75), material=lib.principled("forro", "#ebe8e2", roughness=0.9))
    wood = la.wood_grain("carvalho_aparador", axis="X", scale=30)
    lib.box("aparador", (1.4, 0.42, 0.06), location=(-0.6, 3.75, 0.78), bevel=0.003, material=wood)
    for x in (-1.25, 0.05):
        lib.box("pe", (0.05, 0.38, 0.75), location=(x, 3.75, 0.375), material=wood)
    lathe("tigela_fundo", [(0.0, 0), (0.06, 0), (0.12, 0.05), (0.14, 0.08), (0.0, 0.08)], ceramic("ceramica_fundo", "#cfc8bb"), location=(-0.05, 3.78, 0.81))
    leaf = leaf_material("folha_grande", "#4e5d4b")
    pot = lathe("vaso_planta", [(0.0, 0), (0.2, 0), (0.24, 0.42), (0.0, 0.42)], ceramic("ceramica_planta", "#8f877b", 0.8), location=(-1.5, 3.25, 0))
    plant((-1.5, 3.25, 0.4), 1.5, leaf, seed=6, leaves=48, stem_material=lib.principled("tronco", "#5a4f42", roughness=0.8))
    sconce = lib.emission("arandela", "#ffd9a8", strength=30)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.09, depth=0.02, location=(1.15, 3.98, 1.75), rotation=(math.radians(90), 0, 0))
    bpy.context.object.data.materials.append(sconce)
    lib.point_light((1.15, 3.85, 1.75), 60, radius=0.08, temperature=2800, name="arandela_luz")
    lib.area_light((-0.6, 3.0, 2.68), (-0.6, 3.6, 0.8), 160, size=(1.6, 0.3), temperature=3000, name="sanca_fundo", visible_glossy=False)
    # Janela da sala de lá (parede lateral direita): luz fria e forte.
    win = lib.emission("janela_fundo", "#eef3f6", strength=6)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(3.2, 2.6, 1.4), rotation=(0, math.radians(90), 0))
    w = bpy.context.object
    w.scale = (2.2, 2.2, 1)
    w.data.materials.append(win)
    lib.area_light((3.0, 2.6, 1.5), (0, 2.6, 1.0), 900, size=(2, 2), temperature=6000, name="janela_luz", visible_glossy=False)

    # Lado de cá: luz geral suave (forro) e reflexo discreto do corredor no vidro.
    lib.world_hdri("interior", strength=0.35, rotation=0, tint="#e9e6e0")
    lib.area_light((0.3, -1.6, 2.65), (0.3, -0.6, 0.8), 150, size=(1.2, 1.2), temperature=3500, name="luz_corredor", visible_glossy=False)
    la.gradient_card((0.6, -3.8, 1.6), (0, 0, 1.5), size=(4, 2.6), top="#9a978f", bottom="#3a3936", strength=0.5, split=0.6, softness=0.3)
    # Janela do corredor atrás da câmera: faixa vertical clara refletida no vidro (lado esquerdo).
    lib.reflection_card((-1.45, -3.6, 1.6), (0, 0, 1.5), size=(0.5, 2.4), color="#f4f2ee", strength=0.9, name="janela_refletida")

    cam = la.horizontal_camera((0.3, -2.25, 1.48), look_dir_deg=-6, lens=65, target_z=1.46, frame_h=2.25, fstop=2.0, focus=(0.0, -0.002, 1.5))
    return cam


# ---------------------------------------------------------------- 07 · sinalização interna

INK = "#1d2027"


def arte_direcional(w=400, h=300):
    pad = 34
    c = [la.logo("mcm-monograma-uma-cor-preto", pad + 17, pad + 20, 40, color=INK)]
    c.append(f'<rect x="{pad}" y="{pad + 58}" width="{w - 2 * pad}" height="0.7" fill="{INK}"/>')
    rows = (("RECEPÇÃO", "left"), ("ATENDIMENTO", "right"), ("SALA 01", "right"))
    y0, step, size = pad + 104, 54, 16
    for i, (txt, d) in enumerate(rows):
        y = y0 + i * step
        c.append(la.svg_text(txt, pad, y, size, weight=400, tracking=0.2, anchor="start", fill=INK))
        c.append(la.arrow(w - pad - 46, y - size * 0.36, 46, 1.5, direction=d, fill=INK, head=8))
        if i < len(rows) - 1:
            c.append(f'<rect x="{pad}" y="{y + step / 2 - 6}" width="{w - 2 * pad}" height="0.35" fill="{INK}" fill-opacity="0.55"/>')
    return la.art_png("placa-direcional", w, h, "".join(c), px_per_mm=10)


def arte_sala(text="SALA 01", w=200, h=70, size=13.5):
    c = [la.logo("mcm-monograma-uma-cor-preto", 33, h / 2, 40, color=INK)]
    c.append(f'<rect x="62" y="{h / 2 - 17}" width="0.6" height="34" fill="{INK}"/>')
    c.append(la.svg_text(text, 78, h / 2 + size * 0.36, size, weight=400, tracking=0.22, anchor="start", fill=INK))
    return la.art_png(f"placa-{text.lower().replace(' ', '-')}", w, h, "".join(c), px_per_mm=14)


def sinalizacao():
    lib.setup_render(2000, 2500, samples=512)
    wall = lib.plaster("reboco_perola", "#d6d3cb", scale=4.5, variation=0.06, bump=0.9, roughness=0.9, fine=260)
    alu = la.brushed("aluminio_direcional", color="#c9ccd0", roughness=0.26, anisotropy=0.7, fine=7000,
                     mask=arte_direcional(), fill=INK, fill_roughness=0.45)
    alu2 = la.brushed("aluminio_sala", color="#c9ccd0", roughness=0.26, anisotropy=0.7, fine=7000,
                      mask=arte_sala(), fill=INK, fill_roughness=0.45)
    edge = la.brushed("aluminio_borda", color="#d4d6da", roughness=0.18, anisotropy=0.3, fine=7000)
    cap = la.brushed("inox_afastador", color="#d9dbdf", roughness=0.14, anisotropy=0.4, axis="Y", fine=5000)

    # Parede com vão de porta à direita (0,80 × 2,10 m), batente em carvalho, folha laqueada pérola.
    door_x0, door_w = 0.62, 0.82
    lib.box("parede_esq", (4, 0.12, 3.0), location=(door_x0 - 2, 0.06, 1.5), material=wall)
    lib.box("parede_dir", (2, 0.12, 3.0), location=(door_x0 + door_w + 1, 0.06, 1.5), material=wall)
    lib.box("parede_sup", (door_w, 0.12, 0.9), location=(door_x0 + door_w / 2, 0.06, 2.1 + 0.45), material=wall)
    oak = la.wood_grain("carvalho_batente", light="#c2b6a3", dark="#a39480", axis="Z", scale=40, roughness=0.5)
    jw = 0.07
    lib.box("batente_e", (jw, 0.14, 2.1 + jw), location=(door_x0 + jw / 2, 0.06, (2.1 + jw) / 2), bevel=0.0015, material=oak)
    lib.box("batente_d", (jw, 0.14, 2.1 + jw), location=(door_x0 + door_w - jw / 2, 0.06, (2.1 + jw) / 2), bevel=0.0015, material=oak)
    oak_h = la.wood_grain("carvalho_travessa", light="#c2b6a3", dark="#a39480", axis="X", scale=40, roughness=0.5)
    lib.box("batente_s", (door_w - 2 * jw, 0.14, jw), location=(door_x0 + door_w / 2, 0.06, 2.1 + jw / 2), bevel=0.0015, material=oak_h)
    lacquer = lib.principled("laca_perola", "#d9d5cc", roughness=0.32, coat=0.3)
    lib.box("folha", (door_w - 2 * jw, 0.04, 2.1), location=(door_x0 + door_w / 2, 0.035, 1.05), bevel=0.002, material=lacquer)
    # Maçaneta alavanca em inox.
    hz = 1.02
    hx = door_x0 + jw + 0.07
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.026, depth=0.008, location=(hx, 0.011, hz), rotation=(math.radians(90), 0, 0))
    bpy.context.object.data.materials.append(cap)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.009, depth=0.05, location=(hx, -0.01, hz), rotation=(math.radians(90), 0, 0))
    bpy.context.object.data.materials.append(cap)
    lever = lib.box("alavanca", (0.13, 0.016, 0.016), location=(hx + 0.065, -0.031, hz), bevel=0.006, segments=4, material=cap)

    # Placa direcional 400 × 300 mm, alumínio 3 mm, afastadores Ø16 × 20 mm.
    pw, ph = 0.40, 0.30
    la.sign_plate("direcional", pw, ph, 0.003, alu, cx=-0.1, cz=1.52, gap=0.02, edge_material=edge,
                  standoffs=[(sx * (pw / 2 - 0.022), sz * (ph / 2 - 0.022)) for sx in (-1, 1) for sz in (-1, 1)],
                  standoff_material=cap)
    # Placa de sala 200 × 70 mm junto ao batente, lado da fechadura, a 1,50 m.
    la.sign_plate("sala", 0.2, 0.07, 0.003, alu2, cx=door_x0 - 0.16, cz=1.5, gap=0.012, edge_material=edge,
                  standoffs=[(sx * 0.085, 0) for sx in (-1, 1)], standoff_material=cap, cap_d=0.012, barrel_d=0.01)

    # Luz rasante: linear embutida no forro junto à parede, quente; janela lateral suave; ambiente baixo.
    for x in (-0.1, 0.42):
        la.spot((x, -0.28, 2.75), (x, 0.0, 1.2), 260, size_deg=75, blend=0.55, radius=0.035, temperature=4300, name="rasante")
    lib.area_light((-3.2, -2.2, 1.7), (0, 0, 1.4), 90, size=(1.2, 1.8), temperature=6200, name="janela", visible_glossy=False)
    lib.world_hdri("interior", strength=0.2, tint="#e4e5e3")
    # Reflexo do alumínio: o espelho do olhar da câmera vai para trás e à esquerda.
    la.gradient_card((-1.3, -3.4, 1.8), (-0.1, 0, 1.5), size=(4.5, 3), top="#f2f1ed", bottom="#5a5853", strength=1.8, split=0.5, softness=0.22)

    cam = la.horizontal_camera((0.62, -2.1, 1.5), look_dir_deg=-12, lens=50, target_z=1.42, frame_h=1.9, fstop=5.6, focus=(-0.05, -0.02, 1.52))
    return cam


# ---------------------------------------------------------------- 26 · placa de porta

def placa_porta():
    lib.setup_render(2000, 2500, samples=768)
    W, H, T = 200, 70, 0.003
    # Arte gravada: filete vertical e texto; o monograma é relevo (geometria do SVG), fora da máscara.
    size = 10.5
    art = (f'<rect x="61.7" y="{H / 2 - 16}" width="0.5" height="32" fill="#000"/>'
           + la.svg_text("ATENDIMENTO", 75, H / 2 + size * 0.36, size, weight=400, tracking=0.22, anchor="start"))
    mask = la.art_png("placa-porta-gravacao", W, H, art, px_per_mm=30)
    soft = lib.blur_mask(mask, 3)
    steel = la.brushed("inox_placa", color="#d3d6da", roughness=0.2, anisotropy=0.8, fine=14000, bump=0.05,
                       mask=mask, mask_blur=soft, fill="#202329", fill_roughness=0.75, depth=0.00025)
    edge = la.brushed("inox_borda", color="#dcdfe3", roughness=0.1, anisotropy=0.2, fine=14000)
    relief = la.polished("inox_relevo", "#dfe2e6", roughness=0.06)

    # Porta em carvalho claro (lâmina natural), espessura 40 mm; aresta à direita com folga para o batente.
    oak = la.wood_grain("carvalho_porta", light="#c2b39c", dark="#9c8a71", axis="Z", scale=60, roughness=0.42, coat=0.15, ring_contrast=0.8)
    oak_edge = la.wood_grain("carvalho_topo", light="#b9a88e", dark="#9b886e", axis="Z", scale=55, roughness=0.5)
    door_r = 0.36
    lib.box("porta", (0.9, 0.04, 2.1), location=(door_r - 0.45, 0.02, 1.05), bevel=0.0015, segments=3, material=oak)
    # Batente e guarnição em laca pérola; parede em reboco.
    lacquer = lib.principled("laca_perola", "#d6d2c8", roughness=0.35, coat=0.25)
    lib.box("batente", (0.04, 0.16, 2.2), location=(door_r + 0.004 + 0.02, 0.06, 1.1), bevel=0.001, material=lacquer)
    lib.box("guarnicao", (0.07, 0.015, 2.2), location=(door_r + 0.004 + 0.035, -0.0275, 1.1), bevel=0.002, segments=3, material=lacquer)
    wall = lib.plaster("reboco_perola", "#d6d3cb", scale=4.5, variation=0.05, bump=0.6, roughness=0.9, fine=260)
    lib.box("parede", (2, 0.12, 3), location=(door_r + 0.074 + 1, 0.04, 1.5), material=wall)

    # Placa 200 × 70 × 3 mm colada na porta, a 1,50 m, próxima à aresta (lado da fechadura).
    cx, cz = door_r - 0.03 - 0.1, 1.5
    plate = la.rounded_plate("placa", W / 1000, H / 1000, T, 0.003, steel, edge_material=edge, chamfer=0.0005)
    plate.rotation_euler = (math.radians(90), 0, 0)
    plate.location = (cx, -T, cz)
    mono = lib.import_logo("mcm-monograma-uma-cor-preto", height=0.042, depth=0.0016, bevel=0.00025, name="monograma_relevo")
    mono.rotation_euler = (math.radians(90), 0, 0)
    mono.location = (cx - W / 2000 + 0.032, -T - 0.0006, cz)
    mono.data.materials.append(relief)

    # Luz: janela à esquerda, rasante e fria; spot quente do forro; ambiente baixo.
    lib.world_hdri("interior", strength=0.3, tint="#e6e6e3")
    lib.area_light((-1.6, -0.9, 1.75), (cx, 0, cz), 260, size=(0.9, 1.4), temperature=5800, name="janela", visible_glossy=False)
    la.spot((cx + 0.1, -0.5, 2.7), (cx, 0, cz), 60, size_deg=40, blend=0.6, radius=0.03, temperature=3600, name="spot")
    # Reflexos do inox: o espelho do olhar da câmera vai para a direita-frente.
    la.gradient_card((cx + 0.55, -1.0, 1.6), (cx, 0, cz), size=(1.2, 1.0), top="#f3f1ec", bottom="#3f3d3a", strength=2.2, split=0.5, softness=0.18)

    # Câmera macro: 85 mm, f/4, a 30° da normal da porta; foco no monograma.
    ang = math.radians(28)
    dist = 0.62
    loc = (cx - dist * math.sin(ang), -dist * math.cos(ang), cz + 0.0)
    cam = la.horizontal_camera(loc, look_dir_deg=28.5, lens=70, fstop=4.0, focus=(cx - 0.06, -T, cz))
    return cam


def main():
    output, variant = lib.args()[:2]
    lib.reset()
    {"04-balcao-recepcao": balcao, "06-vidro-jateado": vidro, "07-sinalizacao-interna": sinalizacao, "26-placa-de-porta": placa_porta}[variant]()
    lib.render(output)


main()
