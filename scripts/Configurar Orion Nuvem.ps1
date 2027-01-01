# Orion Nuvem - configuracao inicial (rodar uma vez).
# 1) Detecta as pastas sincronizadas instaladas (Google Drive, OneDrive,
#    Dropbox, MEGA, pCloud, Proton Drive) e cria "Orion Email - Anexos"
#    dentro de cada uma encontrada.
# 2) Registra o ajudante local (native messaging) para a extensao
#    "Orion Nuvem" conseguir gravar o anexo grande nessas pastas.
# Sem senha: quem sobe o arquivo e o aplicativo oficial de cada servico.

$ErrorActionPreference = 'Continue'
$base = Split-Path -Parent $MyInvocation.MyCommand.Path
Write-Host "Orion Nuvem - configurando anexos grandes pela nuvem"
Write-Host ""

$candidatas = @(
    @{ Nome = 'OneDrive';     Pasta = $env:OneDrive },
    @{ Nome = 'OneDrive';     Pasta = $env:OneDriveConsumer },
    @{ Nome = 'OneDrive';     Pasta = (Join-Path $env:USERPROFILE 'OneDrive') },
    @{ Nome = 'Google Drive'; Pasta = (Join-Path $env:USERPROFILE 'Google Drive') },
    @{ Nome = 'Google Drive'; Pasta = (Join-Path $env:USERPROFILE 'Meu Drive') },
    @{ Nome = 'Dropbox';      Pasta = (Join-Path $env:USERPROFILE 'Dropbox') },
    @{ Nome = 'MEGA';         Pasta = (Join-Path $env:USERPROFILE 'MEGAsync') },
    @{ Nome = 'MEGA';         Pasta = (Join-Path $env:USERPROFILE 'MEGA') },
    @{ Nome = 'pCloud';       Pasta = (Join-Path $env:USERPROFILE 'pCloudDrive') },
    @{ Nome = 'Proton Drive'; Pasta = (Join-Path $env:USERPROFILE 'Proton Drive') }
)
# Dropbox guarda o caminho real em %LOCALAPPDATA%\Dropbox\info.json
$infoDropbox = Join-Path $env:LOCALAPPDATA 'Dropbox\info.json'
if (Test-Path $infoDropbox) {
    try {
        $info = Get-Content $infoDropbox -Raw | ConvertFrom-Json
        if ($info.personal.path) { $candidatas += @{ Nome = 'Dropbox'; Pasta = $info.personal.path } }
        if ($info.business.path) { $candidatas += @{ Nome = 'Dropbox'; Pasta = $info.business.path } }
    } catch {}
}
# Google Drive para desktop monta como unidade (G:) na maioria dos PCs
foreach ($letra in 'G','H','I') {
    $raiz = "${letra}:\Meu Drive"
    if (Test-Path $raiz) { $candidatas += @{ Nome = 'Google Drive'; Pasta = $raiz } }
    $raiz2 = "${letra}:\My Drive"
    if (Test-Path $raiz2) { $candidatas += @{ Nome = 'Google Drive'; Pasta = $raiz2 } }
}

$encontradas = @()
$vistos = @{}
foreach ($c in $candidatas) {
    if (-not $c.Pasta) { continue }
    if (-not (Test-Path -LiteralPath $c.Pasta)) { continue }
    $chave = $c.Pasta.ToLowerInvariant()
    if ($vistos.ContainsKey($chave)) { continue }
    $vistos[$chave] = $true
    $sub = Join-Path $c.Pasta 'Orion Email - Anexos'
    New-Item -ItemType Directory -Force -Path $sub | Out-Null
    $encontradas += $c
    Write-Host ("  [ok] {0}: {1}" -f $c.Nome, $c.Pasta)
}
if ($encontradas.Count -eq 0) {
    Write-Host "  Nenhuma pasta sincronizada encontrada."
    Write-Host "  Instale o aplicativo do servico (Drive, OneDrive, Dropbox, MEGA,"
    Write-Host "  pCloud ou Proton Drive), entre na sua conta nele e rode isto de novo."
    Write-Host "  Ou use o modo OAuth (Drive/OneDrive/Dropbox) na configuracao do Orion Nuvem."
} else {
    Write-Host ""
    Write-Host "  Subpasta 'Orion Email - Anexos' criada nas pastas acima."
    Write-Host "  Dica: compartilhe essa subpasta no site do servico e cole o link"
    Write-Host "  na configuracao do Orion Nuvem, para ele ir nas mensagens."
}

# Registra o ajudante local (native messaging) no registro do usuario.
# O manifesto aponta para o .bat ao lado deste script, que chama o host .ps1.
$manifesto = Join-Path $base 'orion-nuvem-host.json'
$conteudo = @{
    name = 'orion_nuvem'
    description = 'Orion Nuvem - grava anexos grandes na pasta sincronizada'
    path = (Join-Path $base 'orion-nuvem-host.bat')
    type = 'stdio'
    # C-P5: as DUAS extensoes. So orion-nuvem (versoes antigas) em HKCU
    # sombreava o registro do instalador e barrava os botoes da Freya.
    allowed_extensions = @('freya-ia@orion-email', 'orion-nuvem@orion-email')
} | ConvertTo-Json
Set-Content -Path $manifesto -Value $conteudo -Encoding UTF8
$chave = 'HKCU:\Software\Mozilla\NativeMessagingHosts\orion_nuvem'
New-Item -Path $chave -Force | Out-Null
Set-ItemProperty -Path $chave -Name '(Default)' -Value $manifesto
Write-Host ""
Write-Host "  [ok] Ajudante local registrado (orion_nuvem)."

Write-Host ""
Write-Host "Agora, no Orion Email: Configuracoes > Composicao > Anexos >"
Write-Host "adicionar Orion Nuvem e escolher o servico. A pasta detectada e"
Write-Host "escolhida com um clique na lista (nao digite caminho). Compartilhe"
Write-Host "a pasta 'Orion Email - Anexos' no site do servico e cole o link na"
Write-Host "configuracao: sem ele, anexo grande e bloqueado com aviso."
Write-Host "Obs.: nas versoes atuais, o botao 'Configurar a nuvem de anexos'"
Write-Host "no painel da Freya faz tudo isto dentro do programa."
Write-Host ""
Read-Host "Pressione Enter para fechar"
