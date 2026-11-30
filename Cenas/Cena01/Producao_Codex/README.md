# Zona Invisível · Cena 1

Este arquivo reúne a produção da Cena 1 feita no Codex e no Higgsfield. A montagem revisada está em `revisao/Zona_Invisivel_Cena_01_Reflexo_e_Faixa.mp4`. É um MP4 vertical de 31,67 segundos, 1080 × 1920, 24 fps, com som estéreo.

## Vídeo e som

- Na raiz estão a primeira versão da cena no Seedance, o animático do Blender e o comparativo A/B de som.
- Em `revisao/` estão a montagem revisada, a composição da vitrine, as versões da travessia, a prévia 3D da faixa e os trechos de produção.
- A mixagem final está em `revisao/Cena_01_som_final.wav`. A trilha instrumental gerada no ElevenLabs está em `revisao/som/partitura.mp3`. Na raiz estão as duas mixagens usadas no animático.
- As imagens completas, quadros de render, folhas de contato e testes de luz estão na raiz e nas pastas `quadros/`, `luz/`, `checagem/` e `revisao/`.

## Projetos do Blender

Abra os arquivos no Blender 4.3.2. Para editar a vitrine, mantenha a pasta de produção completa ao abrir o projeto.

| Arquivo | Conteúdo |
| --- | --- |
| `Zona_Invisivel_Cena_1_previa.blend` | Rua 3D, marcação original da Cena 1, iluminação e câmera |
| `revisao/CruZamento_previa.blend` | Primeiro estudo da chegada do carro pela transversal |
| `revisao/Travessia_na_faixa.blend` | Cruzamento, faixa e trajetórias do Antônio e do carro |
| `revisao/Travessia_na_faixa_estudo_anterior.blend` | Estudo da travessia antes do ajuste de câmera |
| `revisao/Vitrine_composicao.blend` | Tomada-base e sequências de máscaras que mantêm o reflexo de óculos |
| `revisao/Vitrine_composicao_original.blend` | Cópia da sessão original com os caminhos do ambiente de produção |

A versão portátil da composição da vitrine encontra o vídeo `reflexo.mp4` e os quadros PNG de `vfx/` pela estrutura desta pasta. Os scripts Python de produção estão junto aos projetos que geram. Scripts de edição usam FFmpeg, ffprobe e as bibliotecas em `requirements.txt`.

`FONTES_E_AUDIO.md` registra o roteiro, a origem dos materiais e os efeitos licenciados integrados à montagem. `manifesto.csv` lista o tamanho e o SHA-256 de cada item de produção.
