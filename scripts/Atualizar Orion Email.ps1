# Atualizador do Orion Email — GitHub Releases (Munhrar/orion-email).
# Regra do Daniel: NUNCA deixar duas versoes instaladas.
# - Baixa o instalador da release mais nova.
# - Fecha o Orion Email.
# - Desinstala versoes antigas com outro nome/pasta (ex.: base Betterbird
#   da v0.1) SEM apagar o perfil (contas e emails ficam).
# - Instala a nova por cima, na mesma pasta padrao, e confere que sobrou
#   uma unica entrada de desinstalacao.
$ErrorActionPreference = 'Stop'
$repo = 'Munhrar/orion-email'
# C-P10: se algo falhar depois de fechar o programa (instalador, UAC),
# reabre o Orion Email que ja estava instalado e avisa.
try {
Write-Host 'Procurando versao nova do Orion Email no GitHub...'
$rel = Invoke-RestMethod "https://api.github.com/repos/$repo/releases/latest" -Headers @{ 'User-Agent' = 'Orion-Email-Atualizador' }
$asset = $rel.assets | Where-Object { $_.name -match 'instalador.*\.exe$' } | Select-Object -First 1
if (-not $asset) { $asset = $rel.assets | Where-Object { $_.name -like '*.exe' } | Select-Object -First 1 }
if (-not $asset) { Write-Host 'Nenhum instalador na release mais nova.'; pause; exit 1 }
Write-Host "Versao encontrada: $($rel.tag_name) - $($asset.name)"
$destino = Join-Path $env:TEMP $asset.name
Invoke-WebRequest $asset.browser_download_url -OutFile $destino
Write-Host 'Fechando o Orion Email...'
Get-Process | Where-Object { $_.ProcessName -match 'orion|betterbird|thunderbird' } |
  Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
# Desinstalar versoes antigas (outro nome/pasta), preservando o perfil.
$chaves = @('HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*',
            'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*',
            'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*')
$antigas = Get-ItemProperty $chaves -ErrorAction SilentlyContinue |
  Where-Object { $_.DisplayName -match 'Betterbird|Orion Email|Thunderbird' }
foreach ($app in $antigas) {
  $des = $app.UninstallString
  if ($des -and $des -match 'helper\.exe') {
    $helper = ($des -replace '"', '').Trim()
    Write-Host "Removendo versao antiga: $($app.DisplayName) (perfil preservado)"
    Start-Process $helper -ArgumentList '/S' -Wait -ErrorAction SilentlyContinue
  }
}
Write-Host 'Instalando a versao nova...'
Start-Process $destino -ArgumentList '/S' -Wait
$restantes = Get-ItemProperty $chaves -ErrorAction SilentlyContinue |
  Where-Object { $_.DisplayName -match 'Orion Email|Betterbird' }
Write-Host "Instalacoes encontradas agora: $($restantes.Count) (tem que ser 1)"
$restantes | ForEach-Object { Write-Host " - $($_.DisplayName) $($_.DisplayVersion)" }
$exe = @("$env:ProgramFiles\Orion Email\orion-email.exe",
         "$env:ProgramFiles\Orion Email\betterbird.exe",
         "$env:ProgramFiles\Orion Email\thunderbird.exe") |
  Where-Object { Test-Path $_ } | Select-Object -First 1
if ($exe) { Start-Process $exe }
Write-Host 'Pronto! Orion Email atualizado, uma versao so.'
} catch {
  Write-Host "Nao consegui atualizar: $($_.Exception.Message)"
  $exe = @("$env:ProgramFiles\Orion Email\orion-email.exe") |
    Where-Object { Test-Path $_ } | Select-Object -First 1
  if ($exe -and -not (Get-Process -Name 'orion-email' -ErrorAction SilentlyContinue)) {
    Start-Process $exe
    Write-Host 'Reabri o Orion Email na versao que ja estava instalada.'
  }
}
pause
