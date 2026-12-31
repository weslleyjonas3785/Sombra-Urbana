# Leva para o E: o que o jogo ocupava no C: e deixa no lugar um atalho de pasta (juncao). Copia, confere, troca e so entao apaga do C:. Pode rodar de novo: pula o que ja foi.
$ErrorActionPreference='Stop'; $d='E:\jogo da Unreal engine de roubar\_veio_do_C'; $l=$env:LOCALAPPDATA; $reg="$d\registro.txt"; New-Item -ItemType Directory -Force $d|Out-Null
function Diz($t){ $t; Add-Content -LiteralPath $reg -Value "$(Get-Date -Format 'dd/MM HH:mm:ss') $t" -Encoding UTF8 }
function Conta($p){ $x=robocopy $p 'C:\__nada__' /L /S /XJ /NFL /NDL /NJH /BYTES /R:0 /W:0; $n=($x|Select-String '^\s*(Files|Arquivos)\s*:\s*(\d+)').Matches[0].Groups[2].Value; $b=($x|Select-String '^\s*Bytes\s*:\s*(\d+)').Matches[0].Groups[1].Value; "$n arquivos $b bytes" }
$abertos=Get-Process|Where-Object { $_.Name -match '^(JogoDeRoubar|UnrealGame|UnrealEditor|SombraUrbana|zenserver)' }; if($abertos){ Diz "PAROU: feche antes: $($abertos.Name -join ', ')"; exit }
$partes=@(@("$l\Programs\Sombra Urbana",'Jogo_instalado',$true),@("$l\UnrealEngine\Common\Zen",'Cache_da_Unreal\Zen',$false),@("$l\UnrealEngine\Common\DerivedDataCache",'Cache_da_Unreal\DerivedDataCache',$false),@("$l\Temp\claude\s\428556813452",'Trabalho_antigo',$false))
foreach($p in $partes){ $de=$p[0]; $para="$d\$($p[1])"
  try{
    if(-not (Test-Path -LiteralPath $de)){ Diz "nao existe: $de"; continue }
    if((Get-Item -LiteralPath $de -Force).LinkType){ Diz "ja estava no E: $de"; continue }
    if(Test-Path -LiteralPath "${de}_antigo"){ Diz "PULOU: sobrou ${de}_antigo"; continue }
    robocopy $de $para /E /COPY:DAT /DCOPY:DAT /MT:16 /R:1 /W:1 /XJ /NFL /NDL /NJH /NJS /NP|Out-Null; if($LASTEXITCODE -ge 8){ throw "copia falhou $LASTEXITCODE" }
    $a=Conta $de; $b=Conta $para; if($a -ne $b){ throw "contagem diferente: $a / $b" }
    if($p[2]){ Get-ChildItem -LiteralPath $de -Recurse -File -Force|ForEach-Object { $q=$_.FullName.Replace($de,$para); if((Get-FileHash -LiteralPath $q).Hash -ne (Get-FileHash -LiteralPath $_.FullName).Hash){ throw "arquivo diferente: $q" } } }
    Rename-Item -LiteralPath $de -NewName ((Split-Path $de -Leaf)+'_antigo')
    try{ New-Item -ItemType Junction -Path $de -Target $para|Out-Null; $c=Conta "$de\."; if($c -ne $a){ throw "pelo atalho: $c" } }catch{ if((Get-Item -LiteralPath $de -Force -ErrorAction SilentlyContinue).LinkType){ [IO.Directory]::Delete($de) }; Rename-Item -LiteralPath "${de}_antigo" -NewName (Split-Path $de -Leaf); throw }
    cmd /c rmdir /s /q "${de}_antigo"; Diz "OK $de -> $para ($a) sobra=$(Test-Path -LiteralPath "${de}_antigo")"
  }catch{ Diz "FALHOU $de : $($_.Exception.Message)" } }
Diz "TERMINOU livre no C: $([math]::Round((Get-PSDrive C).Free/1GB,1)) GB"