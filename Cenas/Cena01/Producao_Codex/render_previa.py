from pathlib import Path

import bpy

root = Path(__file__).resolve().parent
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.render.resolution_percentage = 75
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(root / "quadros" / "q_")
scene.display.render_aa = "FXAA"
shade = scene.display.shading
shade.light = "STUDIO"
shade.color_type = "MATERIAL"
shade.background_type = "WORLD"
shade.show_shadows = True
shade.show_cavity = True
shade.cavity_type = "WORLD"
scene.frame_step = 2
bpy.ops.render.render(animation=True)
