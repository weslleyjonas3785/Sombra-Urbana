# Abre o jogo de verdade numa janela, visita as cenas de testar.py, mostra as medidas e guarda as fotos em testes\fotos
# Uso: testar.ps1            (todas)      testar.ps1 pizzaria,banco   (so algumas)
param([string[]]$cenas)
$p=Split-Path (Split-Path $PSScriptRoot); $env:CENAS=($cenas -join ','); $env:JOGO_SAIDA="$PSScriptRoot/resultado.txt".Replace('\','/')
Remove-Item "$PSScriptRoot\resultado.txt" -ErrorAction SilentlyContinue; New-Item -ItemType Directory -Force "$PSScriptRoot\fotos" | Out-Null
$ini=Get-Date; $log="$p\Saved\Logs\teste.log"
$q=Start-Process 'D:\unreal\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe' -ArgumentList @("`"$p\JogoDeRoubar.uproject`"",'-game','-windowed','-ResX=1600','-ResY=900','-nosound','-nosplash',"-ExecCmds=`"py $PSScriptRoot/testar.py`"".Replace('\','/'),"-abslog=`"$log`"") -PassThru
if(-not $q.WaitForExit(170000)){ $q.Kill(); 'fechado por tempo' }
Get-Content "$PSScriptRoot\resultado.txt" -Encoding utf8
$n=@(Get-Content "$PSScriptRoot\resultado.txt" -Encoding utf8 | ForEach-Object { ($_ -split ':')[0] }); $i=0
Get-ChildItem "$p\Saved\Screenshots" -Recurse -Filter *.png | Where-Object LastWriteTime -gt $ini | Sort-Object LastWriteTime | ForEach-Object { Copy-Item $_.FullName "$PSScriptRoot\fotos\$($n[$i]).png" -Force; $i++ }
Get-Content $log | Where-Object { $_ -cmatch 'Error:|Fatal|Accessed None|Failed to compile' -and $_ -notmatch 'AutomationTest' } | Select-Object -First 8 | ForEach-Object { $_.Substring(0,[Math]::Min(300,$_.Length)) }
"$i fotos, tempo $([int]((Get-Date)-$ini).TotalSeconds)s"
