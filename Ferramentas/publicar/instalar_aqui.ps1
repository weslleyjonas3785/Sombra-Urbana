# Instala a versao publicada neste PC sem abrir o jogo no fim (Ferramentas/publicar). Depois e so usar o atalho da area de trabalho.
$ErrorActionPreference='Stop'; $origem='E:\jogo da Unreal engine de roubar\Saved\Publicar\baixado_v4\SombraUrbana.exe'
$pasta="$env:LOCALAPPDATA\Programs\Sombra Urbana"; $exe="$pasta\SombraUrbana.exe"; New-Item -ItemType Directory -Force $pasta | Out-Null; Copy-Item $origem $exe -Force
$p=Start-Process $exe -WorkingDirectory $pasta -WindowStyle Minimized -PassThru; $fim=(Get-Date).AddMinutes(25); $n=0
while((Get-Date) -lt $fim -and -not $p.HasExited){
  Start-Sleep -Milliseconds 60
  try{ $n=@((Get-Content "$pasta\instalado.json" -Raw | ConvertFrom-Json).PSObject.Properties).Count }catch{}
  if($n -ge 26){ Start-Sleep -Milliseconds 120; Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue; break }
}
$mb=[int]((Get-ChildItem $pasta -Recurse -File | Measure-Object Length -Sum).Sum/1MB); $lnk=Test-Path (Join-Path ([Environment]::GetFolderPath('Desktop')) 'Sombra Urbana.lnk')
"INSTALADO arquivos=$n tamanho=$mb MB atalho=$lnk pasta=$pasta sobras=$(@(Get-ChildItem $pasta -Recurse -Filter *.novo).Count)"