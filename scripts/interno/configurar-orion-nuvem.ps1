# Configurar a nuvem de anexos - chamado pelo botao dentro do programa.
$ErrorActionPreference = "Stop"
function Achar-Pastas {
  # C-P7: mesma deteccao completa do script antigo (Configurar Orion
  # Nuvem.ps1). O interno tinha regredido para caminhos fixos no perfil e
  # nao achava o Google Drive para desktop (unidade G:) nem Dropbox fora
  # do perfil (caminho real no info.json).
  $candidatas = @(
    @{ nome = "OneDrive"; caminho = $env:OneDrive },
    @{ nome = "OneDrive"; caminho = $env:OneDriveConsumer },
    @{ nome = "OneDrive"; caminho = (Join-Path $env:USERPROFILE "OneDrive") },
    @{ nome = "Google Drive"; caminho = (Join-Path $env:USERPROFILE "Google Drive") },
    @{ nome = "Google Drive"; caminho = (Join-Path $env:USERPROFILE "Meu Drive") },
    @{ nome = "Dropbox"; caminho = (Join-Path $env:USERPROFILE "Dropbox") },
    @{ nome = "MEGA"; caminho = (Join-Path $env:USERPROFILE "MEGAsync") },
    @{ nome = "MEGA"; caminho = (Join-Path $env:USERPROFILE "MEGA") },
    @{ nome = "pCloud"; caminho = (Join-Path $env:USERPROFILE "pCloudDrive") },
    @{ nome = "Proton Drive"; caminho = (Join-Path $env:USERPROFILE "Proton Drive") }
  )
  # Dropbox guarda o caminho real em %LOCALAPPDATA%\Dropbox\info.json
  # (pessoal e/ou empresa, inclusive fora do perfil do usuario).
  $infoDropbox = Join-Path $env:LOCALAPPDATA "Dropbox\info.json"
  if (Test-Path -LiteralPath $infoDropbox) {
    try {
      $info = Get-Content -LiteralPath $infoDropbox -Raw | ConvertFrom-Json
      if ($info.personal.path) { $candidatas += @{ nome = "Dropbox"; caminho = [string]$info.personal.path } }
      if ($info.business.path) { $candidatas += @{ nome = "Dropbox"; caminho = [string]$info.business.path } }
    } catch {}
  }
  # Google Drive para desktop monta como unidade virtual (G:, H:, I:).
  foreach ($letra in "G", "H", "I") {
    foreach ($nomePasta in "Meu Drive", "My Drive") {
      $raiz = "${letra}:\$nomePasta"
      if (Test-Path -LiteralPath $raiz) {
        $candidatas += @{ nome = "Google Drive"; caminho = $raiz }
      }
    }
  }
  $achadas = @(); $vistos = @{}
  foreach ($c in $candidatas) {
    if (-not $c.caminho) { continue }
    # Dedupe sem diferenciar maiusculas nem barra final (OneDrive e
    # OneDriveConsumer costumam apontar para a mesma pasta).
    $chave = ([string]$c.caminho).TrimEnd("\").ToLowerInvariant()
    if ($vistos.ContainsKey($chave)) { continue }
    if (-not (Test-Path -LiteralPath $c.caminho)) { continue }
    $vistos[$chave] = $true
    # Cria ja a subpasta dos anexos: e ela que a pessoa compartilha no site
    # do servico para colar o link (obrigatorio no modo pasta, C-P1).
    try {
      New-Item -ItemType Directory -Force -Path (Join-Path $c.caminho "Orion Email - Anexos") | Out-Null
    } catch {}
    $achadas += $c
  }
  return $achadas
}
try {
  $pastas = @(Achar-Pastas)
  if ($pastas.Count -eq 0) { throw "Nenhuma pasta sincronizada encontrada (OneDrive, Google Drive, Dropbox, MEGA, pCloud ou Proton Drive). Instale/entre em um deles e tente de novo." }
  $dados = Join-Path $env:LOCALAPPDATA "Orion Email"
  New-Item -ItemType Directory -Force -Path $dados | Out-Null
  $config = @{ pastas = @($pastas | ForEach-Object { @{ nome = $_.nome; caminho = $_.caminho } }) }
  $config | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $dados "orion-nuvem.json") -Encoding UTF8
  # O ajudante (.bat + host .ps1) mora AO LADO deste script, em orion-interno.
  # (Antes subia dois niveis e caia fora da pasta do programa.)
  $bat = Join-Path $PSScriptRoot "orion-nuvem-host.bat"
  if (-not (Test-Path -LiteralPath $bat)) { throw "Ajudante da nuvem nao encontrado ao lado do configurador: $bat" }
  $manifesto = @{ name = "orion_nuvem"; description = "Ajudante interno do Orion Email"; path = $bat; type = "stdio"; allowed_extensions = @("freya-ia@orion-email", "orion-nuvem@orion-email") }
  $arqManifesto = Join-Path $dados "orion-nuvem-host.json"
  $manifesto | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $arqManifesto -Encoding UTF8
  # C-P5: reescreve o registro HKCU por inteiro, com as DUAS extensoes.
  # Registro antigo (script das versoes anteriores, so orion-nuvem) em HKCU
  # sombreava o do instalador (HKLM) e barrava a Freya; rodar este
  # configurador (botao no painel ou Detectar na tela da nuvem, que a
  # extensao antiga ja permitia) migra o registro para o manifesto novo.
  New-Item -Path "HKCU:\Software\Mozilla\NativeMessagingHosts\orion_nuvem" -Force | Out-Null
  Set-ItemProperty -Path "HKCU:\Software\Mozilla\NativeMessagingHosts\orion_nuvem" -Name "(default)" -Value $arqManifesto
  @{ ok = $true; mensagem = "Nuvem configurada: " + (($pastas | ForEach-Object { $_.nome }) -join ", ") + ". A extensao Orion Nuvem usa a pasta detectada sozinha (se houver mais de uma, escolha com um clique na tela da nuvem)."; pastas = @($pastas | ForEach-Object { @{ nome = $_.nome; caminho = $_.caminho } }) } | ConvertTo-Json -Depth 4 -Compress
} catch {
  @{ ok = $false; erro = $_.Exception.Message } | ConvertTo-Json -Compress
  exit 1
}
