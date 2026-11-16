"""Notebook e smartphone exibindo capturas reais do showroom (assets/screenshots/).

Os aparelhos são genéricos (sem marcas de fabricante); a tela é a página construída neste projeto.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import bpy
import lib

output, variant = lib.args()[:2]
SHOTS = os.path.join(lib.ROOT, "assets/screenshots")


def tela(nome):
    """Captura da landing conceitual no tema do universo (assets/renders/.cache/telas/<nome>-<universo>.png,
    gerada por scripts/blender/capturar_telas.mjs); sem ela, a captura padrão do showroom."""
    propria = os.path.join(lib.CACHE, "telas", f"{nome}-{lib.UNIVERSO}.png")
    return propria if os.path.exists(propria) else os.path.join(SHOTS, f"{nome}.png")


def rounded_slab(name, w, d, h, radius, material, location=(0, 0, 0)):
    """Placa de cantos arredondados (corpo de aparelho)."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = (w, d, 1)
    bpy.ops.object.transform_apply(scale=True)
    bev = obj.modifiers.new("cantos", "BEVEL")
    bev.affect = "VERTICES"
    bev.width = radius
    bev.segments = 12
    solid = obj.modifiers.new("espessura", "SOLIDIFY")
    solid.thickness = h
    solid.offset = 1
    edge = obj.modifiers.new("aresta", "BEVEL")
    edge.width = min(h * 0.3, 0.0012)
    edge.segments = 4
    edge.limit_method = "ANGLE"
    obj.data.materials.append(material)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    return obj


def screen_material(name, image):
    """Tela: imagem emissiva sob vidro (reflexo especular real)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1)
    bsdf.inputs["Roughness"].default_value = 0.04
    bsdf.inputs["Specular IOR Level"].default_value = 0.5
    tex = lib.image_node(nodes, image, interpolation="Smart")
    coord = nodes.new("ShaderNodeTexCoord")
    links.new(coord.outputs["UV"], tex.inputs["Vector"])
    links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 1.6
    return mat


def screen_plane(name, w, h, material, location, rotation):
    bpy.ops.mesh.primitive_plane_add(size=1, location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.scale = (w, h, 1)
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(material)
    return obj


lib.reset()
aluminium = lib.principled("aluminio", "#c9ccd1", roughness=0.32, metallic=1.0)
dark = lib.principled("preto_fosco", "#121316", roughness=0.5)
linen = lib.fabric("linho", "#d8d4c9", scale=900, sheen=0.4)

def keyboard_material():
    """Grade de teclas: textura de tijolo sem deslocamento, teclas escuras e vão em alumínio."""
    mat = lib.principled("teclado", "#1f2125", roughness=0.55)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    coord = nodes.new("ShaderNodeTexCoord")
    brick = nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Color1"].default_value = lib.srgb("#202226")
    brick.inputs["Color2"].default_value = lib.srgb("#25272c")
    brick.inputs["Mortar"].default_value = lib.srgb("#45484e")
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.0016
    brick.inputs["Brick Width"].default_value = 0.0168
    brick.inputs["Row Height"].default_value = 0.0166
    links.new(coord.outputs["Object"], brick.inputs["Vector"])
    links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    bump.inputs["Distance"].default_value = 0.0006
    links.new(brick.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def phone(location, rotation_z, lean=0.0):
    """Smartphone genérico 71,5 × 147,5 × 7,8 mm com a captura móvel real."""
    W, H = 0.0715, 0.1475
    body = rounded_slab("corpo", W, H, 0.0078, 0.0105, lib.principled("titanio", "#8d939b", roughness=0.28, metallic=1.0), location=location)
    glass = screen_plane("moldura", W - 0.0016, H - 0.0016, dark, (location[0], location[1], location[2] + 0.00785), (0, 0, 0))
    screen = screen_plane("tela", W - 0.0048, (W - 0.0048) * 844 / 390, screen_material("tela_movel", tela("showroom-mobile")), (location[0], location[1], location[2] + 0.0079), (0, 0, 0))
    for m in (glass, screen):
        bev = m.modifiers.new("cantos", "BEVEL")
        bev.affect = "VERTICES"
        bev.width = 0.009
        bev.segments = 10
        m.parent = body
        m.matrix_parent_inverse = body.matrix_world.inverted()
    body.rotation_euler = (lean, 0, rotation_z)
    return body


if variant == "22-notebook-landing":
    lib.setup_render(2400, 1600, samples=384)
    lib.floor(lib.stone("travertino", color="#e2dbcd", vein="#cfc4b0", scale=2.4, roughness=0.35, vein_strength=0.4, stretch=(1, 5, 1)), size=4)
    # Base 30,4 × 21,2 cm; tampa articulada na borda traseira, aberta a 112°.
    W, D, T = 0.304, 0.212, 0.011
    rounded_slab("base", W, D, T, 0.012, aluminium)
    lib.box("teclado", (W * 0.86, 0.1, 0.0006), location=(0, 0.042, T + 0.0001), material=keyboard_material())
    lib.box("trackpad", (W * 0.4, D * 0.3, 0.0003), location=(0, -0.058, T + 0.0001), material=lib.principled("trackpad", "#bfc2c7", roughness=0.25, metallic=1.0))
    bpy.ops.object.empty_add(location=(0, D / 2, T))
    hinge = bpy.context.object
    lid = rounded_slab("tampa", W, D, 0.006, 0.012, aluminium, location=(0, -D / 2, 0.0004))
    bezel = screen_plane("moldura", W - 0.004, D - 0.004, dark, (0, -D / 2, 0.0003), (math.pi, 0, 0))
    sw = W - 0.02
    screen = screen_plane("tela", sw, sw * 900 / 1440, screen_material("tela", tela("showroom-desktop")), (0, -D / 2 - 0.004, 0.0002), (math.pi, 0, 0))
    for o in (lid, bezel, screen):
        o.parent = hinge
    hinge.rotation_euler = (math.radians(-112), 0, 0)
    phone((0.22, -0.03, 0.0), math.radians(-18))
    wall = lib.box("parede", (4, 0.02, 2), location=(0, 0.7, 1.0), material=lib.plaster("parede", "perola", scale=2.0, variation=0.04, bump=0.15))
    lib.world_hdri("interior", strength=0.45, rotation=140)
    sun_deg = (48, 0, -40)
    lib.sun(direction_deg=sun_deg, strength=2.6, angle=2.0, temperature=5500)
    lib.foliage((-0.25, 0.1, 0.0), sun_deg, distance=0.9, count=60, spread=(0.3, 0.25), leaf=(0.015, 0.045), seed=3)
    lib.area_light((-0.8, -0.9, 0.7), (0, 0, 0.1), 25, size=(1.0, 1.0), temperature=5600, visible_glossy=False)
    lib.reflection_card((0.5, -1.0, 0.5), (0, 0, 0.1), size=(1.2, 0.8), strength=1.0)
    lib.camera((0.16, -0.78, 0.36), (0.05, 0.02, 0.1), lens=45, fstop=5.6, focus=(0, -0.02, 0.1))
else:
    lib.setup_render(2000, 2500, samples=384)
    lib.floor(linen, size=3)
    phone((0, 0, 0), math.radians(-14))
    lib.world_hdri("interior", strength=0.45, rotation=60)
    sun_deg = (40, 0, 35)
    lib.sun(direction_deg=sun_deg, strength=3.0, angle=2.5, temperature=5500)
    lib.foliage((0.04, 0.05, 0), sun_deg, distance=0.45, count=40, spread=(0.12, 0.1), leaf=(0.008, 0.024))
    lib.reflection_card((-0.25, -0.3, 0.5), (0, 0, 0), size=(0.5, 0.3), strength=1.2)
    lib.camera((0.02, -0.21, 0.31), (0.0, 0.0, 0.0), lens=70, fstop=6.3, focus=(0, 0, 0.008))

lib.render(output)
