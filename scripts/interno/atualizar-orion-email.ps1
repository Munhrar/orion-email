# Atualizador interno do Orion Email v0.3.2 - chamado pelo botao dentro do programa.
$ErrorActionPreference = "Stop"
function Mostrar($texto) {
  Add-Type -AssemblyName System.Windows.Forms
  [System.Windows.Forms.MessageBox]::Show($texto, "Orion Email") | Out-Null
}
$pasta = $null
$fechouPrograma = $false
try {
  try { $pasta = (Get-ItemProperty -Path "HKLM:\SOFTWARE\Orion Email" -Name PastaInstalacao -ErrorAction Stop).PastaInstalacao } catch {}
  if (-not $pasta -or -not (Test-Path -LiteralPath (Join-Path $pasta "orion-email.exe"))) {
    # Este script mora em "<pasta do programa>\orion-interno": sobe UM nivel.
    # (Antes subia dois e caia em Program Files; quebrava no portatil.)
    $pasta = Split-Path -Parent $PSScriptRoot
  }
  if (-not (Test-Path -LiteralPath (Join-Path $pasta "orion-email.exe"))) { $pasta = $PSScriptRoot }
  if (-not (Test-Path -LiteralPath (Join-Path $pasta "orion-email.exe"))) { throw "Pasta de instalacao do Orion Email nao encontrada." }

  $api = Invoke-RestMethod -Uri "https://api.github.com/repos/Munhrar/orion-email/releases/latest" -Headers @{ "User-Agent" = "OrionEmail" }
  $versaoNova = $null
  if ([string]$api.tag_name -match "(\d+\.\d+\.\d+)") { $versaoNova = [version]$Matches[1] }
  $versaoAtual = $null
  $arqVersao = Join-Path $pasta "orion-version.txt"
  if (Test-Path -LiteralPath $arqVersao) {
    $txtVersao = (Get-Content -LiteralPath $arqVersao -Raw).Trim()
    if ($txtVersao -match "^(\d+\.\d+\.\d+)") { $versaoAtual = [version]$Matches[1] }
  }
  if ($versaoNova -and $versaoAtual -and $versaoNova -le $versaoAtual) {
    Mostrar "Voce ja esta na versao mais nova do Orion Email ($versaoAtual). Nada foi alterado."
    return
  }
  $asset = $api.assets | Where-Object { $_.name -match "instalador.*\.exe$" } | Select-Object -First 1
  if (-not $asset) { throw "Nenhum instalador encontrado na ultima versao publicada." }
  $pastaTmp = Join-Path $env:TEMP ("orion-email-atualizacao-" + [guid]::NewGuid().ToString("N"))
  New-Item -ItemType Directory -Force -Path $pastaTmp | Out-Null
  $tmp = Join-Path $pastaTmp $asset.name
  Invoke-WebRequest -Uri $asset.browser_download_url -OutFile $tmp -Headers @{ "User-Agent" = "OrionEmail" }
  # Se o GitHub informar o hash, confere antes de executar qualquer coisa.
  if ([string]$asset.digest -match "^sha256:([0-9a-fA-F]{64})$") {
    $hash = (Get-FileHash -LiteralPath $tmp -Algorithm SHA256).Hash
    if ($hash -ne $Matches[1]) { throw "O instalador baixado nao confere com o hash publicado. Atualizacao cancelada." }
  }
  # Fecha SOMENTE o Orion Email, do jeito normal (sem forcar): rascunho
  # aberto tem chance de ser salvo. Se nao fechar, cancela e avisa.
  $procs = @(Get-Process -Name "orion-email" -ErrorAction SilentlyContinue)
  foreach ($p in $procs) { try { [void]$p.CloseMainWindow() } catch {} }
  $limite = (Get-Date).AddSeconds(20)
  while ((Get-Date) -lt $limite -and (Get-Process -Name "orion-email" -ErrorAction SilentlyContinue)) { Start-Sleep -Milliseconds 500 }
  if (Get-Process -Name "orion-email" -ErrorAction SilentlyContinue) {
    throw "O Orion Email nao fechou (rascunho aberto?). Feche o programa e clique em Atualizar de novo; nada foi instalado."
  }
  $fechouPrograma = $true
  # Instala na MESMA pasta (/D= por ultimo, sem aspas - regra do NSIS)
  $proc = Start-Process -FilePath $tmp -ArgumentList "/S", "/D=$pasta" -Wait -PassThru
  if ($proc.ExitCode -ne 0) { throw "O instalador retornou codigo $($proc.ExitCode)." }
  Remove-Item -Recurse -Force $pastaTmp -ErrorAction SilentlyContinue
  Start-Process -FilePath (Join-Path $pasta "orion-email.exe")
} catch {
  # C-P10: instalador falhou ou UAC foi negado depois de fechar o programa:
  # reabre o Orion Email (versao que ja estava) e avisa, em vez de deixar
  # a pessoa sem programa aberto achando que atualizou.
  $reabriu = $false
  if ($fechouPrograma -and $pasta) {
    $exe = Join-Path $pasta "orion-email.exe"
    if ((Test-Path -LiteralPath $exe) -and
        -not (Get-Process -Name "orion-email" -ErrorAction SilentlyContinue)) {
      try { Start-Process -FilePath $exe; $reabriu = $true } catch {}
    }
  }
  Mostrar ("Nao consegui atualizar o Orion Email: $($_.Exception.Message)" +
    $(if ($reabriu) { " Reabri o programa na versao que ja estava instalada; suas contas nao foram mexidas." }
      elseif ($fechouPrograma) { " Abra o Orion Email de novo pelo atalho; suas contas nao foram mexidas." }
      else { "" }))
}
