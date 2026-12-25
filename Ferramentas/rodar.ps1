# Roda um script dentro da Unreal. Uso:
#   rodar.ps1 cidade\3_povoar.py            -> modo rapido, sem abrir janela
#   rodar.ps1 cidade\2_blueprints.py -Editor -> editor completo escondido (necessario para criar Blueprints)
#   com -Editor -Video a placa de video fica ligada (para tirar fotos)
# Feche a Unreal antes. O registro fica em Saved\Logs\ferramenta.log
param([string]$script,[switch]$Editor,[switch]$Video,[string]$log,[int]$limite=200)
$p=Split-Path $PSScriptRoot; if(-not $log){$log="$p\Saved\Logs\ferramenta.log"}
$ue='D:\unreal\UE_5.8\Engine\Binaries\Win64'
$f=(Join-Path $PSScriptRoot $script).Replace('\','/')
Remove-Item $log -ErrorAction SilentlyContinue      # registro velho nao pode confundir a busca de erros
if($Editor){
  $env:MAPA_SAIR='1'
  $q=Start-Process "$ue\UnrealEditor.exe" -ArgumentList @("`"$p\JogoDeRoubar.uproject`"","-ExecCmds=`"py $f`"",$(if($Video){'-RenderOffscreen'}else{'-nullrhi'}),'-unattended','-nosplash','-nosound',"-abslog=`"$log`"") -PassThru
  $fim=(Get-Date).AddSeconds($limite)
  while(-not $q.WaitForExit(700)){
    # deu erro no script ou passou do tempo: fecha so a Unreal que este comando abriu
    if((Get-Date) -gt $fim -or ((Test-Path $log) -and (Select-String $log -Pattern 'LogPython: Error: +\w*Error|LogPython: Error: Traceback|Error: MAPA Traceback|MAPA Traceback' -Quiet -ErrorAction SilentlyContinue))){ Start-Sleep 1; $q.Kill(); 'interrompido'; break }
  }
}else{
  $q=Start-Process "$ue\UnrealEditor-Cmd.exe" -ArgumentList @("`"$p\JogoDeRoubar.uproject`"",'-run=pythonscript',"`"-script=$f`"",'-unattended','-nosplash','-stdout','-FullStdOutLogOutput','-nullrhi') -NoNewWindow -PassThru -Wait -RedirectStandardOutput $log
}
Get-Content $log | Where-Object { $_ -cmatch 'MAPA |LogPython: Error|AssertionError|RuntimeError|LogBlueprint: Error|Error:' -and $_ -notmatch 'Display: Log|LogConfig' } | Select-Object -First 45 | ForEach-Object { $x=$_ -replace '^\[[^\]]*\]\[[^\]]*\]',''; $x.Substring(0,[Math]::Min(420,$x.Length)) }
