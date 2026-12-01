"""Exporta, quadro a quadro, a animação local do boneco da prévia original (12 fps)
para atuacao_previa.json. Uso:
  blender -b ../Producao_Codex/Zona_Invisivel_Cena_1_previa.blend --python exportar_atuacao.py
"""
import bpy, json, os

ant = bpy.data.objects["Antônio · bloqueio"]


def descendentes(o):
    for c in o.children:
        yield c
        yield from descendentes(c)


dados = {}
for o in descendentes(ant):
    ad = o.animation_data
    if not (ad and ad.action):
        continue
    canais = {}
    for fc in ad.action.fcurves:
        canais[f"{fc.data_path}|{fc.array_index}"] = [fc.evaluate(f) for f in range(1, 361)]
    dados[o.name] = {"parent": o.parent.name, "rotation_mode": o.rotation_mode, "canais": canais}

saida = os.path.join(os.path.dirname(os.path.abspath(__file__)), "atuacao_previa.json")
with open(saida, "w", encoding="utf-8") as f:
    json.dump(dados, f)
print("EXPORT OK", len(dados), "objetos:", sorted(dados))
