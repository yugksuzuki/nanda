# Gera opções de efeito sonoro no ElevenLabs (eleven_text_to_sound_v3) para os planos da Cena 1.
# Uso:  .\gerar_sons.ps1 2,3,4        (planos)   -Opcoes 4   -Inicio 1
# Saída: audio\planoNN_sfx_K.mp3   (a escolhida vira audio\planoNN_sfx.mp3)
param([Parameter(Mandatory)][int[]]$Planos, [int]$Opcoes = 4, [int]$Inicio = 1)

$ErrorActionPreference = 'Continue'   # o npx escreve avisos no stderr
$base = $PSScriptRoot
$raiz = Split-Path (Split-Path $base)
$linha = Get-Content "$raiz\.env" | Where-Object { $_ -match '^ELEVENLABS_API_KEY=' } | Select-Object -First 1
if ($linha) { $env:ELEVENLABS_API_KEY = ($linha -replace '^ELEVENLABS_API_KEY=', '').Trim().Trim('"') }

$sons = @{
  2 = @(5, 'Heavy ragged exhausted breathing of a man catching his breath after running, close and intimate, low electrical hum of sodium streetlights, distant quiet city at night. No music.')
  3 = @(5, 'Electrical buzzing of sodium streetlights, three sharp crackles and pops as each lamp dies one after another, then sudden silence with distant city hum. No music.')
  4 = @(5, 'Fast footsteps splashing on wet asphalt, heavy panting, cold silent night, faint wind. No music.')
  5 = @(5, 'A loud low truck air horn blasting, getting closer, heavy diesel engine roar approaching fast. No music.')
  6 = @(5, 'Truck horn at maximum volume, screeching brakes on wet asphalt rising to a peak. No music.')
  7 = @(2, 'A single violent dull impact, then total silence. No music.')
  8 = @(5, 'Plastic glasses clattering on wet asphalt, a short scraping slide, then silence and distant city hum. No music.')
  9 = @(5, 'Silence, very faint drizzle on asphalt, a distant low city hum at night. No music.')
}

New-Item -ItemType Directory -Force "$base\audio" | Out-Null
foreach ($p in $Planos) {
  if (-not $sons.ContainsKey($p)) { Write-Warning "Sem prompt de som para o plano $p"; continue }
  $nn = '{0:D2}' -f $p
  $dur, $texto = $sons[$p]
  for ($k = $Inicio; $k -lt $Inicio + $Opcoes; $k++) {
    $saida = "$base\audio\plano${nn}_sfx_$k.mp3"
    & npx -y @elevenlabs/cli@latest text-to-sound-effects convert --text $texto --duration-seconds $dur --model-id eleven_text_to_sound_v3 --output-format mp3_44100_192 -o $saida 2>$null | Out-Null
    if ((Test-Path $saida) -and (Get-Item $saida).Length -gt 1000) { Write-Host "ok  $saida" } else { Write-Warning "falhou: $saida" }
  }
}
