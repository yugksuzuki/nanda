# Prévia v3: corta um clipe de referência por plano e monta o animático com som provisório
# (sons já existentes em ..\audio; a mixagem final vem depois, no ElevenLabs).
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$src = (Get-ChildItem previz_v3_24fps_*.mp4 | Select-Object -First 1).Name
$dir = "refs_v3"
New-Item -ItemType Directory -Force $dir | Out-Null

# plano, início, fim (s) — mesmos tempos de montar_previz_v3.py
$planos = @(
  @("P1_corrida", 0.0, 5.0), @("P2_oculos", 5.0, 11.0), @("P3_joelhos_apagao", 11.0, 16.0),
  @("P4_fuga", 16.0, 19.5), @("P5_cruzamento", 19.5, 22.3), @("P6_farol", 22.3, 22.8),
  @("P6b_impacto", 22.8, 24.4), @("P7_preto", 24.4, 25.4), @("P8_oculos_caem", 25.4, 29.2),
  @("P9_close", 29.2, 33.4)
)
$lista = @()
foreach ($p in $planos) {
  $n, $a, $b = $p
  $out = "$dir\$n.mp4"
  if ($n -eq "P7_preto") {
    ffmpeg -v error -y -f lavfi -i "color=c=black:s=720x1280:r=24:d=$($b-$a)" -c:v libx264 -pix_fmt yuv420p $out
  } else {
    ffmpeg -v error -y -ss $a -to $b -i $src -vf "setpts=PTS-STARTPTS,format=yuv420p" -an -c:v libx264 -crf 18 $out
  }
  $lista += "file '$n.mp4'"
}
$lista | Set-Content -Encoding ascii "$dir\lista.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$dir\lista.txt" -c copy "$dir\_mudo.mp4"

# Som provisório: (arquivo, entra em s, dura s, ganho dB)
$a = "..\audio"
$sons = @(
  @("$a\plano01_sfx_1.mp3", 0.0, 5.0, 0),   @("$a\plano02_sfx_1.mp3", 5.0, 6.0, 0),
  @("$a\plano03_sfx_1.mp3", 11.5, 4.5, 0),  @("$a\plano04_sfx_1.mp3", 16.0, 3.5, 0),
  @("$a\plano04_sfx_2.mp3", 19.5, 2.8, 0),  @("$a\plano05_sfx_1.mp3", 21.6, 1.8, 0),
  @("$a\plano06_sfx_1.mp3", 22.3, 1.1, 2),  @("$a\plano07_sfx_1.mp3", 23.4, 1.2, 4),
  @("$a\plano08_sfx_1.mp3", 26.0, 3.0, 0),  @("$a\plano09_sfx_1.mp3", 29.2, 4.2, -3)
)
$ins = @("-i", "$dir\_mudo.mp4", "-i", "..\Producao_Codex\revisao\som\partitura.mp3")
$fc = "[1:a]atrim=0:23.4,afade=t=out:st=22.6:d=0.8,volume=-12dB,aresample=48000[m];"
$mix = "[m]"
for ($i = 0; $i -lt $sons.Count; $i++) {
  $f, $ini, $dur, $g = $sons[$i]
  $ins += @("-i", $f)
  $ms = [int]($ini * 1000)
  $fc += "[$($i+2):a]atrim=0:$dur,afade=t=out:st=$([math]::Max(0,$dur-0.25)):d=0.25,volume=$($g)dB,aresample=48000,adelay=$ms|$ms[s$i];"
  $mix += "[s$i]"
}
$fc += "$($mix)amix=inputs=$($sons.Count + 1):normalize=0,alimiter=limit=0.9[a]"
ffmpeg -v error -y @ins -filter_complex $fc -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -t 33.4 "Cena01_animatico_v3.mp4"
Remove-Item "$dir\_mudo.mp4"
ffprobe -v error -show_entries format=duration -of csv=p=0 "Cena01_animatico_v3.mp4"
