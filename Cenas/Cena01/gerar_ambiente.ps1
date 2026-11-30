# Gera camadas de clima para a Cena 1 no ElevenLabs (eleven_text_to_sound_v3): suspense, susto, vento, chuva.
# Uso:  .\gerar_ambiente.ps1                       (todas, 4 opções cada)
#       .\gerar_ambiente.ps1 -Camadas vento,chuva -Opcoes 2
# Saída: audio\ambiente\<camada>_K.mp3   (a escolhida vira audio\ambiente\<camada>.mp3)
param([string[]]$Camadas, [int]$Opcoes = 4, [int]$Inicio = 1)

$ErrorActionPreference = 'Continue'   # o npx escreve avisos no stderr
$base = $PSScriptRoot
$raiz = Split-Path (Split-Path $base)
$linha = Get-Content "$raiz\.env" | Where-Object { $_ -match '^ELEVENLABS_API_KEY=' } | Select-Object -First 1
if ($linha) { $env:ELEVENLABS_API_KEY = ($linha -replace '^ELEVENLABS_API_KEY=', '').Trim().Trim('"') }

# duração (s), loop, texto
$sons = [ordered]@{
  vento    = @(30, $true,  'Cold night wind blowing through tall trees in an empty city street, leaves rustling, soft irregular gusts, distant hollow whistle between buildings. Eerie and lonely. No music, no voices.')
  chuva    = @(30, $true,  'Light steady night drizzle falling on wet asphalt and tree leaves in an empty city street, soft dripping from gutters, very faint distant city hum. Calm but cold. No music, no thunder, no voices.')
  drone    = @(30, $true,  'Low dark cinematic suspense drone, deep sub-bass rumble with a faint dissonant metallic shimmer, slowly breathing and unsettling, horror film atmosphere. No melody, no beat, no voices.')
  tensao   = @(8,  $false, 'Slow horror tension riser: deep rumble and dissonant scraping strings rising steadily in pitch and volume for eight seconds, building dread toward an impact, ending abruptly. No melody, no voices.')
  susto    = @(3,  $false, 'Sudden horror jump scare stinger: a violent dissonant string screech with a deep cinematic boom hit, then a short reverb tail into silence. No voices.')
  coracao  = @(10, $true,  'Slow heavy human heartbeat, deep muffled thumps, slightly accelerating, tense and intimate, as heard from inside the body. No music, no voices.')
  # passagens entre takes (cola os cortes)
  whoosh   = @(2,  $false, 'Dark cinematic whoosh transition: a fast airy swoosh passing by with a low rumbling tail, subtle and ominous, for a horror film cut. No music, no voices.')
  swell    = @(3,  $false, 'Reverse cymbal and reverse reverb swell rising into a cut, dark and tense, ending abruptly at the peak. No melody, no voices.')
  boom     = @(3,  $false, 'Deep cinematic sub boom hit with a long dark low-end decay, a heavy downbeat for a horror film transition. No melody, no voices.')
}
if (-not $Camadas) { $Camadas = @($sons.Keys) }

$dir = "$base\audio\ambiente"
New-Item -ItemType Directory -Force $dir | Out-Null
foreach ($c in $Camadas) {
  if (-not $sons.Contains($c)) { Write-Warning "Camada desconhecida: $c"; continue }
  $dur, $loop, $texto = $sons[$c]
  for ($k = $Inicio; $k -lt $Inicio + $Opcoes; $k++) {
    $saida = "$dir\${c}_$k.mp3"
    $args_ = @('-y','@elevenlabs/cli@latest','text-to-sound-effects','convert','--text',$texto,'--duration-seconds',"$dur",'--model-id','eleven_text_to_sound_v3','--output-format','mp3_44100_192','-o',$saida)
    if ($loop) { $args_ += @('--loop','true') }
    & npx @args_ 2>$null | Out-Null
    if ((Test-Path $saida) -and (Get-Item $saida).Length -gt 1000) { Write-Host "ok  $saida" } else { Write-Warning "falhou: $saida" }
  }
}
