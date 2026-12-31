# Passa o jogo instalado e o cache da Unreal do E: (HD) para o D: (SSD). Copia, confere, troca a juncao do C: e so entao apaga do E:. Pode rodar de novo: pula o que ja foi.
$ErrorActionPreference='Stop'; $o='E:\jogo da Unreal engine de roubar\_veio_do_C'; $d='D:\Sombra Urbana'; $l=$env:LOCALAPPDATA; New-Item -ItemType Directory -Force $d|Out-Null; $reg="$d\registro.txt"
function Diz($t){ $t; Add-Content -LiteralPath $reg -Value "$(Get-Date -Format 'dd/MM HH:mm:ss') $t" -Encoding UTF8 }
function Conta($p){ $x=robocopy $p 'C:\__nada__' /L /S /XJ /NFL /NDL /NJH /BYTES /R:0 /W:0; $n=($x|Select-String '^\s*(Files|Arquivos)\s*:\s*(\d+)').Matches[0].Groups[2].Value; $b=($x|Select-String '^\s*Bytes\s*:\s*(\d+)').Matches[0].Groups[1].Value; "$n arquivos $b bytes" }
$abertos=Get-Process|Where-Object { $_.Name -match '^(JogoDeRoubar|UnrealGame|UnrealEditor|SombraUrbana|zenserver)' }; if($abertos){ Diz "PAROU: feche antes: $($abertos.Name -join ', ')"; exit }
$partes=@(@("$l\Programs\Sombra Urbana",'Jogo_instalado',$true),@("$l\UnrealEngine\Common\Zen",'Cache_da_Unreal\Zen',$false),@("$l\UnrealEngine\Common\DerivedDataCache",'Cache_da_Unreal\DerivedDataCache',$false))
foreach($p in $partes){ $at=$p[0]; $de="$o\$($p[1])"; $para="$d\$($p[1])"
  try{
    $alvo=@((Get-Item -LiteralPath $at -Force).Target)[0]
    if($alvo -eq $para){ Diz "ja estava no D: $at"; continue }
    if($alvo -ne $de){ throw "atalho inesperado: $alvo" }
    robocopy $de $para /E /COPY:DAT /DCOPY:DAT /MT:16 /R:1 /W:1 /XJ /NFL /NDL /NJH /NJS /NP|Out-Null; if($LASTEXITCODE -ge 8){ throw "copia falhou $LASTEXITCODE" }
    $a=Conta $de; $b=Conta $para; if($a -ne $b){ throw "contagem diferente: $a / $b" }
    if($p[2]){ Get-ChildItem -LiteralPath $de -Recurse -File -Force|ForEach-Object { $q=$_.FullName.Replace($de,$para); if((Get-FileHash -LiteralPath $q).Hash -ne (Get-FileHash -LiteralPath $_.FullName).Hash){ throw "arquivo diferente: $q" } } }
    [IO.Directory]::Delete($at)
    try{ New-Item -ItemType Junction -Path $at -Target $para|Out-Null; $c=Conta "$at\."; if($c -ne $a){ throw "pelo atalho: $c" } }catch{ if(Test-Path -LiteralPath $at){ [IO.Directory]::Delete($at) }; New-Item -ItemType Junction -Path $at -Target $de|Out-Null; throw }
    cmd /c rmdir /s /q "$de"; Diz "OK $at -> $para ($a) sobra=$(Test-Path -LiteralPath $de)"
  }catch{ Diz "FALHOU $at : $($_.Exception.Message)" } }
Diz 'TERMINOU'