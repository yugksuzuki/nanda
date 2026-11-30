from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 408
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
editor = scene.sequence_editor_create()
strips = editor.sequences
plate = strips.new_movie("Tomada original", str(ROOT/"reflexo.mp4"), 1, 1)
plate.blend_type = "REPLACE"


def pane(folder_name, channel, start, stop, name, envelope):
    folder = ROOT / "vfx" / folder_name
    frames = [folder / f"{i:04d}.png" for i in range(start, stop)]
    if not all(path.is_file() for path in frames):
        raise FileNotFoundError(folder)
    strip = strips.new_image(name, str(frames[0]), channel, start)
    for path in frames[1:]:
        strip.elements.append(path.name)
    strip.frame_final_duration = len(frames)
    strip.blend_type = "ALPHA_OVER"
    for frame, alpha in envelope:
        strip.blend_alpha = alpha
        strip.keyframe_insert(data_path="blend_alpha", frame=frame)
    return strip


pane("reflexo_com_oculos", 2, 87, 222, "Reflexo independente com a armação",
     ((87,0),(92,1),(208,1),(221,0)))
pane("vidro_vazio", 3, 195, 326, "Vitrine vazia durante a ausência",
     ((195,0),(207,1),(319,1),(325,0)))
scene.render.use_sequencer = True

for frame, label in (
        (121,"Antônio sem óculos. Reflexo com óculos."),
        (195,"Reflexo se apaga enquanto Antônio esfrega os olhos."),
        (319,"A armação volta ao rosto e o reflexo reaparece.")):
    scene.timeline_markers.new(label,frame=frame)

scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "PERC_LOSSLESS"
scene.render.ffmpeg.audio_codec = "NONE"
scene.render.filepath = str(ROOT/"Vitrine_composta")
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/"Vitrine_composicao.blend"))
bpy.ops.render.render(animation=True)
