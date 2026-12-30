# Orion Nuvem - ajudante local (native messaging) do Orion Email.
# Recebe o anexo grande da extensao "Orion Nuvem" em pedacos (base64) e
# grava em "<pasta sincronizada>\Orion Email - Anexos\<arquivo>".
# O aplicativo do servico (Drive/OneDrive/Dropbox/MEGA/pCloud/Proton)
# sobe o arquivo sozinho. Nenhuma senha e usada aqui.
# Protocolo: mensagens JSON com prefixo de 4 bytes (tamanho, little-endian),
# padrao do native messaging do Firefox/Thunderbird.

$ErrorActionPreference = 'Stop'
$entrada = [Console]::OpenStandardInput()
$saida = [Console]::OpenStandardOutput()

function Ler-Mensagem {
    $cab = New-Object byte[] 4
    $lidos = 0
    while ($lidos -lt 4) {
        $n = $entrada.Read($cab, $lidos, 4 - $lidos)
        if ($n -le 0) { return $null }
        $lidos += $n
    }
    $tam = [BitConverter]::ToInt32($cab, 0)
    if ($tam -le 0 -or $tam -gt 10485760) { throw "mensagem invalida" }
    $buf = New-Object byte[] $tam
    $lidos = 0
    while ($lidos -lt $tam) {
        $n = $entrada.Read($buf, $lidos, $tam - $lidos)
        if ($n -le 0) { throw "conexao cortada" }
        $lidos += $n
    }
    return [Text.Encoding]::UTF8.GetString($buf) | ConvertFrom-Json
}

function Enviar-Mensagem($obj) {
    $json = $obj | ConvertTo-Json -Compress
    $bytes = [Text.Encoding]::UTF8.GetBytes($json)
    $cab = [BitConverter]::GetBytes([int]$bytes.Length)
    $saida.Write($cab, 0, 4)
    $saida.Write($bytes, 0, $bytes.Length)
    $saida.Flush()
}

try {
    $pasta = $null; $nome = $null; $fluxo = $null; $destino = $null
    while ($true) {
        $msg = Ler-Mensagem
        if ($null -eq $msg) { break }
        switch ($msg.tipo) {
            'atualizar-orion' {
            $script = Join-Path $PSScriptRoot 'atualizar-orion-email.ps1'
            Start-Process -FilePath 'powershell.exe' -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-WindowStyle','Hidden','-File',$script -WindowStyle Hidden
            Enviar-Mensagem @{ tipo = 'resposta'; ok = $true; mensagem = 'Atualizacao iniciada. O Orion Email vai fechar e reabrir atualizado.' }
        }
        'configurar-nuvem' {
            $script = Join-Path $PSScriptRoot 'configurar-orion-nuvem.ps1'
            $saida = & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $script 2>&1 | Out-String
            Enviar-Mensagem @{ tipo = 'resposta'; ok = ($saida -match 'ok.:true'); mensagem = $saida.Trim() }
        }
        'inicio' {
                $pasta = [string]$msg.pasta
                # So o nome do arquivo, sem caminho (nada de escapar da pasta)
                $nome = [IO.Path]::GetFileName([string]$msg.nome)
                if (-not $pasta -or -not (Test-Path -LiteralPath $pasta)) {
                    throw "pasta sincronizada nao encontrada: $pasta"
                }
                $sub = Join-Path $pasta 'Orion Email - Anexos'
                New-Item -ItemType Directory -Force -Path $sub | Out-Null
                $destino = Join-Path $sub $nome
                # Nao sobrescreve: se ja existe, acrescenta numero
                $i = 1
                while (Test-Path -LiteralPath $destino) {
                    $base = [IO.Path]::GetFileNameWithoutExtension($nome)
                    $ext = [IO.Path]::GetExtension($nome)
                    $destino = Join-Path $sub ("{0} ({1}){2}" -f $base, $i, $ext)
                    $i++
                }
                $fluxo = [IO.File]::Create($destino)
            }
            'pedaco' {
                if ($null -eq $fluxo) { throw "pedaco sem inicio" }
                $bytes = [Convert]::FromBase64String([string]$msg.dados)
                $fluxo.Write($bytes, 0, $bytes.Length)
            }
            'fim' {
                if ($null -ne $fluxo) { $fluxo.Close(); $fluxo = $null }
                Enviar-Mensagem @{ pronto = $true; caminho = $destino }
            }
        }
    }
} catch {
    if ($null -ne $fluxo) { try { $fluxo.Close() } catch {} }
    try { Enviar-Mensagem @{ erro = $_.Exception.Message } } catch {}
}
