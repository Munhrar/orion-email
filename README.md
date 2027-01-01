# Orion Email — Projeto

Cliente de email desktop completo, baseado no Betterbird (fork do Thunderbird, MPL-2.0),
com layout contemporâneo, IA integrada (Freya) e **sem limite de contas**.

## Princípios
- Sem limite artificial de contas ou provedores: 10, 100 ou 1000 contas.
  - Sincronização preguiçosa (lazy): só contas ativas/visíveis sincronizam; as demais ficam em repouso.
  - Fila de sincronização com limite de conexões simultâneas (ex.: 8) para não derrubar rede nem provedores.
  - Busca e lista virtualizadas (SQLite + índices) para aguentar milhões de mensagens.
- Segurança primeiro:
  - OAuth2 para Gmail/Microsoft 365; senhas de aplicativo quando o provedor exigir.
  - TLS direto com o provedor, sem servidor intermediário lendo email.
  - Bloqueio de imagens remotas e pixels de rastreamento por padrão.
  - OpenPGP e S/MIME nativos (herdados da base).
  - Aviso anti-phishing: remetente divergente, links mascarados, anexos executáveis.
  - Credenciais no cofre do sistema operacional.
- IA Freya integrada (módulo próprio, não é cópia do Muse):
  - Resumo de conversas, rascunho de resposta, classificação e priorização.
  - Regras automáticas em linguagem natural ("arquive notas fiscais da loja X").
  - Busca semântica local; provedores de IA configuráveis (local via Ollama ou API escolhida pelo usuário).
  - A IA nunca envia email sem confirmação do usuário.
- Experiência simples:
  - Tooltips em todos os botões e campos, em português claro.
  - Assistente de configuração de conta em 3 passos, detecção automática de servidor.
  - Layout contemporâneo: barra lateral de contas com cores, lista em cartões, leitura limpa, tema claro/escuro.

## Base técnica
- Fork do Betterbird 153 ESR (patches públicos em github.com/Betterbird/thunderbird-patches).
- Modificações do Orion mantidas como patches próprios + módulo de IA como extensão interna.
- Compilação via GitHub Actions (Windows/Linux/macOS), instaladores gerados automaticamente.

## Estrutura
- docs/ — pesquisa, arquitetura e plano de implementação
- src-orion/ — código dos módulos novos (IA, layout, tooltips, gerenciador de contas)
- assets/ — ícone e identidade visual

## Versão 0.2.0 (build Windows)
Interface pt-BR (pacote de idioma oficial embutido), identidade Orion completa
(branding próprio aplicado no build), instalador .exe, Freya IA embutida com
avatar, barra de menus (Ferramentas) sempre visível e auto-atualização pelo
GitHub Releases: a Freya avisa da versão nova e o botão "Atualizar o
Orion Email" dentro do programa (painel da Freya) baixa, remove a versão
antiga (perfil preservado) e instala a nova — nunca ficam duas versões
instaladas.

**Orion Nuvem (anexos grandes, Filelink):** Google Drive, OneDrive, Dropbox,
MEGA, pCloud e Proton Drive. Modo pasta sincronizada sem senha (clique em
"Configurar a nuvem de anexos" no painel da Freya; ele detecta as pastas
sozinho, sem digitar caminho, e registra o ajudante local) — é o caminho do
anexo grande, com o link da pasta compartilhada colado na configuração
(obrigatório: sem ele o anexo é bloqueado com aviso, nunca vai link morto).
Modo OAuth com o seu próprio Client ID para Drive/OneDrive/Dropbox gera link
automático por arquivo, mas só para arquivo pequeno (Drive/OneDrive até
4 MB, Dropbox até 150 MB — limite da API de cada serviço; acima disso o
Orion avisa antes e manda usar a pasta sincronizada). O endereço de retorno
OAuth aparece copiável na tela do Orion Nuvem. Na versão portátil (zip), os
botões internos e a nuvem por pasta exigem a versão instalada (instalador),
que registra o ajudante local. Detalhes e limites honestos em
`docs/nuvem.md`. Anexo acima de 100 MB sugere subir para a nuvem.

**Padrões seguros:** atualizador da base desligado (atualização só pelo
GitHub, nunca vira Betterbird), sem telemetria nem estudos, imagens remotas
bloqueadas até liberar, sem página inicial da base, ortografia pt-BR,
lembrete de anexo e encaminhar embutido. Tudo como padrão: o usuário pode
mudar nas configurações.

## Versão 0.3.0 (build Windows)
Correção do que falhou na 0.2.0 (instalador saiu com nome/ícone/idioma da
base): instalador próprio NSIS em português (Brasil) com ícone Orion
(`installer/orion-email.nsi`), que remove a versão antiga/base e nunca
deixa duas; pacote de idioma pt-BR obrigatório no build (se não baixar,
o build falha em vez de sair em inglês); nome Orion aplicado também nos
textos de locale/instalador da base, com conferência dura no build e no
programa compilado (omni.ja) — se sobrar o nome da base, aborta.

Recursos: Freya dentro do Orion para pesquisar/responder (Ollama local ou
API configurável), resumo do dia, traduzir email aberto, busca rápida,
lembrete de responder, agendar envio (rascunho + lembrete; desfazer via
"Enviar depois"), modelos prontos, assinatura bonita, aviso de email
importante (VIP/palavras), regras automáticas simples, modo foco, tema
escuro padrão, importar contas (Ferramentas > Importar), lembrete semanal
de backup (Ferramentas > Exportar perfil), senha de abertura (senha
principal), calendário e contatos da base, várias contas numa caixa só
(pastas unificadas), aviso de leitura padrão, anexo acima de 100 MB
sugere Orion Nuvem, menu Ferramentas visível, auto-atualização pelo
GitHub removendo a antiga. Mantido `--disable-mapi` (correção do build 5).

## Versao 0.3.1 (build Windows)
Correcoes da auditoria: executavel orion-email.exe de verdade (atalhos nao chamam mais ferramenta de console), identidade Orion e pt-BR na tela de boas-vindas, teste de fumaca com screenshot antes de publicar, e os botoes "Atualizar o Orion Email" e "Configurar a nuvem de anexos" dentro do programa (painel da Freya), sem arquivos .bat soltos na pasta de instalacao.

## Versao 0.3.2 (build Windows)
Correcao dos botoes internos achados na auditoria de 01/01/2027: "Atualizar
o Orion Email" funciona instalado em pasta com espaco (Program Files), nao
reinstala a mesma versao, confere o hash do instalador quando publicado, nao
fecha o programa a forca e reabre o programa se a instalacao falhar ou o UAC
for negado; "Configurar a nuvem de anexos" responde, detecta tambem Google
Drive para desktop (unidade G:) e Dropbox fora do perfil, e a extensao Orion
Nuvem usa a pasta detectada sozinha (escolha por clique se houver mais de
uma, sem digitar caminho). Segunda varredura incorporada: botoes do painel
ligados de verdade na tela, painel e tela da nuvem carregam o que ja estava
salvo (Salvar nao apaga configuracao), lembrete semanal de backup dispara
no uso normal, anexo sem link compartilhado e bloqueado com aviso (sem link
morto no email), arquivo parcial nunca sincroniza como pronto, e o modo
OAuth avisa o limite de tamanho antes de tentar (Drive/OneDrive 4 MB,
Dropbox 150 MB; anexo grande vai pela pasta sincronizada). Teste de fumaca mais rigoroso:
Freya, Orion Nuvem e langpack pt-BR ausentes no perfil derrubam o build, e
sem screenshot da primeira tela a release nao publica.
