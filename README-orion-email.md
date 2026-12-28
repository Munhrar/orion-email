<p align="center">
  <img src="banner.png" alt="Orion Email — Cliente de e-mail completo, sem limite de contas, com IA integrada" width="100%">
</p>

Cliente de e-mail desktop **completo e funcional**, construído como fork do
[Betterbird](https://www.betterbird.eu/) (que por sua vez é um fork do
Thunderbird) — não é um programa feito do zero nem entregue em partes: a
base é um cliente de e-mail maduro, com layout contemporâneo, IA integrada
e **sem nenhum limite de contas ou provedores**.

> ⚠️ **Estado atual: em desenvolvimento.** A compilação Linux da base já
> foi concluída e a compilação para Windows está em andamento. Ainda não há
> instalador público para baixar — quando houver, ele aparecerá na aba
> **Releases** deste repositório.

## Destaques

- **Sem limite de contas** — 10, 100 ou 1000 contas, sem teto artificial.
  Sincronização preguiçosa (só contas ativas/visíveis sincronizam; as
  demais ficam em repouso) e fila de sincronização com limite de conexões
  simultâneas, para não derrubar a rede nem os provedores. Busca e lista
  virtualizadas (SQLite + índices) para aguentar milhões de mensagens.
- **IA Freya integrada** — módulo próprio (não é cópia de nenhum assistente
  comercial): resumo de conversas, rascunho de resposta, classificação e
  priorização, regras automáticas em linguagem natural ("arquive notas
  fiscais da loja X") e busca semântica local. Provedores de IA
  configuráveis (local via Ollama ou API escolhida pelo usuário). **A IA
  nunca envia e-mail sem confirmação do usuário.**
- **Importação de tudo** — perfis do Thunderbird/Betterbird, Outlook
  (`.pst`), Gmail/Google Takeout (`.mbox`), arquivos `.eml` soltos e listas
  de contas em CSV sem limite de linhas. Senhas não são importadas em texto
  puro.
- **Tooltips em português claro** em todos os botões e campos, para ninguém
  precisar adivinhar o que cada coisa faz.
- **Layout contemporâneo** — barra lateral de contas com cores, lista em
  cartões, leitura limpa, tema claro/escuro e assistente de configuração
  de conta em 3 passos, com detecção automática de servidor.
- **Segurança primeiro** — OAuth2 para Gmail/Microsoft 365, TLS direto com
  o provedor (sem servidor intermediário lendo e-mail), bloqueio de imagens
  remotas e pixels de rastreamento por padrão, OpenPGP e S/MIME nativos
  (herdados da base), aviso anti-phishing e credenciais no cofre do
  sistema operacional.

## Como usar

Ainda não há versão pública para instalar. O desenvolvimento e a
compilação acontecem neste repositório:

- A compilação roda via **GitHub Actions** (aba **Actions**), gerando a
  base do cliente para Linux e Windows.
- Quando a primeira versão utilizável estiver pronta, o instalador será
  publicado na aba **Releases**.

## Base técnica

- Fork do **Betterbird 153 ESR** (patches públicos em
  [github.com/Betterbird/thunderbird-patches](https://github.com/Betterbird/thunderbird-patches)).
- Modificações do Orion mantidas como patches próprios + módulo de IA como
  extensão interna.
- Compilação via GitHub Actions.

## Estrutura do repositório

- `docs/` — pesquisa, arquitetura e plano de implementação
- `src-orion/` — código dos módulos novos (IA, layout, tooltips,
  gerenciador de contas)
- `assets/` — ícone e identidade visual
- `branding-orion/` — identidade do Orion Email

## Licença

Base Betterbird/Thunderbird sob **MPL-2.0**. As modificações e módulos do
Orion seguem a mesma licença da base.
