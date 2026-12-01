"""Zona Invisível · Cena 1 · prévia v4: plano-sequência contínuo (cerca de 47 s).

Uma câmera só, sem cortes. Ela fecha nos closes, contorna o ombro dele para mostrar
a rua vazia que ele teme, abre no apagão, corre ao lado dele, chicoteia para o farol
no relance, sofre o tranco do impacto e desce até os óculos na faixa.

Ação (decidida com o usuário em 30/11/2026):
  0–9 s    corre desesperado pelo meio da rua, olhando para trás e para os lados
  9–20 s   para; tira os óculos, esfrega os olhos, olha para trás e para os lados
           em movimentos paranoicos, como se visse coisas; recoloca os óculos
  20–28 s  mãos nos joelhos; os postes falham e morrem, do mais longe ao mais perto
  28–30 s  se assusta e se ergue
  30–38 s  corre desesperado até o cruzamento; entra na faixa olhando para trás
  37,4 s   relance para o lado: farol e buzina
  38,3 s   impacto (o caminhão o arremessa para fora do quadro)
  38–47 s  a câmera cambaleia até o chão; os óculos caem, quicam, deslizam e param

Base: Travessia_na_faixa.blend. Atuação: atuacao_previa.json.
Uso:
  blender -b ../Producao_Codex/revisao/Travessia_na_faixa.blend --python montar_previz_v4.py
"""
import bpy, json, math, os
from mathutils import Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
FPS = 24
DUR = 47.0
N = int(DUR * FPS)
s = bpy.context.scene
s.render.fps = FPS
s.frame_start, s.frame_end = 1, N


def q(t):
    return t * FPS + 1


ant = bpy.data.objects["Antônio · bloqueio"]
carro = bpy.data.objects["Carro · trajetória na transversal"]
oculos = bpy.data.objects["Óculos · queda"]
bpy.data.objects["Câmera contínua"].hide_render = True

T_PARA, T_JOELHOS, T_SUSTO, T_CORRE = 9.0, 20.0, 28.0, 30.0
T_RELANCE, T_IMPACTO, T_SOME, T_OCULOS = 37.4, 38.3, 39.3, 39.0
HIT = Vector((-6.8, 20.4))  # na faixa da transversal
Y_PAUSA = 52.0

# ---------------------------------------------------------------- atuação
BRACOS = {"braço 1", "braço -1", "antebraço 1", "antebraço -1", "mão 1", "mão -1"}


def linear(t, t0, t1, a, b):
    return a + (b - a) * (t - t0) / (t1 - t0)


def quadro_corpo(t):
    if t < 5:   return linear(t, 0, 5, 1, 61)          # corrida
    if t < 9:   return linear(t, 5, 9, 1, 49)
    if t < 11:  return linear(t, 9, 11, 49, 61)        # desacelera até parar em pé
    if t < 20:  return 61                              # em pé, parado
    if t < 24:  return linear(t, 20, 24, 61, 110)      # curva-se, mãos nos joelhos
    if t < 28:  return linear(t, 24, 28, 110, 125)
    if t < 30:  return linear(t, 28, 30, 125, 145)     # se ergue no susto
    if t < 35:  return linear(t, 30, 35, 1, 61)        # volta a correr
    if t < 40:  return linear(t, 35, 40, 1, 61)
    return 61


def quadro_bracos(t):
    if 9 <= t < 11:  return linear(t, 9, 11, 20, 28)   # mãos ao rosto: tira os óculos
    if 11 <= t < 15:                                   # esfrega os olhos (vai e volta)
        u = (t - 11) % 1.0
        return 26 + 4 * (1 - abs(2 * u - 1))
    if 15 <= t < 17: return 28                         # óculos na mão, procurando
    if 17 <= t < 20: return linear(t, 17, 20, 28, 33)  # recoloca os óculos
    return quadro_corpo(t)


def interp(chaves, t):
    if t <= chaves[0][0]:
        return chaves[0][1]
    for (t0, v0), (t1, v1) in zip(chaves, chaves[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0)
            u = u * u * (3 - 2 * u)
            return v0 + (v1 - v0) * u
    return chaves[-1][1]


# Olhar (rad): negativo = para trás por cima do ombro direito; positivo = para a esquerda dele.
OLHAR = [
    (0.0, 0.0), (1.4, 0.0), (1.7, -1.0), (2.3, -1.0), (2.6, 0.0),
    (4.0, 0.0), (4.3, -1.2), (5.2, -1.2), (5.5, 0.0), (6.1, 0.6), (6.5, 0.6), (6.8, 0.0),
    (7.2, -1.3), (8.3, -1.3), (8.7, 0.0),
    # pausa paranoica: olha para trás, para os lados, como se visse coisas
    (13.6, 0.0), (13.8, -1.35), (14.7, -1.35), (14.9, 0.95), (15.5, 0.95), (15.7, -0.7),
    (16.0, -1.4), (17.6, -1.4), (17.9, 0.7), (18.3, 0.7), (18.6, 0.0),
    (28.0, 0.0), (28.3, -1.25), (29.0, -1.25), (29.3, 0.0),
    (31.8, 0.0), (32.1, -1.1), (32.8, -1.1), (33.1, 0.0), (33.7, 0.7), (34.0, 0.0),
    (35.8, 0.0), (36.1, -1.25), (36.7, -1.25), (37.0, 0.0),
    (T_RELANCE - 0.05, 0.0), (T_RELANCE + 0.12, 1.0), (DUR, 1.0),   # relance: o caminhão
]
OLHAR_LIVRE = [(20.0, 28.0)]  # mãos nos joelhos: vale o olhar da prévia original

with open(os.path.join(AQUI, "atuacao_previa.json"), encoding="utf-8") as f:
    atuacao = json.load(f)


def amostra(lista, fv):
    i = min(max(fv - 1, 0), len(lista) - 1)
    i0 = int(math.floor(i)); i1 = min(i0 + 1, len(lista) - 1)
    return lista[i0] + (lista[i1] - lista[i0]) * (i - i0)


for nome, info in atuacao.items():
    o = bpy.data.objects.get(nome)
    if o is None:
        continue
    o.rotation_mode = info["rotation_mode"]
    if o.animation_data:
        o.animation_data_clear()
    act = bpy.data.actions.new(nome + " · v4")
    o.animation_data_create().action = act
    fonte = quadro_bracos if nome in BRACOS else quadro_corpo
    for chave, valores in info["canais"].items():
        caminho, idx = chave.split("|"); idx = int(idx)
        fc = act.fcurves.new(caminho, index=idx)
        fc.keyframe_points.add(N)
        co = []
        for k in range(N):
            t = k / FPS
            v = amostra(valores, fonte(t))
            if nome == "Cabeça" and caminho == "rotation_euler":
                if idx == 2 and not any(a <= t < b for a, b in OLHAR_LIVRE):
                    v = interp(OLHAR, t)
                if idx == 0 and 11 <= t < 13.6:  # cabeça baixa enquanto esfrega os olhos
                    v += 0.35
            co += [k + 1, v]
        fc.keyframe_points.foreach_set("co", co)
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"

# ---------------------------------------------------------------- trajeto
CAMINHO = [Vector((0, Y_PAUSA)), Vector((0, 36)), Vector((-3.0, 30.0)), Vector((-6.2, 25.5)), HIT]
comp = [0.0]
for a, b in zip(CAMINHO, CAMINHO[1:]):
    comp.append(comp[-1] + (b - a).length)


def no_caminho(d):
    for i in range(len(CAMINHO) - 1):
        if d <= comp[i + 1]:
            return CAMINHO[i].lerp(CAMINHO[i + 1], (d - comp[i]) / (comp[i + 1] - comp[i]))
    return CAMINHO[-1]


def raiz(t):
    """Posição (x, y) e rumo (rad) do Antônio; rumo None = segue o caminho."""
    if t < T_PARA:
        return Vector((0, 84 - 3.4 * t)), 0.0
    if t < 11.0:
        u = (t - T_PARA) / 2.0
        return Vector((0, 84 - 3.4 * T_PARA - 1.4 * (1 - (1 - u) ** 2))), 0.0
    if t < T_CORRE:
        return Vector((0, Y_PAUSA)), 0.0
    if t <= T_IMPACTO:
        u = min(1.0, (t - T_CORRE) / (T_IMPACTO - T_CORRE) * 1.03)
        return no_caminho(comp[-1] * u), None
    return HIT, None


def rumo(t):
    p, r = raiz(t)
    if r is not None:
        return r
    p2, _ = raiz(min(t + 0.1, T_IMPACTO))
    d = p2 - p
    if d.length < 1e-4:
        p0, _ = raiz(t - 0.1)
        d = p - p0
    return math.atan2(d.x, -d.y)


ant.animation_data_clear()
ant.rotation_mode = "XYZ"
for k in range(N):
    t = k / FPS
    p, _ = raiz(t)
    rot = rumo(min(t, T_IMPACTO))
    z, tomba = 0.0, 0.0
    if t > T_IMPACTO:  # arremessado para a esquerda do quadro, por cima do capô
        dt = t - T_IMPACTO
        u = min(dt / 0.9, 1.0)
        p = Vector((HIT.x - 20.0 * (1 - (1 - u) ** 2), HIT.y - 1.8 * u))
        z = 2.4 * math.sin(math.pi * min(dt / 0.8, 1.0))
        tomba = -min(dt / 0.6, 1.0) * 1.57
        if t >= T_SOME:
            z = -3.0
    ant.location = (p.x, p.y, z)
    ant.rotation_euler = (0, tomba, rot)
    ant.keyframe_insert("location", frame=k + 1)
    ant.keyframe_insert("rotation_euler", frame=k + 1)

# ---------------------------------------------------------------- caminhão
carro.animation_data_clear()
carro.scale = (1.5, 1.5, 1.7)
x_impacto = HIT.x + 2.15 * 1.5
for t, x in [(0, 60.0), (T_IMPACTO - 2.7, 60.0), (T_IMPACTO, x_impacto), (T_IMPACTO + 2.0, -28.0), (DUR, -28.0)]:
    carro.location = (x, 20.4, 0.0)
    carro.keyframe_insert("location", frame=q(t))
for fc in carro.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"


def frente_caminhao(t):
    s.frame_set(int(q(t)))
    return carro.matrix_world.translation + Vector((-3.3, 0, 1.0))


# ---------------------------------------------------------------- óculos
oculos.animation_data_clear()
s.frame_set(1)
filhos = [c.matrix_world.translation for c in oculos.children]
desloc = sum(filhos, Vector()) / len(filhos) - oculos.matrix_world.translation
pouso = Vector((HIT.x + 0.5, HIT.y - 1.6, 0.0))
chaves = [
    (0.0, (pouso.x, pouso.y, -1.0), 0.0),
    (T_OCULOS + 0.35, (pouso.x + 0.2, pouso.y + 0.15, 1.1), 0.0),
    (T_OCULOS + 0.8, (pouso.x, pouso.y, 0.02), 0.9),
    (T_OCULOS + 0.95, (pouso.x - 0.05, pouso.y, 0.08), 1.2),
    (T_OCULOS + 1.1, (pouso.x - 0.1, pouso.y, 0.02), 1.4),
    (T_OCULOS + 2.0, (pouso.x - 0.42, pouso.y - 0.05, 0.02), 1.75),
    (DUR, (pouso.x - 0.42, pouso.y - 0.05, 0.02), 1.75),
]
oculos.rotation_mode = "XYZ"
for t, p, rz in chaves:
    oculos.location = Vector(p) - desloc
    oculos.rotation_euler = (0, 0, rz)
    oculos.keyframe_insert("location", frame=q(t))
    oculos.keyframe_insert("rotation_euler", frame=q(t))
s.frame_set(int(q(DUR)))
POUSO = sum((c.matrix_world.translation for c in oculos.children), Vector()) / len(oculos.children)
POUSO.z = 0.02

# ---------------------------------------------------------------- postes (para Eevee)
# Morrem do mais longe (poste 3, y=27) ao mais perto (poste 1, sobre ele).
for i, morte in ((3, 24.9), (2, 26.0), (1, 27.4)):
    luz = bpy.data.objects[f"Poste {i} · falha elétrica"].data
    luz.animation_data_clear()
    for t, e in [(0, 1700), (morte - 0.9, 1700), (morte - 0.8, 150), (morte - 0.6, 1700),
                 (morte - 0.25, 1700), (morte - 0.2, 300), (morte - 0.1, 1600), (morte, 0), (DUR, 0)]:
        luz.energy = e
        luz.keyframe_insert("energy", frame=q(t))

# ---------------------------------------------------------------- câmera única
def eixos(t):
    r = rumo(min(t, T_IMPACTO))
    frente = Vector((math.sin(r), -math.cos(r), 0))
    direita = Vector((frente.y, -frente.x, 0))
    return frente, direita


def junto(t, f, r, z):
    """Posição relativa a ele: f à frente, r à direita dele, z de altura."""
    p, _ = raiz(min(t, T_IMPACTO))
    frente, direita = eixos(t)
    return Vector((p.x, p.y, 0)) + frente * f + direita * r + Vector((0, 0, z))


def mira(t, tipo):
    p, _ = raiz(min(t, T_IMPACTO))
    frente, direita = eixos(t)
    base = Vector((p.x, p.y, 0))
    if tipo == "rosto":
        return base + Vector((0, 0, 1.15 if T_JOELHOS + 1 <= t < T_SUSTO + 1 else 1.55))
    if tipo == "peito":
        return base + Vector((0, 0, 1.15))
    if tipo == "atras":   # a rua vazia atrás dele: o que ele teme
        return base - frente * 14 + Vector((0, 0, 1.6))
    if tipo == "postes":  # a rua à frente, onde os postes morrem
        return Vector((2.0, p.y - 22, 3.2))
    if tipo == "farol":
        return frente_caminhao(t)
    if tipo == "oculos":
        return POUSO
    raise ValueError(tipo)


# (t, posição, mira). Posição: ("junto", f, r, z) relativa a ele, ou ("abs", x, y, z).
ROTEIRO_CAMERA = [
    # corrida: começa num close do rosto, abre para o médio, contorna o ombro para mostrar a rua vazia
    (0.0,  ("junto", 1.3, 0.2, 1.5),   "rosto"),
    (3.0,  ("junto", 3.0, 0.4, 1.0),   "peito"),
    (5.4,  ("junto", 2.6, -0.9, 1.2),  "peito"),
    (6.6,  ("junto", 2.2, -1.5, 1.5),  "atras"),
    (7.9,  ("junto", 2.5, -0.6, 1.3),  "rosto"),
    (9.0,  ("junto", 2.1, 0.0, 1.5),   "rosto"),
    # pausa paranoica: close nas mãos e nos olhos, arco lento até o ombro dele, a rua vazia, volta ao rosto
    (11.0, ("junto", 1.25, 0.3, 1.55), "rosto"),
    (13.2, ("junto", 0.95, 0.55, 1.45), "rosto"),
    (14.6, ("junto", 1.4, 1.2, 1.6),   "rosto"),
    # por cima do ombro: cabeça dele em primeiro plano, a rua escura para onde ele olha
    (16.1, ("junto", 0.95, 0.2, 1.78), "atras"),
    (17.5, ("junto", 0.85, 0.16, 1.76), "atras"),
    (19.0, ("junto", 1.0, 1.3, 1.55),  "rosto"),
    (20.0, ("junto", 1.8, 0.6, 1.3),   "peito"),
    # mãos nos joelhos e apagão: desce baixa, vai para o lado dele e olha a rua escurecendo
    (22.0, ("junto", 1.5, 0.3, 0.85),  "rosto"),
    (24.0, ("junto", 1.0, -2.4, 0.5),  "postes"),
    (26.8, ("junto", 0.0, -3.0, 0.45), "postes"),
    (28.1, ("junto", 0.6, -2.0, 0.8),  "rosto"),
    (29.6, ("junto", 2.6, -0.3, 0.7),  "peito"),
    # fuga: à frente, baixa; desliza para a lateral; volta à frente na faixa
    (31.5, ("junto", 3.2, -0.5, 0.55), "peito"),
    (33.0, ("junto", 1.0, -2.8, 0.6),  "peito"),
    (34.8, ("junto", -0.4, -2.6, 0.7), "peito"),
    (36.0, ("junto", 2.5, -1.0, 0.9),  "rosto"),
    (37.2, ("junto", 2.0, -0.2, 1.4),  "rosto"),
    # relance: a câmera chicoteia para o farol e volta para ele
    (T_RELANCE + 0.15, ("junto", 2.0, 0.1, 1.4), "farol"),
    (T_RELANCE + 0.6,  ("junto", 2.0, 0.2, 1.4), "rosto"),
    (T_IMPACTO, ("junto", 2.0, 0.25, 1.38), "rosto"),
    # depois do impacto: a câmera cambaleia até o asfalto e encontra os óculos
    (T_IMPACTO + 0.7, ("abs", POUSO.x + 1.5, POUSO.y - 0.9, 0.9), "oculos"),
    (40.6, ("abs", POUSO.x + 0.9, POUSO.y - 0.3, 0.3), "oculos"),
    (DUR,  ("abs", POUSO.x + 0.38, POUSO.y - 0.15, 0.17), "oculos"),
]

cam_dados = bpy.data.cameras.new("Plano-sequência")
cam_dados.lens = 32
suporte = bpy.data.objects.new("Plano-sequência · suporte", bpy.data.cameras.new("suporte"))
s.collection.objects.link(suporte)
alvo = bpy.data.objects.new("Plano-sequência · mira", None)
s.collection.objects.link(alvo)
def lugar(t, pos):
    return junto(t, *pos[1:]) if pos[0] == "junto" else Vector(pos[1:])


# Quadro a quadro: a câmera é interpolada no referencial DELE (steadicam preso ao ator),
# e a mira é interpolada entre os alvos avaliados no mesmo instante.
for k in range(N):
    t = k / FPS
    i = max(j for j in range(len(ROTEIRO_CAMERA)) if ROTEIRO_CAMERA[j][0] <= t) if t >= ROTEIRO_CAMERA[0][0] else 0
    t0, pos0, tipo0 = ROTEIRO_CAMERA[i]
    t1, pos1, tipo1 = ROTEIRO_CAMERA[min(i + 1, len(ROTEIRO_CAMERA) - 1)]
    u = 0.0 if t1 == t0 else min(1.0, (t - t0) / (t1 - t0))
    u = u * u * (3 - 2 * u)
    if pos0[0] == pos1[0] == "junto":
        suporte.location = junto(t, *[a + (b - a) * u for a, b in zip(pos0[1:], pos1[1:])])
    else:
        suporte.location = lugar(t, pos0).lerp(lugar(t, pos1), u)
    alvo.location = mira(t, tipo0).lerp(mira(t, tipo1), u)
    suporte.keyframe_insert("location", frame=k + 1)
    alvo.keyframe_insert("location", frame=k + 1)
c = suporte.constraints.new("TRACK_TO")
c.target = alvo
c.track_axis = "TRACK_NEGATIVE_Z"
c.up_axis = "UP_Y"

# Câmera na mão por cima do suporte, com o tranco do impacto.
camera = bpy.data.objects.new("Plano-sequência", cam_dados)
s.collection.objects.link(camera)
camera.parent = suporte
camera.rotation_mode = "XYZ"
for i in range(3):
    camera.keyframe_insert("rotation_euler", index=i, frame=1)
for fc in camera.animation_data.action.fcurves:
    for t, v in [(T_IMPACTO - 0.02, 0.0), (T_IMPACTO + 0.05, 0.09 * (1, -1, 0.5)[fc.array_index]),
                 (T_IMPACTO + 0.2, -0.05 * (1, -1, 0.5)[fc.array_index]), (T_IMPACTO + 0.6, 0.0)]:
        fc.keyframe_points.insert(q(t), v)
    n = fc.modifiers.new("NOISE")
    n.scale = 3.5
    n.strength = math.radians(1.3) * (0.4 if fc.array_index == 2 else 1.0)
    n.phase = 5.1 * (fc.array_index + 1)
suporte.data.lens = 32
s.camera = camera

for mk in list(s.timeline_markers):
    s.timeline_markers.remove(mk)
for t, nome in [(0, "Corrida"), (T_PARA, "Pausa paranoica: óculos"), (T_JOELHOS, "Mãos nos joelhos"),
                (24.0, "Postes morrem"), (T_SUSTO, "Susto"), (T_CORRE, "Fuga"), (36.0, "Faixa"),
                (T_RELANCE, "Relance: farol"), (T_IMPACTO, "Impacto"), (T_OCULOS, "Óculos caem")]:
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
s.render.filepath = os.path.join(AQUI, "previz_v4_24fps_")
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(AQUI, "Cena01_previz_v4.blend"), copy=False)
bpy.ops.render.render(animation=True)
print("PREVIZ V4 OK")
