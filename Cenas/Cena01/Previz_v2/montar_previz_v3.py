"""Zona Invisível · Cena 1 · prévia v3 (decupagem revisada em 30/11/2026).

Ele fica o tempo todo no meio da rua e corre desesperado. Pausa dos óculos
(tira, esfrega os olhos, tenta enxergar atrás, recoloca), mãos nos joelhos,
postes apagam, volta a correr, entra na faixa do cruzamento, olha de relance
para o lado e o caminhão o atinge. Preto. Os óculos caem na faixa.

Base: Travessia_na_faixa.blend (rua + cruzamento + faixa + veículo).
Atuação: atuacao_previa.json (exportada da prévia original por exportar_atuacao.py).
Uso:
  blender -b ../Producao_Codex/revisao/Travessia_na_faixa.blend --python montar_previz_v3.py
"""
import bpy, json, math, os
from mathutils import Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
FPS = 24
DUR = 33.4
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

# Pontos da história (segundos)
T_PAUSA, T_JOELHOS, T_CORRE, T_CORTE_P5 = 5.0, 11.0, 16.0, 22.3
# P6 (close do relance) → P6b (impacto em plano aberto) → preto → óculos
T_P6B, T_IMPACTO, T_PRETO, T_OCULOS, T_P9 = 22.8, 23.4, 24.4, 25.4, 29.2
HIT = Vector((-6.8, 20.4))  # na faixa da transversal

# ---------------------------------------------------------------- atuação
# Trechos da prévia original (quadros a 12 fps) remontados na ordem nova.
TRECHOS = [  # (t0, t1, quadro_velho0, quadro_velho1)
    (0.0, 5.0, 1, 61),       # corre desesperado, olha para trás
    (5.0, 11.0, 20, 32),     # desacelera, mãos no rosto (óculos)
    (11.0, 16.0, 61, 130),   # mãos nos joelhos
    (16.0, 21.0, 1, 61),     # volta a correr
    (21.0, 26.0, 1, 61),     # segue correndo até o impacto (corta em 23 s)
    (26.0, 36.0, 61, 61),
]


def quadro_velho(t):
    for t0, t1, a, b in TRECHOS:
        if t0 <= t < t1:
            return a + (b - a) * (t - t0) / (t1 - t0)
    return 61


def interp(chaves, t):
    if t <= chaves[0][0]:
        return chaves[0][1]
    for (t0, v0), (t1, v1) in zip(chaves, chaves[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0)
            u = u * u * (3 - 2 * u)
            return v0 + (v1 - v0) * u
    return chaves[-1][1]


# Para onde ele olha (rad; negativo = por cima do ombro direito, para trás;
# positivo = para a esquerda dele, de onde vem o caminhão).
OLHAR = [
    (5.0, 0.0), (6.6, 0.0), (7.1, -1.25), (8.4, -1.25), (8.9, 0.0),   # tenta enxergar atrás
    (16.0, 0.0), (17.6, 0.0), (17.9, -1.1), (18.6, -1.1), (18.9, 0.0),
    (19.9, 0.0), (20.2, -1.2), (20.9, -1.2), (21.2, 0.0),
    (22.0, 0.0), (22.3, 1.0), (24.0, 1.0),                            # relance para o lado
]
OLHAR_LIVRE = [(0.0, 5.0), (11.0, 16.0)]  # nesses trechos vale o olhar da prévia original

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
    act = bpy.data.actions.new(nome + " · v3")
    o.animation_data_create().action = act
    for chave, valores in info["canais"].items():
        caminho, idx = chave.split("|"); idx = int(idx)
        fc = act.fcurves.new(caminho, index=idx)
        fc.keyframe_points.add(N)
        co = []
        for k in range(N):
            t = k / FPS
            v = amostra(valores, quadro_velho(t))
            if nome == "Cabeça" and caminho == "rotation_euler" and idx == 2:
                if not any(a <= t < b for a, b in OLHAR_LIVRE):
                    v = interp(OLHAR, t)
            co += [k + 1, v]
        fc.keyframe_points.foreach_set("co", co)
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"

# ---------------------------------------------------------------- trajeto
CAMINHO = [Vector((0, 44)), Vector((0, 36)), Vector((-3.0, 30.0)), Vector((-6.2, 25.5)), HIT]
comp = [0.0]
for a, b in zip(CAMINHO, CAMINHO[1:]):
    comp.append(comp[-1] + (b - a).length)


def no_caminho(d):
    for i in range(len(CAMINHO) - 1):
        if d <= comp[i + 1]:
            u = (d - comp[i]) / (comp[i + 1] - comp[i])
            return CAMINHO[i].lerp(CAMINHO[i + 1], u)
    return CAMINHO[-1]


def raiz(t):
    if t < T_PAUSA:
        return Vector((0, 66 - 3.6 * t)), 0.0
    if t < T_JOELHOS:
        u = (t - T_PAUSA) / (T_JOELHOS - T_PAUSA)
        return Vector((0, 48 - 4 * (1 - (1 - u) ** 2))), 0.0
    if t < T_CORRE:
        return Vector((0, 44)), 0.0
    if t <= T_IMPACTO:
        u = (t - T_CORRE) / (T_IMPACTO - T_CORRE)
        u = min(1.0, u * 1.04)  # arranque rápido
        return no_caminho(comp[-1] * u), None
    return HIT, None


ant.animation_data_clear()
ant.rotation_mode = "XYZ"
ant.rotation_euler = (0, 0, 0)
ultimo_rot = 0.0
for k in range(N):
    t = k / FPS
    p, rot = raiz(t)
    if rot is None:
        p2, _ = raiz(min(t + 0.1, T_IMPACTO))
        d = p2 - p
        rot = math.atan2(d.x, -d.y) if d.length > 1e-4 else ultimo_rot
    ultimo_rot = rot
    z, tomba = 0.0, 0.0
    if t > T_IMPACTO:
        # Arremessado na direção em que o caminhão vai (−X, esquerda do quadro do P6b).
        dt = t - T_IMPACTO
        u = min(dt / 0.9, 1.0)
        p = Vector((HIT.x - 20.0 * (1 - (1 - u) ** 2), HIT.y - 1.8 * u))  # sobe por cima do capô, para o lado da câmera
        z = 2.4 * math.sin(math.pi * min(dt / 0.8, 1.0))
        tomba = -min(dt / 0.6, 1.0) * 1.57
        if t >= T_PRETO:
            z = -3.0  # fora de cena depois do preto
    ant.location = (p.x, p.y, z)
    ant.rotation_euler = (0, tomba, rot)
    ant.keyframe_insert("location", frame=k + 1)
    ant.keyframe_insert("rotation_euler", frame=k + 1)

# ---------------------------------------------------------------- caminhão
carro.animation_data_clear()
carro.scale = (1.5, 1.5, 1.7)  # porte de caminhão leve
frente = 2.15 * 1.5
x_impacto = HIT.x + frente
for t, x in [(0, 60.0), (20.8, 60.0), (T_IMPACTO, x_impacto), (25.2, -28.0), (DUR, -28.0)]:  # freia longe dos óculos
    carro.location = (x, 20.4, 0.0)
    carro.keyframe_insert("location", frame=q(t))
for fc in carro.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"

# ---------------------------------------------------------------- óculos
oculos.animation_data_clear()
# As peças dos óculos ficam deslocadas do pai (o pai ficava a 1 m abaixo do chão);
# compensa para que as chaves abaixo valham para as peças, não para o pai.
s.frame_set(1)
filhos = [c.matrix_world.translation for c in oculos.children]
desloc = sum(filhos, Vector()) / len(filhos) - oculos.matrix_world.translation
pouso = Vector((HIT.x + 0.5, HIT.y - 0.9, 0.0))
chaves = [
    (0.0, (pouso.x, pouso.y, -1.0), 0.0),
    (T_OCULOS + 0.3, (pouso.x + 0.15, pouso.y + 0.1, 0.95), 0.0),   # entram por cima do quadro
    (T_OCULOS + 0.75, (pouso.x, pouso.y, 0.02), 0.9),              # batem no asfalto
    (T_OCULOS + 0.9, (pouso.x - 0.05, pouso.y, 0.07), 1.2),        # quique
    (T_OCULOS + 1.05, (pouso.x - 0.1, pouso.y, 0.02), 1.4),
    (T_OCULOS + 1.8, (pouso.x - 0.42, pouso.y - 0.05, 0.02), 1.75),  # deslizam e param
    (DUR, (pouso.x - 0.42, pouso.y - 0.05, 0.02), 1.75),
]
oculos.rotation_mode = "XYZ"
for t, p, rz in chaves:
    oculos.location = Vector(p) - desloc
    oculos.rotation_euler = (0, 0, rz)
    oculos.keyframe_insert("location", frame=q(t))
    oculos.keyframe_insert("rotation_euler", frame=q(t))
s.frame_set(int(q(DUR)))  # onde as peças realmente param
POUSO_FINAL = sum((c.matrix_world.translation for c in oculos.children), Vector()) / len(oculos.children)
POUSO_FINAL.z = 0.02

# ---------------------------------------------------------------- luz (para Eevee)
for i in (1, 2, 3):
    luz = bpy.data.objects[f"Poste {i} · falha elétrica"].data
    luz.animation_data_clear()
    chaves = [(0, 1700), (12.0, 1700), (12.3, 200), (12.5, 1700), (13.4, 1700), (13.5, 0),
              (13.7, 1500), (14.4 + 0.2 * i, 1500), (14.5 + 0.2 * i, 0), (DUR, 0)]
    for t, e in chaves:
        luz.energy = e
        luz.keyframe_insert("energy", frame=q(t))

# ---------------------------------------------------------------- câmeras
def alvo(nome, pos=(0, 0, 0), pai=None):
    e = bpy.data.objects.new(nome, None)
    e.empty_display_size = 0.2
    s.collection.objects.link(e)
    if pai:
        e.parent = pai
    e.location = pos
    return e


def camera(nome, lente, chaves, mira, linear=False):
    cam = bpy.data.objects.new(nome, bpy.data.cameras.new(nome))
    cam.data.lens = lente
    s.collection.objects.link(cam)
    for t, p in chaves:
        cam.location = p
        cam.keyframe_insert("location", frame=q(t))
    for fc in cam.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR" if linear else "BEZIER"
    c = cam.constraints.new("TRACK_TO")
    c.target = mira
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    return cam


def tremer(cam, graus, freq):
    """Câmera na mão: a câmera real é filha de um suporte que mira, e treme por cima."""
    if not graus:
        return cam
    real = bpy.data.objects.new(cam.name + " · na mão", cam.data)
    s.collection.objects.link(real)
    real.parent = cam
    for i in range(3):
        real.keyframe_insert("rotation_euler", index=i, frame=1)
    for fc in real.animation_data.action.fcurves:
        n = fc.modifiers.new("NOISE")
        n.scale = freq
        n.strength = math.radians(graus) * (0.4 if fc.array_index == 2 else 1.0)
        n.phase = 5.1 * (fc.array_index + 1)
    cam.data = bpy.data.cameras.new(cam.name + " · suporte")
    return real


mira_peito = alvo("Mira · peito", (0, 0, 1.15), ant)
mira_rosto = alvo("Mira · rosto", (0, 0, 1.5), ant)
planos = []  # (início em s, câmera)

# P1 · corre na direção da câmera. 35mm, altura do joelho, recuando à frente dele.
c = camera("P1 · corrida", 35, [(0, (-0.35, 61.6, 0.55)), (T_PAUSA, (-0.35, 44.2, 0.62))], mira_peito, linear=True)
planos.append((0.0, tremer(c, 1.8, 3.5)))

# P2 · pausa dos óculos. 50mm, cintura para cima, na mão, recuando devagar com ele.
c = camera("P2 · óculos", 50, [(t, (-0.3, raiz(t)[0].y - 2.6, 1.45)) for t in (5.0, 5.5, 6.0, 7.0, 8.0, 9.5, T_JOELHOS)], mira_rosto)
planos.append((T_PAUSA, tremer(c, 0.9, 6.0)))

# P3 · mãos nos joelhos, postes morrem à frente dele. Atrás dele, travada, plano aberto:
# ele pequeno em primeiro plano, a rua e os três postes até o ponto de fuga.
m = alvo("Mira · P3", (0.6, 22.0, 2.2))
c = camera("P3 · apagão", 35, [(T_JOELHOS, (-1.4, 52.5, 1.7)), (T_CORRE, (-1.4, 52.5, 1.7))], m)
planos.append((T_JOELHOS, c))

# P4 · volta a correr. Lateral baixa acompanhando, ele passa da esquerda para a direita.
c = camera("P4 · fuga", 35, [(t, (raiz(t)[0].x - 5.0, raiz(t)[0].y - 0.5, 0.5)) for t in (16.0, 16.5, 17.0, 17.5, 18.0, 18.5, 19.0, 19.5)], mira_peito, linear=True)
planos.append((T_CORRE, tremer(c, 2.2, 3.0)))
T_P5 = 19.5

# P5 · chega ao cruzamento. Câmera baixa à frente, recuando; ele olha para trás e,
# no fim, de relance para a esquerda dele (direita do quadro), de onde vem o caminhão.
def frente_dele(t, dist, z):
    p, _ = raiz(t)
    p2, _ = raiz(min(t + 0.1, T_IMPACTO))
    d = (p2 - p).normalized()
    return (p.x + d.x * dist, p.y + d.y * dist, z)


c = camera("P5 · cruzamento", 35, [(t, frente_dele(t, 4.2, 0.7)) for t in (T_P5, 20.5, 21.5, T_CORTE_P5)], mira_peito)
planos.append((T_P5, tremer(c, 1.8, 3.2)))

# P6 · close 85mm do relance: o farol estoura o rosto. Quase parada.
cab = raiz(T_CORTE_P5)[0]
# Fora da faixa do caminhão, à esquerda dele e um pouco atrás: no relance ele vira
# o rosto para a câmera, e o farol chega pelo mesmo lado.
c = camera("P6 · farol", 85, [(T_CORTE_P5, (cab.x + 1.8, cab.y - 0.3, 1.55)), (T_P6B, (cab.x + 1.7, cab.y - 0.3, 1.55))], mira_rosto)
planos.append((T_CORTE_P5, tremer(c, 0.4, 9.0)))

# P6b · o impacto, em plano aberto. Do outro lado da transversal, olhando para a faixa:
# ele vem correndo na direção da câmera, o caminhão entra pela direita do quadro,
# atinge e arremessa o corpo para a esquerda. Câmera parada, um tranco no impacto.
m = alvo("Mira · impacto", (HIT.x, HIT.y, 1.0))
c = camera("P6b · impacto", 35, [(T_P6B, (HIT.x - 0.5, HIT.y - 5.6, 1.05)), (T_PRETO, (HIT.x - 0.5, HIT.y - 5.6, 1.05))], m)
P6b = tremer(c, 0.5, 5.0)
for fc in P6b.animation_data.action.fcurves:  # tranco de câmera no instante do impacto
    for t, v in [(T_IMPACTO - 0.01, 0.0), (T_IMPACTO + 0.04, 0.05 * (1 if fc.array_index != 1 else -1)), (T_IMPACTO + 0.35, 0.0)]:
        fc.keyframe_points.insert(q(t), v)
planos.append((T_P6B, P6b))

# P8 · os óculos caem na faixa. Rente ao chão, parada; as listras da faixa ao fundo.
m = alvo("Mira · óculos", tuple(POUSO_FINAL))
c = camera("P8 · queda", 50, [(T_OCULOS, (POUSO_FINAL.x + 0.9, POUSO_FINAL.y - 0.3, 0.3)), (T_P9, (POUSO_FINAL.x + 0.9, POUSO_FINAL.y - 0.3, 0.3))], m)
planos.append((T_OCULOS, c))

# P9 · macro nos óculos parados, aproximação lentíssima.
c = camera("P9 · close", 85, [(T_P9, (POUSO_FINAL.x + 0.5, POUSO_FINAL.y - 0.2, 0.2)), (DUR, (POUSO_FINAL.x + 0.4, POUSO_FINAL.y - 0.16, 0.17))], m)
planos.append((T_P9, c))

for mk in list(s.timeline_markers):
    s.timeline_markers.remove(mk)
nomes = ["01 Corrida", "02 Óculos", "03 Joelhos e apagão", "04 Fuga", "05 Cruzamento",
         "06 Farol", "06b Impacto", "08 Óculos caem", "09 Close final"]
for (t, cam), nome in zip(planos, nomes):
    mk = s.timeline_markers.new(nome, frame=int(q(t)))
    mk.camera = cam
s.timeline_markers.new("07 Preto", frame=int(q(T_PRETO)))
s.camera = planos[0][1]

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
s.render.filepath = os.path.join(AQUI, "previz_v3_24fps_")

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(AQUI, "Cena01_previz_v3.blend"), copy=False)
bpy.ops.render.render(animation=True)
print("PREVIZ V3 OK")
