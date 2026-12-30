# Configurar a nuvem de anexos - chamado pelo botao dentro do programa.
$ErrorActionPreference = "Stop"
function Achar-Pastas {
  $candidatas = @(
    @{ nome = "OneDrive"; caminho = $env:OneDrive },
    @{ nome = "Google Drive"; caminho = (Join-Path $env:USERPROFILE "Google Drive") },
    @{ nome = "Google Drive"; caminho = (Join-Path $env:USERPROFILE "Meu Drive") },
    @{ nome = "Dropbox"; caminho = (Join-Path $env:USERPROFILE "Dropbox") },
    @{ nome = "MEGA"; caminho = (Join-Path $env:USERPROFILE "MEGAsync") },
    @{ nome = "pCloud"; caminho = (Join-Path $env:USERPROFILE "pCloudDrive") },
    @{ nome = "Proton Drive"; caminho = (Join-Path $env:USERPROFILE "Proton Drive") }
  )
  $achadas = @()
  foreach ($c in $candidatas) { if ($c.caminho -and (Test-Path -LiteralPath $c.caminho)) { $achadas += $c } }
  return $achadas
}
try {
  $pastas = @(Achar-Pastas)
  if ($pastas.Count -eq 0) { throw "Nenhuma pasta sincronizada encontrada (OneDrive, Google Drive, Dropbox, MEGA, pCloud ou Proton Drive). Instale/entre em um deles e tente de novo." }
  $dados = Join-Path $env:LOCALAPPDATA "Orion Email"
  New-Item -ItemType Directory -Force -Path $dados | Out-Null
  $config = @{ pastas = @($pastas | ForEach-Object { @{ nome = $_.nome; caminho = $_.caminho } }) }
  $config | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $dados "orion-nuvem.json") -Encoding UTF8
  # Manifesto do ajudante na pasta do USUARIO (nunca Program Files/admin em silencio)
  $interno = Join-Path (Split-Path -Parent (Split-Path -Parent $PSScriptRoot)) "orion-interno"
  if (-not (Test-Path -LiteralPath $interno)) { $interno = $PSScriptRoot }
  $bat = Join-Path $interno "orion-nuvem-host.bat"
  $manifesto = @{ name = "orion_nuvem"; description = "Ajudante interno do Orion Email"; path = $bat; type = "stdio"; allowed_extensions = @("freya-ia@orion-email", "orion-nuvem@orion-email") }
  $arqManifesto = Join-Path $dados "orion-nuvem-host.json"
  $manifesto | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $arqManifesto -Encoding UTF8
  New-Item -Path "HKCU:\Software\Mozilla\NativeMessagingHosts\orion_nuvem" -Force | Out-Null
  Set-ItemProperty -Path "HKCU:\Software\Mozilla\NativeMessagingHosts\orion_nuvem" -Name "(default)" -Value $arqManifesto
  @{ ok = $true; mensagem = "Nuvem configurada: " + (($pastas | ForEach-Object { $_.nome }) -join ", ") } | ConvertTo-Json -Compress
} catch {
  @{ ok = $false; erro = $_.Exception.Message } | ConvertTo-Json -Compress
  exit 1
}
