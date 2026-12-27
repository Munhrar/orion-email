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
