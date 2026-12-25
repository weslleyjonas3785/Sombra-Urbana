# Gera o .exe e sobe a atualizacao para o GitHub.  Uso: Ferramentas\publicar.ps1 "o que mudou"
param([string]$nota='Atualizacao')
$env:PYTHONIOENCODING='utf-8'; $env:Path="$PSScriptRoot\publicar\programas\git\cmd;$PSScriptRoot\publicar\programas\gh\bin;$env:Path"
& "$PSScriptRoot\sons\ambiente\Scripts\python.exe" -X utf8 "$PSScriptRoot\publicar\publicar.py" $nota