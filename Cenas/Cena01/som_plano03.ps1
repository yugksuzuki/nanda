# Monta o som do plano 3 sincronizado com as piscadas do poste.
# Padrão = plano 3 contínuo (plano03c, que começa no último quadro do plano 2):
#   pisca de 0,32 a 3,64 s; apaga de vez em 3,68 s (medido quadro a quadro no vídeo).
# Camadas: zumbido (opção 2, antes do estalo dela) até o poste morrer; estalos curtos (opção 3) nas piscadas;
# estalo forte (opção 1) quando o poste morre; depois só silêncio com a cidade ao longe (cauda da opção 2).
# -Piscadas e -Morte são os instantes VISTOS no vídeo (s); o script desconta onde o clique cai em cada recorte.
param(
  [string]$Saida = "$PSScriptRoot\audio\plano03_sfx_sync.wav",
  [double]$Duracao = 5.2,
  [double[]]$Piscadas = @(0.32, 0.64, 1.00, 1.36, 1.96, 2.28, 2.72, 3.08),
  [double]$Morte = 3.68
)

$a = "$PSScriptRoot\audio"
$ganhos = @(-8, -6, -9, -4, -7, -5, -8, -3, -6, -4)       # dB, variação para não soar repetido
$estalos = $Piscadas | ForEach-Object { [int]($_ * 1000) - 90 }   # clique cai 0,09 s dentro do recorte da opção 3
$pop = [int]($Morte * 1000) - 80                                   # clique cai 0,08 s dentro do recorte da opção 1
$fimZumbido = $Morte + 0.02

$n = $estalos.Count
$split = ($(0..($n-1) | ForEach-Object { "[c$_]" }) -join '')
$cr = (0..($n-1) | ForEach-Object { "[c$_]volume=$($ganhos[$_ % $ganhos.Count])dB,adelay=$([math]::Max(0,$estalos[$_]))|$([math]::Max(0,$estalos[$_]))[d$_]" }) -join ';'
$mixIn = ((0..($n-1) | ForEach-Object { "[d$_]" }) -join '')
$caudaMs = [int]($fimZumbido * 1000)

$fc = "[0:a]atrim=0:1.8,asetpts=PTS-STARTPTS,aloop=loop=3:size=79380,atrim=0:$fimZumbido,afade=t=out:st=$($fimZumbido-0.05):d=0.05[hum];" +
      "[0:a]atrim=1.95:5,asetpts=PTS-STARTPTS,afade=t=in:d=0.4,volume=-4dB,adelay=$caudaMs|$caudaMs[cauda];" +
      "[1:a]atrim=0.55:0.85,asetpts=PTS-STARTPTS,afade=t=out:st=0.2:d=0.1,adelay=$pop|$pop[pop];" +
      "[2:a]atrim=1.0:1.25,asetpts=PTS-STARTPTS,afade=t=out:st=0.18:d=0.07,asplit=$n$split;$cr;" +
      "[hum][cauda][pop]$mixIn" + "amix=inputs=$($n+3):normalize=0:duration=longest,atrim=0:$Duracao,alimiter=limit=0.9[out]"

& ffmpeg -hide_banner -loglevel error -y -i "$a\plano03_sfx_2.mp3" -i "$a\plano03_sfx_1.mp3" -i "$a\plano03_sfx_3.mp3" -filter_complex $fc -map '[out]' -ar 44100 $Saida
Write-Host "Pronto: $Saida"
