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
    $json = $obj | ConvertTo-Json -Compress -Depth 5
    $bytes = [Text.Encoding]::UTF8.GetBytes($json)
    $cab = [BitConverter]::GetBytes([int]$bytes.Length)
    $saida.Write($cab, 0, 4)
    $saida.Write($bytes, 0, $bytes.Length)
    $saida.Flush()
}

# C-P6: estado da transferencia em curso. O arquivo so ganha o nome final
# depois de conferir pedacos e bytes; ate la vive com nome temporario
# .orion-parcial e, em qualquer erro/desconexao, e apagado — parcial nunca
# sincroniza como se estivesse pronto.
$pasta = $null; $nome = $null; $fluxo = $null; $destino = $null
$temporario = $null; $totalEsperado = 0; $bytesEsperados = $null
$pedacosRecebidos = 0; $bytesRecebidos = 0
function Limpar-Parcial {
    if ($null -ne $script:fluxo) { try { $script:fluxo.Close() } catch {}; $script:fluxo = $null }
    if ($script:temporario -and (Test-Path -LiteralPath $script:temporario)) {
        try { Remove-Item -LiteralPath $script:temporario -Force } catch {}
    }
    $script:temporario = $null
}
try {
    while ($true) {
        $msg = Ler-Mensagem
        if ($null -eq $msg) { Limpar-Parcial; break }
        switch ($msg.tipo) {
            'atualizar-orion' {
            $script = Join-Path $PSScriptRoot 'atualizar-orion-email.ps1'
            if (-not (Test-Path -LiteralPath $script)) { throw "atualizador interno nao encontrado: $script" }
            # F1: Start-Process junta ArgumentList com espacos SEM aspas; caminho
            # com espaco (Program Files) precisa ir entre aspas explicitas.
            $scriptAspas = '"' + $script + '"'
            Start-Process -FilePath 'powershell.exe' -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-WindowStyle','Hidden','-File',$scriptAspas -WindowStyle Hidden
            Enviar-Mensagem @{ tipo = 'resposta'; ok = $true; mensagem = 'Procurando atualizacao. Se ja estiver na versao mais nova, nada muda; se houver nova, o Orion Email fecha e reabre atualizado.' }
        }
        'configurar-nuvem' {
            $script = Join-Path $PSScriptRoot 'configurar-orion-nuvem.ps1'
            if (-not (Test-Path -LiteralPath $script)) { throw "configurador de nuvem interno nao encontrado: $script" }
            # F2: NUNCA reutilizar $saida (stream do native messaging) como variavel.
            $textoConfig = & powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$script" 2>&1 | Out-String
            $resposta = $null
            try { $resposta = $textoConfig.Trim() | ConvertFrom-Json } catch {}
            if ($null -ne $resposta -and $null -ne $resposta.ok) {
                $mensagem = if ($resposta.mensagem) { [string]$resposta.mensagem } elseif ($resposta.erro) { [string]$resposta.erro } else { 'Configuracao da nuvem concluida.' }
                Enviar-Mensagem @{ tipo = 'resposta'; ok = [bool]$resposta.ok; mensagem = $mensagem; pastas = @($resposta.pastas) }
            } else {
                Enviar-Mensagem @{ tipo = 'resposta'; ok = $false; mensagem = ('Nao consegui configurar a nuvem: ' + $textoConfig.Trim()); pastas = @() }
            }
        }
        'pastas-detectadas' {
            # A extensao nao le arquivo do disco; quem le o orion-nuvem.json
            # gravado pelo botao Configurar e este ajudante.
            $arq = Join-Path (Join-Path $env:LOCALAPPDATA 'Orion Email') 'orion-nuvem.json'
            if (Test-Path -LiteralPath $arq) {
                $config = Get-Content -LiteralPath $arq -Raw | ConvertFrom-Json
                Enviar-Mensagem @{ tipo = 'resposta'; ok = $true; mensagem = 'Pastas detectadas.'; pastas = @($config.pastas) }
            } else {
                Enviar-Mensagem @{ tipo = 'resposta'; ok = $false; mensagem = 'Nuvem ainda nao configurada: clique em Configurar a nuvem de anexos no painel da Freya.'; pastas = @() }
            }
        }
        'inicio' {
                if ($null -ne $fluxo) { throw "transferencia anterior nao terminou" }
                $pasta = [string]$msg.pasta
                # So o nome do arquivo, sem caminho (nada de escapar da pasta);
                # caractere invalido e nome reservado do Windows nao quebram.
                $nome = [IO.Path]::GetFileName([string]$msg.nome)
                foreach ($ch in [IO.Path]::GetInvalidFileNameChars()) {
                    $nome = $nome.Replace([string]$ch, "_")
                }
                if (-not $nome -or $nome -match '^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(\..*)?$') {
                    $nome = "anexo-" + $nome
                }
                $totalEsperado = 0
                if (-not [int]::TryParse([string]$msg.total, [ref]$totalEsperado) -or $totalEsperado -lt 1) {
                    throw "transferencia sem total de pedacos valido"
                }
                $bytesEsperados = $null
                if ($null -ne $msg.bytes) {
                    $b = 0L
                    if ([long]::TryParse([string]$msg.bytes, [ref]$b) -and $b -ge 0) { $bytesEsperados = $b }
                }
                $pedacosRecebidos = 0; $bytesRecebidos = 0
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
                $temporario = Join-Path $sub ($nome + "." + [guid]::NewGuid().ToString("N") + ".orion-parcial")
                $fluxo = [IO.File]::Create($temporario)
            }
            'pedaco' {
                if ($null -eq $fluxo) { throw "pedaco sem inicio" }
                $indice = -1
                if (-not [int]::TryParse([string]$msg.indice, [ref]$indice) -or $indice -ne $pedacosRecebidos) {
                    throw "pedaco fora de ordem ou repetido (esperado $pedacosRecebidos, veio $($msg.indice))"
                }
                if ($pedacosRecebidos -ge $totalEsperado) {
                    throw "pedacos a mais que o total anunciado ($totalEsperado)"
                }
                $bytes = [Convert]::FromBase64String([string]$msg.dados)
                $fluxo.Write($bytes, 0, $bytes.Length)
                $pedacosRecebidos++
                $bytesRecebidos += $bytes.Length
            }
            'fim' {
                if ($null -eq $fluxo) { throw "fim sem inicio: nada foi gravado" }
                if ($pedacosRecebidos -ne $totalEsperado) {
                    throw "transferencia incompleta: chegaram $pedacosRecebidos de $totalEsperado pedacos; arquivo parcial descartado"
                }
                if ($null -ne $bytesEsperados -and $bytesRecebidos -ne $bytesEsperados) {
                    throw "transferencia incompleta: chegaram $bytesRecebidos de $bytesEsperados bytes; arquivo parcial descartado"
                }
                $fluxo.Close(); $fluxo = $null
                # Confere de novo o nome final (pode ter surgido outro igual
                # durante a transferencia) e so entao renomeia o temporario.
                if (Test-Path -LiteralPath $destino) {
                    $i = 1
                    do {
                        $base = [IO.Path]::GetFileNameWithoutExtension($nome)
                        $ext = [IO.Path]::GetExtension($nome)
                        $destino = Join-Path (Split-Path -Parent $destino) ("{0} ({1}){2}" -f $base, $i, $ext)
                        $i++
                    } while (Test-Path -LiteralPath $destino)
                }
                Move-Item -LiteralPath $temporario -Destination $destino
                $temporario = $null
                Enviar-Mensagem @{ pronto = $true; caminho = $destino; pedacos = $pedacosRecebidos; bytes = $bytesRecebidos }
            }
            default {
                Enviar-Mensagem @{ tipo = 'resposta'; ok = $false; mensagem = "Pedido desconhecido ao ajudante do Orion Email: $($msg.tipo)" }
            }
        }
    }
} catch {
    Limpar-Parcial
    try { Enviar-Mensagem @{ erro = $_.Exception.Message } } catch {}
}
