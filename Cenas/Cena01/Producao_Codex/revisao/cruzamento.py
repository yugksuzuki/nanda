from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(ROOT.parent / "Zona_Invisivel_Cena_1_previa.blend"))
scene = bpy.context.scene
FPS = 24
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = 168
scene.render.resolution_x = 432
scene.render.resolution_y = 768
scene.render.resolution_percentage = 100
scene.timeline_markers.clear()


def surface(name, color, roughness, metallic=0, emission=0):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Emission Color"].default_value = (*color, 1)
    shader.inputs["Emission Strength"].default_value = emission
    return material


def block(name, center, dimensions, material, bevel=0, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    obj = bpy.context.object
    obj.name = name
    obj.parent = parent
    obj.location = center
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    if bevel:
        modifier = obj.modifiers.new("Arredondamento", "BEVEL")
        modifier.width = bevel
        modifier.segments = 3
        obj.modifiers.new("Normais", "WEIGHTED_NORMAL")
    return obj


scene.frame_set(200)
for obj in scene.objects:
    if obj.type == "LIGHT" and obj.name.startswith("Poste"):
        obj.data.animation_data_clear()
        obj.data.energy = 0
for mat in bpy.data.materials:
    if mat.name.startswith("Sódio"):
        mat.node_tree.animation_data_clear()
        mat.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"].default_value = 0

road = bpy.data.materials["Asfalto molhado"]
concrete = bpy.data.materials["Concreto frio"]
marking = bpy.data.materials["Pintura viária desgastada"]
block("Transversal · via de onde vem o carro", (32,20,-.091), (60,10,.18), road)
for side in (-1,1):
    block("Meio-fio · transversal", (32,20+5*side,.045), (46,.20,.10), concrete)
    block("Passeio · transversal", (32,20+6.35*side,.052), (46,2.70,.11), concrete)
    for x in range(19,56,9):
        h = 5 + (x%4)
        block("Quarteirão da transversal", (x,20+9.2*side,h/2), (7.8,4.2,h), concrete)
for y in (16.25,17.45,18.65,19.85,21.05,22.25,23.45):
    block("Faixa de pedestres · encontro das vias", (6.8,y,.004), (2.45,.48,.009), marking)

actor = bpy.data.objects["Antônio · bloqueio"]
actor.animation_data_clear()
for obj in actor.children_recursive:
    obj.animation_data_clear()
actor.rotation_euler.z = 0.7
for t, x, y in ((0,-.85,25.0),(2.7,-.25,23.35),(4.3,2.43,20.55),(5.8,2.43,20.55)):
    actor.location = (x,y,0)
    actor.keyframe_insert("location",frame=round(t*FPS)+1)
bpy.data.objects["Óculos · queda"].hide_render = True
main_headlight = bpy.data.objects["Farol fora de quadro"]
main_headlight.data.animation_data_clear()
main_headlight.data.energy = 0

shell = surface("Lataria · grafite", (.11,.14,.16), .24, .7)
windows = surface("Vidro · para-brisa", (.035,.065,.085), .12, .44)
rubber = surface("Pneus", (.023,.024,.025), .87)
alloy = surface("Rodas · alumínio", (.2,.2,.22), .31, .7)
lamp_glass = surface("Faróis · lentes", (.91,.94,1), .20, 0, 6.5)
tail_glass = surface("Lanternas · vermelho", (.38,.012,.01), .22, 0, .7)

car = bpy.data.objects.new("Carro · trajetória na transversal", None)
scene.collection.objects.link(car)
block("Carroceria", (0,0,.63), (4.27,1.77,.58), shell, .21, car)
block("Cabine", (-.10,0,1.02), (2.36,1.56,.64), windows, .28, car)
block("Teto", (.04,0,1.34), (1.83,1.45,.12), shell, .05, car)
block("Grade", (-2.136,0,.61), (.05,1.18,.17), windows, .024, car)
for s in (-1,1):
    block("Farol", (-2.14,s*.64,.79), (.055,.36,.14), lamp_glass, .04, car)
    block("Lanterna", (2.15,s*.64,.75), (.05,.33,.12), tail_glass, .03, car)
    data = bpy.data.lights.new("Facho do farol", "SPOT")
    data.energy = 330
    data.color = (.84,.90,1)
    data.spot_size = .84
    data.spot_blend = .62
    data.shadow_soft_size = .08
    obj = bpy.data.objects.new("Facho do farol",data)
    scene.collection.objects.link(obj)
    obj.parent = car
    obj.location = (-2.22,s*.63,.76)
    obj.rotation_euler = Vector((-1,0,-.095)).to_track_quat("-Z","Y").to_euler()
    for x in (-1.36,1.35):
        for width,radius,mat,offset,name in ((.23,.35,rubber,0,"Pneu"),(.025,.20,alloy,.121,"Roda")):
            bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=radius,depth=width,
                                               rotation=(1.570796,0,0))
            wheel = bpy.context.object
            wheel.name = name
            wheel.parent = car
            wheel.location = (x,s*(.83+offset),.35)
            wheel.data.materials.append(mat)

# The vehicle remains in one lane of the perpendicular street up to the crossing.
for second, x in ((0,34),(1.6,27.5),(3.1,18),(4.45,8.9),(5.4,3.6),(6.55,-2.9)):
    car.location = (x,20.32,0)
    car.keyframe_insert("location",frame=round(second*FPS)+1)
for fc in car.animation_data.action.fcurves:
    for key in fc.keyframe_points:
        key.interpolation = "LINEAR"

cam = scene.camera
cam.animation_data_clear()
cam.data.animation_data_clear()
for t, loc, aim, lens in (
        (0,(-4.5,10.2,1.36),(4.25,23,1.25),17),
        (2.5,(-3.3,11.3,1.22),(4.75,22.7,1.2),16),
        (4.5,(-1.75,13.9,1.22),(5.2,21.9,1.11),16),
        (6.75,(.55,16.2,1.06),(3.7,20.3,1.4),23)):
    frame = round(t*FPS)+1
    cam.location = loc
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector(aim)-cam.location).to_track_quat("-Z","Y")
    cam.keyframe_insert("location",frame=frame)
    cam.keyframe_insert("rotation_quaternion",frame=frame)
    cam.data.lens = lens
    cam.data.keyframe_insert("lens",frame=frame)

for t,text in ((0,"Transversal visível à direita"),(1.6,"Faróis na transversal"),
               (3.1,"Carro sai de trás da esquina"),(4.45,"Antônio chega à faixa"),
               (5.4,"Carro e pedestre na mesma trajetória")):
    scene.timeline_markers.new(text,frame=round(t*FPS)+1)
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/"CruZamento_previa.blend"))
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.color_type = "MATERIAL"
scene.display.shading.show_shadows = True
scene.display.shading.show_cavity = True
scene.display.render_aa = "FXAA"
scene.render.resolution_percentage = 50
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(ROOT / "cruzamento_quadros" / "q_")
scene.frame_step = 4
bpy.ops.render.render(animation=True)
