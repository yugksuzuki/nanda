# Anima um plano da Cena 1 no MAGI-2 (Higgsfield) e aplica a finalização da série.
# Uso:  .\animar.ps1 2        (troque o número do plano)
# Imagem inicial: keyframes\planoNN_realismo_4k.jpg (ou planoNN_final_4k.jpg)
# Imagem final (opcional): keyframes\planoNN_fim_4k.jpg
# Som (opcional): audio\planoNN_sfx.mp3  -> substitui o som do MAGI-2
param([Parameter(Mandatory)][int]$Plano, [int]$Duracao = 5)

$ErrorActionPreference = 'Stop'
$base = $PSScriptRoot
$nn = '{0:D2}' -f $Plano

$prompts = @{
  2 = 'Static handheld camera with very slight natural shake. The man stays bent forward with both hands on his knees, exhausted, chest heaving with heavy breaths, sweat dripping. Slowly he turns only his head back over his right shoulder to look into the empty dark street behind him, eyes wide with fear. The street stays completely empty. Warm amber streetlight and cold teal shadows stay consistent. Realistic subtle motion, natural skin texture, 35mm film look. Sound: heavy ragged breathing, low electrical hum of the streetlights, distant quiet city. No music, no dialogue.'
  3 = 'Static camera with very slight handheld shake. The man stays bent forward with both hands on his knees, catching his breath, looking up at the streetlight above him. The streetlights die slowly, one by one, from the farthest to the nearest: first the distant lamps down the street go dark one after another, then the streetlight above him flickers several times, buzzing, and finally dies near the end, leaving only cold teal moonlight. Each lamp turns off separately, never all at once. He flinches at each flicker, eyes widening, frozen in fear; only his head and eyes move slightly. The street stays completely empty. No other people. One continuous take with no cuts: same face, same black thick-framed glasses, same white turtleneck and black trousers, same street and framing as the first frame; no new objects or people appear. Sound: electrical buzzing, sharp crackles as each lamp dies, then silence.'
  4 = 'Low camera at knee height, fixed in place in the middle of the wide avenue; it only pans slowly to the right on its axis to follow him, it never travels sideways. The man sprints in panic across the wide empty avenue from left to right without looking to the sides, arms pumping, mouth open gasping, crossing the white crosswalk stripes. The open avenue, the trees and the distant buildings stay visible behind him the whole time, far away; he never runs alongside a building or a storefront. Feet splash on the wet asphalt. Slight handheld shake. He never turns his body toward the camera. Lit only by cold teal moonlight; all streetlights stay off. One continuous take with no cuts: same face, same black thick-framed glasses, same white turtleneck and black trousers, same street as the first frame; no cars, no people, no new objects appear. Sound: fast splashing footsteps, heavy panting, silent night.'
  5 = 'He stands frozen in the middle of the avenue looking back over his right shoulder; a blinding white light grows quickly from the right side of the frame until it floods him. Static camera. Sound: loud low truck horn and diesel engine roar approaching fast.'
  6 = 'Extreme close-up. His eyes widen in shock as the white headlight grows brighter and brighter until it blows out the whole frame to pure white. Almost static camera. Sound: truck horn at maximum, screeching brakes.'
  8 = 'Static camera at ground level. The black glasses drop into the frame from above, hit the wet asphalt, slide a few centimeters and stop. Nothing else moves. Sound: plastic clatter on wet asphalt, short scraping slide, silence.'
  9 = 'Almost static camera with an extremely slow push-in on the black glasses lying in the middle of the wet road. Light drizzle makes tiny ripples in the puddle beside them. Nothing else moves. Sound: silence, faint drizzle, distant city hum.'
}
if (-not $prompts.ContainsKey($Plano)) { throw "Sem prompt para o plano $Plano (o plano 7 é só preto, montado na edição)." }

$ini = @("$base\keyframes\plano${nn}_realismo_4k.jpg", "$base\keyframes\plano${nn}_final_4k.jpg") | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $ini) { throw "Falta a imagem inicial: keyframes\plano${nn}_final_4k.jpg" }
$fim = "$base\keyframes\plano${nn}_fim_4k.jpg"

$args_ = @('generate','create','magi_2','--prompt',$prompts[$Plano],'--start-image',$ini,'--duration',"$Duracao",'--aspect_ratio','9:16','--resolution','1080p')
if (Test-Path $fim) { $args_ += @('--end-image',$fim) }

Write-Host "Plano $Plano | imagem: $(Split-Path $ini -Leaf)$(if (Test-Path $fim) {' + fim'})"
Write-Host ("Custo: " + (& higgsfield generate cost magi_2 --prompt 'x' --duration "$Duracao" --aspect_ratio 9:16 2>&1 | Out-String).Trim())
if ((Read-Host 'Gerar no MAGI-2? (s/n)') -ne 's') { return }

$json = & higgsfield @args_ --wait --wait-timeout 20m --json | Out-String | ConvertFrom-Json
$job = @($json)[0]
if ($job.status -ne 'completed') { throw "Geração não terminou: $($job.status) (id $($job.id))" }

New-Item -ItemType Directory -Force "$base\videos" | Out-Null
$bruto = "$base\videos\plano${nn}_magi2.mp4"
Invoke-WebRequest -Uri $job.result_url -OutFile $bruto
Write-Host "Baixado: $bruto"

$fc = '[0:v]scale=2160:3840:flags=lanczos,zoompan=z=''1.04+0.0006*on'':x=''iw/2-(iw/zoom/2)+10*sin(on*0.27)+5*sin(on*0.71)'':y=''ih/2-(ih/zoom/2)+8*sin(on*0.21+1)+4*sin(on*0.83)'':d=1:s=1080x1920:fps=25,split[base][hl];[hl]curves=all=''0/0 0.9/0 1/1'',gblur=sigma=18,colorchannelmixer=rr=1:gg=0.5:bb=0.2[glow];[base][glow]blend=all_mode=screen:all_opacity=0.25,colorbalance=rs=-0.03:bs=0.05:rh=0.04:bh=-0.04,curves=all=''0/0.02 0.25/0.2 0.75/0.8 1/0.98'',unsharp=7:7:0.9:5:5:0,rgbashift=rh=1:bh=-1,noise=alls=7:allf=t+u,vignette=PI/5,format=yuv420p[v]'
$som = "$base\audio\plano${nn}_sfx.mp3"
$saida = "$base\videos\plano${nn}_FINAL.mp4"
if (Test-Path $som) {
  & ffmpeg -hide_banner -loglevel error -y -i $bruto -i $som -filter_complex "$fc;[1:a]apad,atrim=0:$Duracao,loudnorm=I=-16:TP=-1.5:LRA=11[au]" -map '[v]' -map '[au]' -shortest -c:v libx264 -crf 15 -preset slow -c:a aac -b:a 256k $saida
} else {
  & ffmpeg -hide_banner -loglevel error -y -i $bruto -filter_complex $fc -map '[v]' -map '0:a?' -c:v libx264 -crf 15 -preset slow -c:a aac -b:a 256k $saida
}
Write-Host "Pronto: $saida"
