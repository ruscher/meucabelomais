"""Letras-caixa (metal e laca nas cores do universo) para compor sobre imagens-base geradas por IA (sem marca).

Câmera ortográfica frontal casada com a superfície da foto; fundo transparente + shadow catcher
para que só letras e sombras reais entrem na composição (scripts/generate-mockups.mjs).
Modos:
  fachada  — assinatura horizontal (variante proposta) na testeira; painel medido 1108 × 176 px.
  recepcao — monograma na parede azul atrás do balcão, sob luz de sanca.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import bpy
import lib

output, mode = (lib.args() + ["fachada"])[:2]
lib.reset()

if mode == "fachada":
    width_m, height_m = 7.0, 7.0 * 176 / 1108
    scene = lib.setup_render(3180, int(3180 * height_m / width_m), samples=256)
    logo_variant, logo_height, offset_z = "mcm-horizontal-uma-cor-preto", height_m * 0.6, -height_m * 0.02
    parts = (("monograma", lib.MONOGRAM_PARTS, 0.04, 0.0015, -0.05), ("wordmark", lib.WORDMARK_PARTS, 0.015, 0.0006, -0.025))
    surface = "#3a4553"
    lib.world_hdri("courtyard", strength=0.6, rotation=210, tint="#e4ebf3")
    lib.sun(direction_deg=(40, 0, -35), strength=2.4, angle=4.0, temperature=5600)
    # Faces frontais refletem o que está atrás da câmera: céu claro no alto, rua e calçada embaixo.
    lib.reflection_card((0.0, -12.0, 3.0), (0, 0, 0.3), size=(30, 7), color="#f1f5fa", strength=1.5)
    lib.reflection_card((0.0, -12.0, -3.5), (0, 0, 0.3), size=(30, 6), color="#8f897f", strength=0.45, name="calcada_refletida")
else:
    # Região 900 × 760 px (espaço 2400 px) centrada na parede; monograma com 0,9 m de altura.
    px_per_m = 560 / 0.9
    width_m, height_m = 900 / px_per_m, 760 / px_per_m
    scene = lib.setup_render(1800, 1520, samples=256)
    logo_variant, logo_height, offset_z = "mcm-monograma-uma-cor-preto", 0.78, 0.04
    parts = (("monograma", lib.MONOGRAM_PARTS, 0.03, 0.0012, -0.045),)
    surface = "#3b4655"
    lib.world_hdri("interior", strength=0.2, rotation=90, tint="#f3e6d6")
    # Downlights de sanca acima da parede: sombra longa para baixo, como na foto.
    lib.sun(direction_deg=(32, 0, 0), strength=2.4, angle=22.0, temperature=3300)
    lib.area_light((0.0, -4.0, 0.3), (0, 0, 0.1), 120, size=(3, 2), temperature=3600, name="preenchimento", visible_glossy=False)
    lib.reflection_card((0.0, -8.0, 1.5), (0, 0, 0.2), size=(14, 4), color="#e9dccb", strength=0.8, name="salao_refletido")
    lib.reflection_card((0.0, -8.0, -2.5), (0, 0, 0.2), size=(14, 4), color="#8a7d6e", strength=0.22, name="piso_refletido")

scene.render.film_transparent = True
catcher = lib.box("superficie", (width_m * 1.4, 0.02, height_m * 1.6), location=(0, 0.01, 0), material=lib.principled("superficie", surface, roughness=0.6))
catcher.is_shadow_catcher = True

# Letras nas cores do universo (lib.materiais_marca): azul = champagne + bronze; claro = petróleo laqueado + bronze.
mats = lib.materiais_marca()
for name, keep, depth, bevel, y in parts:
    for obj in lib.import_logo_cores(logo_variant, height=logo_height, depth=depth, bevel=bevel, name=name, parts=keep, materiais=mats):
        obj.rotation_euler = (math.radians(90), 0, 0)
        obj.location = (0, y, offset_z)

data = bpy.data.cameras.new("camera")
data.type = "ORTHO"
data.ortho_scale = width_m
cam = bpy.data.objects.new("camera", data)
bpy.context.collection.objects.link(cam)
cam.location = (0, -6, 0)
cam.rotation_euler = (math.radians(90), 0, 0)
scene.camera = cam

lib.render(output)
