"""Helpers das cenas de ambientes internos, sinalização e vestuário (Meu Cabelo Mais).

Complementa lib.py sem alterá-lo: metal escovado fino com gravação por máscara, vidro com
película jateada em região definida, tecidos com trama procedural, bordado (mapas de altura
e direção de fio gerados a partir do SVG do kit) e pequenas peças de montagem.
Todas as máscaras de logotipo vêm dos SVGs de assets/brand/vector (versões uma-cor).
"""
import math
import os
import subprocess

import bpy
import numpy as np
from mathutils import Vector

import lib

LATO = "/usr/share/fonts/TTF/Lato-Regular.ttf"
LATO_LIGHT = "/usr/share/fonts/TTF/Lato-Light.ttf"


# ---------------------------------------------------------------- luzes

def spot(location, target, power, size_deg=60, blend=0.6, radius=0.03, temperature=3000, name="spot", visible_glossy=True):
    data = bpy.data.lights.new(name, "SPOT")
    data.energy = power
    data.spot_size = math.radians(size_deg)
    data.spot_blend = blend
    data.shadow_soft_size = radius
    data.use_temperature = True
    data.temperature = temperature
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    obj.visible_glossy = visible_glossy
    return obj


def horizontal_camera(location, look_dir_deg=0.0, lens=40, target_z=None, frame_h=None, fstop=None, focus=None, sensor=36):
    """Câmera nivelada (eixo óptico horizontal) para verticais retas; o enquadramento vertical
    vem do shift_y. look_dir_deg: 0 olha para +Y; positivo gira para +X."""
    yaw = math.radians(look_dir_deg)
    direction = Vector((math.sin(yaw), math.cos(yaw), 0))
    target = Vector(location) + direction * 3
    cam = lib.camera(location, tuple(target), lens=lens, fstop=fstop, focus=focus, sensor=sensor)
    if target_z is not None and frame_h is not None:
        # frame_h: distância (m) até o plano onde target_z deve ficar centrado.
        scene = bpy.context.scene
        aspect = scene.render.resolution_x / scene.render.resolution_y
        vfov_size = sensor if aspect < 1 else sensor / aspect  # tamanho do sensor na vertical (mm)
        visible_h = frame_h * vfov_size / lens
        ref = sensor  # shift é relativo à maior dimensão
        cam.data.shift_y = (target_z - location[2]) / visible_h * (vfov_size / ref)
    return cam


# ---------------------------------------------------------------- arte 2D

def svg_text(text, x, y, size, family="Lato", weight=400, tracking=0.0, anchor="middle", fill="#000000", opacity=1.0):
    """Texto SVG em mm; tracking em em (0.2 = 200/1000)."""
    text = text.replace("&", "&amp;")
    return (f'<text x="{x:.3f}" y="{y:.3f}" font-family="{family}" font-weight="{weight}" font-size="{size:.3f}" '
            f'letter-spacing="{tracking * size:.3f}" text-anchor="{anchor}" fill="{fill}" fill-opacity="{opacity}">{text}</text>')


def tracked_offset(size, tracking):
    """Com letter-spacing o texto centralizado desloca meio espaço para a esquerda; compensação."""
    return tracking * size / 2


def arrow(x, y, length, stroke, direction="right", fill="#000000", head=None):
    """Seta fina: haste + ponta aberta (linhas), em mm."""
    head = head or length * 0.32
    s = 1 if direction == "right" else -1
    x0, x1 = (x, x + length) if s > 0 else (x + length, x)
    tip = x1
    return (f'<g stroke="{fill}" stroke-width="{stroke:.3f}" fill="none" stroke-linecap="butt" stroke-linejoin="miter">'
            f'<line x1="{x0:.3f}" y1="{y:.3f}" x2="{tip:.3f}" y2="{y:.3f}"/>'
            f'<polyline points="{tip - s * head:.3f},{y - head:.3f} {tip:.3f},{y:.3f} {tip - s * head:.3f},{y + head:.3f}"/></g>')


def art_png(name, width_mm, height_mm, content, px_per_mm=10, background=None):
    svg = lib.art_svg(width_mm, height_mm, content, background=background)
    return lib.rsvg(svg, name, int(width_mm * px_per_mm))


def logo(variant, cx, cy, height, color=None):
    """place_logo com recoloração opcional (para máscaras: a cor não importa, só a alpha)."""
    svg, box = lib.place_logo(variant, cx, cy, height=height)
    if color:
        svg = svg.replace("#000000", color)
    return svg


# ---------------------------------------------------------------- materiais: metal

def _uv_rect(nodes, links, uv_socket, rect):
    """Mapeia UV (0-1 da face) para a região rect=(x0, y0, w, h) em fração da face."""
    if rect is None:
        return uv_socket
    sub = nodes.new("ShaderNodeVectorMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = (rect[0], rect[1], 0)
    div = nodes.new("ShaderNodeVectorMath")
    div.operation = "DIVIDE"
    div.inputs[1].default_value = (rect[2], rect[3], 1)
    links.new(uv_socket, sub.inputs[0])
    links.new(sub.outputs[0], div.inputs[0])
    return div.outputs[0]


def _brush_height(nodes, links, coord_socket, fine=9000.0, ratio=60.0, axis="X"):
    """Riscos de escovamento: ruído muito estirado (frequência alta transversal ao risco)."""
    out = None
    for i, (freq, amp) in enumerate(((fine, 1.0), (fine / 6, 0.6), (fine / 40, 0.35))):
        mapping = nodes.new("ShaderNodeMapping")
        along = freq / ratio
        mapping.inputs["Scale"].default_value = {"X": (along, freq, freq), "Y": (freq, along, freq), "Z": (freq, freq, along)}[axis]
        mapping.inputs["Location"].default_value = (i * 3.1, i * 7.7, i * 1.3)
        links.new(coord_socket, mapping.inputs["Vector"])
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 1.0
        noise.inputs["Detail"].default_value = 2
        links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
        mul = nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = amp
        links.new(noise.outputs["Fac"], mul.inputs[0])
        if out is None:
            out = mul.outputs[0]
        else:
            add = nodes.new("ShaderNodeMath")
            add.operation = "ADD"
            links.new(out, add.inputs[0])
            links.new(mul.outputs[0], add.inputs[1])
            out = add.outputs[0]
    return out


def brushed(name, color="#cfd2d6", roughness=0.22, anisotropy=0.8, fine=9000.0, bump=0.06, axis="X",
            mask=None, mask_rect=None, fill="#22252b", fill_roughness=0.55, fill_metallic=0.0, depth=0.0,
            mask_mode="fill", polish=None, mask_blur=None):
    """Aço/alumínio escovado (risco ao longo de U) com gravação opcional por máscara.

    mask: PNG cuja alpha marca a gravação (UV da face, opcionalmente restrita a mask_rect).
    mask_mode "fill": gravação preenchida com tinta (fill); "etch": gravação a laser fosca e escura;
    "polish": área polida espelhada (alto-relevo polido). depth > 0 adiciona bump negativo (afundado).
    """
    mat = lib.principled(name, color, roughness=roughness, metallic=1.0)
    nodes, links = lib._nodes(mat)
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Anisotropic"].default_value = anisotropy
    tc = nodes.new("ShaderNodeTexCoord")
    h = _brush_height(nodes, links, tc.outputs["Object"], fine=fine, axis=axis)
    rough = nodes.new("ShaderNodeMapRange")
    rough.inputs["From Min"].default_value = 0.4
    rough.inputs["From Max"].default_value = 1.4
    rough.inputs["To Min"].default_value = roughness * 0.7
    rough.inputs["To Max"].default_value = roughness * 1.3
    links.new(h, rough.inputs["Value"])
    bmp = nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    bmp.inputs["Distance"].default_value = 0.00005
    links.new(h, bmp.inputs["Height"])
    tangent = nodes.new("ShaderNodeTangent")
    tangent.direction_type = "UV_MAP"
    links.new(tangent.outputs["Tangent"], bsdf.inputs["Tangent"])
    normal_out = bmp.outputs["Normal"]
    rough_out = rough.outputs["Result"]
    if mask:
        img = lib.image_node(nodes, mask, non_color=True)
        links.new(_uv_rect(nodes, links, tc.outputs["UV"], mask_rect), img.inputs["Vector"])
        alpha = img.outputs["Alpha"]
        if depth:
            soft = img
            if mask_blur:
                soft = lib.image_node(nodes, mask_blur, non_color=True)
                links.new(_uv_rect(nodes, links, tc.outputs["UV"], mask_rect), soft.inputs["Vector"])
            neg = nodes.new("ShaderNodeMath")
            neg.operation = "MULTIPLY"
            neg.inputs[1].default_value = -1.0
            links.new(soft.outputs["Alpha"], neg.inputs[0])
            relief = nodes.new("ShaderNodeBump")
            relief.inputs["Strength"].default_value = 1.0
            relief.inputs["Distance"].default_value = depth
            links.new(neg.outputs[0], relief.inputs["Height"])
            links.new(normal_out, relief.inputs["Normal"])
            normal_out = relief.outputs["Normal"]
        if mask_mode == "polish":
            r2 = nodes.new("ShaderNodeMix")
            r2.data_type = "FLOAT"
            links.new(alpha, r2.inputs["Factor"])
            links.new(rough_out, r2.inputs["A"])
            r2.inputs["B"].default_value = polish if polish is not None else 0.06
            links.new(r2.outputs["Result"], bsdf.inputs["Roughness"])
            an = nodes.new("ShaderNodeMath")
            an.operation = "MULTIPLY_ADD"
            an.inputs[1].default_value = -anisotropy
            an.inputs[2].default_value = anisotropy
            links.new(alpha, an.inputs[0])
            links.new(an.outputs[0], bsdf.inputs["Anisotropic"])
            links.new(normal_out, bsdf.inputs["Normal"])
            return mat
        links.new(rough_out, bsdf.inputs["Roughness"])
        links.new(normal_out, bsdf.inputs["Normal"])
        paint = nodes.new("ShaderNodeBsdfPrincipled")
        paint.inputs["Base Color"].default_value = lib.srgb(fill)
        paint.inputs["Roughness"].default_value = fill_roughness
        paint.inputs["Metallic"].default_value = fill_metallic if mask_mode == "fill" else 0.6
        if mask_mode == "etch":
            paint.inputs["Roughness"].default_value = 0.6
        links.new(normal_out, paint.inputs["Normal"])
        mix = nodes.new("ShaderNodeMixShader")
        links.new(alpha, mix.inputs["Fac"])
        links.new(bsdf.outputs["BSDF"], mix.inputs[1])
        links.new(paint.outputs["BSDF"], mix.inputs[2])
        links.new(mix.outputs["Shader"], nodes["Material Output"].inputs["Surface"])
    else:
        links.new(rough_out, bsdf.inputs["Roughness"])
        links.new(normal_out, bsdf.inputs["Normal"])
    return mat


def polished(name="inox_polido", color="#d9dce0", roughness=0.08):
    return lib.principled(name, color, roughness=roughness, metallic=1.0)


# ---------------------------------------------------------------- vidro jateado

def frosted_glass(name, mask, mask_rect=None, roughness=0.0, frost_roughness=0.45, film="#f4f5f3", film_weight=0.35, tint="#eef3f2"):
    """Vidro float incolor com película jateada (adesivo) na região da máscara.

    A película é um meio translúcido esbranquiçado: transmissão rugosa + parcela difusa/translúcida.
    """
    mat = lib.principled(name, tint, roughness=roughness, transmission=1.0, ior=1.5)
    nodes, links = lib._nodes(mat)
    bsdf = nodes["Principled BSDF"]
    tc = nodes.new("ShaderNodeTexCoord")
    img = lib.image_node(nodes, mask, non_color=True)
    links.new(_uv_rect(nodes, links, tc.outputs["UV"], mask_rect), img.inputs["Vector"])
    alpha = img.outputs["Alpha"]
    # Só a face frontal recebe a película (normal local +Z do card).
    geo = nodes.new("ShaderNodeNewGeometry")
    tr = nodes.new("ShaderNodeVectorTransform")
    tr.vector_type = "NORMAL"
    tr.convert_from = "WORLD"
    tr.convert_to = "OBJECT"
    links.new(geo.outputs["Normal"], tr.inputs["Vector"])
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(tr.outputs["Vector"], sep.inputs["Vector"])
    front = nodes.new("ShaderNodeMath")
    front.operation = "GREATER_THAN"
    front.inputs[1].default_value = 0.5
    links.new(sep.outputs["Z"], front.inputs[0])
    m = nodes.new("ShaderNodeMath")
    m.operation = "MULTIPLY"
    links.new(alpha, m.inputs[0])
    links.new(front.outputs[0], m.inputs[1])
    fac = m.outputs[0]
    # Grão do jateado.
    grain = nodes.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 9000
    grain.inputs["Detail"].default_value = 2
    links.new(tc.outputs["Object"], grain.inputs["Vector"])
    rr = nodes.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = roughness
    rr.inputs["To Max"].default_value = frost_roughness
    links.new(fac, rr.inputs["Value"])
    links.new(rr.outputs["Result"], bsdf.inputs["Roughness"])
    gb = nodes.new("ShaderNodeBump")
    gb.inputs["Strength"].default_value = 0.08
    gb.inputs["Distance"].default_value = 0.00002
    gm = nodes.new("ShaderNodeMath")
    gm.operation = "MULTIPLY"
    links.new(grain.outputs["Fac"], gm.inputs[0])
    links.new(fac, gm.inputs[1])
    links.new(gm.outputs[0], gb.inputs["Height"])
    links.new(gb.outputs["Normal"], bsdf.inputs["Normal"])
    # Parcela translúcida (difusão branca da película).
    trans = nodes.new("ShaderNodeBsdfTranslucent")
    trans.inputs["Color"].default_value = lib.srgb(film)
    diff = nodes.new("ShaderNodeBsdfDiffuse")
    diff.inputs["Color"].default_value = lib.srgb(film)
    td = nodes.new("ShaderNodeMixShader")
    td.inputs["Fac"].default_value = 0.35
    links.new(trans.outputs[0], td.inputs[1])
    links.new(diff.outputs[0], td.inputs[2])
    w = nodes.new("ShaderNodeMath")
    w.operation = "MULTIPLY"
    w.inputs[1].default_value = film_weight
    links.new(fac, w.inputs[0])
    mix = nodes.new("ShaderNodeMixShader")
    links.new(w.outputs[0], mix.inputs["Fac"])
    links.new(bsdf.outputs["BSDF"], mix.inputs[1])
    links.new(td.outputs["Shader"], mix.inputs[2])
    links.new(mix.outputs["Shader"], nodes["Material Output"].inputs["Surface"])
    return mat


# ---------------------------------------------------------------- tecidos

def weave_height(nodes, links, uv_socket, pitch=0.0005, kind="plain", slub=0.25):
    """Altura procedural de trama (UV em metros). plain: tela/linho; twill: sarja diagonal."""
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(uv_socket, sep.inputs["Vector"])

    def m(op, a, b=None, c=None):
        n = nodes.new("ShaderNodeMath")
        n.operation = op
        for i, x in enumerate((a, b, c)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                links.new(x, n.inputs[i])
        return n.outputs[0]

    u = m("DIVIDE", sep.outputs["X"], pitch)
    v = m("DIVIDE", sep.outputs["Y"], pitch)
    fu, fv = m("FLOOR", u), m("FLOOR", v)

    def profile(f):
        t = m("MULTIPLY_ADD", f, 2.0, -1.0)
        return m("SQRT", m("MAXIMUM", m("SUBTRACT", 1.0, m("MULTIPLY", t, t)), 0.0))

    pu = profile(m("FRACT", u))
    pv = profile(m("FRACT", v))
    # Sobre/sob: período 2 (tela) ou 4 (sarja 2/2); deslocar um fio por passada gera a diagonal.
    period = 4.0 if kind == "twill" else 2.0
    k = 2 * math.pi / period
    wu = m("SINE", m("MULTIPLY", m("ADD", v, fu), k))
    wv = m("SINE", m("MULTIPLY", m("ADD", u, fv), k))
    warp = m("MULTIPLY", pu, m("MULTIPLY_ADD", wu, 0.35, 0.65))
    weft = m("MULTIPLY", pv, m("MULTIPLY_ADD", wv, -0.35, 0.65 if kind != "twill" else 0.5))
    h = m("MAXIMUM", warp, weft)
    top_is_warp = m("GREATER_THAN", warp, weft)
    rw = nodes.new("ShaderNodeTexWhiteNoise")
    rw.noise_dimensions = "1D"
    links.new(fu, rw.inputs["W"])
    rf = nodes.new("ShaderNodeTexWhiteNoise")
    rf.noise_dimensions = "1D"
    links.new(m("ADD", fv, 1000.0), rf.inputs["W"])
    mixr = nodes.new("ShaderNodeMix")
    mixr.data_type = "FLOAT"
    links.new(top_is_warp, mixr.inputs["Factor"])
    links.new(rf.outputs["Value"], mixr.inputs["A"])
    links.new(rw.outputs["Value"], mixr.inputs["B"])
    weave_height.thread_rand = mixr.outputs["Result"]
    if slub:
        idx = nodes.new("ShaderNodeCombineXYZ")
        links.new(fu, idx.inputs["X"])
        links.new(m("MULTIPLY", v, 0.08), idx.inputs["Y"])
        nz = nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 1.7
        nz.inputs["Detail"].default_value = 1
        links.new(idx.outputs[0], nz.inputs["Vector"])
        h = m("MULTIPLY", h, m("MULTIPLY_ADD", nz.outputs["Fac"], slub, 1 - slub / 2))
    return h, pu, pv


def textile(name, color, pitch=0.0005, kind="plain", roughness=0.85, sheen=0.5, bump=0.6, color_var=0.08, uv="UV", fuzz=0.3, heather=0.0, slub=0.25):
    """Tecido com trama procedural em UV métrica (linho/sarja/algodão encorpado)."""
    mat = lib.principled(name, color, roughness=roughness, sheen=sheen, specular=0.3)
    nodes, links = lib._nodes(mat)
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Sheen Tint"].default_value = (0.85, 0.87, 0.9, 1)
    bsdf.inputs["Sheen Roughness"].default_value = 0.4
    tc = nodes.new("ShaderNodeTexCoord")
    uvs = tc.outputs[uv] if uv != "UVMAP" else None
    h, pu, pv = weave_height(nodes, links, uvs, pitch=pitch, kind=kind, slub=slub)
    thread_rand = weave_height.thread_rand
    # Fibras soltas (fuzz): ruído fino.
    fz = nodes.new("ShaderNodeTexNoise")
    fz.inputs["Scale"].default_value = 1.0 / pitch * 2.5
    fz.inputs["Detail"].default_value = 6
    links.new(uvs, fz.inputs["Vector"])
    hm = nodes.new("ShaderNodeMath")
    hm.operation = "MULTIPLY_ADD"
    links.new(fz.outputs["Fac"], hm.inputs[0])
    hm.inputs[1].default_value = fuzz
    links.new(h, hm.inputs[2])
    b = nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = bump
    b.inputs["Distance"].default_value = pitch * 0.5
    links.new(hm.outputs[0], b.inputs["Height"])
    links.new(b.outputs["Normal"], bsdf.inputs["Normal"])
    # Cor: vales mais escuros + variação tonal suave.
    vary = nodes.new("ShaderNodeTexNoise")
    vary.inputs["Scale"].default_value = 18
    vary.inputs["Detail"].default_value = 3
    links.new(uvs, vary.inputs["Vector"])
    shade = nodes.new("ShaderNodeMapRange")
    shade.inputs["To Min"].default_value = 0.72
    shade.inputs["To Max"].default_value = 1.08
    links.new(h, shade.inputs["Value"])
    var = nodes.new("ShaderNodeMapRange")
    var.inputs["To Min"].default_value = 1 - color_var
    var.inputs["To Max"].default_value = 1 + color_var
    links.new(vary.outputs["Fac"], var.inputs["Value"])
    mul = nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    links.new(shade.outputs["Result"], mul.inputs[0])
    links.new(var.outputs["Result"], mul.inputs[1])
    if heather:
        # Mescla: cada fio com tom levemente diferente (linho/algodão tinto em fio).
        ht = nodes.new("ShaderNodeMapRange")
        ht.inputs["To Min"].default_value = 1 - heather
        ht.inputs["To Max"].default_value = 1 + heather
        links.new(thread_rand, ht.inputs["Value"])
        mul2 = nodes.new("ShaderNodeMath")
        mul2.operation = "MULTIPLY"
        links.new(mul.outputs[0], mul2.inputs[0])
        links.new(ht.outputs["Result"], mul2.inputs[1])
        mul = mul2
    hue = nodes.new("ShaderNodeHueSaturation")
    hue.inputs["Color"].default_value = lib.srgb(color)
    links.new((mul.outputs[0] if hasattr(mul, "outputs") else mul), hue.inputs["Value"])
    links.new(hue.outputs["Color"], bsdf.inputs["Base Color"])
    mat["_bsdf"] = bsdf.name
    mat["_normal"] = b.name
    mat["_color"] = hue.name
    return mat


# ---------------------------------------------------------------- bordado

def _png_alpha(path):
    """Lê a alpha de um PNG como float32 (0-1) via ImageMagick."""
    w, h = (int(x) for x in subprocess.run(["magick", "identify", "-format", "%w %h", path], capture_output=True, text=True, check=True).stdout.split())
    raw = subprocess.run(["magick", path, "-alpha", "extract", "-depth", "16", "-endian", "MSB", "gray:-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=">u2").reshape(h, w).astype(np.float32) / 65535.0


def _write_png(path, arr, rgb=False):
    arr = np.clip(arr, 0, 1)
    data = (arr * 65535 + 0.5).astype(">u2")
    h, w = arr.shape[:2]
    fmt = "rgb" if rgb else "gray"
    subprocess.run(["magick", "-size", f"{w}x{h}", "-depth", "16", "-endian", "MSB", f"{fmt}:-", path], input=data.tobytes(), check=True)
    return path


def embroidery_maps(name, variant="monograma-uma-cor-preto", height_mm=60.0, px_per_mm=40, thread_mm=0.32,
                    margin_mm=6.0, seed=3, satin_angle=0.0):
    """Gera mapas de bordado (ponto cheio/cetim) a partir da versão uma-cor do kit.

    Retorna dict com: mask (PNG alpha), height (PNG 16 bits, 0-1), dir (PNG RGB com direção do fio
    em espaço UV: R=cos, G=sin, remapeados de -1..1), size_mm (largura, altura da arte), e o retângulo
    do logotipo dentro da arte. A direção do fio segue o gradiente da distância à borda (o fio cruza
    o traço de lado a lado, como no cetim); a textura de fio é uma convolução integral de linha (LIC)
    de ruído ao longo dessa direção.
    """
    from scipy import ndimage

    out_h = os.path.join(lib.CACHE, f"{name}-altura.png")
    out_d = os.path.join(lib.CACHE, f"{name}-dir.png")
    out_m = os.path.join(lib.CACHE, f"{name}-mask.png")
    vb, _ = lib.logo_inner(variant)
    aspect = vb[2] / vb[3]
    logo_w = height_mm * aspect
    W = logo_w + 2 * margin_mm
    H = height_mm + 2 * margin_mm
    info = {"mask": out_m, "height": out_h, "dir": out_d, "size_mm": (W, H), "logo_mm": (logo_w, height_mm)}
    if all(os.path.exists(p) for p in (out_h, out_d, out_m)) and not os.environ.get("MCM_REBUILD"):
        return info
    content = logo(variant, W / 2, H / 2, height_mm)
    src = art_png(f"{name}-src", W, H, content, px_per_mm=px_per_mm)
    a = _png_alpha(src)
    rows, cols = a.shape
    inside = a > 0.5
    dist = ndimage.distance_transform_edt(inside).astype(np.float32)
    outside = ndimage.distance_transform_edt(~inside).astype(np.float32)
    ds = ndimage.gaussian_filter(dist, 1.2)
    gy, gx = np.gradient(ds)
    ang = np.arctan2(gy, gx) + satin_angle
    mag = np.hypot(gx, gy) + 1e-6
    c2 = ndimage.gaussian_filter(np.cos(2 * ang) * mag * inside, 0.12 * px_per_mm)
    s2 = ndimage.gaussian_filter(np.sin(2 * ang) * mag * inside, 0.12 * px_per_mm)
    phi = 0.5 * np.arctan2(s2, c2)
    tx, ty = np.cos(phi).astype(np.float32), np.sin(phi).astype(np.float32)
    # Ruído com correlação ~ espessura do fio, levemente estirado ao longo do fio.
    rng = np.random.default_rng(seed)
    tpx = thread_mm * px_per_mm
    noise = rng.standard_normal((rows, cols)).astype(np.float32)
    # Passa-banda na frequência do fio: listras semi-regulares depois da convolução ao longo do fio.
    noise = ndimage.gaussian_filter(noise, tpx * 0.16) - ndimage.gaussian_filter(noise, tpx * 0.45)
    noise = (noise - noise.mean()) / (noise.std() + 1e-6)
    # LIC sobre os pixels do bordado (duas passadas: fios contínuos de borda a borda).
    iy, ix = np.nonzero(ndimage.binary_dilation(inside, iterations=2))
    L = int(max(6, 1.8 * px_per_mm))

    def lic(field):
        acc = np.zeros(iy.shape, np.float32)
        wsum = np.zeros(iy.shape, np.float32)
        for sign in (1.0, -1.0):
            py, px = iy.astype(np.float32), ix.astype(np.float32)
            dy = ty[iy, ix] * sign
            dx = tx[iy, ix] * sign
            alive = np.ones(iy.shape, bool)
            for k in range(L):
                yi = np.clip(np.rint(py).astype(np.int32), 0, rows - 1)
                xi = np.clip(np.rint(px).astype(np.int32), 0, cols - 1)
                alive &= inside[yi, xi] | (k < 2)
                wk = alive.astype(np.float32)
                acc += ndimage.map_coordinates(field, [py, px], order=1, mode="nearest") * wk
                wsum += wk
                ndx, ndy = tx[yi, xi], ty[yi, xi]
                flip = (ndx * dx + ndy * dy) < 0
                dx = np.where(flip, -ndx, ndx)
                dy = np.where(flip, -ndy, ndy)
                px = px + dx
                py = py + dy
        out = np.zeros((rows, cols), np.float32)
        out[iy, ix] = acc / np.maximum(wsum, 1e-3)
        return out

    lic_img = lic(lic(noise))
    lic_img = lic_img / (lic_img[inside].std() + 1e-6)
    # Fios: cristas definidas (contraste) + sulcos entre fios.
    threads = 0.5 + 0.5 * np.tanh(lic_img * 3.0)
    # Cúpula do cetim: sobe rápido na borda, achatada no meio; borda do traço com pequenas entradas da agulha.
    edge = tpx * 1.6
    dome = np.sqrt(np.clip(dist / edge, 0, 1))
    pierce = ndimage.gaussian_filter(rng.random((rows, cols)).astype(np.float32), tpx * 0.25)
    pierce = (pierce - pierce.min()) / (pierce.max() - pierce.min() + 1e-6)
    dome = dome * (0.85 + 0.15 * pierce)
    height = dome * (0.72 + 0.28 * threads)
    # Franzido leve do tecido ao redor (o bordado puxa o tecido): pequena depressão fora do traço.
    pucker = -0.06 * np.exp(-outside / (0.8 * px_per_mm)) * (~inside)
    height = height + pucker
    height = (height + 0.06) / 1.06
    height = ndimage.gaussian_filter(height, 0.6)
    _write_png(out_h, height)
    # Direção em UV (v para cima: inverte y da imagem).
    d = np.stack([tx * 0.5 + 0.5, -ty * 0.5 + 0.5, np.full_like(tx, 0.5)], axis=-1)
    _write_png(out_d, d, rgb=True)
    # Máscara com borda levemente irregular (pontos de agulha).
    m = np.clip((dist + 0.5 - 0.6 * (pierce - 0.5)) , 0, 1) * inside
    m = ndimage.gaussian_filter(np.maximum(m, ndimage.gaussian_filter(inside.astype(np.float32), 0.7) * 0.0), 0.6)
    rgba = np.zeros((rows, cols, 4), np.float32)
    rgba[..., 3] = np.clip(ndimage.gaussian_filter(inside.astype(np.float32), 0.8), 0, 1)
    rgba[..., 0:3] = 0
    data = (np.clip(rgba, 0, 1) * 65535 + 0.5).astype(">u2")
    subprocess.run(["magick", "-size", f"{cols}x{rows}", "-depth", "16", "-endian", "MSB", "rgba:-", out_m], input=data.tobytes(), check=True)
    return info


def embroidered_textile(name, fabric_color, thread_color, maps, logo_rect, pitch=0.0005, kind="plain",
                        thread_roughness=0.32, thread_metallic=0.0, thread_bump=1.0, thread_depth=0.0006,
                        fabric_bump=0.6, sheen=0.5, fabric_roughness=0.86, heather=0.0, slub=0.25):
    """Tecido (trama em UV métrica) + bordado em fio contínuo (cor, rugosidade, anisotropia orientada).

    logo_rect = (x0, y0, w, h) em metros no espaço UV do tecido onde a arte do bordado (maps["size_mm"])
    é aplicada. A altura do bordado entra por bump (e por geometria se o objeto usar displace_from_maps).
    """
    mat = textile(name, fabric_color, pitch=pitch, kind=kind, sheen=sheen, bump=fabric_bump, roughness=fabric_roughness, heather=heather, slub=slub)
    nodes, links = lib._nodes(mat)
    fab = nodes[mat["_bsdf"]]
    fab_normal = nodes[mat["_normal"]]
    tc = nodes.new("ShaderNodeTexCoord")
    uvn = _uv_rect(nodes, links, tc.outputs["UV"], logo_rect)
    mask = lib.image_node(nodes, maps["mask"], non_color=True)
    links.new(uvn, mask.inputs["Vector"])
    hgt = lib.image_node(nodes, maps["height"], non_color=True, extension="EXTEND")
    links.new(uvn, hgt.inputs["Vector"])
    dirn = lib.image_node(nodes, maps["dir"], non_color=True, interpolation="Closest")
    links.new(uvn, dirn.inputs["Vector"])
    # Altura do bordado como bump sobre a normal do tecido (fora do bordado: franzido sutil).
    sepc = nodes.new("ShaderNodeSeparateColor")
    links.new(hgt.outputs["Color"], sepc.inputs["Color"])
    b = nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = thread_bump
    b.inputs["Distance"].default_value = thread_depth
    links.new(sepc.outputs["Red"], b.inputs["Height"])
    links.new(fab_normal.outputs["Normal"], b.inputs["Normal"])
    links.new(b.outputs["Normal"], fab.inputs["Normal"])
    # Fio: tangente = direção do fio em UV -> mundo (T*dx + B*dy).
    thread = nodes.new("ShaderNodeBsdfPrincipled")
    thread.inputs["Base Color"].default_value = lib.srgb(thread_color)
    thread.inputs["Roughness"].default_value = thread_roughness
    thread.inputs["Metallic"].default_value = thread_metallic
    thread.inputs["Anisotropic"].default_value = 0.85
    thread.inputs["Sheen Weight"].default_value = 0.4
    thread.inputs["Sheen Tint"].default_value = (1, 1, 1, 1)
    sep = nodes.new("ShaderNodeSeparateColor")
    links.new(dirn.outputs["Color"], sep.inputs["Color"])
    def remap(sock):
        n = nodes.new("ShaderNodeMath")
        n.operation = "MULTIPLY_ADD"
        links.new(sock, n.inputs[0])
        n.inputs[1].default_value = 2.0
        n.inputs[2].default_value = -1.0
        return n.outputs[0]
    dx, dy = remap(sep.outputs["Red"]), remap(sep.outputs["Green"])
    tan = nodes.new("ShaderNodeTangent")
    tan.direction_type = "UV_MAP"
    geo = nodes.new("ShaderNodeNewGeometry")
    bit = nodes.new("ShaderNodeVectorMath")
    bit.operation = "CROSS_PRODUCT"
    links.new(geo.outputs["Normal"], bit.inputs[0])
    links.new(tan.outputs["Tangent"], bit.inputs[1])
    st = nodes.new("ShaderNodeVectorMath")
    st.operation = "SCALE"
    links.new(tan.outputs["Tangent"], st.inputs[0])
    links.new(dx, st.inputs["Scale"])
    sb = nodes.new("ShaderNodeVectorMath")
    sb.operation = "SCALE"
    links.new(bit.outputs[0], sb.inputs[0])
    links.new(dy, sb.inputs["Scale"])
    tv = nodes.new("ShaderNodeVectorMath")
    tv.operation = "ADD"
    links.new(st.outputs[0], tv.inputs[0])
    links.new(sb.outputs[0], tv.inputs[1])
    links.new(tv.outputs[0], thread.inputs["Tangent"])
    links.new(b.outputs["Normal"], thread.inputs["Normal"])
    # Variação de brilho do fio: vales (entre fios) mais escuros.
    shade = nodes.new("ShaderNodeMapRange")
    shade.inputs["From Min"].default_value = 0.55
    shade.inputs["From Max"].default_value = 1.0
    shade.inputs["To Min"].default_value = 0.55
    shade.inputs["To Max"].default_value = 1.05
    links.new(sepc.outputs["Red"], shade.inputs["Value"])
    hue = nodes.new("ShaderNodeHueSaturation")
    hue.inputs["Color"].default_value = lib.srgb(thread_color)
    links.new(shade.outputs["Result"], hue.inputs["Value"])
    links.new(hue.outputs["Color"], thread.inputs["Base Color"])
    mix = nodes.new("ShaderNodeMixShader")
    links.new(mask.outputs["Alpha"], mix.inputs["Fac"])
    links.new(fab.outputs["BSDF"], mix.inputs[1])
    links.new(thread.outputs["BSDF"], mix.inputs[2])
    links.new(mix.outputs["Shader"], nodes["Material Output"].inputs["Surface"])
    return mat


def displace_from_maps(obj, maps, logo_rect, strength=0.0007, subdiv=0, name="bordado"):
    """Desloca a malha (UV métrica) pela altura do bordado: silhueta e sombra reais em macro."""
    img = bpy.data.images.load(maps["height"], check_existing=True)
    img.colorspace_settings.name = "Non-Color"
    tex = bpy.data.textures.new(name, "IMAGE")
    tex.image = img
    tex.extension = "EXTEND"
    # Coordenadas: UV normalizada no retângulo -> cria camada UV dedicada.
    mesh = obj.data
    base = mesh.uv_layers[0]
    layer = mesh.uv_layers.new(name="bordado_uv")
    base = mesh.uv_layers[0]
    x0, y0, w, h = logo_rect
    uv = np.empty(len(mesh.loops) * 2, np.float32)
    base.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    uv[:, 0] = (uv[:, 0] - x0) / w
    uv[:, 1] = (uv[:, 1] - y0) / h
    layer.data.foreach_set("uv", uv.ravel())
    mesh.uv_layers.active = base
    for l in mesh.uv_layers:
        l.active_render = l.name == base.name
    if subdiv:
        sm = obj.modifiers.new("subdiv", "SUBSURF")
        sm.subdivision_type = "SIMPLE"
        sm.levels = sm.render_levels = subdiv
    mod = obj.modifiers.new("relevo", "DISPLACE")
    mod.texture = tex
    mod.texture_coords = "UV"
    mod.uv_layer = "bordado_uv"
    mod.mid_level = 0.06 / 1.06
    mod.strength = strength
    mod.direction = "NORMAL"
    return mod


# ---------------------------------------------------------------- geometria

def grid(name, width, height, nx, ny, material=None, location=(0, 0, 0), rotation=(0, 0, 0)):
    """Plano XY subdividido com UV métrica (u = x, v = y em metros, origem no canto inferior esquerdo)."""
    import bmesh
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=nx, y_segments=ny, size=0.5)
    for v in bm.verts:
        v.co.x *= width
        v.co.y *= height
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    uv = mesh.uv_layers.new(name="UVMap")
    co = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    vi = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("vertex_index", vi)
    luv = np.stack([co[vi, 0] + width / 2, co[vi, 1] + height / 2], axis=1)
    uv.data.foreach_set("uv", luv.ravel())
    mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), bool))
    if material:
        mesh.materials.append(material)
    obj.location = location
    obj.rotation_euler = rotation
    return obj


def standoff(location, normal=(0, -1, 0), diameter=0.019, length=0.025, cap=0.004, material=None, name="afastador"):
    """Afastador de parede: corpo cilíndrico + tampa levemente abaulada, eixo ao longo de normal."""
    n = Vector(normal).normalized()
    rot = n.to_track_quat("Z", "Y").to_euler()
    loc = Vector(location)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=diameter / 2, depth=length, location=loc + n * length / 2, rotation=rot)
    body = bpy.context.object
    body.name = name
    bev = body.modifiers.new("chanfro", "BEVEL")
    bev.width = 0.0008
    bev.segments = 3
    bev.limit_method = "ANGLE"
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    if material:
        body.data.materials.append(material)
    return body


def text_mesh(text, size, depth=0.0005, font=LATO, tracking=0.0, align="CENTER", name="texto", bevel=0.0):
    """Texto 3D (Lato) convertido em malha; tracking em em."""
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = text
    curve.font = bpy.data.fonts.load(font, check_existing=True)
    curve.size = size
    curve.space_character = 1 + tracking
    curve.align_x = align
    curve.align_y = "CENTER"
    curve.extrude = depth / 2
    curve.bevel_depth = bevel
    curve.resolution_u = 12
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    obj = bpy.context.view_layer.objects.active
    lib.planar_uv(obj)
    return obj


def rounded_plate(name, width, height, thickness, corner, material, edge_material=None, location=(0, 0, 0), rotation=(0, 0, 0), chamfer=0.0004):
    """Placa (UV 0-1 na frente) com cantos arredondados e aresta chanfrada."""
    obj = lib.card(name, width, height, thickness, material, edge_material=edge_material, location=location, rotation=rotation, corner=corner)
    for mod in obj.modifiers:
        if mod.name == "aresta":
            mod.width = chamfer
            mod.segments = 3
    return obj


def mount_on_wall(obj, wall_y, gap, height_z, x=0.0):
    """Gira um card (frente +Z) para a frente -Y e o posiciona a gap metros da parede em y=wall_y."""
    obj.rotation_euler = (math.radians(90), 0, 0)
    obj.location = (x, wall_y - gap, height_z)
    return obj


# ---------------------------------------------------------------- madeira com veio orientado

def wood_grain(name="carvalho", light="#b9a184", dark="#8e7860", axis="Z", scale=60.0, roughness=0.5, coat=0.1, ring_contrast=0.55):
    """Carvalho claro em corte radial: estrias finas e irregulares ao longo de `axis` (coordenadas de
    objeto), sem periodicidade visível; deslocado por objeto (Object Info Random)."""
    mat = lib.principled(name, light, roughness=roughness, coat=coat)
    nodes, links = lib._nodes(mat)
    bsdf = nodes["Principled BSDF"]
    tc = nodes.new("ShaderNodeTexCoord")
    info = nodes.new("ShaderNodeObjectInfo")
    off = nodes.new("ShaderNodeVectorMath")
    off.operation = "SCALE"
    links.new(info.outputs["Random"], off.inputs["Scale"])
    off.inputs[0].default_value = (37.0, 53.0, 71.0)
    add = nodes.new("ShaderNodeVectorMath")
    add.operation = "ADD"
    links.new(tc.outputs["Object"], add.inputs[0])
    links.new(off.outputs[0], add.inputs[1])
    idx = {"X": 0, "Y": 1, "Z": 2}[axis]

    def streaks(freq, along, detail=3, seed=0.0):
        mp = nodes.new("ShaderNodeMapping")
        sc = [freq, freq, freq]
        sc[idx] = along
        mp.inputs["Scale"].default_value = sc
        mp.inputs["Location"].default_value = (seed, seed * 1.7, seed * 0.3)
        links.new(add.outputs[0], mp.inputs["Vector"])
        n = nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 1.0
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = 0.55
        n.inputs["Distortion"].default_value = 0.3
        links.new(mp.outputs["Vector"], n.inputs["Vector"])
        return n.outputs["Fac"]

    # Faixas largas (variação de tom entre lâminas) + estrias finas (poros/veio) + fibra muito fina.
    broad = streaks(scale * 0.12, 0.6, detail=2, seed=1.0)
    fine = streaks(scale * 1.6, 2.0, detail=4, seed=5.0)
    fiber = streaks(scale * 6.0, 6.0, detail=2, seed=9.0)
    g = nodes.new("ShaderNodeMath")
    g.operation = "MULTIPLY_ADD"
    links.new(fine, g.inputs[0])
    g.inputs[1].default_value = ring_contrast
    links.new(broad, g.inputs[2])
    g2 = nodes.new("ShaderNodeMath")
    g2.operation = "MULTIPLY_ADD"
    links.new(fiber, g2.inputs[0])
    g2.inputs[1].default_value = 0.25
    links.new(g.outputs[0], g2.inputs[2])
    norm = nodes.new("ShaderNodeMapRange")
    norm.inputs["From Min"].default_value = 0.55
    norm.inputs["From Max"].default_value = 1.25
    links.new(g2.outputs[0], norm.inputs["Value"])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.2
    ramp.color_ramp.elements[0].color = lib.srgb(light)
    ramp.color_ramp.elements[1].position = 0.9
    ramp.color_ramp.elements[1].color = lib.srgb(dark)
    links.new(norm.outputs["Result"], ramp.inputs["Fac"])
    hue = nodes.new("ShaderNodeHueSaturation")
    links.new(ramp.outputs["Color"], hue.inputs["Color"])
    val = nodes.new("ShaderNodeMapRange")
    val.inputs["To Min"].default_value = 0.93
    val.inputs["To Max"].default_value = 1.06
    links.new(info.outputs["Random"], val.inputs["Value"])
    links.new(val.outputs["Result"], hue.inputs["Value"])
    links.new(hue.outputs["Color"], bsdf.inputs["Base Color"])
    b = nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = 0.05
    b.inputs["Distance"].default_value = 0.0002
    links.new(fiber, b.inputs["Height"])
    links.new(b.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def gradient_card(location, target, size, top="#f4f1ea", bottom="#5c5850", strength=1.5, name="ceu_gradiente", split=0.5, softness=0.25):
    """Cartão de reflexo com degradê vertical (alto claro, baixo escuro): dá ao metal escovado
    a transição de tons que o faz ler como metal."""
    obj = lib.reflection_card(location, target, size=size, color=top, strength=strength, name=name)
    mat = obj.data.materials[0]
    nodes, links = lib._nodes(mat)
    em = [n for n in nodes if n.type == "EMISSION"][0]
    tc = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    rng = nodes.new("ShaderNodeMapRange")
    rng.interpolation_type = "SMOOTHSTEP"
    rng.inputs["From Min"].default_value = split - softness
    rng.inputs["From Max"].default_value = split + softness
    links.new(sep.outputs["Y"], rng.inputs["Value"])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = lib.srgb(bottom)
    mix.inputs["B"].default_value = lib.srgb(top)
    links.new(rng.outputs["Result"], mix.inputs["Factor"])
    links.new(mix.outputs["Result"], em.inputs["Color"])
    return obj


def travertine(name="travertino", base="#cdc4b4", band="#b1a48f", pore="#8c806d", roughness=0.42, axis="X", band_scale=22.0, pores=0.5):
    """Travertino em corte de veio: faixas finas paralelas a `axis` + poros pequenos e alongados."""
    mat = lib.principled(name, base, roughness=roughness, specular=0.45, coat=0.08)
    nodes, links = lib._nodes(mat)
    bsdf = nodes["Principled BSDF"]
    tc = nodes.new("ShaderNodeTexCoord")
    along = {"X": (0.25, 1, 1), "Y": (1, 0.25, 1), "Z": (1, 1, 0.25)}[axis]
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = tuple(band_scale * a for a in along)
    links.new(tc.outputs["Object"], mp.inputs["Vector"])
    bands = nodes.new("ShaderNodeTexNoise")
    bands.inputs["Scale"].default_value = 1.0
    bands.inputs["Detail"].default_value = 8
    bands.inputs["Roughness"].default_value = 0.62
    bands.inputs["Distortion"].default_value = 0.4
    links.new(mp.outputs["Vector"], bands.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.38
    ramp.color_ramp.elements[0].color = lib.srgb(base)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = lib.srgb(band)
    links.new(bands.outputs["Fac"], ramp.inputs["Fac"])
    # Poros: manchas pequenas, alongadas no mesmo eixo.
    mp2 = nodes.new("ShaderNodeMapping")
    mp2.inputs["Scale"].default_value = tuple(220 * (a if a < 1 else 1) / 0.25 * 0.25 for a in along)
    links.new(tc.outputs["Object"], mp2.inputs["Vector"])
    pn = nodes.new("ShaderNodeTexNoise")
    pn.inputs["Scale"].default_value = 1.0
    pn.inputs["Detail"].default_value = 3
    links.new(mp2.outputs["Vector"], pn.inputs["Vector"])
    pr = nodes.new("ShaderNodeMapRange")
    pr.inputs["From Min"].default_value = 0.66
    pr.inputs["From Max"].default_value = 0.74
    links.new(pn.outputs["Fac"], pr.inputs["Value"])
    pm = nodes.new("ShaderNodeMath")
    pm.operation = "MULTIPLY"
    pm.inputs[1].default_value = pores
    links.new(pr.outputs["Result"], pm.inputs[0])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    links.new(pm.outputs[0], mix.inputs["Factor"])
    links.new(ramp.outputs["Color"], mix.inputs["A"])
    mix.inputs["B"].default_value = lib.srgb(pore)
    links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    neg = nodes.new("ShaderNodeMath")
    neg.operation = "MULTIPLY"
    neg.inputs[1].default_value = -1
    links.new(pm.outputs[0], neg.inputs[0])
    b = nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = 0.4
    b.inputs["Distance"].default_value = 0.0008
    links.new(neg.outputs[0], b.inputs["Height"])
    links.new(b.outputs["Normal"], bsdf.inputs["Normal"])
    rr = nodes.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = roughness
    rr.inputs["To Max"].default_value = 0.85
    links.new(pm.outputs[0], rr.inputs["Value"])
    links.new(rr.outputs["Result"], bsdf.inputs["Roughness"])
    return mat


def sign_plate(name, width, height, thickness, material, wall_y=0.0, cx=0.0, cz=1.5, gap=0.02,
               standoffs=None, standoff_material=None, edge_material=None, corner=0.002, cap_d=0.016, barrel_d=0.013):
    """Placa (card) montada na parede y=wall_y com frente para -Y.

    standoffs: lista de (dx, dz) em metros a partir do centro da placa; cada afastador tem corpo entre
    parede e verso da placa e tampa sobre a frente. gap: distância parede-verso.
    """
    plate = rounded_plate(name, width, height, thickness, corner, material, edge_material=edge_material)
    plate.rotation_euler = (math.radians(90), 0, 0)
    front_y = wall_y - gap - thickness
    plate.location = (cx, front_y, cz)
    parts = [plate]
    for dx, dz in standoffs or ():
        parts.append(standoff((cx + dx, wall_y, cz + dz), normal=(0, -1, 0), diameter=barrel_d, length=gap, material=standoff_material, name=f"{name}_corpo"))
        parts.append(standoff((cx + dx, front_y, cz + dz), normal=(0, -1, 0), diameter=cap_d, length=0.007, material=standoff_material, name=f"{name}_tampa"))
    return parts


def seam_maps(name, width_mm, height_mm, px_per_mm=30, seams=(), stitch_mm=2.8, gap_mm=0.7, thread_mm=0.42,
              fold_y_mm=None, fold_mm=0.55, fold_soft_mm=1.2, seed=5):
    """Mapas (mesmo formato de embroidery_maps) para pesponto e barra de bolso em tecido.

    seams: alturas y (mm, de baixo para cima) de linhas horizontais de pesponto. fold_y_mm: abaixo dessa
    linha o tecido é duplo (bolso/barra), elevado fold_mm com borda arredondada.
    """
    from scipy import ndimage
    out_h = os.path.join(lib.CACHE, f"{name}-altura.png")
    out_d = os.path.join(lib.CACHE, f"{name}-dir.png")
    out_m = os.path.join(lib.CACHE, f"{name}-mask.png")
    info = {"mask": out_m, "height": out_h, "dir": out_d, "size_mm": (width_mm, height_mm)}
    if all(os.path.exists(p) for p in (out_h, out_d, out_m)) and not os.environ.get("MCM_REBUILD"):
        return info
    rng = np.random.default_rng(seed)
    lines = []
    for y in seams:
        ys = height_mm - y  # SVG: y para baixo
        x = rng.uniform(0, stitch_mm)
        while x < width_mm:
            l = stitch_mm * rng.uniform(0.94, 1.06)
            jy = rng.normal(0, 0.03)
            lines.append(f'<line x1="{x:.3f}" y1="{ys + jy:.3f}" x2="{x + l:.3f}" y2="{ys + jy:.3f}"/>')
            x += l + gap_mm
    svg = f'<g stroke="#000" stroke-width="{thread_mm}" stroke-linecap="round">{"".join(lines)}</g>'
    src = art_png(f"{name}-src", width_mm, height_mm, svg, px_per_mm=px_per_mm)
    a = _png_alpha(src)
    rows, cols = a.shape
    inside = a > 0.5
    dist = ndimage.distance_transform_edt(inside).astype(np.float32)
    tpx = thread_mm * px_per_mm
    dome = np.sqrt(np.clip(dist / (tpx * 0.5), 0, 1))
    # Fios torcidos: estrias diagonais finas ao longo do ponto.
    yy, xx = np.mgrid[0:rows, 0:cols].astype(np.float32)
    twist = 0.5 + 0.5 * np.sin((xx + yy * 1.4) / (tpx * 0.22))
    stitch = dome * (0.8 + 0.2 * twist)
    h = np.zeros((rows, cols), np.float32)
    for y in seams:
        r = (height_mm - y) * px_per_mm
        h -= 0.12 * np.exp(-((yy - r) / (0.35 * px_per_mm)) ** 2)
    if fold_y_mm is not None:
        r = (height_mm - fold_y_mm) * px_per_mm
        t = np.clip((yy - r) / (fold_soft_mm * px_per_mm), 0, 1)
        h += fold_mm * 0.5 * (1 - np.cos(np.pi * t))
    # Altura em mm (use displace com strength=0.00106 para 1 unidade = 1 mm).
    h = h + stitch * 0.35
    h = ndimage.gaussian_filter(h, 0.5)
    _write_png(out_h, (np.clip(h, -0.06, 0.94) + 0.06) / 1.06)
    d = np.stack([np.ones_like(h), np.full_like(h, 0.5), np.full_like(h, 0.5)], axis=-1)
    _write_png(out_d, d, rgb=True)
    rgba = np.zeros((rows, cols, 4), np.float32)
    rgba[..., 3] = np.clip(ndimage.gaussian_filter(inside.astype(np.float32), 0.7), 0, 1)
    data = (np.clip(rgba, 0, 1) * 65535 + 0.5).astype(">u2")
    subprocess.run(["magick", "-size", f"{cols}x{rows}", "-depth", "16", "-endian", "MSB", "rgba:-", out_m], input=data.tobytes(), check=True)
    return info
