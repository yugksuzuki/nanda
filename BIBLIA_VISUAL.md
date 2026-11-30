# Zona Invisível: Bíblia Visual

Regras de imagem da série. Cada plano, imagem-chave e vídeo segue isto, para que toda a série pareça um filme só.

---

## 01 Look geral

- **Gênero:** suspense psicológico. A ameaça **nunca aparece**: ela é a "zona invisível". O perigo está sempre fora do quadro ou no espaço vazio atrás do Antônio.
- **Formato:** **9:16 vertical**, sempre.
- **Textura:** película 35mm de cinema noturno, com grão fino, leve *halation* (brilho em volta das luzes) e pretos profundos sem estourar.
- **Cidade:** bairro nobre de São Paulo (Jardins / Oscar Freire): ruas arborizadas com tipuanas, calçada de pedra portuguesa preta e branca, prédios residenciais de vidro, butiques fechadas. Tudo deserto e limpo.
- **Proibido:** letreiros, nomes de loja, marcas, logos e qualquer texto legível. Também nada de pessoas ao fundo nem multidão.

## 02 Enquadramento (pintura como referência)

Referência principal: **Edward Hopper** (*Nighthawks*). Cidade noturna, solidão, fachadas fechadas e luz artificial isolando a figura. Para os closes de choque: **Caravaggio**, com rosto saindo do escuro e um só foco de luz.

Regras para o 9:16:
- **Espaço negativo em cima:** árvores e prédios ocupam o terço superior, e o Antônio fica pequeno e vulnerável.
- **Ponto de fuga da rua** sempre visível atrás dele. A rua vazia é o "personagem" ameaçador.
- **Antônio nos terços verticais**, nunca colado na borda.
- **Câmera baixa** nas corridas (altura do joelho) para dar urgência. **Câmera na altura dos olhos** nos momentos de pausa.
- **Lentes:** 35mm nos planos abertos, 50mm nos médios, 85mm nos closes.

## 03 Luz (só fontes que existem na cena)

Nada de luz "de cinema" inventada. Toda luz tem que vir de uma fonte que o espectador pode ver ou deduzir:

| Fonte | Cor | Uso |
|---|---|---|
| Postes de rua | âmbar quente (vapor de sódio) | luz principal das ruas |
| Vitrines apagadas | luz de vitrine fraca, branca fria | preenchimento lateral |
| Lua | azul-ciano frio | sombras e, **depois que os postes apagam**, a única luz |
| Farol do caminhão | branco puro que estoura | só no clímax |

**Arco de luz da Cena 1:** quente (postes) → postes piscam e apagam → frio (só a lua) → branco total (farol) → escuro.

## 04 Paleta

- **Âmbar / laranja** dos postes contra o **azul-petróleo** das sombras (contraste quente e frio).
- **A blusa branca de gola alta** do Antônio é sempre o ponto mais claro da pessoa no quadro. É assim que o olho encontra ele.
- **Óculos pretos de armação grossa:** objeto-símbolo. Ficam sempre nítidos e visíveis.
- Pele natural, sem saturação exagerada. Pretos densos.

## 05 Imagens-chave

- **Modelo:** Nano Banana Pro **no Google Flow** (sem custo no plano Ultra), em 9:16, baixando em 4K.
- **Referências sempre anexadas:** `antonio_rosto.png`, `oculos.png` e a pose específica (`antonio_corpo.png`, `antonio_joelhos.png`…).
- **Modelo de prompt** (em inglês, que funciona melhor nos modelos):

```
Cinematic 35mm film still, shot on Kodak Vision3 500T, fine film grain, subtle halation,
vertical 9:16 frame, [LENTE] lens, [ENQUADRAMENTO].
Late night in an upscale neighborhood of São Paulo (Jardins / Oscar Freire): tree-lined street
with tipuana trees, black-and-white Portuguese stone sidewalks, modern glass residential towers,
closed unbranded glass storefronts, wet asphalt. Completely deserted.
Lighting only from practical sources: [LUZ DA CENA].
The man from the reference photos (same face, short gray hair, gray stubble beard, black
thick-framed glasses exactly like the reference glasses, white turtleneck sweater, black trousers,
wristwatch) [AÇÃO].
Composition inspired by Edward Hopper: generous negative space above, vanishing point of the
empty street visible behind him. Warm amber streetlight vs cold teal shadows.
No people in the background, no text, no signage, no logos, no brand names.
```

## 06 Animação

- **Sempre no modo primeiro quadro:** a imagem-chave aprovada é o quadro inicial do vídeo. Assim o rosto e o cenário não mudam.
- **Modelo:** **MAGI-2** no Higgsfield (`magi_2`, 12,5 créditos por 5 s, 1080p), 9:16, com `--start-image` = imagem-chave aprovada **depois do passe de realismo**. Escolhido pelo usuário em 26/11/2026 depois de comparar MAGI-2, Kling 3.0 pro, Seedance 2.5 Flash e Seedance 2.5 (`Cenas/Cena01/videos/comparacao_4_modelos.mp4`). Alternativa para textura: Kling 3.0 pro.
- **Atuação:** o Kling tende a exagerar viradas de corpo. Quando ele só deve olhar para trás, escrever: `only his head turns back over his right shoulder; his body keeps running forward, both arms swinging`.
- **Quadro final:** o Kling aceita `--end-image` para transições controladas (ver seção 08 E).
- **Som:** vem do **ElevenLabs** (efeitos sonoros `eleven_text_to_sound_v3`, 4 opções por plano), normalizado em −16 LUFS e montado na finalização. O som gerado pelo Kling é descartado.
- **Finalização local (ffmpeg), igual em todos os clipes:** avanço lento com tremida de câmera na mão, brilho só nas luzes mais fortes, contraste âmbar e azul, nitidez leve, grão fino e vinheta.
- **Movimento de câmera:** discreto. Câmera na mão leve nas corridas, travelling lento para trás ou para a frente, nunca giros rápidos.
- **Duração:** de 4 a 6 segundos por plano.

## 07 Cor (finalização)

- Todos os clipes recebem **a mesma correção de cor** no final: o mesmo LUT e a mesma curva, aplicados em lote com o ffmpeg (já instalado nesta máquina), para ficarem iguais.
- Objetivo: reforçar o contraste âmbar e azul, deixar os pretos densos e pôr um grão uniforme por cima de tudo, escondendo a diferença entre os clipes gerados.

## 08 Fórmulas de prompt (Nano Banana Pro)

Blocos testados para colar nos prompts. Ficam em inglês, que funciona melhor nos modelos.

**A. Trava de identidade** (abre todo prompt com o Antônio):
```
Use the attached portrait as the exact facial reference. Preserve identity, proportions and full facial structure. Do not stylize, replace or alter his features.
```

**B. Passe de realismo** (edição de acabamento em toda imagem-chave aprovada, antes de animar; de graça no Flow):
```
Retexture with extreme photorealism. Skin texture detail: visible pores, subtle freckles, natural skin imperfections; remove any plastic AI look. High-fidelity fabric weave on the sweater and trousers: visible fibers, realistic creases, micro-texture. Keep 100% of identity, silhouette, colors and composition. Fix artifacts and distortions, preserve the original motion blur and lighting. Raw photo look, sharp focus on the eyes, tactile detail. Avoid: creative reinterpretation, style change, face reshaping, over-sharpening, plastic skin, HDR look.
```

**C. Luz por plano:**
- *Rosto em choque (plano 6, Caravaggio):* `Strong directional key light from the headlight, narrow beam, lighting only part of the face (one cheekbone, bridge of the nose, upper lip); 60-70% of the face in shadow; minimal or no fill; deep but detailed shadows; strong chiaroscuro; no soft beauty light.`
- *Silhueta com contorno (planos 4 e 5):* `Backlight: main light source behind him, crisp rim light on hair and shoulders, controlled spill so the face stays mostly in shadow, clear separation from the background.`
- *Integração com o fundo* (evita o Antônio "recortado"): `Integrate the subject with the scene lighting: matching light direction and color temperature, soft natural edges, slight contrast loss with depth, consistent depth of field, light wrap from the background onto his outline.`

**D. Edição sem estragar o resto** (estrutura que deu certo nas correções):
```
Change only [X]. Keep exactly the same position, scale, camera angle and framing. The new element inherits the original light direction, intensity and shadows. Adjust occlusions and contact points so it looks physically real. Leave no trace of the old element. Everything else stays completely unchanged.
```

**E. Quadro final para o vídeo a partir do inicial:** o Kling 3.0 aceita imagem inicial **e** final (`--end-image`). Para mudanças de luz, gera-se o quadro final editando o inicial:
```
Keep the angle, layout, textures and every object exactly as in this image. Change only the lighting: [e.g. all streetlights are now off; the street is lit only by cold teal moonlight]. Contrast, reflections and light falloff must behave consistently with the new lighting.
```
Usar no plano 3 (postes acesos → apagados) e no plano 5 (sem farol → farol estourando). O modelo de vídeo anima a transição entre os dois quadros, com mais controle do que só descrever no prompt.

**F. Óculos no asfalto (planos 8 e 9):** `The glasses are the absolute focal element. Discreet, physically coherent reflections on the lenses, no artificial distortion. Wet asphalt with rich realistic texture and small natural imperfections. Shallow depth of field: razor-sharp glasses, creamy progressive blur behind. 50mm (plan 8) / 85mm macro (plan 9).`

**G. Ângulos (descrição que o modelo entende):**
- *Plano 3, plano geral:* `Extreme long shot: he appears small, occupying a tiny part of the frame; wide street and sky dominate; full body visible with correct proportions; sense of isolation.`
- *Plano 4, câmera baixa:* `Low angle, camera below eye level pointing up, clear ascending perspective without exaggerated distortion.`
- *Opção para a "presença invisível":* `High angle, camera above him looking down, as if he is being watched from above.`

**H. Continuidade em lote:** para manter rosto, luz e rua iguais em planos seguidos, dá para gerar uma única imagem com 3 quadros empilhados (`three frames stacked vertically, same person, same street, same lighting: frame 1 …, frame 2 …, frame 3 …`) e recortar cada quadro depois. Serve como teste rápido de continuidade antes de gerar cada plano separado.

---

## Cena 1: decupagem com as regras

| Plano | Ação | Lente / câmera | Luz |
|---|---|---|---|
| 1 | Antônio corre em direção à câmera, olha para trás, ajusta os óculos | 35mm, câmera baixa | postes âmbar |
| 2 | Para, mãos nos joelhos, ofegante | 50mm, altura dos olhos | postes âmbar |
| 3 | Postes piscam, falham e apagam | 35mm, plano aberto da rua | âmbar → piscando → lua |
| 4 | Se assusta e volta a correr, atravessa a avenida | 35mm, câmera baixa | só a lua (azul) |
| 5 | Para no meio da pista, olha para trás aterrorizado; buzina | 50mm | lua + farol chegando de lado |
| 6 | Se vira; farol estoura no rosto em choque | 85mm, close | farol branco (Caravaggio) |
| 7 | Corte para preto + som do impacto | — | escuro |
| 8 | Óculos caem no asfalto, deslizam e param | 50mm, rente ao chão | lua + reflexo do farol |
| 9 | Close dos óculos parados no meio da rua | 85mm macro, rente ao chão | lua azul |
