# Joga sozinho um roteiro de jogar.py e guarda as fotos em testes\fotos.  Uso: jogar.ps1 rua   (roteiros: menu rua loja banco policia tiro)
param([string]$roteiro='rua',[int]$limite=150)
$p=Split-Path (Split-Path $PSScriptRoot); $env:ROTEIRO=$roteiro; $env:JOGO_SAIDA="$PSScriptRoot/jogar_$roteiro.txt".Replace('\','/')
Remove-Item "$PSScriptRoot\jogar_$roteiro.txt" -ErrorAction SilentlyContinue; New-Item -ItemType Directory -Force "$PSScriptRoot\fotos" | Out-Null
[Environment]::SetEnvironmentVariable('UE-LocalDataCachePath','D:\Sombra Urbana\Cache_da_Unreal\DerivedDataCache','Process'); $ini=Get-Date; $log="$p\Saved\Logs\jogar_$roteiro.log"
$q=Start-Process 'D:\unreal\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe' -ArgumentList @("`"$p\JogoDeRoubar.uproject`"",'-game','-windowed',$(if($env:CHEIO){'-ResX=1920'}else{'-ResX=1280'}),$(if($env:CHEIO){'-ResY=1080'}else{'-ResY=720'}),$(if($env:COM_SOM){'-log'}else{'-nosound'}),'-nosplash',$(if($env:COM_JANELA){'-log'}else{'-RenderOffscreen'}),"-ExecCmds=`"py $PSScriptRoot/jogar.py`"".Replace('\','/'),"-abslog=`"$log`"") -PassThru
try{ $q.PriorityClass='BelowNormal' }catch{}
if(-not $q.WaitForExit($limite*1000)){ $q.Kill(); 'fechado por tempo' }
$l=@(Get-Content $env:JOGO_SAIDA -Encoding utf8); $l; $n=@($l | ? { $_ -like 'FOTO *' } | % { $_.Substring(5) }); $i=0
Get-ChildItem "$p\Saved\Screenshots" -Recurse -Filter *.png | ? LastWriteTime -gt $ini | Sort-Object LastWriteTime | % { if($i -lt $n.Count){ Move-Item $_.FullName "$PSScriptRoot\fotos\$($n[$i]).png" -Force }; $i++ }
Get-Content $log | ? { $_ -cmatch 'Error:|Fatal|Accessed None|Script Msg|Failed to compile' -and $_ -notmatch 'AutomationTest' } | % { ($_ -replace '^\[[^\]]*\]\[[^\]]*\]','') } | Group-Object | Sort-Object Count -Descending | Select-Object -First 14 | % { "$($_.Count)x $($_.Name.Substring(0,[Math]::Min(330,$_.Name.Length)))" }
"$i fotos, tempo $([int]((Get-Date)-$ini).TotalSeconds)s"