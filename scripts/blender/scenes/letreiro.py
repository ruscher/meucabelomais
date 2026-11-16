"""Letreiro em aço escovado com afastadores — versão diurna (sol rasante) e noturna (retroiluminação halo)."""
import math
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import bpy
from mathutils import Vector
import lib

output, mode = lib.args()[:2]
night = mode == "noite"
hero = mode == "hero"  # enquadramento 2:1 com o letreiro no terço direito (texto do site à esquerda)

lib.reset()
lib.setup_render(2880, 1440, samples=384) if hero else lib.setup_render(2400, 1600, samples=512 if night else 384, exposure=0.0)

# Parede em placas de pedra com juntas (1,2 × 0,6 m).
# Universo azul: placas em pedra pintada azul-petróleo; claro e institucional: pedra clara quente.
azul = lib.UNIVERSO == "azul"
if azul:
    wall_mat = lib.stone("pedra_fachada", color=lib.P["petroleo"], vein=lib.P["petroleoElevado"], scale=0.9, roughness=0.5 if not night else 0.4, vein_strength=0.25, stretch=(1, 1, 5))
    joint_mat = lib.principled("junta", lib.P["petroleoNoite"], roughness=0.9)
else:
    wall_mat = lib.stone("pedra_fachada", color="#e6dfd4" if not night else "#2b3038", vein="#d6ccbd" if not night else "#22262d", scale=0.9, roughness=0.55 if not night else 0.4, vein_strength=0.35, stretch=(1, 1, 5))
    joint_mat = lib.principled("junta", "#8f8a80" if not night else "#15171b", roughness=0.9)
panel_w, panel_h, joint = 1.2, 0.6, 0.006
for col in range(-3, 4):
    for row in range(-2, 6):
        offset = (row % 2) * panel_w / 2
        x = col * panel_w + offset
        z = row * panel_h
        lib.box(f"placa_{col}_{row}", (panel_w - joint, 0.03, panel_h - joint), location=(x, 0.015, z + panel_h / 2), bevel=0.0015, segments=2, material=wall_mat)
backing = lib.box("fundo_juntas", (10, 0.01, 6), location=(0, 0.035, 1.5), material=joint_mat)

# Logotipo: face do monograma + wordmark em curvas, aço inox escovado, afastado 4 cm da parede.
# Materiais da marca por universo (letras, C/“Cabelo”, mecha) — ver lib.materiais_marca.
mats = lib.materiais_marca(noite=night)
# Monograma com 3 cm de espessura; wordmark e ornamento com 1 cm e chanfro fino, como letras caixa reais.
logos = lib.import_logo_cores("mcm-uma-cor-preto", height=1.25, depth=0.03, bevel=0.001, name="letreiro", parts=lib.MONOGRAM_PARTS, materiais=mats)
words = lib.import_logo_cores("mcm-uma-cor-preto", height=1.25, depth=0.01, bevel=0.0003, name="wordmark", parts=lib.WORDMARK_PARTS + ("estrela-inferior",), materiais=mats)
for obj in logos + words:
    obj.rotation_euler = (math.radians(90), 0, 0)
    obj.location = (0.15, -0.04 if obj in logos else -0.012, 1.55)
logo, word = logos[0], words[0]

if night:
    # Retroiluminação: cópia emissiva recuada 1 cm da parede, levemente menor que as letras.
    halo = lib.emission("halo", "#ffe7c4", strength=38)
    for source in logos + words:
        glow = source.copy()
        glow.data = source.data.copy()
        bpy.context.collection.objects.link(glow)
        glow.location = (0.15, -0.006, 1.55)
        glow.scale = (0.985, 0.985, 0.25)
        glow.data.materials.clear()
        glow.data.materials.append(halo)
        glow.visible_camera = False
    lib.world_hdri("night", strength=0.35, rotation=40, tint="#6f86b0")
    # Luz rasante de piso, discreta, revela a textura da pedra.
    lib.area_light((0.2, -0.35, 0.05), (0.2, 0.0, 2.5), 6, size=(3.0, 0.05), temperature=3200, name="rasante", visible_glossy=False)
    lib.area_light((-2.5, -3.5, 4.2), (0.2, 0, 1.4), 22, size=(2, 2), temperature=4800, name="rua", visible_glossy=False)
    lib.point_light((2.9, -0.35, 3.3), 25, radius=0.03, temperature=3000, name="arandela")
    cam = lib.camera((2.15, -3.05, 1.2), (0.05, 0, 1.6), lens=55, fstop=4.0, focus=(0.15, -0.045, 1.6))
else:
    lib.world_hdri("courtyard", strength=0.55, rotation=210, tint="#dfe8f2")
    sun_deg = (42, 0, -50)
    lib.sun(direction_deg=sun_deg, strength=4.0, angle=1.2, temperature=6000)
    if hero:
        lib.foliage((-1.9, 0, 1.7), sun_deg, distance=2.6, count=84, spread=(1.1, 0.9), leaf=(0.04, 0.11), seed=5)
    else:
        lib.foliage((1.4, 0, 2.4), sun_deg, distance=3.2, count=56, spread=(0.9, 0.7), leaf=(0.035, 0.1))
    if hero:
        cam = lib.camera((1.15, -4.1, 1.25), (0.15, 0, 1.55), lens=38, fstop=6.3, focus=(0.15, -0.045, 1.6), shift=(-0.24, 0.0))
    else:
        cam = lib.camera((2.05, -3.15, 1.05), (0.05, 0, 1.6), lens=55, fstop=5.6, focus=(0.15, -0.045, 1.6))

# Céu/rua refletidos no aço: gradiente frio no alto, mais escuro embaixo.
if night:
    lib.reflection_card((-1.0, -5.0, 3.5), (0.15, 0, 1.6), size=(5, 1.2), color="#8ea3c4", strength=0.25)
else:
    lib.reflection_card((-1.5, -5.5, 4.5), (0.15, 0, 1.6), size=(9, 3.5), color="#eef3f8", strength=1.6)
    lib.reflection_card((0.5, -5.5, 0.2), (0.15, 0, 1.6), size=(9, 2.0), color="#9a958c", strength=0.5, name="rua_refletida")

lib.render(output)
