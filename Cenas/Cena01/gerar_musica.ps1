# Gera a trilha de suspense/perigo da Cena 1 no ElevenLabs Music (instrumental), com a forma da cena.
# Uso:  .\gerar_musica.ps1              (3 opções)    -Opcoes 2 -Inicio 4 -Segundos 36
# Saída: audio\musica\trilha_K.mp3   (a escolhida vira audio\musica\trilha.mp3)
# Obs.: o CLI exige o corpo em JSON (--json -) para "music compose" com prompt simples.
param([int]$Opcoes = 3, [int]$Inicio = 1, [int]$Segundos = 36)

$ErrorActionPreference = 'Continue'
$base = $PSScriptRoot
$raiz = Split-Path (Split-Path $base)
$linha = Get-Content "$raiz\.env" | Where-Object { $_ -match '^ELEVENLABS_API_KEY=' } | Select-Object -First 1
if ($linha) { $env:ELEVENLABS_API_KEY = ($linha -replace '^ELEVENLABS_API_KEY=', '').Trim().Trim('"') }

$prompt = "Instrumental dark suspense film score for a $Segundos-second horror thriller scene at night, no vocals. " +
  "Structure: 0-3 s a nervous low pulse under a man running; 3-12 s sparse and breathing, low cello drone, distant piano notes, unease growing as streetlights flicker; " +
  "12-16 s a driving urgent pulse with low percussion as he runs across an avenue; 16-25 s relentless crescendo of dissonant strings and deep brass, danger approaching fast; " +
  "at 25 s an abrupt total stop into silence; 27-$Segundos s a quiet, cold, mournful low drone with a few sparse piano notes, fading out. " +
  "Mood: dread, danger, isolation. Style: modern horror cinema, tense, minimal, no melody hooks, no drum kit, no electronic beat."

$corpo = @{ prompt = $prompt; music_length_ms = $Segundos * 1000; force_instrumental = $true; model_id = 'music_v2_5' } | ConvertTo-Json -Compress
$tmp = Join-Path $env:TEMP 'zona_musica.json'
[IO.File]::WriteAllText($tmp, $corpo, (New-Object System.Text.UTF8Encoding $false))

$dir = "$base\audio\musica"
New-Item -ItemType Directory -Force $dir | Out-Null
for ($k = $Inicio; $k -lt $Inicio + $Opcoes; $k++) {
  $saida = "$dir\trilha_$k.mp3"
  cmd /c "type `"$tmp`" | npx -y @elevenlabs/cli@latest music compose --json - -o `"$saida`" 2>nul" | Out-Null
  if ((Test-Path $saida) -and (Get-Item $saida).Length -gt 1000) { Write-Host "ok  $saida" } else { Write-Warning "falhou: $saida" }
}
Remove-Item $tmp -ErrorAction SilentlyContinue
