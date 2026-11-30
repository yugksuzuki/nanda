import math
import os
import random
from pathlib import Path

import bpy
from mathutils import Vector

random.seed(21)
ROOT = Path(__file__).resolve().parent
FPS = 12
FRAMES = 30 * FPS
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.eevee.taa_render_samples = 8
scene.render.resolution_x = 288
scene.render.resolution_y = 512
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.frame_end = FRAMES
scene.view_settings.view_transform = "AgX"
scene.world = bpy.data.worlds.new("Noite em São Paulo")
scene.world.use_nodes = True
world = scene.world.node_tree.nodes.get("Background")
world.inputs[0].default_value = (0.035, 0.08, 0.13, 1)
world.inputs[1].default_value = 0.22


def material(name, color, roughness=0.55, metal=0, glow=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Emission Color"].default_value = (*color, 1)
    shader.inputs["Emission Strength"].default_value = glow
    return mat


def paint(obj, name, mat):
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def box(name, xyz, dimensions, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=xyz)
    obj = paint(bpy.context.object, name, mat)
    obj.scale = dimensions
    return obj


def sphere(name, xyz, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, radius=1, location=xyz)
    obj = paint(bpy.context.object, name, mat)
    obj.scale = scale
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    return obj


def segment(name, radius, mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=1, depth=1)
    obj = paint(bpy.context.object, name, mat)
    obj.scale.x = radius
    obj.scale.y = radius
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    return obj


def place(obj, start, end):
    a, b = Vector(start), Vector(end)
    obj.location = (a + b) * 0.5
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = (b - a).to_track_quat("Z", "Y")
    obj.scale.z = (b - a).length


def point_light(name, xyz, color, energy, radius):
    data = bpy.data.lights.new(name, "POINT")
    data.color, data.energy, data.shadow_soft_size = color, energy, radius
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = xyz
    return obj


asphalt = material("Asfalto molhado", (0.028, 0.037, 0.045), 0.25, 0.19)
nodes = asphalt.node_tree.nodes
links = asphalt.node_tree.links
noise = nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 155
bump = nodes.new("ShaderNodeBump")
bump.inputs["Strength"].default_value = 0.24
bump.inputs["Distance"].default_value = 0.03
links.new(noise.outputs["Fac"], bump.inputs["Height"])
links.new(bump.outputs["Normal"], nodes.get("Principled BSDF").inputs["Normal"])
concrete = material("Concreto frio", (0.16, 0.18, 0.19))
glass = material("Vidro das lojas fechadas", (0.028, 0.061, 0.066), 0.17, 0.55)
metal = material("Caixilhos e postes", (0.046, 0.052, 0.055), 0.37, 0.65)
stone = material("Calçada portuguesa", (0.13, 0.13, 0.13), 0.64)
nodes = stone.node_tree.nodes
links = stone.node_tree.links
coord = nodes.new("ShaderNodeTexCoord")
voronoi = nodes.new("ShaderNodeTexVoronoi")
voronoi.inputs["Scale"].default_value = 17
ramp = nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.26
ramp.color_ramp.elements[0].color = (0.035, 0.04, 0.042, 1)
ramp.color_ramp.elements[1].position = 0.44
ramp.color_ramp.elements[1].color = (0.33, 0.31, 0.27, 1)
links.new(coord.outputs["Object"], voronoi.inputs["Vector"])
links.new(voronoi.outputs["Distance"], ramp.inputs["Fac"])
links.new(ramp.outputs["Color"], nodes.get("Principled BSDF").inputs["Base Color"])
paint_white = material("Pintura viária desgastada", (0.29, 0.28, 0.23), 0.72)
leaves = material("Copa da tipuana", (0.026, 0.065, 0.040))
bark = material("Tronco da tipuana", (0.070, 0.054, 0.041))
box("Rua e cruzamento", (0, 39, -0.09), (38, 126, 0.18), asphalt)
for side in (-1, 1):
    for start, end in ((-24, 15), (25, 102)):
        box("Passeio", (side * 6.8, (start + end) / 2, 0.06), (3.2, end - start, 0.12), stone)
        box("Meio-fio", (side * 5.3, (start + end) / 2, 0.085), (0.19, end - start, 0.17), concrete)
    for y in [-11, 1, 11, 29, 39, 49, 59, 69, 79, 89]:
        height = random.uniform(6, 14)
        width = random.uniform(7.1, 9.5)
        x = side * 12.6
        box("Edifício residencial", (x, y, height / 2), (7.6, width, height), concrete)
        for floor in range(1, int(height // 2.4) + 1):
            z = (floor - 1) * 2.4 + 1.38
            box("Fachada envidraçada", (side * 8.77, y, z), (0.08, width - 0.43, 1.75), glass)
            for mullion in range(-3, 4):
                box("Caixilho", (side * 8.70, y + mullion * (width - 0.55) / 7.0, z),
                    (0.15, 0.065, 1.82), metal)
    for y in (-5, 7, 30, 44, 58, 72, 86):
        x = side * 6.8
        trunk = segment("Tipuana", 0.23, bark)
        place(trunk, (x, y, 0.1), (x - side * 0.55, y + 0.4, 5.7))
        for j in range(5):
            tx, ty = x + random.uniform(-2.4, 1.7), y + random.uniform(-2.7, 2.7)
            canopy = (tx, ty, random.uniform(5.8, 8.0))
            branch = segment("Galho", random.uniform(0.06, 0.13), bark)
            place(branch, (x - side * 0.3, y + 0.25, 3.8), canopy)
            sphere("Copa", canopy, (2.25, 2.1, random.uniform(0.95, 1.65)), leaves)
for y in range(-18, 98, 5):
    if not 14 < y < 25:
        box("Faixa central", (0, y, 0.006), (0.12, 2.1, 0.012), paint_white)

for i, y in enumerate((53, 39, 27)):
    x = 5.65
    post = segment("Poste", 0.068, metal)
    place(post, (x, y, 0.1), (x, y, 6.2))
    arm = segment("Braço do poste", 0.055, metal)
    place(arm, (x, y, 5.92), (x - 1.35, y, 6.23))
    fixture = material(f"Sódio {i+1}", (1, 0.48, 0.11), 0.33, 0, 5)
    box("Lâmpada de sódio", (x - 1.37, y, 6.18), (0.43, 0.26, 0.11), fixture)
    lamp = point_light(f"Poste {i+1} · falha elétrica", (x - 1.37, y, 5.91), (1, 0.48, 0.14), 1700, 0.34)
    emission = fixture.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"]
    cutoff = (9.1, 9.94, 10.91)[i]
    for offset, intensity in ((-0.12, 1), (0, 0.08), (0.11, 0.85), (0.24, 0), (0.35, 0.3), (0.49, 0)):
        frame = round((cutoff + offset) * FPS) + 1
        lamp.data.energy = 1700 * intensity
        lamp.data.keyframe_insert("energy", frame=frame)
        emission.default_value = 5 * intensity
        emission.keyframe_insert("default_value", frame=frame)

moon = bpy.data.lights.new("Luz fria difusa", "SUN")
moon.energy, moon.color, moon.angle = 0.68, (0.32, 0.61, 0.85), 0.24
moon_obj = bpy.data.objects.new("Lua", moon)
scene.collection.objects.link(moon_obj)
moon_obj.rotation_euler = (0.56, -0.53, -0.27)
headlight = point_light("Farol fora de quadro", (6.3, 18.4, 0.85), (0.86, 0.93, 1), 0, 0.31)
for second, energy in ((0,0), (21.1,0), (22,380), (23.1,1900), (23.5,9600), (23.7,0), (30,0)):
    headlight.data.energy = energy
    headlight.data.keyframe_insert("energy", frame=round(second * FPS) + 1)

sweater = material("Gola alta marfim", (0.73, 0.68, 0.58), 0.82)
trousers = material("Alfaiataria preta", (0.029, 0.031, 0.036), 0.84)
skin = material("Pele · bloqueio", (0.43, 0.245, 0.157), 0.56)
hair = material("Cabelo grisalho", (0.19, 0.19, 0.18), 0.82)
frames_mat = material("Acetato preto", (0.024, 0.024, 0.026), 0.22, 0.12)

actor = bpy.data.objects.new("Antônio · bloqueio", None)
scene.collection.objects.link(actor)
torso = sphere("Tronco", (0, 0, 1.25), (0.247, 0.133, 0.33), sweater)
hips = sphere("Quadril", (0, 0, 0.96), (0.202, 0.12, 0.17), trousers)
neck = sphere("Gola alta", (0, 0, 1.53), (0.087, 0.077, 0.083), sweater)
head = bpy.data.objects.new("Cabeça", None)
scene.collection.objects.link(head)
head.parent = actor
face = sphere("Rosto provisório", (0, 0, 0.073), (0.091, 0.106, 0.139), skin)
scalp = sphere("Cabelo", (0, 0.016, 0.147), (0.094, 0.1, 0.067), hair)
nose = sphere("Nariz", (0, -0.100, 0.075), (0.022, 0.034, 0.027), skin)
for obj in (torso, hips, neck):
    obj.parent = actor
for obj in (face, scalp, nose):
    obj.parent = head


def glasses(name, parent, center, scale=1):
    group = bpy.data.objects.new(name, None)
    scene.collection.objects.link(group)
    group.parent = parent
    group.location = center
    group.scale = (scale,) * 3
    for side in (-1, 1):
        x = side * 0.046
        for z in (-0.022, 0.022):
            box("Aro horizontal", (x, 0, z), (0.079, 0.011, 0.008), frames_mat).parent = group
        for edge in (-0.039, 0.039):
            box("Aro vertical", (x + edge, 0, 0), (0.008, 0.011, 0.045), frames_mat).parent = group
        box("Haste", (side * 0.088, 0.058, 0.01), (0.008, 0.12, 0.009), frames_mat).parent = group
    box("Ponte", (0, 0, 0.011), (0.023, 0.010, 0.008), frames_mat).parent = group
    return group


face_glasses = glasses("Óculos no rosto", head, (0, -0.107, 0.102))
prop = glasses("Óculos · queda", None, (2.45, 20.0, -1))
limbs = {}
for side in (-1, 1):
    for label, rad, mat in (("coxa", .087, trousers), ("canela", .06, trousers),
                             ("braço", .056, sweater), ("antebraço", .048, sweater)):
        obj = segment(f"{label} {side}", rad, mat)
        obj.parent = actor
        limbs[side, label] = obj
    for label, scale, mat in (("mão", (.042, .050, .038), skin), ("sapato", (.057, .115, .050), trousers)):
        obj = sphere(f"{label} {side}", (0, 0, 0), scale, mat)
        obj.parent = actor
        limbs[side, label] = obj

cam_data = bpy.data.cameras.new("Câmera contínua")
cam = bpy.data.objects.new("Câmera contínua", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam_data.sensor_fit = "HORIZONTAL"
cam_data.sensor_width = 25.0
cam_data.clip_end = 180
cam_data.clip_start = 0.02

beats = [
    (0, (0, 50, 0), (-0.56, 44.8, 1.29), (0, 51.6, 1.62), 25),
    (4.8, (0, 32, 0), (-0.6, 27.6, 1.29), (0, 33.3, 1.45), 25),
    (6.3, (0, 30.2, 0), (-1.65, 26.55, 1.2), (0, 31.4, 1.27), 29),
    (9.0, (0, 30.2, 0), (-2.5, 25.1, 1.0), (0, 33, 1.70), 23),
    (11.7, (0, 30.2, 0), (-2.1, 25.3, 1.03), (0, 32.1, 1.53), 24),
    (14.0, (0.45, 25, 0), (-1.52, 20.9, 0.74), (0.55, 26.4, 1.42), 22),
    (17.9, (2.43, 20.1, 0), (-0.05, 16.6, 0.90), (2.48, 21.15, 1.39), 25),
    (20.9, (2.43, 20.1, 0), (0.95, 17.44, 1.42), (2.40, 20.3, 1.55), 34),
    (23.45, (2.43, 20.1, 0), (1.84, 18.48, 1.52), (2.44, 20.12, 1.68), 45),
    (24.0, (2.43, 20.1, 0), (1.92, 18.72, 0.34), (2.48, 19.82, 0.06), 27),
    (26.3, (2.43, 20.1, 0), (2.0, 19.10, 0.12), (2.55, 19.75, 0.045), 34),
    (30.0, (2.43, 20.1, 0), (2.13, 19.28, 0.095), (2.55, 19.76, 0.045), 39),
]


def interp(t, table):
    for current, following in zip(table, table[1:]):
        if t <= following[0]:
            amount = (t-current[0])/(following[0]-current[0])
            return tuple(Vector(a).lerp(Vector(b), amount) if isinstance(a, tuple)
                         else a+(b-a)*amount for a,b in zip(current[1:], following[1:]))
    return table[-1][1:]


def ease(a,b,t):
    f = min(1, max(0, (t-a)/(b-a)))
    return f*f*(3-2*f)


def key(obj, frame):
    for attr in ("location", "rotation_quaternion" if obj.rotation_mode == "QUATERNION" else "rotation_euler", "scale"):
        obj.keyframe_insert(attr, frame=frame)


for frame in range(1, FRAMES+1):
    t = (frame-1) / FPS
    pos, view, target, lens = interp(t, beats)
    intensity = (1-ease(4.4,6.2,t)) + ease(11.65,12.5,t)*(1-ease(16.8,17.9,t))
    bend = ease(4.85,6.25,t)*(1-ease(9.2,11.5,t))
    gait = 2*math.pi*(1.8*t)
    bob = 0.039*intensity*math.cos(2*gait)+0.025*bend*math.sin(t*6)
    actor.location = pos if t<23.59 else (2.43,20.1,-3)
    actor.rotation_euler.z = (0.17*ease(13,15.5,t) + 0.33*ease(16.1,17.7,t)
                              - 0.22*ease(21.7,23,t))
    torso.location = (0, -.20*bend, 1.24-.26*bend+bob)
    torso.rotation_euler.x = -0.80*bend-0.16*intensity
    hips.location.z = 0.94-0.10*bend+bob
    neck.location = (0, -.36*bend, 1.52-.30*bend+bob)
    head.location = (0, -.40*bend, 1.55-.32*bend+bob)
    head.rotation_euler = (-.28*bend + .30*ease(9.0,10.2,t)*(1-ease(11.2,12.2,t)), 0,
                           -.69*ease(1.25,1.95,t)*(1-ease(2.2,3.1,t))
                           -.77*ease(18.05,19.35,t)*(1-ease(21.65,22.7,t))
                           + .60*ease(21.65,22.9,t))
    for side in (-1, 1):
        cycle = math.sin(gait + (math.pi if side>0 else 0))
        hip = (side*.112, 0, hips.location.z)
        knee = (side*.116, -.254*cycle*intensity-.18*bend, .50-.066*bend)
        foot = (side*.12, -.39*cycle*intensity + .13*bend, .057+.22*max(0, -cycle)*intensity)
        shoulder = (side*.205, -.29*bend, 1.43-.25*bend+bob)
        elbow = (side*.24, .12*cycle*intensity-.25*bend, 1.15-.35*bend)
        hand = Vector((side*.24, .26*cycle*intensity-.16-.024*bend, 1.02-.58*bend+.11*intensity))
        if side == 1:
            touch = ease(1.6,2.1,t)*(1-ease(2.5,3.2,t))
            hand = hand.lerp(Vector((.10,-.16,1.65+bob)),touch)
        for label, p1, p2 in (("coxa",hip,knee),("canela",knee,foot),("braço",shoulder,elbow),("antebraço",elbow,hand)):
            place(limbs[side,label],p1,p2)
        limbs[side,"mão"].location = hand
        limbs[side,"sapato"].location = Vector(foot) + Vector((0,-.05,0))
    for obj in (actor, torso, hips, neck, head, *limbs.values()):
        key(obj,frame)
    drop = max(0, t-24.10)
    z = -1 if t<24.10 else max(0.025, 1.21-5.3*drop*drop)
    slide = ease(24.48,25.32,t)
    prop.location = (2.49+.065*slide,19.95-.19*slide,z)
    prop.rotation_euler = (1.35*(1-ease(24.1,24.58,t)), .53*(1-ease(24.1,24.58,t)), -.62+.2*slide)
    key(prop,frame)
    cam.location = Vector(view) + Vector((.018*math.sin(t*8),.01*math.sin(t*5),.018*intensity*math.sin(gait)))
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector(target)-cam.location).to_track_quat("-Z","Y")
    cam.data.lens = lens
    key(cam,frame)
    cam.data.keyframe_insert("lens",frame=frame)

for obj in (actor, torso, hips, neck, head, *limbs.values(), prop, cam, cam.data):
    for curve in obj.animation_data.action.fcurves:
        for point in curve.keyframe_points:
            point.interpolation = "LINEAR"
for t, label in ((0,"01 Corrida"),(5,"02 Respiração"),(9,"03 Apagão"),(12,"04 Travessia"),
                 (18,"05 Pausa e buzina"),(22,"06 Farol"),(23.6,"07 Impacto fora de quadro"),
                 (24.1,"08 Queda dos óculos"),(26,"09 Close final")):
    scene.timeline_markers.new(label, frame=round(t*FPS)+1)

scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/"Zona_Invisivel_Cena_1_previa.blend"))
if os.getenv("ZONA_TEST"):
    scene.frame_set(37)
    scene.render.filepath = str(ROOT/"previa_teste.png")
    bpy.ops.render.render(write_still=True)
