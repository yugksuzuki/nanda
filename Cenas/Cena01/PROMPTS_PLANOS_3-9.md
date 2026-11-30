# Cena 1: prompts dos planos 3 a 9

Passo a passo de cada plano:
1. **Imagem no Flow** (Nano Banana Pro, 9:16, de graça). Anexe `antonio_rosto.png` e `oculos.png`. Nos planos com o corpo, anexe também `antonio_corpo.png` e, como **referência de look**, o `plano02_realismo_4k.jpg` (está no projeto do Flow como "Man resting on deserted street"; use **⋮ → Incluir no comando** no card dele).
2. Escolha a melhor, aplique o **passe de realismo** (bloco B da BIBLIA_VISUAL.md) como edição e baixe em **4K**.
3. Salve como `keyframes\planoNN_final_4k.jpg` (ex.: `plano03_final_4k.jpg`). Para quadro final, use `planoNN_fim_4k.jpg`.
4. Rode o script: `.\animar.ps1 3` (troque o número). Ele gera no MAGI-2 (12,5 créditos), baixa e aplica a finalização.
5. Som: gere 4 opções no ElevenLabs com o prompt de som e salve como `audio\planoNN_sfx.mp3`. O script junta o som se o arquivo existir.

Todo prompt de imagem começa com:
`Use the attached portrait as the exact facial reference. Preserve identity, proportions and full facial structure. Do not alter his features. Match exactly the look, color grade, lighting, lens and film texture of the reference photo of the man bent over on the night street.`

E termina com:
`Vertical 9:16, 35mm film, Kodak Vision3 500T grain, subtle halation. Late night in an upscale São Paulo street (Jardins / Oscar Freire): tipuana trees, Portuguese stone sidewalks, glass towers, closed unbranded storefronts, overhead wires, wet asphalt. Completely deserted. No people in the background, no text, no signage, no logos.`

---

## Plano 3: os postes apagam
- **Imagem (início):** `Extreme long shot from street level, static camera. The man (white turtleneck, black trousers, glasses) stands small in the middle of the empty street, catching his breath, seen from the front. Three sodium streetlights along the street are on, warm amber pools of light on the wet asphalt; cold teal moonlight in the sky.`
- **Imagem (fim):** edite a imagem de início com: `Keep the angle, layout, textures and every object exactly as in this image, including the man. Change only the lighting: all streetlights are now off; the street is lit only by cold teal moonlight and faint storefront glow. Contrast, reflections and light falloff consistent with the new lighting.` Salve como `plano03_fim_4k.jpg`.
- **Vídeo:** `Static camera. The streetlights flicker, buzz and die one by one, from the farthest to the nearest, until only cold moonlight remains. The man flinches and looks up at the dying lights, frozen in fear. No other people.`
- **Som:** `Electrical buzzing of sodium streetlights, three sharp crackles and pops as each lamp dies, then sudden silence with distant city hum. No music.`

## Plano 4: corre e atravessa a avenida
- **Imagem:** `Low camera at knee height, side view. Only cold teal moonlight; streetlights are off. The man runs in panic from left to right across a wide empty avenue, mid-stride, body leaning forward, arms pumping, almost a silhouette with a rim of moonlight on his gray hair and glasses.`
- **Vídeo:** `Camera pans and tracks from left to right following him as he sprints across the avenue without looking to the sides. Feet splash on wet asphalt. Slight handheld shake. He never turns his body toward the camera.`
- **Som:** `Fast footsteps splashing on wet asphalt, heavy panting, cold silent night, faint wind. No music.`

## Plano 5: para no meio da pista
- **Imagem (início):** `Medium shot at eye level, 50mm. The man has stopped in the middle of the avenue, head turned back over his right shoulder, terrified. Moonlight only; the right edge of the frame is dark.`
- **Imagem (fim):** edite com: `Change only the lighting: a blinding white truck headlight now floods the frame from the right, lighting the right side of his body, strong flare. Keep everything else identical.` Salve como `plano05_fim_4k.jpg`.
- **Vídeo:** `He stands frozen looking back; a white light grows quickly from the right side of the frame until it floods him. Static camera.`
- **Som:** `A loud low truck air horn blasting, getting closer, heavy diesel engine roar approaching fast. No music.`

## Plano 6: o farol no rosto
- **Imagem:** `Extreme close-up of his face, 85mm, turning toward the camera in shock. Strong directional white headlight from the front-right, narrow beam lighting only part of the face (one cheekbone, bridge of the nose, upper lip); 60-70% of the face in shadow; no fill; deep chiaroscuro like Caravaggio. Reflections of the headlight in his glasses. Visible pores and sweat.`
- **Vídeo:** `His eyes widen in shock as the white light grows brighter and brighter until it blows out the whole frame to pure white. Almost static camera.`
- **Som:** `Truck horn at maximum volume, screeching brakes on wet asphalt rising to a peak. No music.`

## Plano 7: preto
- Sem imagem nem vídeo: 2 s de preto montados na edição.
- **Som:** `A single violent dull impact, then total silence. No music.`

## Plano 8: os óculos caem
- **Imagem:** `Camera at ground level on the wet asphalt, 50mm. The black thick-framed glasses (exactly like the reference) lie on the wet road in the foreground, sharp; the empty avenue blurred behind, moonlight and a fading warm reflection on the wet asphalt.`
- **Vídeo:** `The glasses drop into the frame from above, hit the wet asphalt, slide a few centimeters and stop. Static camera at ground level.`
- **Som:** `Plastic glasses clattering on wet asphalt, a short scraping slide, then silence and distant city hum. No music.`

## Plano 9: close final
- **Imagem:** `Macro close-up at ground level, 85mm macro: the black glasses lying still in the middle of the empty wet road, razor sharp, discreet physically coherent reflections on the lenses, cold teal moonlight, creamy blur behind.`
- **Vídeo:** `Almost static camera, an extremely slow push-in. Light drizzle makes tiny ripples in the puddle beside the glasses. Nothing else moves.`
- **Som:** `Silence, very faint drizzle on asphalt, a distant low city hum. No music.`
