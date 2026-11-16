"""Embalagens MeuCabeloMais — nova identidade MCM (papel e hot stamping por universo).

Uso: scripts/render-scene.sh embalagens <saida.png> <variante>
Variantes: 14-sacola-premium, 15-caixa-rigida, 16-frasco-cosmetico, 17-etiqueta-adesivo,
28-kit-presente-aberto, 29-fita-personalizada.

Acabamentos comuns: papel carvão texturizado/laminação soft-touch, hot stamping prata,
fita gorgorão/cetim azul original ou pervinca, papel de seda pérola com o padrão oficial,
vidro jateado azul-gelo e metal escovado.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
from mathutils import Matrix, Vector, noise

import lib
import lib_embalagens as E

output, variant = lib.args()[:2]

# Acabamentos por universo (tokens de src/content/paleta.mjs via lib.P):
#   azul          → papel petróleo, hot stamping champagne
#   claro         → papel champagne, hot stamping bronze
#   institucional → papel terracota, hot stamping champagne
_U = {"azul": (lib.P["petroleo"], lib.P["champagne"]), "claro": (lib.P["champagne"], lib.P["bronze"]),
      "institucional": (lib.P["terracota"], lib.P["champagne"])}
CARVAO_PAPEL, FOIL = _U.get(lib.UNIVERSO, _U["azul"])
# Tinta impressa sobre o papel de marca: petróleo no papel champagne (claro), champagne nos demais.
TINTA = lib.P["petroleo"] if lib.UNIVERSO == "claro" else lib.P["champagne"]
TINTA_SEC = lib.P["taupe"] if lib.UNIVERSO == "claro" else lib.P["areiaClara"]


# ---------------------------------------------------------------- artes compartilhadas

def tissue_art():
    """Papel de seda pérola com o padrão oficial em pervinca (tile de 252 mm, 14 células)."""
    return E.raster("seda-padrao", 252, 252, lib.pattern(252, 252, cell=18, color="pervinca", opacity=0.42), px_per_mm=8)


def foil_mask(name, w_mm, h_mm, content, ppm=14):
    return E.raster(name, w_mm, h_mm, content, px_per_mm=ppm)


def studio_backdrop(color="perola", y=0.9, floor_z=-0.6, width=6, variation=0.05):
    wall = lib.plaster("parede", color=color, scale=2.2, variation=variation, bump=0.15, roughness=0.9)
    # lib.sweep ergue a parede em -y local; gira 180° para a parede ficar atrás do produto (em +y).
    obj = lib.sweep(wall, width=width, depth=4, height=4, radius=0.6, location=(0, y - 2, floor_z))
    obj.rotation_euler.z = math.pi
    return obj


def travertine(name="travertino", scale=1.0):
    return E.travertine(name, scale=scale)


# ---------------------------------------------------------------- 14 sacola

def sacola():
    lib.setup_render(2000, 2500, samples=512)
    W, D, H = 0.24, 0.10, 0.30
    logo = E.logo_at("mcm-uma-cor-preto", 120, 300 - 150, width=86)
    mask = foil_mask("sacola-frente", 240, 300, logo, ppm=14)
    front = E.pkg_paper("sacola_frente", CARVAO_PAPEL, foil=mask, foil_color=FOIL, roughness=0.5, specular=0.45, linen=0.0, tooth=0.03, sheen=0.08)
    plain = E.pkg_paper("sacola_lisa", CARVAO_PAPEL, roughness=0.5, specular=0.45, tooth=0.03, sheen=0.08)
    inner = E.pkg_paper("sacola_dentro", "#2a2d34", roughness=0.85, specular=0.3, tooth=0.06)
    bag = E.shopping_bag("sacola", W, D, H, [front, plain, inner], t=0.0011, pinch=0.009)

    # Alças de gorgorão pervinca coladas por dentro, com torção natural de 90° nas pernas.
    rib = E.ribbon_mat("gorgorao", "pervinca", kind="grosgrain")
    a, rw, tilt = 0.048, 0.015, math.radians(5)
    handles = []
    for side in (-1, 1):
        y0 = side * (D / 2 - 0.0011 - 0.0006)
        def Y(z):
            return y0 + side * max(0.0, z - H) * math.tan(tilt)
        ctrl = [(-a, H - 0.05), (-a, H - 0.01), (-a * 1.04, H + 0.03), (-a * 0.86, H + 0.075), (-a * 0.45, H + 0.104), (0, H + 0.112)]
        ctrl = ctrl + [(-x, z) for x, z in reversed(ctrl[:-1])]
        pts = E.catmull([(x, Y(z), z) for x, z in ctrl], steps=16)
        pts = E.resample(pts, 0.001)

        def hint(i, p, f, side=side):
            phi = E.smoothstep(H + 0.003, H + 0.05, p.z) * math.pi / 2
            return Vector((math.cos(phi), math.sin(phi) * side, 0))
        handles.append(E.strip(f"alca_{side}", pts, rw, hint, rib, thickness=0.0006, segs=4, offset=0))

    def ymax(x, z):
        # Alças: pernas em |x|≈a, encostadas à parede e torcendo acima da borda.
        near = math.exp(-((abs(x) - a) / 0.016) ** 2)
        lift = E.smoothstep(H - 0.01, H + 0.03, z)
        free = D / 2 - 0.004 + 0.012 * E.smoothstep(H, H + 0.12, z)
        return free - near * lift * 0.018
    def xlim(y, z):
        # Lateral vincada para dentro no topo (mesma lei de E.shopping_bag).
        pinch = (0.0015 + 0.009 * (z / H) ** 3) * (1 - min(1.0, abs(y) / (D / 2)))
        return W / 2 - pinch - 0.0011 - 0.0025
    seda = E.tissue("seda", "papel", art=tissue_art(), translucency=0.35)
    sheets = [
        E.tissue_puff("seda_a", W / 2 - 0.004, D / 2 - 0.004, H - 0.12, H, heights=(0.15, 0.10, 0.165, 0.09), flare=(0.06, 0.012),
                      petals=5, seed=4, material=seda, phase=0.25, ymax=ymax, xlim=xlim, crinkle=0.0032, folds=0.007),
        E.tissue_puff("seda_b", W / 2 - 0.004, D / 2 - 0.004, H - 0.10, H - 0.005, heights=(0.11, 0.17, 0.08, 0.14), flare=(0.025, 0.004),
                      petals=4, seed=9, material=seda, phase=1.05, ymax=ymax, xlim=xlim, crinkle=0.003, folds=0.005, scale_xy=0.72),
    ]

    group = E.parent_all([bag] + handles + sheets, "sacola_grp", rotation=(0, 0, math.radians(-24)))

    # Bloco de travertino como apoio e parede pérola.
    stone = travertine()
    lib.box("bloco", (0.78, 0.42, 0.6), location=(0.05, 0.04, -0.3), bevel=0.004, segments=3, material=stone)
    studio_backdrop("perola", y=0.75, floor_z=-0.6)

    lib.world_hdri("interior", strength=0.06, rotation=120, tint="#f1f1ef")
    sun_deg = (58, 0, -42)
    lib.sun(direction_deg=sun_deg, strength=3.0, angle=1.2, temperature=5400)
    lib.foliage((0.42, 0.72, 0.42), sun_deg, distance=1.5, count=64, spread=(0.55, 0.45), leaf=(0.03, 0.085), seed=5)
    lib.area_light((1.3, -1.2, 0.6), (0, 0, 0.2), 14, size=(1.0, 1.0), temperature=5600, name="rebatedor", visible_glossy=False)
    # Foil: a direção espelhada da câmera na frente da sacola aponta para -x; o card pega a metade de cima.
    lib.reflection_card((-1.25, -0.72, 0.40), (0, -0.05, 0.17), size=(1.4, 0.7), color="#f3f3f1", strength=2.2, name="softbox_foil")
    lib.reflection_card((1.6, -0.4, 0.5), (0, 0, 0.18), size=(0.6, 1.2), color="#ecedee", strength=0.6, name="faixa_lateral")
    lib.camera((0.32, -1.55, 0.36), (0.02, 0, 0.215), lens=85, fstop=4.0, focus=(0.0, -0.07, 0.17))

# ---------------------------------------------------------------- 15 caixa rígida

def rigid_box(L, W, Hb, Hl, outer, lid_art_mask, liner="papel", wall=0.0022, lid_wall=0.0022, name="caixa", linen=0.9):
    """Caixa rígida tampa-e-fundo revestida (papelão 2 mm + papel texturizado). Retorna (base, tampa, dims)."""
    Ll, Wl = L + 2 * lid_wall + 0.0006, W + 2 * lid_wall + 0.0006
    paper_kw = dict(roughness=0.66, specular=0.38, linen=linen, linen_scale=800, tooth=0.04, sheen=0.14)
    top = E.pkg_paper(f"{name}_tampa_topo", outer, foil=lid_art_mask, foil_color=FOIL, **paper_kw)
    side = E.pkg_paper(f"{name}_lateral", outer, **paper_kw)
    inner_base = E.interior_band(f"{name}_forro", outer, liner, Hb - 0.014)
    inner_lid = E.interior_band(f"{name}_forro_tampa", outer, liner, 1.0)
    base = E.tray(f"{name}_fundo", L, W, Hb, wall, [side, side, side, inner_base], open_side="top")
    lid = E.tray(f"{name}_tampa", Ll, Wl, Hl, lid_wall, [top, side, side, inner_lid], open_side="bottom")
    return base, lid, (Ll, Wl)


def caixa():
    lib.setup_render(2400, 1600, samples=512)
    L, W, Hb, Hl = 0.30, 0.22, 0.085, 0.032
    Ll, Wl = L + 0.0050, W + 0.0050
    mask = foil_mask("caixa-tampa", Ll * 1000, Wl * 1000, E.logo_at("mcm-monograma-uma-cor-preto", Ll * 500, Wl * 500, height=74), ppm=14)
    base, lid, (Ll, Wl) = rigid_box(L, W, Hb, Hl, CARVAO_PAPEL, mask)
    dx = 0.046
    lid.location = (dx, 0, Hb - Hl + 0.0022)

    # Seda dentro do fundo (visível pela fresta), mais baixa que a parede da tampa que entra na caixa.
    seda = E.tissue("seda", "papel", art=tissue_art(), translucency=0.3)
    cr = E.crinkle_field(seed=7, scale=34, amp=0.0045, ridge=1.0)
    ix, iy = L / 2 - 0.0026, W / 2 - 0.0026

    lid_wall_x = -Ll / 2 + dx
    y_r, rw, rt = -0.035, 0.025, 0.0005
    slot_z = 0.064

    def ribbon_z(x):
        # Sai de baixo da parede da tampa (base em z≈0,055) e sobe até repousar sobre a seda.
        return 0.050 + (slot_z - 0.050) * E.smoothstep(lid_wall_x - 0.002, lid_wall_x - 0.02, x)

    def h(x, y):
        # Na fresta a seda sobe (≈2 cm abaixo da borda); sob a tampa fica abaixo da parede da tampa.
        edge = min(ix - abs(x), iy - abs(y))
        rise = 0.010 * math.exp(-edge / 0.01)
        open_ = 1 - E.smoothstep(lid_wall_x - 0.016, lid_wall_x - 0.002, x)
        z = 0.046 + (slot_z - 0.048) * open_ + cr(x, y) * (0.55 + 0.45 * (1 - open_)) + rise
        # A fita assenta: a seda cede sob ela, com transição suave nas bordas da fita.
        under = 1 - E.smoothstep(rw / 2, rw / 2 + 0.006, abs(y - y_r))
        if under > 0 and x < lid_wall_x + 0.03:
            z = z * (1 - under) + E.smin(z, ribbon_z(x) - rt / 2 - 0.0004, 0.004) * under
        return z
    E.heightfield("seda_caixa", -ix, ix, -iy, iy, 260, 190, h, material=seda, uv_scale=(2 * ix / 0.252, 2 * iy / 0.252))

    # Fita de gorgorão pervinca: sai da fresta, passa pela borda e cai sobre a mesa.
    rib = E.ribbon_mat("gorgorao", "pervinca", kind="grosgrain")
    xs = [lid_wall_x + 0.03 - 0.004 * k for k in range(int((lid_wall_x + 0.03 - (-0.138)) / 0.004))]
    pts = [(x, y_r, ribbon_z(x)) for x in xs]
    pts += [(-L / 2 + 0.0011, y_r, Hb + rt / 2 + 0.0002), (-L / 2 - rt / 2 - 0.0002, y_r, Hb - 0.0012),
            (-L / 2 - rt / 2 - 0.0002, y_r, rt / 2 + 0.0004), (-L / 2 - 0.02, y_r, rt / 2 + 0.0001), (-L / 2 - 0.15, y_r, rt / 2 + 0.0001)]
    radii = [0.0005] * (len(xs) - 1) + [0.012, 0.0016, 0.0016, 0.004, 0.02]
    E.strip("fita", E.fillet(pts, radius=radii, steps=10), rw, Vector((0, 1, 0)), rib, thickness=rt, segs=6, vcut=(0, 0.009))

    # Mesa de travertino e parede.
    stone = travertine()
    lib.box("mesa", (2.4, 1.4, 0.04), location=(0, 0.2, -0.02), bevel=0.003, material=stone)
    studio_backdrop("perola", y=0.62, floor_z=-0.04)
    lib.world_hdri("interior", strength=0.06, rotation=120, tint="#f1f1ef")
    sun_deg = (55, 0, -48)
    lib.sun(direction_deg=sun_deg, strength=3.0, angle=0.7, temperature=5400)
    dvec = lib.sun_vector(sun_deg)
    gt = Vector((0.05, 0.05, 0.0))
    E.mullions((0.03, 0.0, 0.06), sun_deg, distance=0.9, size=(1.35, 1.25), panes=(3, 3), bar=0.024, frame=0.05, roll=math.radians(6))
    lib.area_light((0.7, -0.6, 0.9), (0, 0, 0.05), 14, size=(1.0, 1.0), temperature=5800, name="rebatedor", visible_glossy=False)
    cam_loc = Vector((0.16, -0.78, 0.86))
    target = Vector((-0.01, 0.0, 0.05))
    # Foil na tampa: reflexo do raio da câmera sobe para trás; card com borda na linha do reflexo.
    c = Vector((dx, 0, Hb + 0.0022))
    E.reflection_edge(c, cam_loc, (0, 0, 1), distance=0.5, size=(1.0, 0.4), edge_offset=-0.004, side=-1)
    E.reflection_edge(c, cam_loc, (0, 0, 1), distance=0.55, size=(1.0, 0.6), edge_offset=0.004, side=1, color="#eef1f5", strength=1.6, name="softbox_foil")
    lib.camera(tuple(cam_loc), tuple(target), lens=58, fstop=5.6, focus=(dx, -0.02, Hb))



# ---------------------------------------------------------------- 16 frasco

def label_art(w, h, name):
    """Rótulo minimalista: monograma em foil, wordmark impresso carvão e só a palavra "Conceito"."""
    art = (E.logo_at("mcm-wordmark-uma-cor-preto", w / 2, h * 0.60, width=w * 0.74, color=TINTA)
           + E.text(w / 2, h * 0.84, "CONCEITO", 2.3, family=lib.SANS, weight=400, color=TINTA_SEC, spacing=0.9))
    foil = E.logo_at("mcm-monograma-uma-cor-preto", w / 2, h * 0.31, height=h * 0.36)
    return E.raster(f"{name}-arte", w, h, art, px_per_mm=40), E.raster(f"{name}-foil", w, h, foil, px_per_mm=40)


def frasco_obj(name="frasco", location=(0, 0, 0), rotation=(0, 0, 0), label=True, milky=0.0):
    glass = E.frosted_glass("vidro_gelo", color="#dde9ec" if not milky else "#e9f0f2", roughness=0.30, milky=milky)
    metal = E.turned_metal("aco_torneado", color="#d2d5d9", roughness=0.2)
    tube = lib.principled("tubo", "#f4f6f6", roughness=0.15, transmission=1.0, ior=1.45)
    R, H = 0.024, 0.118
    liquid = lib.principled("liquido", "#eef3f3", roughness=0.0, transmission=1.0, ior=1.34)
    objs, total = E.bottle(name, glass, metal, R=R, H=H, tube_mat=tube, liquid_mat=liquid, fill=0.8)
    if label:
        arc = 112
        lw = 2 * math.pi * (R + 0.0002) * arc / 360 * 1000
        lh = 54.0
        art, foil = label_art(lw, lh, "rotulo")
        mat = E.pkg_paper("rotulo", CARVAO_PAPEL, art=art, foil=foil, foil_color=FOIL, roughness=0.7, linen=0.0, tooth=0.05, sheen=0.12)
        z0 = 0.030
        objs.append(E.cyl_label(name + "_rotulo", R + 0.00015, z0, z0 + lh / 1000, arc, mat, center_deg=-90))
    group = E.parent_all(objs, name + "_grp", location=location, rotation=rotation)
    return group, total


def frasco():
    lib.setup_render(2000, 2500, samples=640, exposure=0.35)
    top = 0.07
    frasco_obj(location=(0, 0, top), rotation=(0, 0, math.radians(8)))
    # Pedestal de travertino emergindo de uma lâmina d'água sobre ardósia.
    ped = E.revolve("pedestal", E.arc_profile([(0, -0.06), (0.075, -0.06), (0.075, top), (0, top)], radius=[0.0, 0.003, 0.0], steps=6), 128, travertine("travertino", scale=2.5))
    ped.location = (0, 0.005, 0)
    slate = lib.stone("ardosia", color="#3b434c", vein="#2e353d", scale=4, roughness=0.5, vein_strength=0.3)
    lib.box("leito", (3, 2, 0.02), location=(0, 0.4, -0.04), material=slate)
    agua = E.water("agua", ripple=0.35, scale=30)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.5, 0.0))
    w = bpy.context.object
    w.scale = (3, 2.1, 1)
    bpy.ops.object.transform_apply(scale=True)
    w.name = "agua"
    w.data.materials.append(agua)
    # Parede de reboco gelo que desce até a lâmina d'água (sem curva de fundo infinito).
    wall = lib.plaster("parede", color="#cbd5d6", scale=2.2, variation=0.04, bump=0.15, roughness=0.9)
    lib.box("parede", (3, 0.02, 2), location=(0, 0.56, 0.95), material=wall)

    lib.world_hdri("interior", strength=0.05, rotation=120, tint="#eef2f4")
    sun_deg = (60, 0, -40)
    lib.sun(direction_deg=sun_deg, strength=3.0, angle=0.6, temperature=5400)
    E.branch_shadow((-0.06, 0.55, 0.22), sun_deg, distance=0.8, branches=5, leaves=16, leaf=(0.05, 0.012), spread=(0.2, 0.16), seed=21)
    lib.area_light((0.6, -0.5, 0.45), (0, 0, 0.14), 6, size=(0.6, 0.6), temperature=5800, name="rebatedor", visible_glossy=False)
    # Contraluz suave para desenhar as bordas do vidro jateado.
    lib.area_light((0.05, 0.35, 0.22), (0, 0, 0.15), 5, size=(0.25, 0.4), temperature=6000, name="contraluz", visible_glossy=False)
    # Faixas verticais (softboxes) só nos reflexos: contornam vidro e metal.
    lib.reflection_card((-0.45, -0.25, 0.2), (0, 0, 0.16), size=(0.12, 0.6), color="#f4f6f8", strength=3.0, name="faixa_esq")
    lib.reflection_card((0.42, -0.2, 0.2), (0, 0, 0.16), size=(0.08, 0.6), color="#eef2f6", strength=1.8, name="faixa_dir")
    lib.reflection_card((0.0, -0.2, 0.75), (0, 0, 0.2), size=(0.6, 0.3), color="#f2f4f6", strength=1.2, name="teto")
    # Softbox atrás da câmera, borda na altura do rótulo: foil prata com gradiente.
    lib.reflection_card((0.08, -0.88, 0.25), (0, -0.024, 0.13), size=(0.8, 0.3), color="#f1f3f5", strength=2.4, name="softbox_foil")
    lib.camera((0.06, -1.0, 0.2), (0.0, 0, 0.145), lens=100, fstop=4.0, focus=(0.0, -0.025, 0.13))



# ---------------------------------------------------------------- 17 etiqueta / adesivo

def sticker_masks(d_mm, name):
    r = d_mm / 2
    foil = (E.logo_at("mcm-monograma-uma-cor-preto", r, r * 0.98, height=d_mm * 0.6)
            + f'<circle cx="{r}" cy="{r}" r="{r - 2.2}" fill="none" stroke="#000" stroke-width="0.35"/>')
    return E.raster(f"{name}-foil", d_mm, d_mm, foil, px_per_mm=60)


def sticker(name, center, radius, surfaces, material, thickness=0.00012, n=160, rotation=0.0):
    """Adesivo redondo assentado sobre as superfícies (projeção + suavização que faz 'ponte' em degraus).

    Malha: grade quadrada mapeada ao disco (sem polo central → sem artefato de sombreamento).
    """
    verts, uvs, faces = [], [], []
    for j in range(n + 1):
        for i in range(n + 1):
            a, b = 2 * i / n - 1, 2 * j / n - 1
            x = a * math.sqrt(max(0.0, 1 - b * b / 2))
            y = b * math.sqrt(max(0.0, 1 - a * a / 2))
            xr = x * math.cos(rotation) - y * math.sin(rotation)
            yr = x * math.sin(rotation) + y * math.cos(rotation)
            verts.append(Vector((center[0] + xr * radius, center[1] + yr * radius, 0)))
            uvs.append((0.5 + x / 2, 0.5 + y / 2))
    for j in range(n):
        for i in range(n):
            k = j * (n + 1) + i
            faces.append((k, k + 1, k + n + 2, k + n + 1))
    floor = E.project_down([(v.x, v.y) for v in verts], surfaces, lift=0.00006)
    z = list(floor)
    W = n + 1
    for _ in range(160):
        nz = z[:]
        for j in range(W):
            for i in range(W):
                k = j * W + i
                acc, c = 0.0, 0
                for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ii, jj = i + di, j + dj
                    if 0 <= ii < W and 0 <= jj < W:
                        acc += z[jj * W + ii]
                        c += 1
                nz[k] = max(floor[k], acc / c)
        z = nz
    for v, zz in zip(verts, z):
        v.z = zz
    obj = E.mesh_obj(name, verts, faces, uvs=uvs, mats=[material])
    E.solidify(obj, thickness, offset=1)
    E.bevel(obj, thickness * 0.45, segments=2, angle=60)
    return obj


def etiqueta():
    lib.setup_render(2400, 1600, samples=640)
    L, W, Hb = 0.30, 0.22, 0.085
    base, lid, _ = rigid_box(L, W, Hb, 0.032, CARVAO_PAPEL, None)
    bpy.data.objects.remove(lid)
    seda = E.tissue("seda", "papel", art=tissue_art(), translucency=0.3, crinkle=0.15)
    ix, iy = L / 2 - 0.0026, W / 2 - 0.0026
    cr = E.crinkle_field(seed=11, scale=40, amp=0.0012, ridge=0.8)
    cr2 = E.crinkle_field(seed=5, scale=55, amp=0.0008, ridge=1.0)
    level = Hb - 0.016
    c0 = Vector((-0.075, 0.045, 0))
    ang = math.radians(-9)
    t_dir = Vector((math.cos(ang), math.sin(ang), 0))
    n_dir = Vector((-t_dir.y, t_dir.x, 0))  # para dentro da aba (+y)
    s_st = 0.004  # posição do adesivo ao longo da borda
    sc = c0 + t_dir * s_st
    d_mm = 40

    def pressed(x, y):
        # A cola do adesivo alisa a seda sob ele (e um pouco em volta).
        return E.smoothstep(d_mm / 2000 - 0.001, d_mm / 2000 + 0.006, math.hypot(x - sc.x, y - sc.y))

    def z_low(x, y):
        edge = min(ix - abs(x), iy - abs(y))
        dome = 0.006 * math.exp(-((x / 0.11) ** 2 + (y / 0.08) ** 2))
        return level + dome + cr(x, y) * pressed(x, y) + 0.004 * math.exp(-max(edge, 0.0) / 0.006)
    m = 0.0012
    E.heightfield("seda_baixo", -ix + m, ix - m, -iy + m, iy - m, 420, 320, z_low, material=seda, uv_scale=(2 * ix / 0.252, 2 * iy / 0.252))

    # Aba de cima: borda dobrada (raio ~0,5 mm) ao longo de uma linha levemente diagonal.
    rr = 0.0005
    prof = []
    for k in range(60):
        d = 0.12 - (0.12 - rr) * (k / 59) ** 0.35 if k < 59 else rr
        prof.append((d, 2 * rr + 0.0002))
    for k in range(1, 13):
        a = math.pi / 2 * (1 - k / 12) + math.pi / 2
        prof.append((rr + rr * math.cos(a), rr + 0.0002 + rr * math.sin(a)))
    for k in range(1, 6):
        prof.append((rr + 0.0015 * k / 5, 0.0002))

    # Extensão da borda dentro da caixa.
    s0 = max(-0.2, (-ix + 0.004 - c0.x) / t_dir.x)
    s1 = min(0.2, (ix - 0.004 - c0.x) / t_dir.x)

    def d_max(s):
        # Maior avanço da aba para dentro (n_dir) sem sair da caixa.
        p = c0 + t_dir * s
        lim = []
        for comp, nd, bound in ((p.x, n_dir.x, ix - 0.003), (p.y, n_dir.y, iy - 0.003)):
            if abs(nd) > 1e-6:
                lim.append(((bound if nd > 0 else -bound) - comp) / nd)
        return max(0.02, min(lim + [0.12]))

    def flap(u, v):
        s = s0 + (s1 - s0) * u
        d, dz = prof[min(int(v * (len(prof) - 1) + 0.5), len(prof) - 1)]
        if d > 0.02:
            d = 0.02 + (d - 0.02) * (d_max(s) - 0.02) / 0.10
        wav = 0.0012 * math.sin(s * 40) + 0.0006 * math.sin(s * 97 + 1.3)
        p = c0 + t_dir * s + n_dir * (d + wav)
        far = E.smoothstep(0.004, 0.02, d)
        # Longe do adesivo a borda da aba se solta e sobe alguns milímetros.
        lift = 0.0028 * E.smoothstep(0.026, 0.07, abs(s - s_st)) * (1 - E.smoothstep(0.0, 0.03, d))
        return (p.x, p.y, z_low(p.x, p.y) + dz + lift + max(0.0, cr2(p.x, p.y)) * far * pressed(p.x, p.y))
    flap_obj = E.grid("seda_aba", 900, len(prof) - 1, flap, mats=[seda])
    E.unwrap_uniform(flap_obj, 0.252)

    st_mat = E.pkg_paper("adesivo", "carvao", foil=sticker_masks(d_mm, "adesivo"), foil_color=FOIL, foil_roughness=0.09, roughness=0.62, specular=0.3, tooth=0.02, sheen=0.05)
    bpy.context.view_layer.update()
    sticker("adesivo", (sc.x, sc.y), d_mm / 2000, [bpy.data.objects["seda_baixo"], flap_obj], st_mat, rotation=0.0)

    lib.box("mesa", (2.4, 1.4, 0.04), location=(0, 0.2, -0.02), bevel=0.003, material=travertine())
    studio_backdrop("perola", y=0.62, floor_z=-0.04)
    lib.world_hdri("interior", strength=0.05, rotation=120, tint="#eef2f4")
    sun_deg = (52, 0, -38)
    lib.sun(direction_deg=sun_deg, strength=3.0, angle=0.8, temperature=5400)
    E.branch_shadow((sc.x + 0.07, sc.y - 0.02, level), sun_deg, distance=0.45, branches=3, leaves=12, leaf=(0.035, 0.009), spread=(0.06, 0.04), seed=31)
    lib.area_light((0.4, -0.4, 0.5), (sc.x, sc.y, level), 6, size=(0.6, 0.6), temperature=5800, name="rebatedor", visible_glossy=False)
    cam = Vector((sc.x + 0.10, sc.y - 0.31, level + 0.27))
    tgt = Vector((sc.x - 0.006, sc.y + 0.016, level + 0.004))
    pc = Vector((sc.x, sc.y, level + 0.009))
    # Softbox amplo: cobre as duas inclinações do adesivo (plano e ponte sobre a dobra).
    E.reflection_edge(pc, cam, (0, 0, 1), distance=0.38, size=(0.6, 0.34), edge_offset=-0.14, side=1, color="#eef1f5", strength=1.5, name="softbox_foil")
    lib.camera(tuple(cam), tuple(tgt), lens=100, fstop=5.0, focus=tuple(pc))



# ---------------------------------------------------------------- 28 kit presente aberto

def card_art(w, h, name):
    """Cartão de agradecimento: monograma em foil + relevo, frase curta e wordmark impressos."""
    art = (E.text(w / 2, h * 0.70, "Com gratidão", 6.2, family=lib.SERIF, weight=400, color="carvao", style="italic")
           + E.logo_at("mcm-wordmark-uma-cor-preto", w / 2, h * 0.86, width=w * 0.30, color="ardosia"))
    foil = E.logo_at("mcm-monograma-uma-cor-preto", w / 2, h * 0.33, height=h * 0.36)
    return E.raster(f"{name}-arte", w, h, art, px_per_mm=24), E.raster(f"{name}-foil", w, h, foil, px_per_mm=24)


def bottle_radius(a):
    """Raio externo do frasco conceitual ao longo do eixo (a = 0 no fundo)."""
    if a < 0 or a > 0.171:
        return 0.0
    if a < 0.104:
        return 0.024 - max(0.0, 0.0015 - a) * 0.6
    if a < 0.118:
        t = (a - 0.104) / 0.014
        return 0.024 - (0.024 - 0.0105) * t ** 1.6
    if a < 0.1295:
        return 0.0085
    if a < 0.146:
        return 0.0128
    if a < 0.1545:
        return 0.0032
    return 0.0108


def kit():
    lib.setup_render(2400, 1600, samples=640)
    L, W, Hb, Hl, wall = 0.30, 0.22, 0.085, 0.032, 0.0022
    Ll, Wl = L + 0.0050, W + 0.0050
    mask = foil_mask("kit-tampa", Ll * 1000, Wl * 1000, E.logo_at("mcm-monograma-uma-cor-preto", Ll * 500, Wl * 500, height=74), ppm=14)
    base, lid, (Ll, Wl) = rigid_box(L, W, Hb, Hl, CARVAO_PAPEL, mask)
    lid_pos = (0.265, 0.28, 0.0)
    lid.location = lid_pos
    lid.rotation_euler.z = math.radians(16)

    ix, iy = L / 2 - wall, W / 2 - wall
    bed = Hb - 0.040
    cr_big = E.crinkle_field(seed=17, scale=11, amp=0.0045, ridge=0.5)
    cr_fine = E.crinkle_field(seed=23, scale=34, amp=0.0012, ridge=1.0)

    def cr(x, y):
        return cr_big(x, y) + cr_fine(x, y)

    # Frasco deitado (eixo em +x), rótulo virado para cima/frente.
    Rb = 0.024
    yb, xb = 0.048, -0.118
    za = bed + Rb - 0.007
    rot = (Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Rotation(math.radians(-50), 4, "Z")).to_euler()
    frasco_obj("frasco", location=(xb, yb, za), rotation=tuple(rot), milky=0.35)

    # Cartão sobre a seda, levemente girado.
    cw, ch, ct = 0.120, 0.080, 0.0008
    cc = Vector((0.035, -0.052, 0))
    crot = math.radians(-6)
    zc = bed + 0.0035
    art, foil = card_art(cw * 1000, ch * 1000, "cartao")
    card_mat = E.pkg_paper("cartao", "papel", art=art, foil=foil, deboss=foil, foil_color=FOIL, roughness=0.85, tooth=0.08, sheen=0.1, deboss_depth=0.6)
    edge_mat = lib.principled("cartao_borda", "#e9e5dc", roughness=0.9)
    lib.card("cartao", cw, ch, ct, card_mat, edge_material=edge_mat, location=(cc.x, cc.y, zc + ct), rotation=(0, 0, crot))

    # Fita: sai de cima da seda, passa pela parede direita e cai na mesa.
    y_r, rw, rt = -0.078, 0.025, 0.0005
    x0r = 0.105
    zr_in = bed + 0.006

    def in_card(x, y):
        q = Vector((x, y, 0)) - cc
        u = q.x * math.cos(-crot) - q.y * math.sin(-crot)
        v = q.x * math.sin(-crot) + q.y * math.cos(-crot)
        return max(abs(u) - cw / 2, abs(v) - ch / 2)

    def z_bed(x, y):
        edge = min(ix - abs(x), iy - abs(y))
        near = math.exp(-max(edge, 0) / 0.02)
        z = bed + cr(x, y) * (1 + 1.2 * near) + 0.012 * math.exp(-max(edge, 0) / 0.012)
        # ninho do frasco
        a = x - xb
        r = bottle_radius(a)
        d = abs(y - yb)
        if r > 0 and d < r + 0.012:
            if d < r:
                under = za - math.sqrt(r * r - d * d) - 0.0004
            else:
                under = za + 0.002 * (d - r) / 0.012 - 0.0004
            z = E.smin(z, under, 0.006)
        # cartão
        dc = in_card(x, y)
        if dc < 0.01:
            z = E.smin(z, zc - 0.0004 + max(0.0, dc) * 0.4, 0.004)
        # fita
        if abs(y - y_r) < rw / 2 + 0.006 and x > x0r - 0.01:
            z = E.smin(z, zr_in - rt / 2 - 0.0004 + 0.0, 0.004)
        return z

    # Seda: perfil transversal (frente → fundo) varrido ao longo de x, com abas por fora das paredes.
    seda = E.tissue("seda", "papel", art=tissue_art(), translucency=0.3)
    rnd_off = Vector((3.1, 7.7, 0))
    xs0, xs1 = -ix + 0.004, ix - 0.004
    nx = 420

    def section(x):
        hang_f = 0.020 + 0.006 * math.sin(x * 31 + 0.4) + 0.003 * math.sin(x * 77)
        hang_b = 0.030 + 0.007 * math.sin(x * 23 + 1.1) + 0.003 * math.sin(x * 61)
        o = 0.0007
        pts = [(-W / 2 - o, Hb - hang_f), (-W / 2 - o, Hb + o), (-W / 2 + wall + o, Hb + o), (-W / 2 + wall + o, bed + 0.016)]
        ys = [-iy + 0.004 + k * 0.002 for k in range(int((2 * iy - 0.008) / 0.002) + 1)]
        bedpts = [(y, z_bed(x, y)) for y in ys]
        pts += bedpts
        pts += [(W / 2 - wall - o, bed + 0.016), (W / 2 - wall - o, Hb + o), (W / 2 + o, Hb + o), (W / 2 + o, Hb - hang_b)]
        return pts

    rows = []
    for i in range(nx + 1):
        x = xs0 + (xs1 - xs0) * i / nx
        sec = section(x)
        pts3 = [Vector((x, y, z)) for y, z in sec]
        k = 4
        fil = E.fillet(pts3[:k + 1], radius=[0.0012, 0.0012, 0.006], steps=6)
        fil2 = E.fillet(pts3[-k - 1:], radius=[0.006, 0.0012, 0.0012], steps=6)
        row = fil[:-1] + pts3[k:-k] + fil2[1:]
        rows.append(row)
    # Reamostra todas as seções com o mesmo número de pontos (malha regular).
    m = 260
    rows = [E.resample_n(r, m) for r in rows]
    verts, faces = [], []
    for i, r in enumerate(rows):
        for j in range(m):
            v = r[min(j, len(r) - 1)]
            # Vincos nas abas externas (fora da caixa) e leve ondulação nas bordas.
            if v.z < Hb - 0.002 and abs(v.y) > W / 2:
                n = noise.noise(v * 90 + rnd_off) * 0.0009
                v = Vector((v.x, v.y + math.copysign(abs(n) + 0.0002, v.y), v.z))
            verts.append(v)
    for i in range(len(rows) - 1):
        for j in range(m - 1):
            a = i * m + j
            faces.append((a, a + 1, a + m + 1, a + m))
    t_obj = E.mesh_obj("seda_kit", verts, faces, mats=[seda])
    E.unwrap_uniform(t_obj, 0.252)

    # Fita de gorgorão pervinca.
    rib = E.ribbon_mat("gorgorao", "pervinca", kind="grosgrain")
    pts = [(x0r, y_r, zr_in), (ix - 0.012, y_r, zr_in + 0.001), (L / 2 - 0.0011, y_r, Hb + 0.0007 + rt / 2 + 0.0002),
           (L / 2 + 0.0007 + rt / 2 + 0.0003, y_r, Hb - 0.0015), (L / 2 + 0.0007 + rt / 2 + 0.0003, y_r, rt / 2 + 0.0004),
           (L / 2 + 0.025, y_r, rt / 2 + 0.0001), (L / 2 + 0.07, y_r, rt / 2 + 0.0001)]
    path = E.fillet(pts, radius=[0.01, 0.0018, 0.0018, 0.004, 0.02], steps=10)
    # Cacho: o gorgorão guarda a curvatura do rolo e faz uma volta solta antes de assentar de novo.
    xc, rc = L / 2 + 0.07, 0.019
    loop = []
    dy = -(rw + 0.004)  # a volta desloca a fita de lado (hélice), sem se atravessar
    for k in range(1, 61):
        t = k / 60
        a = -math.pi / 2 + math.tau * t
        loop.append(Vector((xc + rc * math.cos(a) + 0.012 * t, y_r + dy * E.smoothstep(0.1, 0.9, t), rt / 2 + 0.0001 + rc + rc * math.sin(a))))
    loop[-1].z = rt / 2 + 0.0001
    tail = [Vector((xc + 0.012 + 0.004 * k, y_r + dy - 0.0006 * k, rt / 2 + 0.0001)) for k in range(1, 22)]
    path = E.resample(path + loop + tail, 0.001)
    E.strip("fita", path, rw, Vector((0, 1, 0)), rib, thickness=rt, segs=6, vcut=(0, 0.009))

    lib.box("mesa", (2.4, 2.4, 0.04), location=(0, -0.2, -0.02), bevel=0.003, material=travertine())
    studio_backdrop("perola", y=0.75, floor_z=-0.04)
    lib.world_hdri("interior", strength=0.06, rotation=120, tint="#f1f1ef")
    sun_deg = (44, 0, -46)
    lib.sun(direction_deg=sun_deg, strength=3.0, angle=0.8, temperature=5400)
    E.branch_shadow((-0.30, 0.30, 0.0), sun_deg, distance=0.8, branches=4, leaves=15, leaf=(0.05, 0.012), spread=(0.11, 0.10), seed=44)
    lib.area_light((0.8, -0.7, 0.9), (0.05, 0, 0.05), 14, size=(1.0, 1.0), temperature=5800, name="rebatedor", visible_glossy=False)
    cam = Vector((0.30, -0.70, 0.66))
    tgt = Vector((0.085, 0.07, 0.03))
    # Reflexos dos foils horizontais (tampa e cartão) e do rótulo.
    for nm, pt in (("tampa", Vector((lid_pos[0], lid_pos[1], Hl))), ("cartao", Vector((cc.x, cc.y, zc)))):
        E.reflection_edge(pt, cam, (0, 0, 1), distance=0.5, size=(0.7, 0.5), edge_offset=-0.03, side=1, color="#eef1f5", strength=1.5, name=f"softbox_{nm}")
    lib.reflection_card((-0.2, -0.5, 0.7), (xb + 0.05, yb, za), size=(0.5, 0.3), color="#f1f3f5", strength=1.6, name="softbox_rotulo")
    lib.camera(tuple(cam), tuple(tgt), lens=52, fstop=4.5, focus=(cc.x - 0.02, cc.y + 0.04, zc))



# ---------------------------------------------------------------- 29 fita personalizada

def ribbon_tile(tile_mm, width_mm, name):
    """Tile da fita: wordmark do kit (máscara para tinta metálica prata), repetido a cada tile_mm."""
    word = E.logo_at("mcm-wordmark-uma-cor-preto", tile_mm / 2, width_mm / 2, height=width_mm * 0.25, color="#000000")
    return E.raster(name, tile_mm, width_mm, word, px_per_mm=40)


def fita():
    lib.setup_render(2000, 2500, samples=640)
    L, W, Hb, Hl, wall = 0.30, 0.22, 0.085, 0.032, 0.0022
    base, lid, (Ll, Wl) = rigid_box(L, W, Hb, Hl, "carvao", None, name="caixa_fita")
    zl = Hb - Hl + wall
    lid.location = (0, 0, zl)
    zt = zl + Hl  # topo da tampa
    zlb = zl  # borda inferior da tampa

    rw, rt = 0.025, 0.0003
    tile = ribbon_tile(90, 25, "fita-wordmark")
    satin = E.ribbon_mat("cetim_impresso", "azul_original", kind="satin", ink_tile=tile, tile_len=0.09, ink_color="#d3d6db", ink_roughness=0.2)
    lift = rt / 2 + 0.00015
    verso = E.ribbon_mat("cetim_verso", "azul_original", kind="satin")

    def band(axis, offset_z=0.0, name="faixa"):
        # Faixa que contorna a caixa: lateral da tampa, degrau até o fundo, desce até a mesa.
        hl = (Ll if axis == "x" else Wl) / 2
        hb = (L if axis == "x" else W) / 2
        prof = [(-(hb + lift), 0.0008), (-(hb + lift), zlb - 0.006), (-(hl + lift), zlb - 0.0004), (-(hl + lift), zt - 0.0006),
                (-(hl - 0.001), zt + lift + offset_z), (0.0, zt + lift + offset_z),
                ((hl - 0.001), zt + lift + offset_z), ((hl + lift), zt - 0.0006), ((hl + lift), zlb - 0.0004), ((hb + lift), zlb - 0.006), ((hb + lift), 0.0008)]
        pts = [(c, 0, z) if axis == "x" else (0, c, z) for c, z in prof]
        path = E.fillet(pts, radius=[0.002, 0.003, 0.0015, 0.0018, 0.05, 0.05, 0.0018, 0.0015, 0.003, 0.002], steps=10)
        hint = Vector((0, 1, 0)) if axis == "x" else Vector((-1, 0, 0))
        return E.strip(name, path, rw, hint, satin, thickness=rt, segs=8, back_material=verso)

    band("x", 0.0, "faixa_x")
    # A faixa em y cruza por cima da faixa em x (sobe a espessura da fita só no cruzamento).
    hy = Wl / 2
    prof_pts = []
    for k in range(-60, 61):
        y = hy * 0.98 * k / 60
        bump = rt * (1 - E.smoothstep(rw / 2, rw / 2 + 0.006, abs(y)))
        prof_pts.append((0, y, zt + lift + bump))
    ends_lo = [(0, -(W / 2 + lift), 0.0008), (0, -(W / 2 + lift), zlb - 0.006), (0, -(hy + lift), zlb - 0.0004), (0, -(hy + lift), zt - 0.0006)]
    ends_hi = [(0, (hy + lift), zt - 0.0006), (0, (hy + lift), zlb - 0.0004), (0, (W / 2 + lift), zlb - 0.006), (0, (W / 2 + lift), 0.0008)]
    path = E.fillet(ends_lo + [prof_pts[0]], radius=[0.002, 0.003, 0.0015, 0.0018], steps=10)[:-1] + [Vector(p) for p in prof_pts] + \
        E.fillet([prof_pts[-1]] + ends_hi, radius=[0.0018, 0.0015, 0.003, 0.002], steps=10)[1:]
    E.strip("faixa_y", E.resample(path, 0.0008), rw, Vector((-1, 0, 0)), satin, thickness=rt, segs=8, back_material=verso)

    # Laço: nó assentado sobre o cruzamento; alças franzidas com as pontas escondidas no nó;
    # pontas da fita saem por baixo das alças pelas laterais do nó, em alturas diferentes.
    band_top = zt + lift + rt / 2 + rt          # topo das faixas cruzadas
    kz, ky, khz = zt + 0.0016 + 0.0074, 0.0108, 0.0074  # centro e semi-eixos do nó (YZ)
    kw = 0.021
    loop_pts = [(0.0, 0.0050), (0.012, 0.0046), (0.025, 0.0046), (0.045, 0.0078), (0.061, 0.0185), (0.059, 0.030),
                (0.043, 0.0335), (0.022, 0.0218), (0.010, 0.0148), (0.0, 0.0128)]

    def gather(f):
        return 0.6 + 0.4 * E.smoothstep(0.03, 0.12, f) * (1 - E.smoothstep(0.88, 0.97, f))
    for side, yaw in ((1, math.radians(-7)), (-1, math.radians(187))):
        pts = []
        for x, z in loop_pts:
            v = Vector((x, 0, 0))
            v.rotate(Matrix.Rotation(yaw, 3, "Z"))
            pts.append(Vector((v.x, v.y, zt + z)))
        path = E.resample(E.catmull(pts, steps=14), 0.0007)
        hint = Vector((0, 1, 0))
        hint.rotate(Matrix.Rotation(yaw, 3, "Z"))
        E.strip(f"alca_{side}", path, rw, hint, satin, thickness=rt, segs=10, width_scale=gather, back_material=verso)
    knot = []
    for k in range(97):
        a = math.tau * k / 96
        knot.append(Vector((0, ky * math.cos(a), kz + khz * math.sin(a))))
    E.strip("no", knot, kw, Vector((1, 0, 0)), satin, thickness=rt, segs=8, back_material=verso)

    def surface_z(x, y):
        on_x = 1 - E.smoothstep(rw / 2, rw / 2 + 0.003, abs(y))
        on_y = 1 - E.smoothstep(rw / 2, rw / 2 + 0.003, abs(x))
        return zt + lift + rt * (on_x + on_y) + rt / 2 + 0.00012
    for nm, sgn, z0, ang, length in (("ponta_a", -1, 0.0031, math.radians(-128), 0.075), ("ponta_b", 1, 0.0024, math.radians(-57), 0.068)):
        d = Vector((math.cos(ang), math.sin(ang), 0))
        p2 = Vector((sgn * 0.024, -0.011, 0))
        ctrl = [Vector((0.0, -0.001, zt + z0)), Vector((sgn * 0.012, -0.003, zt + z0 - 0.0002)), p2]
        ctrl += [p2 + d * (length * k / 4) for k in range(1, 5)]
        pts = []
        for i, c in enumerate(ctrl):
            if i >= 2:
                t = (i - 2) / 4
                wave = 0.0016 * math.sin(math.pi * E.smoothstep(0.25, 0.95, t)) ** 2
                c = Vector((c.x, c.y, surface_z(c.x, c.y) + wave + (0.0006 if i == 2 else 0.0)))
            pts.append(c)
        path = E.resample(E.catmull(pts, steps=16), 0.0007)

        def hint(i, p, f, d=d, sgn=sgn):
            # Ao sair do nó corre em ±x (largura em y); depois gira para a direção da ponta.
            h0 = Vector((0, 1, 0)) * sgn
            h1 = Vector((-d.y, d.x, 0))
            k = E.smoothstep(0.08, 0.3, f)
            return (h0 * (1 - k) + h1 * k).normalized()
        if sgn < 0:
            # Ponta esquerda: impressão corre da ponta para o nó (wordmark lido sem ficar de cabeça para baixo).
            E.strip(nm, list(reversed(path)), rw, lambda i, p, f, h=hint: -h(i, p, 1 - f), satin, thickness=rt, segs=10,
                    vcut=(0.010, 0), back_material=verso)
        else:
            E.strip(nm, path, rw, hint, satin, thickness=rt, segs=10, vcut=(0, 0.010), back_material=verso)

    lib.box("mesa", (2.4, 2.4, 0.04), location=(0, -0.2, -0.02), bevel=0.003, material=travertine())
    studio_backdrop("perola", y=0.75, floor_z=-0.04)
    lib.world_hdri("interior", strength=0.06, rotation=120, tint="#f1f1ef")
    sun_deg = (50, 0, -44)
    lib.sun(direction_deg=sun_deg, strength=3.0, angle=0.8, temperature=5400)
    E.branch_shadow((-0.08, 0.06, zt), sun_deg, distance=0.6, branches=3, leaves=14, leaf=(0.045, 0.011), spread=(0.05, 0.05), seed=52)
    lib.area_light((0.6, -0.6, 0.7), (0, 0, zt), 10, size=(0.8, 0.8), temperature=5800, name="rebatedor", visible_glossy=False)
    cam = Vector((0.07, -0.36, zt + 0.15))
    tgt = Vector((-0.004, -0.02, zt + 0.008))
    E.reflection_edge(Vector((-0.04, 0, zt)), cam, (0, 0, 1), distance=0.45, size=(0.5, 0.3), edge_offset=-0.004, side=1, color="#eef1f5", strength=1.2, name="softbox_fita")
    lib.reflection_card((-0.35, -0.3, 0.35), (0, 0, zt), size=(0.2, 0.5), color="#f2f4f7", strength=0.6, name="faixa_brilho")
    lib.camera(tuple(cam), tuple(tgt), lens=85, fstop=3.5, focus=(0.0, -0.012, zt + 0.008))



VARIANTS = {
    "14-sacola-premium": sacola,
    "15-caixa-rigida": caixa,
    "16-frasco-cosmetico": frasco,
    "17-etiqueta-adesivo": etiqueta,
    "28-kit-presente-aberto": kit,
    "29-fita-personalizada": fita,
}

lib.reset()
VARIANTS[variant]()
if os.environ.get("MCM_BLEND"):
    bpy.ops.wm.save_as_mainfile(filepath=os.environ["MCM_BLEND"])
else:
    lib.render(output)
