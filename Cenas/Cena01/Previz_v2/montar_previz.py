"""Zona Invisível · Cena 1 · prévia v2 (câmeras por plano).

Abre a prévia original, mantém rua, luz e a atuação do boneco, e troca a
câmera contínua por uma câmera por plano, ligada aos marcadores do roteiro.
Salva Cena01_previz_v2.blend e renderiza previz_v2_12fps.mp4 (Workbench).

Uso:
  blender -b ../Producao_Codex/Zona_Invisivel_Cena_1_previa.blend --python montar_previz.py
"""
import bpy
import math
import os
from mathutils import Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
s = bpy.context.scene
ant = bpy.data.objects["Antônio · bloqueio"]

# A câmera antiga orbitava em volta dele: fica no arquivo, mas fora de uso.
velha = bpy.data.objects["Câmera contínua"]
velha.hide_render = True


def alvo(nome, pos=(0, 0, 0), pai=None):
    e = bpy.data.objects.new(nome, None)
    e.empty_display_size = 0.2
    s.collection.objects.link(e)
    if pai:
        e.parent = pai
    e.location = pos
    return e


def camera(nome, lente, chaves, mira):
    """chaves: [(quadro, (x, y, z)), ...]. A tremida entra depois, em tremer()."""
    dados = bpy.data.cameras.new(nome)
    dados.lens = lente
    dados.sensor_width = 36
    cam = bpy.data.objects.new(nome, dados)
    s.collection.objects.link(cam)
    for q, p in chaves:
        cam.location = p
        cam.keyframe_insert("location", frame=q)
    for fc in cam.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = "BEZIER"
            k.easing = "EASE_IN_OUT"
    c = cam.constraints.new("TRACK_TO")
    c.target = mira
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    return cam


def tremer(cam, graus, freq):
    """Coloca a câmera num 'suporte' que segue a mira e treme a câmera por cima."""
    if not graus:
        return cam
    cam.rotation_mode = "XYZ"
    filho_dados = cam.data
    suporte = cam
    tremida = bpy.data.objects.new(cam.name + " · na mão", filho_dados)
    s.collection.objects.link(tremida)
    tremida.parent = suporte
    tremida.location = (0, 0, 0)
    tremida.rotation_euler = (0, 0, 0)
    for i in range(3):
        tremida.keyframe_insert("rotation_euler", index=i, frame=1)
    for fc in tremida.animation_data.action.fcurves:
        n = fc.modifiers.new("NOISE")
        n.scale = freq
        n.strength = math.radians(graus) * (0.4 if fc.array_index == 2 else 1.0)
        n.phase = 5.1 * (fc.array_index + 1)
    suporte.data = bpy.data.cameras.new(cam.name + " · suporte")
    suporte.hide_render = True
    return tremida


# Mira que acompanha o Antônio (peito) e mira no rosto.
mira_peito = alvo("Mira · peito", (0, 0, 1.15), ant)
mira_rosto = alvo("Mira · rosto", (0, 0, 1.52), ant)

planos = {}

# P1 · corre na direção da câmera, olha para trás. 35mm, altura do joelho,
# câmera recuando à frente dele e deixando ele ganhar terreno. Sem órbita.
c = camera("P1 · corrida", 35, [(1, (-0.35, 45.4, 0.55)), (61, (-0.35, 28.6, 0.62))], mira_peito)
for fc in c.animation_data.action.fcurves:  # recua no mesmo ritmo dele
    for k in fc.keyframe_points:
        k.interpolation = "LINEAR"
planos["01 Corrida"] = tremer(c, 1.6, 4.0)

# P2 · para, mãos nos joelhos. 50mm, altura dos olhos dele curvado, parada.
m = alvo("Mira · P2", (0, 30.2, 1.0))
c = camera("P2 · respiração", 50, [(61, (-0.9, 25.6, 1.25)), (109, (-0.9, 25.75, 1.25))], m)
planos["02 Respiração"] = tremer(c, 0.35, 10.0)

# P3 · postes falham. Plano aberto parado, ele pequeno, postes à direita.
m = alvo("Mira · P3", (0.6, 34.0, 3.2))
c = camera("P3 · apagão", 35, [(109, (-2.6, 13.5, 1.6)), (145, (-2.6, 13.5, 1.6))], m)
planos["03 Apagão"] = c

# P4 · volta a correr. Lateral baixa, panorâmica seguindo da esquerda para a direita.
c = camera("P4 · travessia", 35, [(145, (-4.9, 24.5, 0.5)), (217, (-4.6, 21.5, 0.5))], mira_peito)
planos["04 Travessia"] = tremer(c, 2.0, 3.5)

# P5 · para no meio da pista e olha para trás. 50mm na altura dos olhos,
# aproximação lenta. O farol entra pela direita do quadro.
frente = Vector((math.sin(0.5), -math.cos(0.5), 0))  # direção em que ele está virado
cabeca = Vector((2.4, 20.1, 1.5))
m = alvo("Mira · P5", tuple(cabeca))
p0 = cabeca + frente * 4.6
p1 = cabeca + frente * 3.0
c = camera("P5 · buzina", 50, [(217, (p0.x, p0.y, 1.5)), (265, (p1.x, p1.y, 1.5))], m)
planos["05 Pausa e buzina"] = tremer(c, 0.5, 8.0)

# P6 · close 85mm, o farol estoura no rosto. Quase parada.
lado = Vector((frente.y, -frente.x, 0))  # lado direito do quadro
p0 = cabeca + frente * 1.7 + lado * 0.25
c = camera("P6 · farol", 85, [(265, (p0.x, p0.y, 1.55)), (290, (p0.x, p0.y, 1.55))], m)
planos["06 Farol"] = tremer(c, 0.3, 10.0)

# P7 · preto: a câmera do P6 aponta para o nada; o preto entra na montagem.
planos["07 Impacto fora de quadro"] = planos["06 Farol"]

# P8 · óculos caem. Câmera rente ao chão, parada.
m = alvo("Mira · óculos", (2.55, 19.9, 0.02))
c = camera("P8 · queda", 50, [(290, (2.55 - 0.35, 19.9 - 1.3, 0.09)), (313, (2.55 - 0.35, 19.9 - 1.3, 0.09))], m)
planos["08 Queda dos óculos"] = c

# P9 · macro nos óculos, aproximação lentíssima.
c = camera("P9 · close", 85, [(313, (2.55 - 0.2, 19.9 - 0.75, 0.06)), (360, (2.55 - 0.16, 19.9 - 0.6, 0.055))], m)
planos["09 Close final"] = c

for mk in s.timeline_markers:
    if mk.name in planos:
        mk.camera = planos[mk.name]
s.camera = planos["01 Corrida"]

# Render de prévia: Workbench, rápido e legível para servir de referência.
s.render.engine = "BLENDER_WORKBENCH"
sh = s.display.shading
sh.light = "STUDIO"
sh.color_type = "MATERIAL"
sh.show_shadows = True
sh.show_cavity = True
s.render.resolution_x, s.render.resolution_y = 720, 1280
s.render.resolution_percentage = 100
s.render.fps = 12
s.frame_start, s.frame_end = 1, 360
s.render.image_settings.file_format = "FFMPEG"
s.render.ffmpeg.format = "MPEG4"
s.render.ffmpeg.codec = "H264"
s.render.ffmpeg.constant_rate_factor = "HIGH"
s.render.filepath = os.path.join(AQUI, "previz_v2_12fps_")

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(AQUI, "Cena01_previz_v2.blend"), copy=False)
bpy.ops.render.render(animation=True)
print("PREVIZ OK")
