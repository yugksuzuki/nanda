# Corta a prévia do Blender (12 fps) em um clipe de referência por plano (24 fps, 9:16)
# e monta o animático com o preto do plano 7 e a trilha atual como som provisório.
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$src = "previz_v2_12fps_0001-0360.mp4"
New-Item -ItemType Directory -Force refs | Out-Null

# plano, início (s), fim (s), fator de lentidão (o P6 e o P8 duram pouco no bloqueio)
$planos = @(
  @("P1", 0.0, 5.0, 1), @("P2", 5.0, 9.0, 1), @("P3", 9.0, 12.0, 1.4),
  @("P4", 12.0, 18.0, 1), @("P5", 18.0, 22.0, 1), @("P6", 22.0, 23.6, 2.2),
  @("P8", 24.1, 26.0, 2.0), @("P9", 26.0, 30.0, 1)
)
$lista = @()
foreach ($p in $planos) {
  $n, $a, $b, $k = $p
  $out = "refs\$($n)_ref.mp4"
  ffmpeg -v error -y -ss $a -to $b -i $src -vf "setpts=$k*(PTS-STARTPTS),fps=24,scale=720:1280,format=yuv420p" -an -c:v libx264 -crf 18 $out
  if ($n -eq "P8") {
    ffmpeg -v error -y -f lavfi -i "color=c=black:s=720x1280:r=24:d=2" -c:v libx264 -pix_fmt yuv420p "refs\P7_preto.mp4"
    $lista += "file 'P7_preto.mp4'"
  }
  $lista += "file '$($n)_ref.mp4'"
}
$lista | Set-Content -Encoding ascii refs\lista.txt
ffmpeg -v error -y -f concat -safe 0 -i refs\lista.txt -c copy refs\_mudo.mp4
$trilha = "..\Producao_Codex\revisao\som\partitura.mp3"
ffmpeg -v error -y -i refs\_mudo.mp4 -i $trilha -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -af "afade=t=out:st=31:d=2" -shortest "Cena01_animatico_v2.mp4"
Remove-Item refs\_mudo.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 "Cena01_animatico_v2.mp4"
