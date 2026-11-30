import math
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(ROOT / "CruZamento_previa.blend"))
scene = bpy.context.scene
FPS = 24
scene.frame_start = 1
scene.frame_end = 180
scene.render.fps = FPS
scene.timeline_markers.clear()


def box(name, center, scale, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    ob = bpy.context.object
    ob.name = name
    ob.scale = scale
    ob.data.materials.append(mat)
    return ob


street = bpy.data.materials["Asfalto molhado"]
concrete = bpy.data.materials["Concreto frio"]
paint = bpy.data.materials["Pintura viária desgastada"]
paint.diffuse_color = (0.77, 0.76, 0.69, 1)
for ob in tuple(scene.objects):
    if ob.name.startswith("Faixa de pedestres"):
        bpy.data.objects.remove(ob, do_unlink=True)
box("Continuação da transversal a oeste", (-26, 20, -.091), (42, 9.98, .18), street)
for direction in (-1, 1):
    box("Meio-fio do outro lado da faixa", (-28,20+direction*5,.055), (38,.16,.11), concrete)
for j in range(8):
    box("Faixa de pedestres · marcas no asfalto",
        (-6.84,15.75+1.145*j,.005), (2.85,.54,.010), paint)

actor = bpy.data.objects["Antônio · bloqueio"]
car = bpy.data.objects["Carro · trajetória na transversal"]
actor.animation_data_clear()
car.animation_data_clear()
scene.frame_set(1)
actor_path = (
    (0.0,-7.17,10.82), (1.25,-7.02,12.35), (2.55,-6.93,14.85),
    (3.55,-6.87,17.06), (4.75,-6.78,19.69), (5.17,-6.72,20.36),
    (7.5,-6.72,20.36),
)
car_path = ((0,30), (1.2,25.3), (2.45,17.9), (3.68,10.2),
            (4.70,3.95), (5.60,-1.35), (6.63,-4.52), (7.5,-4.62))
children = {ob.name: ob for ob in actor.children_recursive}


def velocity(t, channel, path):
    for a, b in zip(path, path[1:]):
        if a[0] <= t < b[0]:
            return (b[channel] - a[channel]) / (b[0] - a[0])
    return 0.0


def interpolate(t, path):
    for a, b in zip(path, path[1:]):
        if t <= b[0]:
            alpha = max(0., (t-a[0])/(b[0]-a[0]))
            return tuple(x + (y-x)*alpha for x,y in zip(a[1:],b[1:]))
    return path[-1][1:]


def member(name, start, end, frame):
    obj = children[name]
    start,end = Vector(start), Vector(end)
    obj.location = (start+end)*.5
    obj.scale.z = (end-start).length
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = (end-start).to_track_quat("Z","Y")
    obj.keyframe_insert("location", frame=frame)
    obj.keyframe_insert("rotation_quaternion", frame=frame)
    obj.keyframe_insert("scale", frame=frame)


def key_pos(obj, pos, frame):
    obj.location = pos
    obj.keyframe_insert("location",frame=frame)


for frame in range(1,181):
    t = (frame-1)/FPS
    x,y = interpolate(t,actor_path)
    pace = min(1., max(0., velocity(t,2,actor_path)/2.1))
    step = 2*math.pi*(1.55*t)
    bob = .025*pace*math.cos(step*2)
    ground = .12 if y<15 else 0
    key_pos(actor,(x,y,ground),frame)
    actor.rotation_euler.z = math.pi - .09
    actor.keyframe_insert("rotation_euler",frame=frame)
    head = children["Cabeça"]
    key_pos(head,(0,-.015,1.54+bob),frame)
    head.rotation_euler = (.05,0,-1.01*min(1,max(0,(t-5.02)/.7)))
    head.keyframe_insert("rotation_euler",frame=frame)
    key_pos(children["Tronco"],(0,-.02,1.24+bob),frame)
    key_pos(children["Quadril"],(0,0,.95+bob),frame)
    key_pos(children["Gola alta"],(0,-.02,1.50+bob),frame)
    for side in (-1,1):
        stride = pace*math.sin(step+(math.pi if side>0 else 0))
        hip = (side*.108,0,.95+bob)
        knee = (side*.118,-.23*stride,.48)
        ankle = (side*.121,-.34*stride,.053+.15*max(0,-stride))
        shoulder = (side*.21,-.015,1.42+bob)
        elbow = (side*.23,.082*stride,1.13+bob)
        hand = (side*.24,.215*stride-.11,.96+bob)
        member(f"coxa {side}",hip,knee,frame)
        member(f"canela {side}",knee,ankle,frame)
        member(f"braço {side}",shoulder,elbow,frame)
        member(f"antebraço {side}",elbow,hand,frame)
        key_pos(children[f"sapato {side}"],Vector(ankle)+Vector((0,-.045,0)),frame)
        key_pos(children[f"mão {side}"],hand,frame)
    car_x, = interpolate(t,car_path)
    key_pos(car,(car_x,20.36,0),frame)
for ob in (actor, *actor.children_recursive, car):
    if ob.animation_data and ob.animation_data.action:
        for fc in ob.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"

cam = scene.camera
cam.animation_data_clear()
cam.data.animation_data_clear()
for t, xyz, target, lens in (
        (0,(-7.96,7.11,1.74),(-4.48,16.25,1.30),18),
        (2.45,(-8.11,10.35,1.74),(-3.55,19.01,1.17),17),
        (4.7,(-8.23,13.65,1.68),(-4.16,20.35,1.12),17),
        (6.22,(-9.12,16.55,1.58),(-5.06,20.36,1.12),18),
        (7.5,(-9.18,16.61,1.58),(-5.06,20.36,1.11),18)):
    frame = round(t*FPS)+1
    cam.location = xyz
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector(target)-cam.location).to_track_quat("-Z","Y")
    cam.data.lens = lens
    cam.keyframe_insert("location",frame=frame)
    cam.keyframe_insert("rotation_quaternion",frame=frame)
    cam.data.keyframe_insert("lens",frame=frame)
for t, marker in ((0,"Percorre a calçada"),(2.55,"Desce o meio-fio"),
                  (4.75,"Chega ao centro da faixa"),(5.52,"Vira para o carro"),
                  (6.63,"Clarão e impacto fora de quadro")):
    scene.timeline_markers.new(marker,frame=round(t*FPS)+1)
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/"Travessia_na_faixa.blend"))

scene.render.engine = "BLENDER_WORKBENCH"
scene.render.resolution_percentage = 50
scene.display.render_aa = "FXAA"
scene.display.shading.show_shadows = True
scene.display.shading.show_cavity = True
scene.display.shading.color_type = "MATERIAL"
scene.view_settings.view_transform = "Standard"
scene.view_settings.exposure = 0.8
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(ROOT/"faixa_frames"/"q_")
scene.frame_step = 4
bpy.ops.render.render(animation=True)
