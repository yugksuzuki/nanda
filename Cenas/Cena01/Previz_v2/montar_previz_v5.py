"""Zona Invisível · Cena 1 · prévia v5: plano-sequência contínuo com boneco articulado.

Segue o roteiro (PDF) com as ampliações do usuário (30/11/2026):
  0–9,3 s    surge correndo, ofegante; olha para trás; ajusta os óculos correndo
  9,3–20 s   para; tira os óculos, esfrega os olhos, olha para trás tentando enxergar,
             para os lados (paranoia, como se visse coisas), olha para frente, recoloca
  20–28 s    exausto, mãos nos joelhos; os postes piscam, falham e apagam
  28–29,6 s  se assusta
  29,6–37,6  volta a correr como se alguém o perseguisse; atravessa sem olhar para os lados
  37,6–39    no meio da pista, para; olha para trás e se aterroriza; buzina (38,85)
  39–40      se vira; o farol ilumina seu rosto em choque
  40,0       impacto: o caminhão o atinge e arremessa para fora do quadro
  40–49      os óculos caem no asfalto da faixa, deslizam e param; close final

Uma câmera só, sem cortes, presa ao ator quadro a quadro (steadicam / câmera na mão),
com balanço de passada nas corridas.

Uso:
  blender -b ../Producao_Codex/revisao/Travessia_na_faixa.blend --python montar_previz_v5.py
"""
import bpy, bmesh, math, os
from mathutils import Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
FPS = 24
DUR = 49.0
N = int(DUR * FPS)
s = bpy.context.scene
s.render.fps = FPS
s.frame_start, s.frame_end = 1, N


def q(t):
    return t * FPS + 1


def suave(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def interp(chaves, t):
    if t <= chaves[0][0]:
        return chaves[0][1]
    for (t0, v0), (t1, v1) in zip(chaves, chaves[1:]):
        if t0 <= t <= t1:
            return v0 + (v1 - v0) * suave((t - t0) / (t1 - t0))
    return chaves[-1][1]


ant = bpy.data.objects["Antônio · bloqueio"]
carro = bpy.data.objects["Carro · trajetória na transversal"]
oculos_queda = bpy.data.objects["Óculos · queda"]
bpy.data.objects["Câmera contínua"].hide_render = True

# ---------------------------------------------------------------- tempos do roteiro
T_PARA, T_JOELHOS, T_SUSTO, T_CORRE = 9.3, 20.0, 28.2, 29.6
T_CHEGA, T_BUZINA, T_VIRA, T_IMPACTO = 37.6, 38.85, 39.0, 40.0
HIT = Vector((-5.8, 22.5))      # na faixa de pedestres da transversal, faixa de rolamento do caminhão
Y_PAUSA = 52.0

# ---------------------------------------------------------------- o boneco antigo sai de cena
def descendentes(o):
    for c in o.children:
        yield c
        yield from descendentes(c)


for o in descendentes(ant):
    o.hide_render = True
    o.hide_viewport = True

# ---------------------------------------------------------------- boneco articulado novo
def material(nome, cor):
    m = bpy.data.materials.get(nome) or bpy.data.materials.new(nome)
    m.diffuse_color = (*cor, 1.0)
    return m


BRANCO = material("v5 · blusa branca", (0.86, 0.85, 0.82))
PRETO = material("v5 · calça preta", (0.03, 0.03, 0.035))
PELE = material("v5 · pele", (0.62, 0.45, 0.36))
CABELO = material("v5 · cabelo grisalho", (0.62, 0.62, 0.62))
ARMACAO = material("v5 · armação", (0.01, 0.01, 0.01))


def junta(nome, pai, loc):
    e = bpy.data.objects.new("v5 · " + nome, None)
    e.empty_display_size = 0.05
    s.collection.objects.link(e)
    e.parent = pai
    e.location = loc
    e.rotation_mode = "XYZ"
    return e


def peca(nome, pai, tipo, medidas, mat, loc=(0, 0, 0), escala=(1, 1, 1)):
    me = bpy.data.meshes.new("v5 · " + nome)
    bm = bmesh.new()
    if tipo == "cil":
        r1, r2, L = medidas
        bmesh.ops.create_cone(bm, cap_ends=True, segments=18, radius1=r1, radius2=r2, depth=L)
    elif tipo == "esf":
        bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=12, radius=medidas)
    else:
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co = Vector((v.co.x * medidas[0], v.co.y * medidas[1], v.co.z * medidas[2]))
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    ob = bpy.data.objects.new("v5 · " + nome, me)
    s.collection.objects.link(ob)
    ob.parent = pai
    ob.location = loc
    ob.scale = escala
    return ob


# Ele olha para −Y (frente). Lado esquerdo dele = +X.
J = {}
J["pelve"] = junta("pelve", ant, (0, 0, 1.0))
peca("quadril", J["pelve"], "cil", (0.16, 0.15, 0.2), PRETO, (0, 0, -0.02), (1.15, 0.8, 1))
J["coluna"] = junta("coluna", J["pelve"], (0, 0, 0.06))
peca("tronco", J["coluna"], "cil", (0.15, 0.18, 0.56), BRANCO, (0, 0, 0.28), (1.2, 0.78, 1))
J["peito"] = junta("peito", J["coluna"], (0, 0, 0.52))
peca("gola alta", J["peito"], "cil", (0.065, 0.06, 0.13), BRANCO, (0, 0, 0.07))
J["pescoco"] = junta("pescoço", J["peito"], (0, 0, 0.11))
peca("cabeça", J["pescoco"], "esf", 0.11, PELE, (0, 0, 0.14), (0.92, 1.0, 1.18))
peca("cabelo", J["pescoco"], "esf", 0.112, CABELO, (0, 0.018, 0.19), (0.95, 1.0, 0.75))
peca("nariz", J["pescoco"], "esf", 0.022, PELE, (0, -0.11, 0.13))
oculos_rosto = peca("óculos no rosto", J["pescoco"], "caixa", (0.2, 0.02, 0.05), ARMACAO, (0, -0.105, 0.16))

for lado, sx in (("E", 1), ("D", -1)):  # E = esquerda dele (+X)
    J["ombro" + lado] = junta("ombro " + lado, J["peito"], (0.2 * sx, 0, -0.02))
    peca("braço " + lado, J["ombro" + lado], "cil", (0.055, 0.05, 0.3), BRANCO, (0, 0, -0.15))
    J["cotovelo" + lado] = junta("cotovelo " + lado, J["ombro" + lado], (0, 0, -0.3))
    peca("antebraço " + lado, J["cotovelo" + lado], "cil", (0.048, 0.042, 0.27), BRANCO, (0, 0, -0.135))
    J["punho" + lado] = junta("punho " + lado, J["cotovelo" + lado], (0, 0, -0.27))
    peca("mão " + lado, J["punho" + lado], "esf", 0.048, PELE, (0, 0, -0.05), (0.8, 1.0, 1.2))
    J["quadril" + lado] = junta("quadril " + lado, J["pelve"], (0.095 * sx, 0, -0.06))
    peca("coxa " + lado, J["quadril" + lado], "cil", (0.085, 0.07, 0.44), PRETO, (0, 0, -0.22))
    J["joelho" + lado] = junta("joelho " + lado, J["quadril" + lado], (0, 0, -0.44))
    peca("canela " + lado, J["joelho" + lado], "cil", (0.065, 0.05, 0.44), PRETO, (0, 0, -0.22))
    J["tornozelo" + lado] = junta("tornozelo " + lado, J["joelho" + lado], (0, 0, -0.44))
    peca("sapato " + lado, J["tornozelo" + lado], "caixa", (0.1, 0.27, 0.08), PRETO, (0, -0.07, -0.04))

oculos_mao = peca("óculos na mão", J["punhoD"], "caixa", (0.2, 0.02, 0.05), ARMACAO, (0, -0.05, -0.1))

# ---------------------------------------------------------------- poses
# Convenções: membro que aponta para baixo, rotação X negativa = para a frente.
# Coluna (aponta para cima), X positivo = inclina para a frente. Z positivo = gira para a esquerda dele.
CANAIS = ["pelve_z", "coluna_x", "coluna_z", "peito_x", "pescoco_x", "pescoco_z",
          "ombroE_x", "ombroE_y", "cotoveloE_x", "ombroD_x", "ombroD_y", "cotoveloD_x",
          "quadrilE_x", "joelhoE_x", "tornozeloE_x", "quadrilD_x", "joelhoD_x", "tornozeloD_x"]


def base():
    return {c: 0.0 for c in CANAIS} | {"pelve_z": 1.0, "cotoveloE_x": -0.15, "cotoveloD_x": -0.15,
                                        "ombroE_y": -0.08, "ombroD_y": 0.08}


PERIODO = 0.68  # passada de um homem de 70 anos correndo no limite, pesada


def corrida(t, forca=1.0):
    """Corrida natural de um senhor exausto: passada curta e pesada, braços dobrados
    perto do corpo, balanço moderado, leve cruzamento na frente do tronco."""
    f = 2 * math.pi * t / PERIODO
    p = base()
    sn, cs = math.sin(f), math.cos(f)
    p["pelve_z"] = 0.96 + 0.035 * abs(cs) * forca
    p["coluna_x"] = 0.18 * forca
    p["coluna_z"] = 0.08 * sn * forca
    p["quadrilE_x"] = (-0.55 * sn - 0.1) * forca
    p["quadrilD_x"] = (0.55 * sn - 0.1) * forca
    p["joelhoE_x"] = (0.2 + 0.85 * max(0.0, math.sin(f + 2.3))) * forca
    p["joelhoD_x"] = (0.2 + 0.85 * max(0.0, math.sin(f + 2.3 + math.pi))) * forca
    p["tornozeloE_x"] = -0.18 * max(0.0, -sn)
    p["tornozeloD_x"] = -0.18 * max(0.0, sn)
    # braços dobrados a ~90°, junto ao corpo, balanço oposto às pernas, suave
    p["ombroE_x"] = (0.55 * sn - 0.1) * forca
    p["ombroD_x"] = (-0.55 * sn - 0.1) * forca
    p["ombroE_y"], p["ombroD_y"] = -0.1, 0.1
    p["cotoveloE_x"] = -1.4 - 0.15 * sn
    p["cotoveloD_x"] = -1.4 + 0.15 * sn
    p["pescoco_x"] = -0.12 * forca  # cabeça erguida contra a inclinação do tronco
    return p


def maos_no_rosto(p, lado, esfrega=0.0, t=0.0):
    p["ombro" + lado + "_x"] = -1.25
    p["ombro" + lado + "_y"] = 0.25 if lado == "E" else -0.25
    p["cotovelo" + lado + "_x"] = -2.25 + esfrega * 0.18 * math.sin(2 * math.pi * 3.2 * t)
    return p


def em_pe(t):
    p = base()
    p["pelve_z"] = 0.99
    p["peito_x"] = 0.04 * math.sin(2 * math.pi * t / 1.1)  # respiração ofegante
    p["coluna_x"] = 0.08
    p["quadrilE_x"] = p["quadrilD_x"] = -0.05
    p["joelhoE_x"] = p["joelhoD_x"] = 0.12
    return p


def pausa(t):
    """Tira os óculos, esfrega os olhos, procura atrás e dos lados, recoloca."""
    p = em_pe(t)
    if t < 10.3:          # as duas mãos vão ao rosto
        u = suave((t - 9.4) / 0.9)
        for lado in "ED":
            m = maos_no_rosto(dict(p), lado)
            for k in ("ombro" + lado + "_x", "ombro" + lado + "_y", "cotovelo" + lado + "_x"):
                p[k] = p[k] + (m[k] - p[k]) * u
    elif t < 11.0:        # direita desce com os óculos até o peito; esquerda fica no rosto
        maos_no_rosto(p, "E")
        u = suave((t - 10.3) / 0.7)
        p["ombroD_x"], p["ombroD_y"], p["cotoveloD_x"] = -1.25 + 0.6 * u, -0.25 + 0.2 * u, -2.25 + 0.75 * u
    elif t < 13.6:        # esfrega os olhos com força (as duas mãos)
        maos_no_rosto(p, "E", 1.0, t)
        maos_no_rosto(p, "D", 1.0, t + 0.15)
    elif t < 17.9:        # óculos na mão direita, junto ao peito; esquerda solta e tensa
        p["ombroD_x"], p["ombroD_y"], p["cotoveloD_x"] = -0.6, -0.1, -1.6
        p["ombroE_x"], p["ombroE_y"], p["cotoveloE_x"] = -0.15, -0.2, -0.5
    elif t < 18.9:        # recoloca os óculos
        maos_no_rosto(p, "E")
        maos_no_rosto(p, "D")
    return p


def joelhos(t):
    p = base()
    ar = 0.06 * math.sin(2 * math.pi * t / 0.9)  # ofegante
    p["pelve_z"] = 0.9
    p["coluna_x"] = 1.0 + ar
    p["quadrilE_x"] = p["quadrilD_x"] = -0.45
    p["joelhoE_x"] = p["joelhoD_x"] = 0.55
    p["tornozeloE_x"] = p["tornozeloD_x"] = -0.1
    p["ombroE_x"] = p["ombroD_x"] = -0.72
    p["ombroE_y"], p["ombroD_y"] = -0.18, 0.18
    p["cotoveloE_x"] = p["cotoveloD_x"] = -0.15
    p["pescoco_x"] = -0.55 if t < 24 else -0.85  # ergue os olhos para os postes que morrem
    return p


def susto(t):
    p = em_pe(t)
    p["ombroE_x"] = p["ombroD_x"] = -0.55
    p["ombroE_y"], p["ombroD_y"] = -0.35, 0.35
    p["cotoveloE_x"] = p["cotoveloD_x"] = -1.2
    p["coluna_x"] = -0.05
    return p


def terror(t):
    p = em_pe(t)
    p["peito_x"] = 0.06 * math.sin(2 * math.pi * t / 0.5)
    if t < T_VIRA:   # paralisado olhando para trás, braços meio erguidos
        p["ombroE_x"] = p["ombroD_x"] = -0.5
        p["ombroE_y"], p["ombroD_y"] = -0.3, 0.3
        p["cotoveloE_x"] = p["cotoveloD_x"] = -1.3
    else:            # se vira para o farol e ergue os braços para se proteger
        u = suave((t - T_VIRA) / 0.6)
        p["ombroE_x"] = p["ombroD_x"] = -0.5 - 0.9 * u
        p["ombroE_y"], p["ombroD_y"] = -0.3 - 0.2 * u, 0.3 + 0.2 * u
        p["cotoveloE_x"] = p["cotoveloD_x"] = -1.3 - 0.6 * u
        p["coluna_x"] = -0.12 * u
    return p


def arremessado(t):
    p = base()
    p["ombroE_y"], p["ombroD_y"] = -1.4, 1.4
    p["quadrilE_x"], p["quadrilD_x"] = -0.6, 0.3
    p["joelhoE_x"] = p["joelhoD_x"] = 0.7
    return p


def corrida1(t):
    p = corrida(t)
    if 3.6 <= t < 4.7:   # ajusta os óculos correndo, tentando enxergar melhor
        u = suave((t - 3.6) / 0.3) * (1 - suave((t - 4.4) / 0.3))
        m = maos_no_rosto(dict(p), "D")
        for k in ("ombroD_x", "ombroD_y", "cotoveloD_x"):
            p[k] = p[k] + (m[k] - p[k]) * u
    return p


def fuga(t):
    p = corrida(t)
    if t > T_CHEGA - 0.6:  # freia
        u = suave((t - (T_CHEGA - 0.6)) / 0.6)
        e = em_pe(t)
        p = {k: p[k] + (e[k] - p[k]) * u for k in CANAIS}
    return p


TRECHOS = [(0.0, corrida1), (T_PARA, pausa), (T_JOELHOS, joelhos), (T_SUSTO, susto),
           (T_CORRE, fuga), (T_CHEGA, terror), (T_IMPACTO, arremessado)]
TRANSICAO = {T_PARA: 0.45, T_JOELHOS: 0.8, T_SUSTO: 0.25, T_CORRE: 0.5, T_CHEGA: 0.3, T_IMPACTO: 0.08}


def pose(t):
    i = max(j for j in range(len(TRECHOS)) if TRECHOS[j][0] <= t)
    atual = TRECHOS[i][1](t)
    # mistura com o trecho anterior logo depois de cada fronteira
    t0 = TRECHOS[i][0]
    h = TRANSICAO.get(t0, 0)
    if i > 0 and t - t0 < h:
        antes = TRECHOS[i - 1][1](t)
        u = suave((t - t0) / h)
        atual = {k: antes[k] + (atual[k] - antes[k]) * u for k in CANAIS}
    return atual


# Olhar (rad): − = para trás por cima do ombro direito; + = para a esquerda dele.
OLHAR = [
    (0.0, 0.0), (1.4, 0.0), (1.7, -1.1), (2.4, -1.1), (2.7, 0.0),
    (5.8, 0.0), (6.1, -1.25), (7.2, -1.25), (7.5, 0.0), (7.9, 0.55), (8.3, 0.55), (8.6, 0.0),
    (13.6, 0.0), (14.0, -1.4), (16.3, -1.4), (16.6, 0.9), (16.9, 0.9), (17.1, -0.8),
    (17.35, -0.8), (17.55, 0.6), (17.75, 0.0),
    (28.2, 0.0), (28.45, -1.3), (29.1, -1.3), (29.4, 0.0),
    (31.8, 0.0), (32.1, -1.1), (32.8, -1.1), (33.1, 0.0),
    (T_CHEGA, 0.0), (T_CHEGA + 0.3, -1.45), (T_BUZINA, -1.45), (T_VIRA + 0.2, 1.1), (DUR, 1.1),
]
CABECA_BAIXA = [(11.0, 0.0), (11.3, 0.35), (13.4, 0.35), (13.7, 0.0)]  # esfregando os olhos

# ---------------------------------------------------------------- trajeto
CAMINHO = [Vector((0, Y_PAUSA)), Vector((0, 44)), Vector((HIT.x, 34)), HIT]
comp = [0.0]
for a, b in zip(CAMINHO, CAMINHO[1:]):
    comp.append(comp[-1] + (b - a).length)


def no_caminho(d):
    for i in range(len(CAMINHO) - 1):
        if d <= comp[i + 1]:
            return CAMINHO[i].lerp(CAMINHO[i + 1], (d - comp[i]) / (comp[i + 1] - comp[i]))
    return CAMINHO[-1]


def raiz(t):
    if t < T_PARA:
        return Vector((0, 84 - 3.4 * t))
    if t < 10.0:
        u = (t - T_PARA) / 0.7
        y0 = 84 - 3.4 * T_PARA
        return Vector((0, y0 - (y0 - Y_PAUSA) * (1 - (1 - u) ** 2)))
    if t < T_CORRE:
        return Vector((0, Y_PAUSA))
    if t < T_CHEGA:
        u = (t - T_CORRE) / (T_CHEGA - T_CORRE)
        u = u if u < 0.92 else 0.92 + (1 - 0.92) * (1 - (1 - (u - 0.92) / 0.08) ** 2)  # freia no fim
        return no_caminho(comp[-1] * u)
    return HIT


def rumo(t):
    t = min(t, T_CHEGA - 0.05)
    p = raiz(t)
    p2 = raiz(t + 0.1)
    d = p2 - p
    if d.length < 1e-4:
        return 0.0
    return math.atan2(d.x, -d.y)


# ---------------------------------------------------------------- grava a animação
def curva(ob, caminho, idx, valores, constante=False):
    ad = ob.animation_data or ob.animation_data_create()
    if not ad.action:
        ad.action = bpy.data.actions.new(ob.name + " · v5")
    fc = ad.action.fcurves.find(caminho, index=idx) or ad.action.fcurves.new(caminho, index=idx)
    fc.keyframe_points.add(len(valores))
    co = []
    for k, v in enumerate(valores):
        co += [k + 1, v]
    fc.keyframe_points.foreach_set("co", co)
    for kp in fc.keyframe_points:
        kp.interpolation = "CONSTANT" if constante else "LINEAR"


tempos = [k / FPS for k in range(N)]
poses = [pose(t) for t in tempos]


def mola(alvos, freq, amort):
    """Segue os alvos como uma mola amortecida: atraso natural e leve passagem do ponto."""
    w = 2 * math.pi * freq
    x, v, saida = alvos[0], 0.0, []
    dt = 1.0 / FPS
    for a in alvos:
        for _ in range(4):  # subpassos para estabilidade
            acc = w * w * (a - x) - 2 * amort * w * v
            v += acc * dt / 4
            x += v * dt / 4
        saida.append(x)
    return saida


def tremor(t, fase):
    return (0.6 * math.sin(2 * math.pi * 0.9 * t + fase) + 0.3 * math.sin(2 * math.pi * 2.3 * t + 2 * fase)
            + 0.1 * math.sin(2 * math.pi * 5.1 * t + 3 * fase))


# Olhar orgânico: a cabeça chega com atraso e passa um pouco do ponto; o tronco vem depois.
olhar_alvo = [interp(OLHAR, t) for t in tempos]
cabeca_yaw = [0.65 * y + 0.035 * tremor(t, 1.3) for y, t in zip(mola(olhar_alvo, 2.2, 0.55), tempos)]
tronco_yaw = [0.35 * y for y in mola(olhar_alvo, 1.1, 0.8)]
correndo = [interp([(0.0, 1.0), (T_PARA, 1.0), (T_PARA + 0.7, 0.0), (T_CORRE, 0.0), (T_CORRE + 0.5, 1.0),
                    (T_CHEGA - 0.4, 1.0), (T_CHEGA, 0.0)], t) for t in tempos]
# a cabeça balança com a passada (duas vezes por ciclo) e tem microtremores de pânico
cabeca_pitch = [interp(CABECA_BAIXA, t) + 0.045 * c * math.sin(4 * math.pi * t / PERIODO + 0.8)
                + 0.025 * tremor(t, 2.9) for t, c in zip(tempos, correndo)]
cabeca_roll = [0.05 * c * math.sin(2 * math.pi * t / PERIODO) + 0.02 * tremor(t, 4.4) for t, c in zip(tempos, correndo)]

for canal in CANAIS:
    nome, eixo = canal.rsplit("_", 1)
    alvo = J[nome]
    if eixo == "z" and nome == "pelve":
        curva(alvo, "location", 2, [p[canal] for p in poses])
        continue
    idx = "xyz".index(eixo)
    vals = []
    for t, p in zip(tempos, poses):
        v = p[canal]
        k = len(vals)
        if nome == "pescoco" and eixo == "z":
            v = cabeca_yaw[k]
        if nome == "pescoco" and eixo == "x":
            v += cabeca_pitch[k]
        if nome == "coluna" and eixo == "z":
            v += tronco_yaw[k]  # o tronco acompanha o olhar, com atraso
        vals.append(v)
    if nome == "pescoco" and eixo == "x":  # inclinação lateral da cabeça com a passada
        curva(alvo, "rotation_euler", 1, cabeca_roll)
    curva(alvo, "rotation_euler", idx, vals)

# Óculos: no rosto, na mão (tirados), de volta ao rosto, somem no impacto.
na_mao = [10.6 <= t < 18.6 for t in tempos]
curva(oculos_rosto, "hide_render", 0, [float(m or t >= T_IMPACTO) for t, m in zip(tempos, na_mao)], True)
curva(oculos_mao, "hide_render", 0, [float(not m) for m in na_mao], True)

ant.animation_data_clear()
ant.rotation_mode = "XYZ"
loc_x, loc_y, loc_z, rot_y, rot_z = [], [], [], [], []
for t in tempos:
    p = raiz(min(t, T_IMPACTO))
    z, tomba = 0.0, 0.0
    if t > T_IMPACTO:  # arremessado para a esquerda do quadro, por cima do capô
        dt = t - T_IMPACTO
        u = min(dt / 0.9, 1.0)
        p = Vector((HIT.x - 20.0 * (1 - (1 - u) ** 2), HIT.y - 0.8 * u))
        z = 2.2 * math.sin(math.pi * min(dt / 0.8, 1.0))
        tomba = -min(dt / 0.5, 1.0) * 1.57
        if dt > 1.2:
            z = -4.0
    loc_x.append(p.x); loc_y.append(p.y); loc_z.append(z)
    rot_y.append(tomba); rot_z.append(rumo(t))
curva(ant, "location", 0, loc_x); curva(ant, "location", 1, loc_y); curva(ant, "location", 2, loc_z)
curva(ant, "rotation_euler", 0, [0.0] * N); curva(ant, "rotation_euler", 1, rot_y); curva(ant, "rotation_euler", 2, rot_z)

# ---------------------------------------------------------------- caminhão (vem da direita do quadro)
carro.animation_data_clear()
carro.scale = (1.5, 1.5, 1.7)
FRENTE = 2.15 * 1.5
for t, x in [(0, 60.0), (37.4, 60.0), (T_IMPACTO, HIT.x + FRENTE), (T_IMPACTO + 2.0, -28.0), (DUR, -28.0)]:
    carro.location = (x, HIT.y, 0.0)
    carro.keyframe_insert("location", frame=q(t))
for fc in carro.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"


def farol(t):
    s.frame_set(int(q(t)))
    return carro.matrix_world.translation + Vector((-FRENTE - 0.1, 0, 0.9))


# ---------------------------------------------------------------- óculos que voam no impacto
oculos_queda.animation_data_clear()
s.frame_set(1)
filhos = [c.matrix_world.translation for c in oculos_queda.children]
desloc = sum(filhos, Vector()) / len(filhos) - oculos_queda.matrix_world.translation
POUSO = Vector((-7.0, 20.3, 0.02))
chaves = [
    (0.0, (POUSO.x, POUSO.y, -1.0), 0.0),
    (T_IMPACTO - 0.01, (POUSO.x, POUSO.y, -1.0), 0.0),
    (T_IMPACTO, (HIT.x, HIT.y - 0.15, 1.6), 0.0),
    (T_IMPACTO + 0.6, (-6.6, 21.2, 1.2), 2.5),
    (T_IMPACTO + 1.2, (POUSO.x, POUSO.y + 0.2, 0.02), 4.2),
    (T_IMPACTO + 1.35, (POUSO.x - 0.05, POUSO.y + 0.15, 0.08), 4.5),
    (T_IMPACTO + 1.5, (POUSO.x - 0.1, POUSO.y + 0.12, 0.02), 4.7),
    (T_IMPACTO + 2.3, (POUSO.x - 0.4, POUSO.y + 0.05, 0.02), 5.0),
    (DUR, (POUSO.x - 0.4, POUSO.y + 0.05, 0.02), 5.0),
]
oculos_queda.rotation_mode = "XYZ"
for t, p, rz in chaves:
    oculos_queda.location = Vector(p) - desloc
    oculos_queda.rotation_euler = (0, 0, rz)
    oculos_queda.keyframe_insert("location", frame=q(t))
    oculos_queda.keyframe_insert("rotation_euler", frame=q(t))
for fc in oculos_queda.animation_data.action.fcurves:
    fc.keyframe_points[1].interpolation = "CONSTANT"
s.frame_set(N)
PARADOS = sum((c.matrix_world.translation for c in oculos_queda.children), Vector()) / len(oculos_queda.children)
PARADOS.z = 0.02

# ---------------------------------------------------------------- postes: morrem do mais longe ao mais perto
for i, morte in ((3, 24.9), (2, 26.0), (1, 27.4)):
    luz = bpy.data.objects[f"Poste {i} · falha elétrica"].data
    luz.animation_data_clear()
    for t, e in [(0, 1700), (morte - 0.9, 1700), (morte - 0.8, 150), (morte - 0.6, 1700),
                 (morte - 0.25, 1700), (morte - 0.2, 300), (morte - 0.1, 1600), (morte, 0), (DUR, 0)]:
        luz.energy = e
        luz.keyframe_insert("energy", frame=q(t))

# ---------------------------------------------------------------- câmera única
def eixos(t):
    r = rumo(t)
    frente = Vector((math.sin(r), -math.cos(r), 0))
    return frente, Vector((frente.y, -frente.x, 0))


def junto(t, f, r, z):
    p = raiz(min(t, T_IMPACTO))
    frente, direita = eixos(t)
    return Vector((p.x, p.y, 0)) + frente * f + direita * r + Vector((0, 0, z))


def mira(t, tipo):
    p = raiz(min(t, T_IMPACTO))
    frente, _ = eixos(t)
    chao = Vector((p.x, p.y, 0))
    if tipo == "rosto":
        return chao + Vector((0, 0, 1.2 if T_JOELHOS + 0.6 <= t < T_SUSTO + 0.2 else 1.6))
    if tipo == "peito":
        return chao + Vector((0, 0, 1.2))
    if tipo == "atras":
        return chao - frente * 14 + Vector((0, 0, 1.6))
    if tipo == "postes":
        return Vector((2.0, p.y - 22, 3.2))
    if tipo == "cruzamento":  # o cruzamento e a faixa à frente dele
        return Vector((HIT.x - 0.5, 19.5, 0.9))
    if tipo == "farol":
        return farol(t)
    if tipo == "rastro":      # acompanha o caminhão e o corpo indo embora pela esquerda
        return Vector((-13.0, HIT.y, 1.0))
    if tipo == "oculos":
        return PARADOS
    raise ValueError(tipo)


def ab(x, y, z):
    return ("abs", x, y, z)


ROTEIRO_CAMERA = [
    # surge correndo: colada no rosto, recua até o médio, close no ajuste dos óculos, ombro e rua vazia
    (0.0,  ("junto", 1.25, 0.2, 1.5),  "rosto"),
    (2.8,  ("junto", 2.8, 0.4, 1.05),  "peito"),
    (4.0,  ("junto", 1.9, -0.25, 1.5), "rosto"),
    (5.5,  ("junto", 2.4, -0.9, 1.25), "peito"),
    (6.6,  ("junto", 2.2, -1.5, 1.5),  "atras"),
    (7.9,  ("junto", 2.5, -0.6, 1.3),  "rosto"),
    (9.2,  ("junto", 2.0, 0.0, 1.5),   "rosto"),
    # pausa paranoica
    (10.4, ("junto", 1.15, 0.25, 1.55), "rosto"),
    (12.4, ("junto", 0.85, 0.45, 1.5),  "rosto"),
    (13.6, ("junto", 1.3, 0.9, 1.62),   "rosto"),
    (14.8, ("junto", 1.0, 0.2, 1.8),    "atras"),
    (16.3, ("junto", 0.9, 0.16, 1.78),  "atras"),
    (17.3, ("junto", 1.2, -0.6, 1.58),  "rosto"),
    (18.4, ("junto", 1.0, 0.3, 1.56),   "rosto"),
    (20.0, ("junto", 1.8, 0.6, 1.3),    "peito"),
    # mãos nos joelhos e apagão
    (22.0, ("junto", 1.3, 1.2, 0.95),   "rosto"),  # três quartos: a curvatura lê
    (24.0, ("junto", 1.0, -2.4, 0.5),   "postes"),
    (26.8, ("junto", 0.0, -3.0, 0.45),  "postes"),
    (28.2, ("junto", 0.6, -2.0, 0.8),   "rosto"),
    (29.6, ("junto", 2.6, -0.3, 0.7),   "peito"),
    # fuga sem olhar para os lados
    (31.5, ("junto", 3.2, -0.5, 0.55),  "peito"),
    (33.0, ("junto", 1.0, -2.8, 0.6),   "peito"),
    (34.4, ("junto", -0.6, -2.2, 0.9),  "peito"),
    # por trás dele: o cruzamento e a faixa se abrem à frente
    (35.6, ("junto", -1.7, -0.9, 1.6),  "cruzamento"),
    (36.9, ("junto", -1.3, -0.8, 1.55), "cruzamento"),
    # para no meio da pista: a câmera contorna e fica à frente dele, do lado do caminhão
    (T_CHEGA + 0.15, ab(HIT.x + 1.9, HIT.y - 1.9, 1.4), "rosto"),
    (T_BUZINA - 0.05, ab(HIT.x + 2.8, HIT.y - 2.8, 1.4), "rosto"),
    (T_BUZINA + 0.15, ab(HIT.x + 2.9, HIT.y - 2.9, 1.4), "farol"),   # chicote para o farol
    (T_VIRA + 0.3, ab(HIT.x + 3.0, HIT.y - 3.0, 1.42), "rosto"),     # volta: o farol no rosto dele
    (T_IMPACTO - 0.02, ab(HIT.x + 2.75, HIT.y - 2.75, 1.42), "rosto"),
    (T_IMPACTO + 0.45, ab(HIT.x + 2.4, HIT.y - 3.0, 1.2), "rastro"),
    # a câmera cambaleia até o asfalto e encontra os óculos
    (T_IMPACTO + 1.1, ab(PARADOS.x + 1.7, PARADOS.y - 1.2, 0.55), "oculos"),
    (T_IMPACTO + 2.5, ab(PARADOS.x + 0.85, PARADOS.y - 0.4, 0.28), "oculos"),
    (DUR, ab(PARADOS.x + 0.36, PARADOS.y - 0.15, 0.17), "oculos"),
]


def lugar(t, pos):
    return junto(t, *pos[1:]) if pos[0] == "junto" else Vector(pos[1:])


CORRENDO = [(0.0, 1.0), (T_PARA, 1.0), (T_PARA + 0.7, 0.0), (T_CORRE, 0.0), (T_CORRE + 0.5, 1.0),
            (T_CHEGA - 0.4, 1.0), (T_CHEGA, 0.0)]

cam_dados = bpy.data.cameras.new("Plano-sequência")
cam_dados.lens = 32
suporte = bpy.data.objects.new("Plano-sequência · suporte", bpy.data.cameras.new("suporte"))
s.collection.objects.link(suporte)
alvo = bpy.data.objects.new("Plano-sequência · mira", None)
s.collection.objects.link(alvo)
px, py, pz, ax, ay, az = [], [], [], [], [], []
for t in tempos:
    i = max(j for j in range(len(ROTEIRO_CAMERA)) if ROTEIRO_CAMERA[j][0] <= t)
    t0, pos0, tipo0 = ROTEIRO_CAMERA[i]
    t1, pos1, tipo1 = ROTEIRO_CAMERA[min(i + 1, len(ROTEIRO_CAMERA) - 1)]
    u = 0.0 if t1 == t0 else suave((t - t0) / (t1 - t0))
    if pos0[0] == pos1[0] == "junto":
        c = junto(t, *[a + (b - a) * u for a, b in zip(pos0[1:], pos1[1:])])
    else:
        c = lugar(t, pos0).lerp(lugar(t, pos1), u)
    c.z += 0.035 * interp(CORRENDO, t) * math.sin(2 * math.pi * t / (PERIODO / 2))  # passada do operador
    m = mira(t, tipo0).lerp(mira(t, tipo1), u)
    px.append(c.x); py.append(c.y); pz.append(c.z); ax.append(m.x); ay.append(m.y); az.append(m.z)
for i, v in enumerate((px, py, pz)):
    curva(suporte, "location", i, v)
for i, v in enumerate((ax, ay, az)):
    curva(alvo, "location", i, v)
c = suporte.constraints.new("TRACK_TO")
c.target = alvo
c.track_axis = "TRACK_NEGATIVE_Z"
c.up_axis = "UP_Y"

# Câmera na mão por cima do suporte: tremida maior correndo, tranco forte no impacto.
camera = bpy.data.objects.new("Plano-sequência", cam_dados)
s.collection.objects.link(camera)
camera.parent = suporte
camera.rotation_mode = "XYZ"
for eixo, fase in ((0, 0.0), (1, 1.7), (2, 3.1)):
    vals = []
    for t in tempos:
        amp = math.radians(0.7 + 1.1 * interp(CORRENDO, t))
        v = amp * (0.6 * math.sin(2 * math.pi * 1.3 * t + fase) + 0.3 * math.sin(2 * math.pi * 3.1 * t + 2 * fase)
                   + 0.1 * math.sin(2 * math.pi * 7.3 * t + fase))
        if eixo == 2:
            v *= 0.4
        dt = t - T_IMPACTO
        if 0 <= dt < 0.7:  # tranco
            v += (0.12, -0.09, 0.06)[eixo] * math.exp(-6 * dt) * math.cos(2 * math.pi * 6 * dt)
        vals.append(v)
    curva(camera, "rotation_euler", eixo, vals)
s.camera = camera

for mk in list(s.timeline_markers):
    s.timeline_markers.remove(mk)
for t, nome in [(0, "Surge correndo"), (3.6, "Ajusta os óculos"), (T_PARA, "Para: tira os óculos"),
                (11.0, "Esfrega os olhos"), (13.6, "Olha para trás e para os lados"),
                (17.9, "Recoloca os óculos"), (T_JOELHOS, "Mãos nos joelhos"), (24.0, "Postes falham"),
                (T_SUSTO, "Susto"), (T_CORRE, "Volta a correr"), (35.6, "O cruzamento"),
                (T_CHEGA, "Para no meio da pista"), (T_BUZINA, "Buzina"), (T_VIRA, "Se vira: farol"),
                (T_IMPACTO, "Impacto"), (T_IMPACTO + 1.2, "Óculos no asfalto")]:
    s.timeline_markers.new(nome, frame=int(q(t)))

# ---------------------------------------------------------------- render
s.render.engine = "BLENDER_WORKBENCH"
sh = s.display.shading
sh.light = "STUDIO"
sh.color_type = "MATERIAL"
sh.show_shadows = True
sh.show_cavity = True
s.render.resolution_x, s.render.resolution_y = 720, 1280
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "FFMPEG"
s.render.ffmpeg.format = "MPEG4"
s.render.ffmpeg.codec = "H264"
s.render.ffmpeg.constant_rate_factor = "HIGH"
s.render.filepath = os.path.join(AQUI, "previz_v5_24fps_")
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(AQUI, "Cena01_previz_v5.blend"), copy=False)
bpy.ops.render.render(animation=True)
print("PREVIZ V5 OK")
