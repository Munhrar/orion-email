# Atualizador interno do Orion Email v0.3.1 - chamado pelo botao dentro do programa.
$ErrorActionPreference = "Stop"
try {
  $pasta = $null
  try { $pasta = (Get-ItemProperty -Path "HKLM:\SOFTWARE\Orion Email" -Name PastaInstalacao -ErrorAction Stop).PastaInstalacao } catch {}
  if (-not $pasta -or -not (Test-Path -LiteralPath (Join-Path $pasta "orion-email.exe"))) {
    $pasta = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
  }
  if (-not (Test-Path -LiteralPath (Join-Path $pasta "orion-email.exe"))) { throw "Pasta de instalacao do Orion Email nao encontrada." }
  $desinstalador = Join-Path $pasta "Desinstalar Orion Email.exe"
  $api = Invoke-RestMethod -Uri "https://api.github.com/repos/Munhrar/orion-email/releases/latest" -Headers @{ "User-Agent" = "OrionEmail" }
  $asset = $api.assets | Where-Object { $_.name -match "instalador.*\.exe$" } | Select-Object -First 1
  if (-not $asset) { throw "Nenhum instalador encontrado na ultima versao publicada." }
  $tmp = Join-Path $env:TEMP $asset.name
  Invoke-WebRequest -Uri $asset.browser_download_url -OutFile $tmp -Headers @{ "User-Agent" = "OrionEmail" }
  # Fecha SOMENTE o Orion Email (nunca Betterbird/Thunderbird do usuario)
  Get-Process -Name "orion-email" -ErrorAction SilentlyContinue | Stop-Process -Force
  Start-Sleep -Seconds 2
  # Instala na MESMA pasta (/D= por ultimo, sem aspas - regra do NSIS)
  $proc = Start-Process -FilePath $tmp -ArgumentList "/S", "/D=$pasta" -Wait -PassThru
  if ($proc.ExitCode -ne 0) { throw "O instalador retornou codigo $($proc.ExitCode)." }
  Start-Process -FilePath (Join-Path $pasta "orion-email.exe")
} catch {
  Add-Type -AssemblyName System.Windows.Forms
  [System.Windows.Forms.MessageBox]::Show("Nao consegui atualizar o Orion Email: $($_.Exception.Message)", "Orion Email") | Out-Null
}
