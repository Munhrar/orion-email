// Freya IA — módulo de inteligência do Orion Email
// Provedores configuráveis: Ollama local (padrão, privado) ou API escolhida pelo usuário.
// Regra de ouro: a Freya nunca envia, apaga ou arquiva email sem confirmação do usuário.

export const FREYA = {
  nome: "Freya",
  avatar: "assets/freya-avatar.webp", // mesmo avatar da Freya assistente
  provedorPadrao: { tipo: "ollama", url: "http://127.0.0.1:11434", modelo: "huihui-16k-rapido" },
};

export async function resumirConversa(mensagens, provedor = FREYA.provedorPadrao) {
  const texto = mensagens.map(m => `${m.remetente}: ${m.corpo}`).join("\n---\n");
  return perguntarIA(provedor,
    "Resuma esta conversa de email em português, em até 5 linhas, destacando decisões e prazos:\n" + texto);
}

export async function rascunharResposta(mensagem, instrucao, provedor = FREYA.provedorPadrao) {
  return perguntarIA(provedor,
    `Escreva um rascunho de resposta em português, tom cordial e direto.\n` +
    `Email recebido:\n${mensagem.corpo}\nInstrução do usuário: ${instrucao}`);
}

export async function classificar(mensagem, provedor = FREYA.provedorPadrao) {
  // Retorna: urgente | importante | normal | promocao | spam-provavel
  return perguntarIA(provedor,
    "Classifique este email em uma palavra: urgente, importante, normal, promocao ou spam-provavel.\n" +
    `Assunto: ${mensagem.assunto}\nDe: ${mensagem.remetente}\nTrecho: ${mensagem.trecho}`);
}

async function perguntarIA(provedor, prompt) {
  if (provedor.tipo === "ollama") {
    const r = await fetch(`${provedor.url}/api/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        model: provedor.modelo, stream: false, think: false,
        messages: [{ role: "user", content: prompt }],
      }),
    });
    const dados = await r.json();
    return dados.message.content.trim();
  }
  throw new Error("Provedor de IA não configurado. Abra Configurações > Freya IA.");
}
