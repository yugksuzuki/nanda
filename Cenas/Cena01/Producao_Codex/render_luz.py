from pathlib import Path

import bpy

root = Path(__file__).resolve().parent
scene = bpy.context.scene
scene.render.resolution_percentage = 50
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(root / "luz" / "q_")
scene.eevee.taa_render_samples = 2
scene.frame_step = 4
bpy.ops.render.render(animation=True)
