# Monta a Cena 1 (9:16, 1080x1920, 25 fps) a partir dos vídeos BRUTOS e aplica a finalização UMA vez só,
# para o avanço de câmera, a tremida e o grão seguirem contínuos por cima de todas as emendas.
# Uso:  .\montar_cena01.ps1                 -> videos\CENA01_montagem.mp4
# Trocar um som: tabela $sons. Mudar um corte: tabela $planos. Trechos que ainda não existem são pulados.
param([string]$Saida = "$PSScriptRoot\videos\CENA01_montagem.mp4")

$ErrorActionPreference = 'Stop'
$v = "$PSScriptRoot\videos"; $a = "$PSScriptRoot\audio"; $amb = "$a\ambiente"; $mus = "$a\musica"

# ---------- IMAGEM (brutos, na ordem) ----------
# Pontes encadeadas: o último quadro de um trecho é o primeiro do seguinte, por isso alguns cortam 0,04 s (1 quadro repetido).
$planos = @(
  @{ id='1';   arq="$v\abertura_magi2.mp4";       ini=0;    fim=6.12;  cor='' }   # mesma rua do plano 2: vem correndo, para e se curva
  @{ id='2';   arq="$v\plano02_magi2.mp4";        ini=0;    fim=5.2;   cor='' }   # olha por cima do ombro
  @{ id='3';   arq="$v\plano03c_magi2.mp4";       ini=0.04; fim=4.2;   cor='' }   # poste pisca e morre em 3,68 s
  @{ id='4';   arq="$v\plano04_magi2.mp4";        ini=0;    fim=4.0;   cor='eq=gamma=1.08' }  # corte de ângulo: travessia
  @{ id='5';   arq="$v\plano05_magi2.mp4";        ini=0;    fim=4.5;   cor='' }
  @{ id='6';   arq="$v\plano06_magi2.mp4";        ini=0;    fim=3.5;   cor='' }
  @{ id='7';   arq='PRETO';                       ini=0;    fim=2.0;   cor='' }
  @{ id='8-9'; arq="$v\plano0809_magi2.mp4";      ini=0;    fim=9.0;   cor='' }
)
$seq = @()
foreach ($p in $planos) {
  if ($p.arq -eq 'PRETO') { if ($seq.id -contains '6') { $seq += $p; continue } else { break } }
  if (Test-Path $p.arq) { $seq += $p } else { Write-Host "Parando antes do trecho $($p.id) (ainda não existe)"; break }
}
$t = 0.0; $Em = @{}; foreach ($p in $seq) { $Em[$p.id] = $t; $t += ($p.fim - $p.ini) }; $total = [math]::Round($t, 3)
Write-Host ("Trechos: " + (($seq | ForEach-Object { "$($_.id) ($([math]::Round($_.fim-$_.ini,2)) s)" }) -join ' + ') + " = $total s")

# Finalização da série (a mesma do animar.ps1), com o avanço de câmera "respirando" em vez de crescer sem parar.
$fin = "scale=2160:3840:flags=lanczos,zoompan=z='1.05+0.025*sin(on/120)':x='iw/2-(iw/zoom/2)+10*sin(on*0.27)+5*sin(on*0.71)':y='ih/2-(ih/zoom/2)+8*sin(on*0.21+1)+4*sin(on*0.83)':d=1:s=1080x1920:fps=25,split[base][hl];[hl]curves=all='0/0 0.9/0 1/1',gblur=sigma=18,colorchannelmixer=rr=1:gg=0.5:bb=0.2[glow];[base][glow]blend=all_mode=screen:all_opacity=0.25,colorbalance=rs=-0.03:bs=0.05:rh=0.04:bh=-0.04,curves=all='0/0.02 0.25/0.2 0.75/0.8 1/0.98',unsharp=7:7:0.9:5:5:0,rgbashift=rh=1:bh=-1,noise=alls=7:allf=t+u,vignette=PI/5,format=yuv420p"

# ---------- SOM ----------
function S($arq, $em, $ini=0, $dur=$null, $db=0, $fi=0, $fo=0, $loop=$false, $req=$null) {
  @{ arq=$arq; em=$em; ini=$ini; dur=$dur; db=$db; fi=$fi; fo=$fo; loop=$loop; req=$req }
}
$sons = @()
$fimClima = if ($Em.ContainsKey('7')) { $Em['7'] } else { $total }      # no preto do impacto TUDO para
# --- som de cada trecho ---
$sons += S "$v\abertura_magi2.mp4"    0 0 5.0 -2 0.3 0.8                            # passos chegando e desacelerando (áudio do MAGI-2)
$sons += S "$a\plano02_sfx_2.mp3"     4.2 0 5 8 0.6 0.8                             # ofego quando ele para (provisório)
$sons += S "$a\plano02_sfx_3.mp3"     ($Em['2']+2.0) 0 5 8 0.8 1.2 -req '2'           # ofego continua (provisório)
$sons += S "$a\plano03_sfx_2.mp3"     ($Em['3']-0.4) 0 0.4 6 0.35 0 -req '3'          # zumbido entra antes
$sons += S "$a\plano03_sfx_sync.wav"  ($Em['3']-0.04) 0.04 4.2 6 0 0.2 -req '3'       # estalos sincronizados
$sons += S "$a\plano04_sfx_2.mp3"     $Em['4'] 0.08 4.0 2 0 0.3 -req '4'              # passos na poça (provisório)
# --- passagens ---
$sons += S "$amb\whoosh_1.mp3"        ($Em['4']-0.6) 0 1.6 -2 0 0.4 -req '4'          # cola o corte 3->4
# --- clima e tensão ---
$morte3 = $Em['3'] + 3.64
$sons += S "$amb\vento_1.mp3"   0 0 $fimClima -4 2 0.05 $true
$sons += S "$amb\chuva_1.mp3"   0 0 $fimClima 6 2 0.05 $true
$sons += S "$amb\drone_1.mp3"   0 0 $morte3 -13 6 0.1 $true -req '3'
$sons += S "$amb\coracao_1.mp3" ($Em['2']+1) 0 ($morte3-$Em['2']-1) -8 2 0.1 $true -req '3'
$sons += S "$amb\susto_1.mp3"   ($morte3-0.03) 0 3 -4 0 1.0 -req '3'
if ($Em.ContainsKey('4')) {
  $sons += S "$amb\drone_1.mp3"  $Em['4'] 5 ($fimClima-$Em['4']) -8 0.8 0.05 $true
  $sons += S "$amb\tensao_1.mp3" $Em['4'] 0 ([math]::Min(8, $fimClima-$Em['4'])) 0 0.5 0.3
}
# --- trilha de suspense (para seca no impacto) ---
$sons += S "$mus\trilha_2.mp3"  0 0 $fimClima -9 1.5 0.05

$sons = $sons | Where-Object { (-not $_.req -or $Em.ContainsKey($_.req)) -and $_.em -lt $total -and (Test-Path $_.arq) }

# ---------- FFMPEG ----------
$in = @(); $fc = @(); $n = 0
foreach ($p in $seq) {
  if ($p.arq -eq 'PRETO') { $fc += "color=c=black:s=1080x1920:r=25:d=$($p.fim - $p.ini),format=yuv420p,setsar=1[r$($p.id)]"; continue }
  $cor = if ($p.cor) { ",$($p.cor)" } else { '' }
  $in += @('-i', $p.arq)
  $fc += "[$n`:v]trim=$($p.ini):$($p.fim),setpts=PTS-STARTPTS,fps=25,scale=1080:1920,setsar=1$cor,format=yuv420p[r$($p.id)]"; $n++
}
$fc += ((($seq | ForEach-Object { "[r$($_.id)]" }) -join '') + "concat=n=$($seq.Count):v=1:a=0[bruto]")
$fc += "[bruto]$fin[v]"
$k = 0; $mix = @()
foreach ($s in $sons) {
  $loopArgs = if ($s.loop) { @('-stream_loop','-1') } else { @() }
  $in += $loopArgs + @('-i', $s.arq)
  $dur = if ($s.dur) { [math]::Min($s.dur, $total - $s.em) } else { $total - $s.em }
  $ms = [int]([math]::Max(0,$s.em) * 1000)
  $f = "[$n`:a]atrim=$($s.ini):$($s.ini + $dur),asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=stereo,volume=$($s.db)dB"
  if ($s.fi -gt 0) { $f += ",afade=t=in:d=$($s.fi)" }
  if ($s.fo -gt 0) { $f += ",afade=t=out:st=$([math]::Max(0,$dur - $s.fo)):d=$($s.fo)" }
  $f += ",adelay=$ms|$ms[s$k]"; $fc += $f; $mix += "[s$k]"; $n++; $k++
}
$fc += ($mix -join '') + "amix=inputs=$k`:normalize=0:duration=longest,atrim=0:$total,loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=out:st=$([math]::Max(0,$total-0.4)):d=0.4[a]"

& ffmpeg -hide_banner -loglevel error -y @in -filter_complex ($fc -join ';') -map '[v]' -map '[a]' -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart $Saida
Write-Host "Pronto: $Saida ($total s)"
$Em.GetEnumerator() | Sort-Object Value | ForEach-Object { Write-Host ("  trecho {0,-4} começa em {1,6:N2} s" -f $_.Key, $_.Value) }
