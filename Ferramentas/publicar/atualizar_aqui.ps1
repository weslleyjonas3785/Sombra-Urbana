# Atualiza a copia instalada neste PC pelo proprio programa do jogo e o fecha assim que os arquivos batem com a ultima versao (nao deixa o jogo aberto).
$ErrorActionPreference='Stop'; [Net.ServicePointManager]::SecurityProtocol='Tls12'; $pasta="$env:LOCALAPPDATA\Programs\Sombra Urbana"; $exe="$pasta\SombraUrbana.exe"
if(Get-Process | Where-Object { $_.Path -like "$pasta\*" }){ 'JOGO ABERTO: nao mexi'; exit }
$man=(New-Object Net.WebClient).DownloadString('https://github.com/weslleyjonas3785/Sombra-Urbana/releases/latest/download/manifesto.json')
$t0=Get-Date; $p=Start-Process $exe -WorkingDirectory $pasta -WindowStyle Minimized -PassThru; $ok=$false
while(((Get-Date)-$t0).TotalMinutes -lt 15){
  Start-Sleep -Milliseconds 100; $txt=''; try{ $txt=Get-Content "$pasta\instalado.json" -Raw }catch{}
  $h=[regex]::Matches([string]$txt,'[0-9a-f]{40,64}') | ForEach-Object { $_.Value }; $falta=@($h | Where-Object { $man -notmatch $_ }).Count
  if($h.Count -ge 26 -and $falta -eq 0){ $ok=$true; break }
  if($p.HasExited -and -not (Get-Process SombraUrbana -ErrorAction SilentlyContinue)){ break }
}
Get-Process | Where-Object { $_.Path -like "$pasta\*" } | Stop-Process -Force
"ATUALIZADO ok=$ok em $([int]((Get-Date)-$t0).TotalSeconds)s arquivos=$($h.Count) diferentes=$falta sobras=$(@(Get-ChildItem $pasta -Recurse -Filter *.novo).Count)"