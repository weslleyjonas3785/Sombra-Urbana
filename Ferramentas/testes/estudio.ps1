# Fotografa modelos num cenario vazio (nao abre o nivel do jogo). Uso: estudio.ps1 'mascara,armas'   grupos: elenco, armas, mascara, poses, carros
param([string]$grupos)
$p=Split-Path (Split-Path $PSScriptRoot); $env:GRUPOS=$grupos; $log="$p\Saved\Logs\estudio.log"; Remove-Item $log -ErrorAction SilentlyContinue
$q=Start-Process 'D:\unreal\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe' -ArgumentList @("`"$p\JogoDeRoubar.uproject`"",'/Engine/Maps/Entry',"-ExecCmds=`"py $PSScriptRoot/estudio.py`"".Replace('\','/'),'-RenderOffscreen','-unattended','-nosplash','-nosound',"-abslog=`"$log`"") -PassThru
$fim=(Get-Date).AddSeconds(170)
while(-not $q.WaitForExit(700)){ if((Get-Date) -gt $fim -or ((Test-Path $log) -and (Select-String $log -Pattern 'LogPython: Error: (Traceback|MAPA)' -Quiet))){ Start-Sleep 1; $q.Kill(); 'interrompido'; break } }
Get-Content $log | ? { $_ -match 'LogPython: (Error|MAPA)' } | select -First 25 | % { ($_ -replace '^\[[^\]]*\]\[[^\]]*\]','') }