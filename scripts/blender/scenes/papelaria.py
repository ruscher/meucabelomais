"""Papelaria Meu Cabelo Mais — cenas fotorrealistas por variante.

Uso: scripts/render-scene.sh papelaria <saida.png> <variante>
Variantes: 08-cartao-de-visita, 09-papel-timbrado, 10-envelope, 11-pasta-institucional,
12-cartao-agradecimento, 13-cartao-agendamento, 27-conjunto-papelaria, 05-mesa-de-boas-vindas.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
from mathutils import Vector

import lib
import lib_papelaria as P

MM = 0.001
CW, CH, CT = 0.090, 0.050, 0.0006  # cartão de visita 90×50×0,6 mm


# ---------------------------------------------------------------- família de materiais

_cache = {}


def once(key, fn):
    if key not in _cache:
        _cache[key] = fn()
    return _cache[key]


def m_borda_carvao():
    return once("borda_carvao", lambda: P.borda("borda_carvao", "#22262e", 0.85))


def m_borda_perola():
    return once("borda_perola", lambda: P.borda("borda_perola", "#cfcabd", 0.9))


def m_cartao_frente():
    def f():
        a = P.cartao_frente()
        return P.impresso("cartao_frente", base="perola", foil=a["foil"], sink=a["sink"], foil_cor="#c8c9cc", foil_rug=0.12)
    return once("cartao_frente", f)


def m_cartao_verso(espelhado=True):
    def f():
        a = P.cartao_verso(espelhado=espelhado)
        return P.impresso("cartao_verso" + str(espelhado), base="carvao", art=a["art"], verniz=a["verniz"],
                          rugosidade=0.86, sheen=0.1, verniz_rug=0.42)
    return once("cartao_verso" + str(espelhado), f)


def m_liso(nome, cor, rug=0.85):
    return once("liso_" + nome, lambda: P.impresso(nome, base=cor, rugosidade=rug))


def cartao_visita(nome, x, y, z, rz=0.0, virado=False):
    """Cartão duplex: frente pérola com foil prata, verso carvão, borda pintada carvão."""
    frente = m_cartao_frente()
    verso = m_cartao_verso(espelhado=True)
    return P.cartao(nome, CW, CH, CT, frente, verso=verso, aresta=m_borda_carvao(), x=x, y=y, z=z, rz=rz, virado=virado, canto=0.0008)


def pilha_cartoes(x, y, n=9, rz=0.0, seed=4):
    rnd = random.Random(seed)
    z = 0.0
    top = None
    for i in range(n):
        last = i == n - 1
        jx = 0 if last else rnd.uniform(-0.5, 0.5) * MM
        jy = 0 if last else rnd.uniform(-0.5, 0.5) * MM
        jr = 0 if last else rnd.uniform(-0.9, 0.9)
        top = cartao_visita(f"pilha_{i}", x + jx, y + jy, z, rz=rz + jr)
        z += CT + 0.00002
    return top, z


def superficie_linho(cor="#c9c4b9", escala=2400):
    return lib.floor(P.linho("linho", cor, escala), size=4)


def janela(alvo, azimute=135, elevacao=38, distancia=1.0, potencia=10, tamanho=(0.9, 0.7), temp=5400, nome="janela"):
    """Luz de janela: painel de área grande e suave (azimute em graus, 0 = +X, 90 = +Y)."""
    a, e = math.radians(azimute), math.radians(elevacao)
    loc = Vector(alvo) + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * distancia
    return lib.area_light(tuple(loc), alvo, potencia, size=tamanho, temperature=temp, name=nome, visible_glossy=False)


def espelho_normal(cam_loc, alvo, normal, distancia=0.6):
    """Ponto na direção especular da câmera sobre uma superfície de normal qualquer."""
    d = (Vector(alvo) - Vector(cam_loc)).normalized()
    n = Vector(normal).normalized()
    r = d - 2 * d.dot(n) * n
    return tuple(Vector(alvo) + r * distancia)


def espelho_camera(cam_loc, alvo, distancia=0.9):
    """Ponto na direção especular da câmera sobre superfície horizontal (para posicionar softboxes de reflexo)."""
    d = Vector(alvo) - Vector(cam_loc)
    r = Vector((d.x, d.y, -d.z)).normalized()
    return tuple(Vector(alvo) + r * distancia)


# ---------------------------------------------------------------- variantes

def v08():
    lib.setup_render(2400, 1600, samples=384)
    lib.world_hdri("interior", strength=0.12, rotation=120, tint="#e8ecf0")
    lib.floor(P.tecido_linho("linho", "#8f9aa0"), size=4)
    sx, sy = -0.030, -0.010
    top, h = pilha_cartoes(sx, sy, n=9, rz=-6)
    cartao_visita("virado", 0.064, 0.040, 0.0, rz=14, virado=True)
    alvo = (sx, sy, h)
    cam_loc = (0.035, -0.33, 0.30)
    lib.camera(cam_loc, (-0.009, 0.008, 0.0), lens=100, fstop=4.5, focus=(sx + 0.002, sy - 0.004, h))
    janela(alvo, azimute=165, elevacao=32, distancia=0.9, potencia=6, tamanho=(0.9, 0.6))
    sun_deg = (58, 0, -105)
    lib.sun(direction_deg=sun_deg, strength=2.2, angle=2.0, temperature=5400)
    lib.foliage((0.16, 0.08, 0.0), sun_deg, distance=0.7, count=150, spread=(0.12, 0.1), leaf=(0.014, 0.04), seed=21)
    esp = Vector(espelho_camera(cam_loc, alvo, 0.7)) + Vector((0.14, 0, 0))
    P.softbox_gradiente(tuple(esp), alvo, size=(0.5, 0.5), cor="#ffffff", forca=(0.0, 3.0), eixo="X")
    lib.render(OUTPUT)


def m_timbrado():
    return once("timbrado", lambda: P.impresso("timbrado", base="papel", art=P.timbrado(), rugosidade=0.8, fibra=0.04))


def m_papel_liso(cor="papel"):
    return once("papel_liso_" + cor, lambda: P.impresso("papel_liso_" + cor, base=cor, rugosidade=0.82, fibra=0.04))


def m_envelope_frente(cor="gelo"):
    return once("env_frente_" + cor, lambda: P.impresso("env_frente_" + cor, base=cor, art=P.envelope_frente(cor), rugosidade=0.8))


def m_metal_caneta():
    return once("metal_caneta", lambda: lib.brushed_metal("caneta_aco", color="#cfd2d6", roughness=0.18, anisotropy=0.6))


def m_pedra():
    return once("pedra", lambda: lib.stone("pedra_clara", color="#dcd7ce", vein="#c4bcae", scale=1.4, roughness=0.42, vein_strength=0.45, stretch=(1, 5, 1)))


def m_pedra_escura():
    return once("pedra_escura", lambda: lib.plaster("pedra_cinza", color="#686d72", scale=9, variation=0.09, bump=0.05, roughness=0.55, fine=1100))


def folha_a4(nome, x, y, rz, mat, levanta=None, z=0.0):
    t = 0.00022
    obj = P.folha(nome, 0.210, 0.297, t, [mat, m_borda_perola(), m_papel_liso()], levanta=levanta, res=(70, 99))
    obj.location = (x, y, z + t)
    obj.rotation_euler.z = math.radians(rz)
    return obj


def soma(*fs):
    fs = [f for f in fs if f]
    return lambda x, y: sum(f(x, y) for f in fs)


def ponta_levantada(cx, cy, raio, altura):
    """Canto da folha levemente erguido (curvatura natural do papel)."""
    def f(x, y):
        d = math.hypot(x - cx, y - cy)
        if d >= raio:
            return 0.0
        t = 1 - d / raio
        return altura * t ** 2.2
    return f


def v09():
    lib.setup_render(2000, 2500, samples=384, exposure=-0.15)
    lib.world_hdri("interior", strength=0.12, rotation=60, tint="#e8ecf0")
    lib.floor(m_pedra_escura(), size=4)
    # Envelope sob a folha (frente com assinatura carvão).
    ex, ey, erz = 0.085, 0.135, 8.0
    et = 0.0006
    P.cartao("envelope", 0.220, 0.110, et, m_envelope_frente("gelo"), aresta=m_borda_perola(), x=ex, y=ey, z=0.0, rz=erz, canto=0.0006)
    fx, fy, frz = -0.012, -0.012, -3.0
    lev = soma(P.sobre_retangulo((fx, fy), frz, (ex, ey), erz, (0.220, 0.110), et + 0.00005, queda=0.014),
               ponta_levantada(-0.105, -0.1485, 0.06, 0.0035))
    folha_a4("timbrado", fx, fy, frz, m_timbrado(), levanta=lev)
    # Caneta deitada na parte baixa da folha (região plana).
    P.caneta("caneta", corpo=m_metal_caneta(), x=0.086, y=-0.126, z=0.00022, rz=-20)
    alvo = (fx - 0.045, fy + 0.125, 0.0)
    cam_loc = (0.012, -0.20, 0.62)
    lib.camera(cam_loc, (0.006, 0.012, 0.0), lens=60, fstop=5.0, focus=alvo)
    janela(alvo, azimute=165, elevacao=32, distancia=0.75, potencia=11, tamanho=(0.6, 0.5), temp=5800)
    sun_deg = (62, 0, -118)
    lib.sun(direction_deg=sun_deg, strength=0.8, angle=3, temperature=5300)
    P.softbox_gradiente((0.35, 0.55, 0.75), (0.06, -0.04, 0.0), size=(0.8, 0.5), cor="#ffffff", forca=(0.2, 2.0), eixo="X")
    lib.render(OUTPUT)


def m_cera():
    return once("cera", lambda: P.cera("cera", "#34465a"))


def m_superficie_clara():
    return once("sup_clara", lambda: lib.plaster("superficie_clara", color="#d3cdc2", scale=7, variation=0.05, bump=0.04, roughness=0.75, fine=1200))


def m_superficie_neutra():
    return once("sup_neutra", lambda: lib.plaster("superficie_neutra", color="#bdbcb6", scale=7, variation=0.05, bump=0.04, roughness=0.75, fine=1200))


def v10():
    lib.setup_render(2000, 2500, samples=384, exposure=0.0)
    lib.world_hdri("studio", strength=0.2, rotation=200, tint="#eef1f4")
    lib.floor(P.tecido_linho("linho_azul", "#3b4957", fio=0.0008, variacao=0.1), size=4)
    papel = m_papel_liso("#bccfd5")
    # Envelope de baixo: frente com assinatura.
    P.cartao("env_frente", 0.220, 0.110, 0.0007, m_envelope_frente("#bccfd5"), aresta=m_borda_perola(), x=0.06, y=0.092, z=0.0, rz=-6, canto=0.0006)
    # Envelope de cima: verso com aba em bico e lacre.
    raiz, bico, ztop = P.envelope_costas("env_costas", papel, m_borda_perola(), x=0.0, y=-0.045, z=0.0, rz=8)
    P.lacre("lacre", raio=0.0152, altura=0.0028, mat=m_cera(), x=bico.x, y=bico.y, z=ztop - 0.00012, rz=8, seed=5)
    alvo = (bico.x, bico.y, ztop + 0.002)
    cam_loc = (0.05, -0.36, 0.52)
    lib.camera(cam_loc, (-0.002, 0.012, 0.0), lens=68, fstop=4.0, focus=alvo)
    janela(alvo, azimute=155, elevacao=26, distancia=0.8, potencia=12, tamanho=(0.6, 0.45), temp=5600)
    P.softbox_gradiente(espelho_camera(cam_loc, alvo, 0.7), alvo, size=(0.6, 0.45), cor="#ffffff", forca=(0.0, 1.5), eixo="X")
    lib.render(OUTPUT)


PW, PH, PT = 0.230, 0.310, 0.0006  # pasta A4 (painel)


def m_pasta_capa():
    def f():
        a = P.pasta_capa()
        return P.impresso("pasta_capa", base="carvao", foil=a["foil"], sink=a["sink"], rugosidade=0.8, sheen=0.12,
                          foil_cor="#c8c9cc", foil_rug=0.14)
    return once("pasta_capa", f)


def m_pasta_interna():
    def f():
        a = P.pasta_interna()
        return P.impresso("pasta_interna", base="carvao", art=a["art"], verniz=a["verniz"], rugosidade=0.85, sheen=0.1, verniz_rug=0.42)
    return once("pasta_interna", f)


def m_pasta_bolso():
    def f():
        a = P.pasta_bolso()
        return P.impresso("pasta_bolso", base="carvao", foil=a["foil"], sink=a["sink"], rugosidade=0.82, sheen=0.1,
                          foil_cor="#c8c9cc", foil_rug=0.14)
    return once("pasta_bolso", f)


def m_carvao_liso():
    return once("carvao_liso", lambda: P.impresso("carvao_liso", base="carvao", rugosidade=0.85, sheen=0.1))


def filho(obj, raiz):
    obj.parent = raiz
    return obj


def pasta_fechada(nome, x, y, z=0.0, rz=0.0, espessura=0.0024):
    """Pasta fechada: bloco capa+contracapa com lombada; capa com monograma em hot stamping prata."""
    return P.cartao(nome, PW, PH, espessura, m_pasta_capa(), aresta=m_borda_carvao(), verso=m_carvao_liso(),
                    x=x, y=y, z=z, rz=rz, canto=0.002)


def pasta_aberta(nome, x, y, z=0.0, rz=0.0, cartao=True):
    """Pasta aberta: painéis internos com padrão, bolso com corte inclinado, timbrado e cartão encaixado."""
    raiz = bpy.data.objects.new(nome, None)
    bpy.context.collection.objects.link(raiz)
    gap = 0.003
    for lado, cx in (("esq", -(PW / 2 + gap / 2)), ("dir", PW / 2 + gap / 2)):
        filho(P.cartao(f"{nome}_{lado}", PW, PH, PT, m_pasta_interna(), aresta=m_borda_carvao(), verso=m_carvao_liso(),
                       x=cx, y=0, z=0, canto=0.002 if lado == "dir" else 0.0), raiz)
    # Lombada: faixa fina entre os painéis.
    filho(P.cartao(f"{nome}_lombada", gap + 0.001, PH, PT * 0.8, m_carvao_liso(), aresta=m_borda_carvao(), x=0, y=0, z=0), raiz)
    # Timbrado dentro do bolso, saindo pelo topo.
    st = 0.00022
    folha = P.folha(f"{nome}_timbrado", 0.210, 0.297, st, [m_timbrado(), m_borda_perola(), m_papel_liso()], res=(4, 6))
    folha.location = (PW / 2 + gap / 2 + 0.002, 0.028, PT + st + 0.00003)
    folha.rotation_euler.z = math.radians(1.2)
    filho(folha, raiz)
    # Bolso.
    bw, bh, bh_esq = PW, 0.105, 0.085
    x0, y0 = gap / 2, -PH / 2
    pts = [(x0 + 0.0004, y0 + 0.0004), (x0 + bw - 0.0004, y0 + 0.0004), (x0 + bw - 0.0004, y0 + bh), (x0 + 0.0004, y0 + bh_esq)]
    zb = PT + st + 0.0001
    borda_clara = once("borda_bolso", lambda: P.borda("borda_bolso", "#3a3e46", 0.7))
    bolso = P.poligono(f"{nome}_bolso", pts, 0.0005, [m_pasta_bolso(), borda_clara], z=zb, caixa=(x0, y0, bw, bh), chanfro=0.0015)
    filho(bolso, raiz)
    topo_bolso = zb + 0.0005
    if cartao:
        cx, cy = x0 + bw - 0.072, y0 + 0.048
        filho(cartao_visita(f"{nome}_cartao", cx, cy, topo_bolso), raiz)
        # Abas do encaixe sobre os quatro cantos do cartão.
        zc = topo_bolso + CT + 0.00003
        L = 0.008
        for sx in (-1, 1):
            for sy in (-1, 1):
                ax, ay = cx + sx * CW / 2, cy + sy * CH / 2
                tri = [(ax + sx * 0.0012, ay + sy * 0.0012), (ax - sx * L, ay + sy * 0.0012), (ax + sx * 0.0012, ay - sy * L)]
                filho(P.poligono(f"{nome}_aba{sx}{sy}", tri, 0.0003, [m_carvao_liso(), m_borda_carvao()], z=zc, chanfro=0.0006), raiz)
    raiz.location = (x, y, z)
    raiz.rotation_euler.z = math.radians(rz)
    return raiz


def v11():
    lib.setup_render(2000, 2500, samples=384)
    lib.world_hdri("interior", strength=0.15, rotation=150, tint="#e8ecf0")
    lib.floor(m_superficie_clara_fria(), size=4)
    pasta_aberta("aberta", 0.0, -0.075, rz=4)
    pasta_fechada("fechada", -0.115, 0.085, z=PT + 0.0002, rz=-7)
    alvo = (-0.115, 0.085 - 0.02, PT + 0.0026)
    cam_loc = (0.035, -0.31, 0.82)
    lib.camera(cam_loc, (0.012, -0.012, 0.0), lens=55, fstop=5.6, focus=(-0.06, -0.03, 0.002))
    janela(alvo, azimute=160, elevacao=34, distancia=1.0, potencia=14, tamanho=(0.8, 0.6), temp=5600)
    sun_deg = (52, 0, -125)
    lib.sun(direction_deg=sun_deg, strength=1.6, angle=1.6, temperature=5400)
    lib.foliage((0.36, 0.2, 0.0), sun_deg, distance=0.6, count=70, spread=(0.04, 0.04), leaf=(0.014, 0.04), seed=12)
    P.softbox_gradiente(tuple(Vector(espelho_camera(cam_loc, alvo, 0.8)) + Vector((0.12, 0, 0))), alvo, size=(0.6, 0.6), cor="#ffffff", forca=(0.0, 3.0), eixo="X")
    lib.render(OUTPUT)


def m_superficie_clara_fria():
    return once("sup_clara_fria", lambda: lib.plaster("superficie_clara_fria", color="#c9cac6", scale=6, variation=0.05, bump=0.04, roughness=0.8, fine=1200))


def m_tenda(nome, frase, w_mm, h_mm, base="papel", foil=False, sub=None, mono_h=13, frase_size=6.2, peso=400, familia=None):
    def f():
        a = P.tenda_frente(nome, frase, w_mm, h_mm, mono_h=mono_h, frase_size=frase_size, sub=sub, peso=peso, familia=familia)
        if foil:
            return P.impresso(nome, base=base, art=a["art"], foil=a["mono"], sink=a["mono_blur"], rugosidade=0.82,
                              foil_cor="#c8c9cc", foil_rug=0.14)
        return P.impresso(nome, base=base, art=a["art"], deboss=a["mono_blur"], profundidade=0.0005, rugosidade=0.82)
    return once("tenda_" + nome, f)


def fundo(mat, parede_y=0.6, raio=0.3):
    """Fundo infinito com a parede atrás da cena (+Y)."""
    obj = lib.sweep(mat, width=3, depth=2.0, height=1.2, radius=raio, location=(0, parede_y - 1.0, 0))
    obj.rotation_euler.z = math.pi
    return obj


def m_parede(cor="#c9cbc8"):
    return once("parede_" + cor, lambda: lib.plaster("parede_" + cor, color=cor, scale=4, variation=0.04, bump=0.05, roughness=0.9, fine=900))


def v12():
    lib.setup_render(2000, 2500, samples=384)
    lib.world_hdri("interior", strength=0.12, rotation=180, tint="#e8ecf0")
    fundo(m_parede("#a7b2b6"), parede_y=0.45)
    mat = m_tenda("obrigada", "Agradecemos a sua confiança.", 140, 90, base="papel", mono_h=17, frase_size=6.0, peso=500)
    t = P.tenda("tenda", 0.140, 0.090, 0.0005, [mat, m_borda_perola(), m_papel_liso()], abertura=21)
    t.location = (0.0, 0.0, 0.00012)
    t.rotation_euler.z = math.radians(-27)
    # Envelope pérola deitado à frente, verso para cima.
    P.envelope_costas("env", m_papel_liso("perola"), m_borda_perola(), w=0.162, h=0.114, aba=0.06, x=0.085, y=-0.13, z=0.0, rz=-12)
    # Ponto focal: monograma em relevo na face frontal.
    th = math.radians(21)
    fz = 0.09 * 0.40
    alvo = Vector((0, -0.09 * math.sin(th) + fz * math.tan(th), fz))
    alvo.rotate(__import__("mathutils").Euler((0, 0, math.radians(-27))))
    cam_loc = (-0.07, -0.64, 0.22)
    lib.camera(cam_loc, (0.022, -0.035, 0.04), lens=85, fstop=4.5, focus=tuple(alvo))
    janela(tuple(alvo), azimute=168, elevacao=18, distancia=0.7, potencia=8, tamanho=(0.35, 0.5), temp=5600)
    lib.area_light((0.5, -0.4, 0.3), tuple(alvo), 1.5, size=(0.6, 0.6), temperature=6000, name="rebatedor", visible_glossy=False)
    lib.render(OUTPUT)


def m_agenda():
    def f():
        a = P.cartao_agendamento()
        return P.impresso("agenda", base="perola", art=a["art"], foil=a["foil"], sink=a["sink"], foil_cor="#c8c9cc", foil_rug=0.12)
    return once("agenda", f)


def m_madeira():
    return once("madeira", lambda: P.madeira_clara(cor="#c6bcab", veio="#afa38f"))


def cartao_agenda(nome, x, y, z=0.0, rz=0.0, virado=False):
    return P.cartao(nome, CW, CH, CT, m_agenda(), verso=m_cartao_verso(True), aresta=m_borda_carvao(), x=x, y=y, z=z, rz=rz, virado=virado, canto=0.0008)


def v13():
    lib.setup_render(2400, 1600, samples=384)
    lib.world_hdri("interior", strength=0.14, rotation=140, tint="#e8ecf0")
    lib.floor(m_madeira(), size=4)
    # Dois cartões de agendamento: um em destaque, outro virado (verso carvão) atrás.
    cartao_agenda("agenda_verso", -0.085, 0.062, rz=17, virado=True)
    cartao_agenda("agenda", -0.022, -0.008, rz=-4)
    P.caneta("caneta", corpo=m_metal_caneta(), x=0.05, y=-0.045, z=0.0, rz=-116)
    alvo = (-0.022, 0.002, CT)
    cam_loc = (0.01, -0.33, 0.30)
    lib.camera(cam_loc, (0.0, 0.012, 0.0), lens=70, fstop=4.0, focus=alvo)
    janela(alvo, azimute=150, elevacao=30, distancia=0.8, potencia=8, tamanho=(0.7, 0.5), temp=5400)
    sun_deg = (55, 0, -120)
    lib.sun(direction_deg=sun_deg, strength=1.6, angle=1.4, temperature=5300)
    lib.foliage((-0.17, 0.12, 0.0), sun_deg, distance=0.6, count=70, spread=(0.04, 0.04), leaf=(0.012, 0.034), seed=31)
    esp = Vector(espelho_camera(cam_loc, alvo, 0.7)) + Vector((0.14, 0, 0))
    P.softbox_gradiente(tuple(esp), alvo, size=(0.5, 0.5), cor="#ffffff", forca=(0.0, 3.0), eixo="X")
    lib.reflection_card((0.4, 0.3, 0.4), (0.1, -0.05, 0.0), size=(0.6, 0.4), color="#f4f6f8", strength=1.5, name="ceu_caneta")
    lib.render(OUTPUT)


def v27():
    lib.setup_render(2400, 1600, samples=384)
    lib.world_hdri("interior", strength=0.14, rotation=150, tint="#e8ecf0")
    lib.floor(P.tecido_linho("linho_mineral", "#8b959b", fio=0.0008, variacao=0.1), size=4)
    # Pasta fechada (esquerda) — o timbrado repousa sobre a borda dela.
    px, py, prz, pt = -0.175, 0.045, 7.0, 0.0024
    pasta_fechada("pasta", px, py, rz=prz, espessura=pt)
    fx, fy, frz = 0.02, 0.0, -4.0
    lev = P.sobre_retangulo((fx, fy), frz, (px, py), prz, (PW, PH), pt + 0.00005, queda=0.03)
    folha_a4("timbrado", fx, fy, frz, m_timbrado(), levanta=lev)
    # Envelope com lacre sobre o canto inferior direito do timbrado.
    ez = 0.00026
    raiz, bico, ztop = P.envelope_costas("env", m_papel_liso("#bccfd5"), m_borda_perola(), x=0.155, y=-0.112, z=ez, rz=9)
    P.lacre("lacre", raio=0.0145, altura=0.0027, mat=m_cera(), x=bico.x, y=bico.y, z=ztop - 0.00012, rz=9, seed=5)
    # Cartões (direita).
    pilha_cartoes(0.215, 0.05, n=7, rz=-9, seed=8)
    cartao_visita("virado", 0.255, 0.135, 0.0, rz=13, virado=True)
    # Cartão de agradecimento em pé, ao fundo.
    mat = m_tenda("obrigada", "Agradecemos a sua confiança.", 140, 90, base="papel", mono_h=17, frase_size=6.0, peso=500)
    t = P.tenda("tenda", 0.140, 0.090, 0.0005, [mat, m_borda_perola(), m_papel_liso()], abertura=21)
    t.location = (0.085, 0.215, 0.00012)
    t.rotation_euler.z = math.radians(-10)
    alvo = (0.035, 0.022, 0.0)
    cam_loc = (0.07, -0.53, 0.66)
    lib.camera(cam_loc, alvo, lens=50, fstop=5.6, focus=(-0.02, 0.03, 0.0))
    janela(alvo, azimute=155, elevacao=32, distancia=1.2, potencia=24, tamanho=(1.0, 0.8), temp=5600)
    sun_deg = (52, 0, -125)
    lib.sun(direction_deg=sun_deg, strength=2.2, angle=1.6, temperature=5400)
    lib.foliage((-0.36, 0.26, 0.0), sun_deg, distance=0.7, count=80, spread=(0.05, 0.05), leaf=(0.016, 0.045), seed=12)
    esp = Vector(espelho_camera(cam_loc, (px, py, 0.002), 1.0)) + Vector((0.14, 0, 0))
    P.softbox_gradiente(tuple(esp), (px, py, 0.0), size=(0.9, 0.7), cor="#ffffff", forca=(0.0, 2.6), eixo="X")
    lib.render(OUTPUT)


def v05():
    lib.setup_render(2000, 2500, samples=512)
    lib.world_hdri("interior", strength=0.18, rotation=150, tint="#e8ecf0")
    H = 0.55  # altura do tampo
    # Piso e parede.
    lib.floor(P.madeira_clara("piso_madeira", cor="#b9ab97", veio="#a39580", rug=0.55), size=6)
    parede = lib.box("parede", (4, 0.05, 3), location=(0, 0.42, 1.5), material=m_parede("#bebcb5"))
    # Mesa lateral: tampo de pedra clara, coluna e base em metal escurecido.
    pedra = lib.stone("travertino", color="#d6cfc2", vein="#b9ad9a", scale=3.0, roughness=0.4, vein_strength=0.55, stretch=(1, 3, 1))
    tampo = P.torno("tampo", [(0.0, H - 0.028), (0.238, H - 0.028), (0.245, H - 0.024), (0.248, H - 0.014), (0.245, H - 0.003), (0.238, H), (0.0, H)], segs=160)
    tampo.data.materials.append(pedra)
    escuro = lib.brushed_metal("metal_escuro", color="#3a3d42", roughness=0.35, anisotropy=0.4)
    P.torno("coluna", [(0.0, 0.0), (0.16, 0.0), (0.16, 0.012), (0.05, 0.02), (0.035, 0.06), (0.035, H - 0.03), (0.06, H - 0.028), (0.0, H - 0.028)], segs=96).data.materials.append(escuro)
    # Bandeja de metal escovado com cartão de boas-vindas em pé.
    aco = lib.brushed_metal("aco_bandeja", color="#cdd0d4", roughness=0.2, anisotropy=0.7)
    bx, by, brz = -0.03, -0.035, -8
    P.bandeja("bandeja", w=0.30, h=0.20, r=0.028, mat=aco, x=bx, y=by, z=H, rz=brz)
    mat = m_tenda("boasvindas", "Boas-vindas", 120, 78, base="papel", foil=True, mono_h=17, frase_size=7.0, peso=400, familia=lib.SERIF_TEXT)
    t = P.tenda("tenda_bv", 0.120, 0.078, 0.0005, [mat, m_borda_perola(), m_papel_liso()], abertura=20)
    t.location = (bx - 0.02, by - 0.005, H + 0.0012 + 0.00012)
    t.rotation_euler.z = math.radians(brz - 6)
    # Vaso cerâmico com galho de oliveira.
    vaso, boca = P.vaso("vaso", mat=P.ceramica("ceramica", "#d9d5cc", rug=0.6), x=0.15, y=0.075, z=H, escala=1.2)
    caule = lib.principled("caule", "#6b5f4c", roughness=0.7)
    pts = [(0, 0, -0.06), (0, 0, 0.0), (-0.01, 0.0, 0.06), (-0.035, -0.005, 0.13), (-0.075, -0.015, 0.19), (-0.12, -0.02, 0.22)]
    P.galho("galho", boca, pts, caule, P.mat_folha_oliveira(), seed=5, folhas=26)
    pts2 = [(0, 0, -0.06), (0.002, 0, 0.0), (0.012, 0.004, 0.07), (0.03, 0.01, 0.13), (0.05, 0.02, 0.16)]
    P.galho("galho2", boca, pts2, caule, P.mat_folha_oliveira(), seed=9, folhas=14)
    # Câmera.
    alvo = (bx - 0.02, by - 0.02, H + 0.035)
    cam_loc = (-0.11, -0.80, 0.97)
    lib.camera(cam_loc, (0.012, 0.0, H + 0.075), lens=50, fstop=4.0, focus=alvo)
    # Luz de janela pela esquerda + sol filtrado por folhas na parede.
    lib.area_light((-1.4, -0.3, 1.3), (0.0, 0.0, H), 45, size=(1.0, 1.4), temperature=5600, name="janela", visible_glossy=True)
    sun_deg = (52, 0, -55)
    lib.sun(direction_deg=sun_deg, strength=3.0, angle=1.0, temperature=5300)
    lib.foliage((0.22, 0.40, 0.80), sun_deg, distance=1.0, count=90, spread=(0.08, 0.08), leaf=(0.025, 0.07), seed=17)
    lib.reflection_card((-0.2, -1.0, 1.6), (bx, by, H), size=(1.6, 0.8), color="#f2f4f6", strength=1.4)
    # Reflexo em degradê para o foil da face frontal do cartão (face inclinada 20° para trás).
    rz = math.radians(brz - 6)
    normal = Vector((0, -math.cos(math.radians(20)), math.sin(math.radians(20))))
    normal.rotate(__import__("mathutils").Euler((0, 0, rz)))
    esp = Vector(espelho_normal(cam_loc, alvo, normal, 0.6)) + Vector((-0.11, 0.045, 0))
    P.softbox_gradiente(tuple(esp), alvo, size=(0.35, 0.3), cor="#ffffff", forca=(0.0, 3.0), eixo="X", nome="softbox_foil")
    lib.render(OUTPUT)


VARIANTES = {
    "08-cartao-de-visita": v08,
    "09-papel-timbrado": v09,
    "10-envelope": v10,
    "11-pasta-institucional": v11,
    "12-cartao-agradecimento": v12,
    "13-cartao-agendamento": v13,
    "27-conjunto-papelaria": v27,
    "05-mesa-de-boas-vindas": v05,
}

OUTPUT, VARIANTE = lib.args()[:2]
lib.reset()
VARIANTES[VARIANTE]()
