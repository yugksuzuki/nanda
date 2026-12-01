# Animático do plano-sequência (prévia v5) com som provisório dos arquivos já existentes.
# Os efeitos paranoicos definitivos (sussurros, zumbido, batimento, graves) vêm depois, no ElevenLabs.
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$src = (Get-ChildItem previz_v5_24fps_*.mp4 | Select-Object -First 1).Name
$a = "..\audio"; $c = "..\Producao_Codex\audio"
# (arquivo, entra em s, dura s, ganho dB)
$sons = @(
  @("$c\chuva_1.mp3", 0.0, 49.0, -9),        # chuva fina a cena toda
  @("$a\plano01_sfx_1.mp3", 0.0, 9.3, 0),    # corrida, respiração
  @("$a\plano02_sfx_1.mp3", 9.3, 10.7, 0),   # ofego na pausa
  @("$c\vento_1.mp3", 9.3, 19.0, -7),
  @("$c\drone_1.mp3", 12.0, 28.0, -4),       # grave de tensão
  @("$a\plano02_sfx_2.mp3", 20.0, 4.0, 0),   # mãos nos joelhos
  @("$a\plano03_sfx_1.mp3", 23.9, 4.0, 2),   # postes zumbem e estouram
  @("$a\plano04_sfx_1.mp3", 29.6, 6.0, 0),   # passos na fuga
  @("$a\plano04_sfx_2.mp3", 35.6, 2.0, 0),
  @("$a\plano05_sfx_1.mp3", 37.6, 1.3, 0),   # motor chegando
  @("$a\plano06_sfx_1.mp3", 38.85, 1.15, 3), # buzina e freio
  @("$a\plano07_sfx_1.mp3", 40.0, 1.5, 5),   # impacto
  @("$a\plano08_sfx_1.mp3", 41.1, 2.5, 0),   # óculos no asfalto
  @("$a\plano09_sfx_1.mp3", 43.5, 5.5, -3)
)
$ins = @("-i", $src, "-i", "..\Producao_Codex\revisao\som\partitura.mp3")
$fc = "[1:a]atrim=0:40.0,afade=t=out:st=39.3:d=0.7,volume=-13dB,aresample=48000[m];"
$mix = "[m]"
for ($i = 0; $i -lt $sons.Count; $i++) {
  $f, $ini, $dur, $g = $sons[$i]
  $ins += @("-i", $f)
  $ms = [int]($ini * 1000)
  $fc += "[$($i+2):a]aloop=loop=-1:size=2e9,atrim=0:$dur,afade=t=in:d=0.15,afade=t=out:st=$([math]::Max(0,$dur-0.3)):d=0.3,volume=$($g)dB,aresample=48000,adelay=$ms|$ms[s$i];"
  $mix += "[s$i]"
}
$fc += "$($mix)amix=inputs=$($sons.Count + 1):normalize=0,alimiter=limit=0.9[a]"
ffmpeg -v error -y @ins -filter_complex $fc -map 0:v -map "[a]" -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -t 49 "Cena01_animatico_v5.mp4"
ffprobe -v error -show_entries format=duration -of csv=p=0 "Cena01_animatico_v5.mp4"
