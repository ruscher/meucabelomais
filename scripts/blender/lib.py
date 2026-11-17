"""Biblioteca de cenas Meu Cabelo Mais para Blender (Cycles).

Princípio: a cena é construída sem marca; o logotipo entra depois como geometria
importada do SVG em curvas ou como textura rasterizada do mesmo SVG. Nenhum
modelo gerativo desenha o logotipo.
"""
import math
import os
import subprocess
import sys

import bpy
from mathutils import Euler, Vector

ROOT = os.environ.get("MCM_ROOT", os.getcwd())
VECTOR = os.path.join(ROOT, "assets/brand/vector")
CACHE = os.path.join(ROOT, "assets/renders/.cache")
os.makedirs(CACHE, exist_ok=True)

# ---------------------------------------------------------------- universo e paleta
# Universo da cena: "claro" (feminino), "azul" (masculino) ou "institucional".
UNIVERSO = os.environ.get("MCM_UNIVERSO", "azul")


def _paleta_oficial():
    """Lê os HEX oficiais e derivados de src/content/paleta.mjs (fonte única), via Node."""
    import json
    cache = os.path.join(CACHE, "paleta.json")
    fonte = os.path.join(ROOT, "src/content/paleta.mjs")
    if not os.path.exists(cache) or os.path.getmtime(cache) < os.path.getmtime(fonte):
        js = ("import('" + fonte + "').then(m=>console.log(JSON.stringify({o:Object.fromEntries(Object.entries(m.PALETA).map(([k,v])=>[k,v.hex])),"
              "d:Object.fromEntries(Object.entries(m.DERIVADOS).map(([k,v])=>[k,v.hex]))})))")
        out = subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout
        with open(cache, "w", encoding="utf-8") as fh:
            fh.write(out)
    with open(cache, encoding="utf-8") as fh:
        dados = json.load(fh)
    return dados["o"], dados["d"]


OFICIAL, DERIVADO = _paleta_oficial()
P = {**OFICIAL, **DERIVADO}

# Chaves históricas das cenas → papel na nova marca, por universo.
_PAPEIS = {
    "azul": {"carvao": P["petroleo"], "tinta": P["petroleoNoite"], "azul_original": P["petroleo"], "ardosia": P["petroleoElevado"],
             "mineral": P["taupe"], "pervinca": P["bronze"], "prata": P["bronzeLuz"], "gelo": P["areiaClara"],
             "perola": P["champagne"], "papel": P["areiaClara"], "branco_quente": P["marfim"]},
    "claro": {"carvao": P["terracota"], "tinta": P["terracotaTexto"], "azul_original": P["petroleo"], "ardosia": P["taupe"],
              "mineral": P["nude"], "pervinca": P["bronze"], "prata": P["bronzeLuz"], "gelo": P["marfim"],
              "perola": P["champagne"], "papel": P["marfim"], "branco_quente": P["marfim"]},
    "institucional": {"carvao": P["petroleo"], "tinta": P["petroleoNoite"], "azul_original": P["petroleo"], "ardosia": P["taupe"],
                      "mineral": P["nude"], "pervinca": P["bronze"], "prata": P["bronze"], "gelo": P["areiaClara"],
                      "perola": P["champagne"], "papel": P["areiaClara"], "branco_quente": P["marfim"]},
}
# Parede/fundo de marca (ambientes): petróleo no azul, champagne no claro, terracota no institucional.
for _u, _c in (("azul", P["petroleo"]), ("claro", P["champagne"]), ("institucional", P["terracota"])):
    _PAPEIS[_u]["parede_marca"] = _c
PALETTE = {**_PAPEIS.get(UNIVERSO, _PAPEIS["azul"]), **P}
_ISENTOS = {v.lower() for v in P.values()} | {"#000000", "#ffffff"}


def _lab(hex_color):
    h = hex_color.lstrip("#")
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    x = (0.4124 * lin[0] + 0.3576 * lin[1] + 0.1805 * lin[2]) / 0.95047
    y = 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    z = (0.0193 * lin[0] + 0.1192 * lin[1] + 0.9505 * lin[2]) / 1.08883
    f = [t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116 for t in (x, y, z)]
    return 116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])


def _hex_lab(L, a, b):
    fy = (L + 16) / 116
    fx, fz = fy + a / 500, fy - b / 200
    inv = [t ** 3 if t ** 3 > 0.008856 else (t - 16 / 116) / 7.787 for t in (fx, fy, fz)]
    x, y, z = inv[0] * 0.95047, inv[1], inv[2] * 1.08883
    lin = [3.2406 * x - 1.5372 * y - 0.4986 * z, -0.9689 * x + 1.8758 * y + 0.0415 * z, 0.0557 * x - 0.2040 * y + 1.0570 * z]
    out = [12.92 * c if c <= 0.0031308 else 1.055 * max(c, 0) ** (1 / 2.4) - 0.055 for c in lin]
    return "#" + "".join(f"{round(min(max(c, 0), 1) * 255):02x}" for c in out)


def _matiz(hex_color):
    _, a, b = _lab(hex_color)
    c = (a * a + b * b) ** 0.5 or 1
    return a / c, b / c, c


def aquecer(hex_color):
    """Converte cinzas e azuis frios da cena antiga para a família quente da nova paleta,
    preservando a luminosidade L*. Madeira, vegetação, cores da paleta, preto e branco ficam."""
    h = hex_color.lower()
    if h in _ISENTOS or len(h) != 7:
        return hex_color
    L, a, b = _lab(h)
    c = (a * a + b * b) ** 0.5
    if a < -3 and b > 3:          # vegetação
        return hex_color
    if c >= 14 and b > 0 and a > -2:  # madeiras, couro, bronze: já quentes
        return hex_color
    if c >= 12 and b <= 0:        # acentos azuis → bronze
        ua, ub, _ = _matiz(P["bronze"])
        return _hex_lab(L, ua * 24, ub * 24)
    if L >= 70:                   # claros e metais prateados → champagne
        ua, ub, cc = _matiz(P["champagne"])
        return _hex_lab(L, ua * cc * 0.85, ub * cc * 0.85)
    if L >= 38:                   # médios → azul-petróleo acinzentado (azul) ou taupe (claro, institucional)
        if UNIVERSO == "azul":
            ua, ub, cc = _matiz(P["petroleo"])
            return _hex_lab(L, ua * cc * 0.8, ub * cc * 0.8)
        ua, ub, cc = _matiz(P["taupe"])
        return _hex_lab(L, ua * cc, ub * cc)
    if UNIVERSO == "claro":       # escuros: terracota (claro) ou petróleo
        ua, ub, cc = _matiz(P["terracota"])
        return _hex_lab(28 + L * 0.55, ua * cc * 0.8, ub * cc * 0.8)
    ua, ub, cc = _matiz(P["petroleo"])
    return _hex_lab(max(L, 12), ua * cc, ub * cc)


def aquecer_svg(svg_text):
    import re
    return re.sub(r"#[0-9a-fA-F]{6}\b", lambda m: aquecer(m.group(0)), svg_text)


def srgb(hex_color, alpha=1.0, cru=False):
    hex_color = PALETTE.get(hex_color, hex_color)
    hex_color = (hex_color if cru else aquecer(hex_color)).lstrip("#")
    def lin(c):
        c = c / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (*(lin(int(hex_color[i:i + 2], 16)) for i in (0, 2, 4)), alpha)


# ---------------------------------------------------------------- cena e render

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    return scene


def setup_render(width, height, samples=384, exposure=0.0, look="AgX - Medium High Contrast"):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = int(os.environ.get("MCM_PERCENT", "100"))
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_depth = "8"
    cycles = scene.cycles
    cycles.samples = int(os.environ.get("MCM_SAMPLES", samples))
    cycles.use_adaptive_sampling = True
    cycles.adaptive_threshold = 0.01
    cycles.use_denoising = True
    cycles.denoiser = "OPENIMAGEDENOISE"
    cycles.max_bounces = 10
    cycles.glossy_bounces = 6
    cycles.transmission_bounces = 10
    cycles.caustics_reflective = False
    cycles.caustics_refractive = False
    cycles.blur_glossy = 0.6
    cycles.seed = 7
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = look
    except TypeError:
        pass
    scene.view_settings.exposure = exposure
    # GPU AMD via HIP (precisa de hip-runtime-amd). Sem GPU, para — CPU só com MCM_ALLOW_CPU=1.
    prefs = bpy.context.preferences.addons["cycles"].preferences
    try:
        prefs.compute_device_type = "HIP"
        prefs.get_devices()
        for device in prefs.devices:
            device.use = device.type == "HIP"
    except Exception:
        pass
    gpus = [d.name for d in prefs.devices if d.use]
    if gpus:
        cycles.device = "GPU"
        print(f"MCM_DEVICE GPU {', '.join(gpus)}")
    elif os.environ.get("MCM_ALLOW_CPU") == "1":
        cycles.device = "CPU"
        print("MCM_DEVICE CPU (MCM_ALLOW_CPU=1)")
    else:
        raise SystemExit("GPU HIP não encontrada — instale hip-runtime-amd ou use MCM_ALLOW_CPU=1")
    return scene


def render(output):
    os.makedirs(os.path.dirname(output), exist_ok=True)
    bpy.context.scene.render.filepath = output
    bpy.ops.render.render(write_still=True)
    print(f"RENDER_OK {output}")


def world_hdri(name="interior", strength=0.6, rotation=0.0, tint="#ffffff", background=None):
    """HDRIs embarcados no Blender (licença CC0, datafiles/studiolights/world)."""
    world = bpy.data.worlds.new("mundo")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    mapping = nt.nodes.new("ShaderNodeMapping")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    base = os.path.join(os.path.dirname(bpy.app.binary_path), f"{bpy.app.version[0]}.{bpy.app.version[1]}", "datafiles/studiolights/world")
    if not os.path.isdir(base):
        base = os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles/studiolights/world")
    if not os.path.isdir(base):
        base = os.path.join(bpy.utils.system_resource("DATAFILES"), "studiolights/world")
    env.image = bpy.data.images.load(os.path.join(base, f"{name}.exr"))
    mapping.inputs["Rotation"].default_value[2] = math.radians(rotation)
    nt.links.new(coord.outputs["Generated"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], env.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(env.outputs["Color"], mix.inputs["A"])
    mix.inputs["B"].default_value = srgb(tint, cru=True)  # luz ambiente: cor física, não de marca
    nt.links.new(mix.outputs["Result"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    if background is not None:
        # Fundo visível à câmera diferente da luz do HDRI.
        cam_bg = nt.nodes.new("ShaderNodeBackground")
        cam_bg.inputs["Color"].default_value = srgb(background)
        cam_bg.inputs["Strength"].default_value = 1.0
        light_path = nt.nodes.new("ShaderNodeLightPath")
        shader_mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(light_path.outputs["Is Camera Ray"], shader_mix.inputs["Fac"])
        nt.links.new(bg.outputs["Background"], shader_mix.inputs[1])
        nt.links.new(cam_bg.outputs["Background"], shader_mix.inputs[2])
        nt.links.new(shader_mix.outputs["Shader"], out.inputs["Surface"])
    else:
        nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return world


def world_color(color, strength=1.0):
    world = bpy.data.worlds.new("mundo")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = srgb(color)
    bg.inputs["Strength"].default_value = strength
    return world


def camera(location, target, lens=50, fstop=None, focus=None, sensor=36, shift=(0, 0)):
    data = bpy.data.cameras.new("camera")
    data.lens = lens
    data.sensor_width = sensor
    data.shift_x, data.shift_y = shift
    cam = bpy.data.objects.new("camera", data)
    bpy.context.collection.objects.link(cam)
    cam.location = location
    direction = Vector(target) - Vector(location)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if fstop:
        data.dof.use_dof = True
        data.dof.aperture_fstop = fstop
        if isinstance(focus, (tuple, list, Vector)):
            data.dof.focus_distance = (Vector(focus) - Vector(location)).length
        elif focus is not None:
            data.dof.focus_object = focus
        else:
            data.dof.focus_distance = direction.length
    bpy.context.scene.camera = cam
    return cam


def area_light(location, target, power, size=(1, 1), color="#ffffff", temperature=None, name="luz", visible_glossy=True, spread=180):
    data = bpy.data.lights.new(name, "AREA")
    data.shape = "RECTANGLE"
    data.size, data.size_y = size
    data.energy = power
    data.spread = math.radians(spread)
    if temperature:
        data.use_temperature = True
        data.temperature = temperature
    else:
        data.color = srgb(color)[:3]
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    obj.visible_glossy = visible_glossy
    return obj


def sun(direction_deg=(50, 0, 30), strength=3.0, angle=1.5, color="#fff4e6", temperature=None):
    data = bpy.data.lights.new("sol", "SUN")
    data.energy = strength
    data.angle = math.radians(angle)
    if temperature:
        data.use_temperature = True
        data.temperature = temperature
    else:
        data.color = srgb(color)[:3]
    obj = bpy.data.objects.new("sol", data)
    bpy.context.collection.objects.link(obj)
    obj.rotation_euler = Euler(tuple(math.radians(a) for a in direction_deg))
    return obj


def point_light(location, power, radius=0.05, color="#ffe9cf", temperature=None, name="ponto"):
    data = bpy.data.lights.new(name, "POINT")
    data.energy = power
    data.shadow_soft_size = radius
    if temperature:
        data.use_temperature = True
        data.temperature = temperature
    else:
        data.color = srgb(color)[:3]
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    return obj


# ---------------------------------------------------------------- materiais

def _nodes(mat):
    mat.use_nodes = True
    return mat.node_tree.nodes, mat.node_tree.links


def principled(name, color, roughness=0.5, metallic=0.0, specular=0.5, coat=0.0, sheen=0.0, transmission=0.0, ior=1.45, alpha=1.0):
    mat = bpy.data.materials.new(name)
    nodes, _ = _nodes(mat)
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = srgb(color) if isinstance(color, str) else color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Specular IOR Level"].default_value = specular
    bsdf.inputs["Coat Weight"].default_value = coat
    bsdf.inputs["Sheen Weight"].default_value = sheen
    bsdf.inputs["Transmission Weight"].default_value = transmission
    bsdf.inputs["IOR"].default_value = ior
    bsdf.inputs["Alpha"].default_value = alpha
    return mat


def _noise_bump(nodes, links, bsdf, scale=400.0, strength=0.08, distance=0.0005, detail=8, stretch=None, roughness_mix=None, coord="Object"):
    coord_node = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = detail
    noise.inputs["Roughness"].default_value = 0.6
    vector = coord_node.outputs[coord]
    if stretch:
        mapping = nodes.new("ShaderNodeMapping")
        mapping.inputs["Scale"].default_value = stretch
        links.new(vector, mapping.inputs["Vector"])
        vector = mapping.outputs["Vector"]
    links.new(vector, noise.inputs["Vector"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = distance
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    if roughness_mix:
        ramp = nodes.new("ShaderNodeMapRange")
        ramp.inputs["To Min"].default_value = roughness_mix[0]
        ramp.inputs["To Max"].default_value = roughness_mix[1]
        links.new(noise.outputs["Fac"], ramp.inputs["Value"])
        links.new(ramp.outputs["Result"], bsdf.inputs["Roughness"])
    return bump


def brushed_metal(name="aco_escovado", color="#c9ccd1", roughness=0.24, anisotropy=0.75, brush_scale=900, direction="X"):
    mat = principled(name, color, roughness=roughness, metallic=1.0)
    nodes, links = _nodes(mat)
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Anisotropic"].default_value = anisotropy
    stretch = (1, brush_scale / 6, brush_scale / 6) if direction == "X" else (brush_scale / 6, 1, brush_scale / 6)
    _noise_bump(nodes, links, bsdf, scale=6, strength=0.12, distance=0.0002, stretch=stretch, roughness_mix=(roughness * 0.75, roughness * 1.25))
    tangent = nodes.new("ShaderNodeTangent")
    tangent.direction_type = "UV_MAP"
    links.new(tangent.outputs["Tangent"], bsdf.inputs["Tangent"])
    return mat


def paper(name="papel", color="papel", roughness=0.78, tooth=0.05, scale=900, sheen=0.15):
    mat = principled(name, color, roughness=roughness, sheen=sheen, specular=0.35)
    nodes, links = _nodes(mat)
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Subsurface Weight"].default_value = 0.05
    bsdf.inputs["Subsurface Radius"].default_value = (0.002, 0.002, 0.002)
    _noise_bump(nodes, links, bsdf, scale=scale, strength=tooth, distance=0.0003)
    return mat


def fabric(name="tecido", color="carvao", scale=1800, sheen=0.6, roughness=0.9, weave=True):
    mat = principled(name, color, roughness=roughness, sheen=sheen, specular=0.25)
    nodes, links = _nodes(mat)
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Sheen Tint"].default_value = (0.8, 0.82, 0.86, 1)
    coord = nodes.new("ShaderNodeTexCoord")
    wave1 = nodes.new("ShaderNodeTexWave")
    wave1.inputs["Scale"].default_value = scale
    wave1.inputs["Distortion"].default_value = 1.5
    wave2 = nodes.new("ShaderNodeTexWave")
    wave2.bands_direction = "Y"
    wave2.inputs["Scale"].default_value = scale
    wave2.inputs["Distortion"].default_value = 1.5
    links.new(coord.outputs["Object"], wave1.inputs["Vector"])
    links.new(coord.outputs["Object"], wave2.inputs["Vector"])
    mix = nodes.new("ShaderNodeMath")
    mix.operation = "MAXIMUM"
    links.new(wave1.outputs["Fac"], mix.inputs[0])
    links.new(wave2.outputs["Fac"], mix.inputs[1])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.0004
    links.new(mix.outputs["Value"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def plaster(name="reboco", color="perola", scale=3.0, variation=0.06, bump=0.25, roughness=0.85, fine=600):
    """Microcimento/reboco: variação tonal suave + microtextura."""
    mat = principled(name, color, roughness=roughness, specular=0.3)
    nodes, links = _nodes(mat)
    bsdf = nodes["Principled BSDF"]
    coord = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 6
    links.new(coord.outputs["Object"], noise.inputs["Vector"])
    hue = nodes.new("ShaderNodeHueSaturation")
    hue.inputs["Color"].default_value = srgb(color)
    value = nodes.new("ShaderNodeMapRange")
    value.inputs["To Min"].default_value = 1 - variation
    value.inputs["To Max"].default_value = 1 + variation
    links.new(noise.outputs["Fac"], value.inputs["Value"])
    links.new(value.outputs["Result"], hue.inputs["Value"])
    links.new(hue.outputs["Color"], bsdf.inputs["Base Color"])
    fine_noise = nodes.new("ShaderNodeTexNoise")
    fine_noise.inputs["Scale"].default_value = fine
    fine_noise.inputs["Detail"].default_value = 4
    links.new(coord.outputs["Object"], fine_noise.inputs["Vector"])
    add = nodes.new("ShaderNodeMath")
    add.operation = "MULTIPLY_ADD"
    add.inputs[1].default_value = 0.3
    links.new(fine_noise.outputs["Fac"], add.inputs[0])
    links.new(noise.outputs["Fac"], add.inputs[2])
    b = nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = bump
    b.inputs["Distance"].default_value = 0.001
    links.new(add.outputs["Value"], b.inputs["Height"])
    links.new(b.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def stone(name="pedra", color="#d9d2c4", vein="#b9ae9c", scale=1.6, roughness=0.32, vein_strength=0.5, stretch=(1, 6, 1)):
    """Travertino/mármore claro com veios estirados."""
    mat = principled(name, color, roughness=roughness, specular=0.5, coat=0.15)
    nodes, links = _nodes(mat)
    bsdf = nodes["Principled BSDF"]
    coord = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = stretch
    links.new(coord.outputs["Object"], mapping.inputs["Vector"])
    wave = nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = scale
    wave.inputs["Distortion"].default_value = 9
    wave.inputs["Detail"].default_value = 8
    wave.inputs["Detail Roughness"].default_value = 0.65
    links.new(mapping.outputs["Vector"], wave.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = srgb(color)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = srgb(vein)
    links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["Factor"].default_value = vein_strength
    mix.inputs["A"].default_value = srgb(color)
    links.new(ramp.outputs["Color"], mix.inputs["B"])
    links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    _noise_bump(nodes, links, bsdf, scale=250, strength=0.05, distance=0.0005)
    return mat


def wood(name="madeira", light="#a88a6a", dark="#7a5e44", scale=3.0, roughness=0.45):
    mat = principled(name, light, roughness=roughness, coat=0.2)
    nodes, links = _nodes(mat)
    bsdf = nodes["Principled BSDF"]
    coord = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1, 14, 1)
    links.new(coord.outputs["Object"], mapping.inputs["Vector"])
    wave = nodes.new("ShaderNodeTexWave")
    wave.wave_profile = "SAW"
    wave.inputs["Scale"].default_value = scale
    wave.inputs["Distortion"].default_value = 4
    wave.inputs["Detail"].default_value = 6
    links.new(mapping.outputs["Vector"], wave.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = srgb(light)
    ramp.color_ramp.elements[1].color = srgb(dark)
    links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def glass(name="vidro", color="#f3f6f6", roughness=0.02, ior=1.5, frost_mask=None, frost_roughness=0.38, tint_mask=None):
    mat = principled(name, color, roughness=roughness, transmission=1.0, ior=ior)
    if frost_mask:
        nodes, links = _nodes(mat)
        bsdf = nodes["Principled BSDF"]
        img = image_node(nodes, frost_mask, non_color=True)
        ramp = nodes.new("ShaderNodeMapRange")
        ramp.inputs["To Min"].default_value = roughness
        ramp.inputs["To Max"].default_value = frost_roughness
        links.new(img.outputs["Alpha"], ramp.inputs["Value"])
        links.new(ramp.outputs["Result"], bsdf.inputs["Roughness"])
        if tint_mask:
            mix = nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.inputs["A"].default_value = srgb(color)
            mix.inputs["B"].default_value = srgb(tint_mask)
            links.new(img.outputs["Alpha"], mix.inputs["Factor"])
            links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    return mat


def emission(name, color="#fff3df", strength=8.0):
    mat = bpy.data.materials.new(name)
    nodes, links = _nodes(mat)
    nodes.remove(nodes["Principled BSDF"])
    em = nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = srgb(color)
    em.inputs["Strength"].default_value = strength
    links.new(em.outputs["Emission"], nodes["Material Output"].inputs["Surface"])
    return mat


def image_node(nodes, path, non_color=False, extension="CLIP", interpolation="Cubic"):
    node = nodes.new("ShaderNodeTexImage")
    node.image = bpy.data.images.load(path, check_existing=True)
    if non_color:
        node.image.colorspace_settings.name = "Non-Color"
    node.extension = extension
    node.interpolation = interpolation
    return node


def printed(name, base, art=None, foil=None, deboss=None, emboss=None, foil_color="#d6d9de", foil_roughness=0.16, base_roughness=0.78, tooth=0.05, deboss_depth=0.35, sheen=0.15, uv="UV", art_roughness=None):
    """Papel/cartão com arte impressa (art), hot stamping (foil) e relevo seco (deboss/emboss).

    art: PNG RGBA cuja cor é impressa sobre a base; foil/deboss/emboss: PNG cuja alpha é a máscara.
    """
    mat = paper(name, base, roughness=base_roughness, tooth=tooth, sheen=sheen)
    nodes, links = _nodes(mat)
    bsdf = nodes["Principled BSDF"]
    coord = nodes.new("ShaderNodeTexCoord")
    uvs = coord.outputs[uv]
    color_socket = None
    if art:
        art_node = image_node(nodes, art)
        links.new(uvs, art_node.inputs["Vector"])
        mix = nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs["A"].default_value = srgb(base)
        links.new(art_node.outputs["Alpha"], mix.inputs["Factor"])
        links.new(art_node.outputs["Color"], mix.inputs["B"])
        color_socket = mix.outputs["Result"]
        links.new(color_socket, bsdf.inputs["Base Color"])
        if art_roughness is not None:
            r = nodes.new("ShaderNodeMapRange")
            r.inputs["To Min"].default_value = base_roughness
            r.inputs["To Max"].default_value = art_roughness
            links.new(art_node.outputs["Alpha"], r.inputs["Value"])
            links.new(r.outputs["Result"], bsdf.inputs["Roughness"])
    height = None
    if deboss or emboss:
        mask = image_node(nodes, deboss or emboss, non_color=True)
        links.new(uvs, mask.inputs["Vector"])
        sign = nodes.new("ShaderNodeMath")
        sign.operation = "MULTIPLY"
        sign.inputs[1].default_value = -1.0 if deboss else 1.0
        links.new(mask.outputs["Alpha"], sign.inputs[0])
        height = sign.outputs["Value"]
    if height is not None:
        old = bsdf.inputs["Normal"].links[0].from_node if bsdf.inputs["Normal"].is_linked else None
        relief = nodes.new("ShaderNodeBump")
        relief.inputs["Strength"].default_value = deboss_depth
        relief.inputs["Distance"].default_value = 0.0006
        links.new(height, relief.inputs["Height"])
        if old is not None:
            links.new(old.outputs["Normal"], relief.inputs["Normal"])
        links.new(relief.outputs["Normal"], bsdf.inputs["Normal"])
    if foil:
        foil_mask = image_node(nodes, foil, non_color=True)
        links.new(uvs, foil_mask.inputs["Vector"])
        metal = nodes.new("ShaderNodeBsdfPrincipled")
        metal.inputs["Base Color"].default_value = srgb(foil_color)
        metal.inputs["Metallic"].default_value = 1.0
        metal.inputs["Roughness"].default_value = foil_roughness
        fb = nodes.new("ShaderNodeTexNoise")
        fb.inputs["Scale"].default_value = 2500
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.06
        bump.inputs["Distance"].default_value = 0.0002
        links.new(fb.outputs["Fac"], bump.inputs["Height"])
        # Foil assenta levemente afundado no papel.
        sink = nodes.new("ShaderNodeBump")
        sink.inputs["Strength"].default_value = 0.25
        sink.inputs["Distance"].default_value = 0.0004
        inv = nodes.new("ShaderNodeMath")
        inv.operation = "MULTIPLY"
        inv.inputs[1].default_value = -1
        links.new(foil_mask.outputs["Alpha"], inv.inputs[0])
        links.new(inv.outputs["Value"], sink.inputs["Height"])
        links.new(bump.outputs["Normal"], sink.inputs["Normal"])
        links.new(sink.outputs["Normal"], metal.inputs["Normal"])
        shader_mix = nodes.new("ShaderNodeMixShader")
        out = nodes["Material Output"]
        links.new(foil_mask.outputs["Alpha"], shader_mix.inputs["Fac"])
        links.new(bsdf.outputs["BSDF"], shader_mix.inputs[1])
        links.new(metal.outputs["BSDF"], shader_mix.inputs[2])
        links.new(shader_mix.outputs["Shader"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------- arte 2D (SVG -> PNG)

def rsvg(svg_text, name, width_px):
    """Rasteriza um SVG (com fontes do sistema: Bodoni Moda, GFS Didot, Lato) para PNG RGBA."""
    svg_path = os.path.join(CACHE, f"{name}.svg")
    png_path = os.path.join(CACHE, f"{name}.png")
    with open(svg_path, "w", encoding="utf-8") as fh:
        fh.write(aquecer_svg(svg_text))
    subprocess.run(["rsvg-convert", "-w", str(width_px), svg_path, "-o", png_path], check=True)
    return png_path


def logo_inner(variant):
    """Conteúdo interno (defs + corpo, sem <title>) de um SVG do kit para ser embutido em outra arte."""
    import re
    with open(os.path.join(VECTOR, f"{variant}.svg"), encoding="utf-8") as fh:
        src = fh.read()
    vb = [float(v) for v in src.split('viewBox="')[1].split('"')[0].split()]
    abre = re.search(r"<svg\b[^>]*>", src)
    body = src[abre.end():src.rindex("</svg>")]
    body = re.sub(r"<title[^>]*>.*?</title>|<!--.*?-->", "", body, flags=re.S)
    return vb, body


def place_logo(variant, x, y, width=None, height=None, anchor="center", opacity=1.0):
    """Retorna um <svg> aninhado posicionando a variante do logo em coordenadas da arte (mm)."""
    vb, body = logo_inner(variant)
    aspect = vb[2] / vb[3]
    if width is None:
        width = height * aspect
    if height is None:
        height = width / aspect
    if anchor == "center":
        x -= width / 2
        y -= height / 2
    return f'<svg x="{x:.3f}" y="{y:.3f}" width="{width:.3f}" height="{height:.3f}" viewBox="{" ".join(map(str, vb))}" opacity="{opacity}">{body}</svg>', (x, y, width, height)


def art_svg(width_mm, height_mm, content, background=None):
    bg = f'<rect width="{width_mm}" height="{height_mm}" fill="{PALETTE.get(background, background)}"/>' if background else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{width_mm}mm" height="{height_mm}mm" viewBox="0 0 {width_mm} {height_mm}">{bg}{content}</svg>')


def blur_mask(png, radius):
    out = png.replace(".png", f"-blur{radius}.png")
    subprocess.run(["magick", png, "-channel", "A", "-blur", f"0x{radius}", "+channel", out], check=True)
    return out


# ---------------------------------------------------------------- geometria

def svg_for_3d(variant):
    """Caminho da variante para o importador do Blender (a nova marca não precisa de estrela poligonal)."""
    import json
    import re
    with open(os.path.join(VECTOR, f"{variant}.svg"), encoding="utf-8") as fh:
        svg = fh.read()
    poly = os.path.join(VECTOR, "estrela-poligono-3d.json")
    if os.path.exists(poly):
        with open(poly, encoding="utf-8") as fh:
            star = json.load(fh).get("path107")
        if star:
            svg = re.sub(r'(<path id="estrela"[^>]*?\sd=")[^"]+(")', lambda m: m.group(1) + star + m.group(2), svg)
    path = os.path.join(CACHE, f"3d-{variant}.svg")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(svg)
    return path


# Ids das peças nos SVGs da nova marca (ver scripts/generate-brand.mjs). Itens terminados em "-" são prefixos.
MONOGRAM_PARTS = ("m-esquerdo", "m-direito", "m-direito-haste", "c", "mecha-1", "mecha-2", "fio-cobre", "estrela-superior")
WORDMARK_PARTS = ("meu-", "cabelo-", "mais-")
ORNAMENT_PARTS = ("filete-esquerdo", "estrela-inferior", "filete-direito")


def _parte_ok(nome, parts):
    return any(nome.startswith(p) if p.endswith("-") else nome == p for p in parts)


def import_logo(variant="mcm-uma-cor-preto", height=1.0, depth=0.02, bevel=0.0015, name="logo", parts=None):
    """Importa a variante em curvas do kit e escala o conjunto para a altura desejada (m).

    parts filtra objetos (ex.: MONOGRAM_PARTS) sem perder o registro: a escala e a origem
    são sempre as do logotipo completo, então monograma e wordmark importados em separado
    se encaixam exatamente.
    """
    before = set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=svg_for_3d(variant))
    objs = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    corners = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(c.x for c in corners), min(c.y for c in corners), 0))
    hi = Vector((max(c.x for c in corners), max(c.y for c in corners), 0))
    center = (lo + hi) / 2
    scale = height / (hi.y - lo.y)
    if parts:
        for o in list(objs):
            if not _parte_ok(o.name.split(".")[0], parts):
                bpy.data.objects.remove(o)
                objs.remove(o)
    # Cada parte vira malha isoladamente: unir curvas antes aplicaria par-ímpar entre formas
    # sobrepostas (ex.: estrela sobre o pingo do "i") e abriria furos.
    meshes = []
    for o in objs:
        o.data.extrude = depth / 2 / scale
        o.data.bevel_depth = bevel / scale
        o.data.bevel_resolution = 3
        o.data.resolution_u = 24
        o.data.materials.clear()
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.convert(target="MESH")
        meshes.append(bpy.context.view_layer.objects.active)
    bpy.ops.object.select_all(action="DESELECT")
    for m in meshes:
        m.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.name = name
    for coll in list(obj.users_collection):
        if coll is not bpy.context.scene.collection:
            coll.objects.unlink(obj)
    if obj.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.clear()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for v in obj.data.vertices:
        v.co = (v.co - center) * scale
    obj.data.update()
    planar_uv(obj)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
    return obj


def planar_uv(obj, axes=(0, 1)):
    """UV planar no espaço local: dá tangente horizontal estável ao metal escovado."""
    mesh = obj.data
    layer = mesh.uv_layers.new(name="UVMap") if not mesh.uv_layers else mesh.uv_layers[0]
    for loop in mesh.loops:
        co = mesh.vertices[loop.vertex_index].co
        layer.data[loop.index].uv = (co[axes[0]], co[axes[1]])


def box(name, size, location=(0, 0, 0), bevel=0.0, segments=3, material=None, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        mod = obj.modifiers.new("chanfro", "BEVEL")
        mod.width = bevel
        mod.segments = segments
        mod.limit_method = "ANGLE"
        mod.harden_normals = False
    if material:
        obj.data.materials.append(material)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    return obj


def card(name, width, height, thickness, material, edge_material=None, location=(0, 0, 0), rotation=(0, 0, 0), corner=0.0, back_material=None):
    """Cartão/folha com UV 0-1 na face superior (frente) e na inferior (verso, espelhada)."""
    import bmesh
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    if corner > 0:
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    else:
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    for v in bm.verts:
        v.co.x *= width
        v.co.y *= height
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    # UV planar.
    mesh.uv_layers.new(name="UVMap")
    for loop in mesh.loops:
        co = mesh.vertices[loop.vertex_index].co
        mesh.uv_layers[0].data[loop.index].uv = (co.x / width + 0.5, co.y / height + 0.5)
    mats = [material, edge_material or material, back_material or material]
    for m in mats:
        obj.data.materials.append(m)
    solid = obj.modifiers.new("espessura", "SOLIDIFY")
    solid.thickness = thickness
    solid.offset = -1
    solid.material_offset = 2 if back_material else 0
    solid.material_offset_rim = 1 if edge_material else 0
    if corner > 0:
        bev = obj.modifiers.new("cantos", "BEVEL")
        bev.affect = "VERTICES"
        bev.width = corner
        bev.segments = 6
        obj.modifiers.move(1, 0)
    bev2 = obj.modifiers.new("aresta", "BEVEL")
    bev2.width = min(thickness * 0.35, 0.0003)
    bev2.segments = 2
    bev2.limit_method = "ANGLE"
    obj.location = location
    obj.rotation_euler = rotation
    return obj


def floor(material, size=20, location=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=size, location=location)
    obj = bpy.context.object
    obj.name = "piso"
    obj.data.materials.append(material)
    return obj


def sweep(material, width=6, depth=4, height=3, radius=0.8, location=(0, 0, 0)):
    """Fundo infinito de estúdio (cyclorama)."""
    import bmesh
    mesh = bpy.data.meshes.new("fundo")
    bm = bmesh.new()
    steps = 16
    profile = [(depth / 2, 0)]
    for i in range(steps + 1):
        a = math.pi / 2 * i / steps
        profile.append((-depth / 2 + radius - math.sin(a) * radius, radius - math.cos(a) * radius))
    profile.append((-depth / 2, height))
    left = [bm.verts.new((-width / 2, y, z)) for y, z in profile]
    right = [bm.verts.new((width / 2, y, z)) for y, z in profile]
    for i in range(len(profile) - 1):
        bm.faces.new((left[i], right[i], right[i + 1], left[i + 1]))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("fundo", mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.data.materials.append(material)
    for p in mesh.polygons:
        p.use_smooth = True
    return obj


def look_down(obj_location, height, tilt=0.0):
    return (obj_location[0], obj_location[1] - math.tan(tilt) * height, obj_location[2] + height)


def args():
    argv = sys.argv
    return argv[argv.index("--") + 1:] if "--" in argv else []


def sun_vector(direction_deg):
    """Vetor de propagação da luz de um SUN com a rotação dada."""
    return Euler(tuple(math.radians(a) for a in direction_deg)).to_matrix() @ Vector((0, 0, -1))


def foliage(target, sun_deg, distance=2.5, count=60, spread=(1.6, 1.2), leaf=(0.05, 0.14), seed=11):
    """Folhas invisíveis à câmera entre o sol e a cena: sombra orgânica e suave."""
    import random
    rnd = random.Random(seed)
    direction = sun_vector(sun_deg)
    center = Vector(target) - direction * distance
    basis = direction.to_track_quat("-Z", "Y").to_matrix()
    mat = principled("folha_sombra", "#000000", roughness=1)
    # Ramos: folhas agrupadas ao longo de curvas, não espalhadas ao acaso.
    branches = max(3, count // 14)
    for b in range(branches):
        start = Vector((rnd.uniform(-1, 1) * spread[0], rnd.uniform(-1, 1) * spread[1], 0))
        heading = rnd.uniform(0, math.tau)
        for i in range(count // branches):
            heading += rnd.uniform(-0.35, 0.35)
            start += Vector((math.cos(heading), math.sin(heading), 0)) * 0.06
            side = 1 if i % 2 else -1
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=10, ring_count=6)
            obj = bpy.context.object
            w = leaf[0] * rnd.uniform(0.7, 1.2)
            obj.scale = (w, leaf[1] * rnd.uniform(0.7, 1.25), 0.003)
            obj.rotation_euler = (0, 0, heading + side * rnd.uniform(0.5, 1.1))
            bpy.ops.object.transform_apply(scale=True, rotation=True)
            obj.location = center + basis @ (start + Vector((math.cos(heading + side * 1.4), math.sin(heading + side * 1.4), rnd.uniform(-0.05, 0.05))) * 0.07)
            obj.rotation_euler = basis.to_euler()
            obj.visible_camera = False
            obj.visible_glossy = False
            obj.visible_transmission = False
            obj.data.materials.append(mat)


def reflection_card(location, target, size=(6, 3), color="#e9eef5", strength=2.0, name="ceu_refletido"):
    """Painel emissivo visível só em reflexos (céu/softbox), sem iluminar difusamente a cena."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = (size[0], size[1], 1)
    obj.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("Z", "Y").to_euler()
    mat = emission(name, color, strength)
    obj.data.materials.append(mat)
    obj.visible_camera = False
    obj.visible_diffuse = False
    obj.visible_shadow = False
    obj.visible_transmission = False
    obj.visible_volume_scatter = False
    return obj


# ---------------------------------------------------------------- padrões tipográficos e gráficos
# Famílias instaladas: "Bodoni Moda 28pt" (títulos), "Bodoni Moda 18pt"/"Bodoni Moda 9pt" (texto pequeno),
# "GFS Didot" (apenas wordmark), "Lato" (rótulos, pesos 300/400; caixa alta com tracking).
# Já entre aspas CSS: "28pt" não é identificador válido e, sem aspas, o rsvg cai para Times.
SERIF = "'Bodoni Moda 28pt'"
SERIF_TEXT = "'Bodoni Moda 9pt'"
SANS = "Lato"


def pattern(width_mm, height_mm, cell=18.0, color="pervinca", opacity=0.12, variant="mcm-monograma-uma-cor-preto"):
    """Padrão oficial proposto: face do monograma em grade alternada (half-drop), tom sobre tom.

    Retorna conteúdo SVG (sem <svg> externo) para ser usado dentro de art_svg().
    A cor vem de `color`; o arquivo de origem é a versão de uma cor do kit.
    """
    vb, body = logo_inner(variant)
    body = body.replace("#000000", PALETTE.get(color, color))
    h = cell * 0.62
    w = h * vb[2] / vb[3]
    out = []
    rows = int(height_mm / cell) + 3
    cols = int(width_mm / cell) + 3
    for r in range(-1, rows):
        for c in range(-1, cols):
            x = c * cell + (cell / 2 if r % 2 else 0)
            y = r * cell
            out.append(f'<svg x="{x - w / 2:.2f}" y="{y - h / 2:.2f}" width="{w:.2f}" height="{h:.2f}" viewBox="{" ".join(map(str, vb))}">{body}</svg>')
    return f'<g opacity="{opacity}">{"".join(out)}</g>'


# ---------------------------------------------------------------- marca em 3D por universo

GRUPOS_LOGO = {
    "letra": ("m-esquerdo", "m-direito", "m-direito-haste", "meu-", "mais-"),
    "cobre": ("c", "estrela-superior", "cabelo-", "filete-esquerdo", "estrela-inferior", "filete-direito"),
    "mecha": ("mecha-1", "mecha-2"),
    # Fio acobreado: pintado sobre a mecha no SVG; em 3D fica um pouco à frente (sem z-fighting).
    "fio": ("fio-cobre",),
}


def materiais_marca(noite=False):
    """Materiais da marca por universo, sempre a partir dos HEX da paleta.
    azul: letras champagne metálico, C/“Cabelo” bronze, mecha nude metálico.
    claro: letras petróleo laqueado acetinado, C bronze, mecha nude.
    institucional: tudo em bronze (o metal comum aos dois universos)."""
    r = 0.26 if noite else 0.2
    bronze = brushed_metal("bronze_marca", color=P["bronze"], roughness=r, anisotropy=0.7)
    if UNIVERSO == "claro":
        letra = principled("petroleo_laca", P["petroleo"], roughness=0.32, coat=0.6)
        mecha = brushed_metal("nude_marca", color=P["nude"], roughness=0.24, anisotropy=0.6)
    elif UNIVERSO == "institucional":
        letra = bronze
        mecha = brushed_metal("bronze_mecha", color=P["bronzeLuz"], roughness=0.22, anisotropy=0.7)
    else:
        letra = brushed_metal("champagne_marca", color=P["champagne"], roughness=r, anisotropy=0.75)
        mecha = brushed_metal("nude_marca", color=P["nude"], roughness=0.22, anisotropy=0.6)
    return {"letra": letra, "cobre": bronze, "mecha": mecha, "fio": bronze}


def import_logo_cores(variant="mcm-uma-cor-preto", height=1.0, depth=0.02, bevel=0.0015, name="logo", parts=None, materiais=None):
    """Importa a marca em três objetos (letras, cobre, mecha), cada um com o material do universo.
    `parts` limita o conjunto (ex.: MONOGRAM_PARTS). Registro e escala iguais aos de import_logo."""
    materiais = materiais or materiais_marca()
    objs = []
    for grupo, prefixos in GRUPOS_LOGO.items():
        sel = [p for p in prefixos if not parts or any((p.startswith(q) if q.endswith("-") else p == q) or (p.endswith("-") and p == q) for q in parts)]
        if not sel:
            continue
        try:
            o = import_logo(variant, height=height, depth=depth, bevel=bevel, name=f"{name}_{grupo}", parts=tuple(sel))
        except (IndexError, RuntimeError):
            continue
        o.data.materials.clear()
        o.data.materials.append(materiais.get(grupo, materiais["cobre"]))
        if grupo == "fio":
            # +z local = em direção ao observador (as cenas giram o logotipo para a câmera)
            for v in o.data.vertices:
                v.co.z += max(depth * 0.35, 0.0004)
            o.data.update()
        objs.append(o)
    return objs
