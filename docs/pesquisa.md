# Pesquisa — melhores aplicativos de email (dez/2026)

## Conclusões
- Thunderbird: cliente aberto mais completo; múltiplas contas sem limite, OpenPGP, OAuth2,
  Exchange (EWS), calendário/contatos, extensões.
- Betterbird: fork fino do Thunderbird ESR com correções e extras (lista em várias linhas,
  abas verticais, cores por conta, busca regex). Base escolhida para o Orion.
- Recursos modernos que valem copiar (de Spark/Superhuman/Mail Labs, sem o rastreamento):
  desfazer envio, enviar depois, adiar (snooze), lembrete sem resposta, modelos de resposta,
  triagem de remetentes novos (Screener), caixa unificada.
- O que evitar: clientes que passam credenciais/tokens por servidor do fabricante e carregam
  pixels de rastreamento (novo Outlook, Spark, Superhuman nesse aspecto).

## Segurança — checklist do Orion
1. OAuth2 (Gmail, Microsoft) e senhas de aplicativo; nunca senha principal em texto puro.
2. TLS direto ao provedor; sem proxy de email.
3. Imagens remotas bloqueadas por padrão; liberação por remetente.
4. OpenPGP + S/MIME; chaves no cofre do SO.
5. Anti-phishing: destaque de domínio real do remetente e do link ao passar o mouse.
6. Atualizações automáticas assinadas; código aberto MPL-2.0.

## Escala — 1000 contas
- Sem limite no cadastro; o limite prático é rede/disco, gerenciado por:
  - sincronização sob demanda e por prioridade (contas fixadas primeiro);
  - no máximo N conexões IMAP simultâneas, fila com backoff;
  - cabeçalhos primeiro, corpo/anexos sob demanda;
  - índices SQLite por conta + busca global paginada.
