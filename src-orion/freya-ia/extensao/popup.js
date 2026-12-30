// Freya IA — painel do Orion Email v0.3.1 (pt-BR).
const resp = document.getElementById("resposta");
const $ = id => document.getElementById(id);
const mostrar = t => { resp.textContent = t; };

async function ia(prompt) {
  const cfg = await messenger.storage.local.get(["iaEndpoint", "iaModelo", "iaChave"]);
  const modelo = cfg.iaModelo || "huihui-16k-rapido";
  if (cfg.iaEndpoint) { // API compatível com OpenAI
    const r = await fetch(cfg.iaEndpoint.replace(/\/$/, "") + "/chat/completions", {
      method: "POST",
      headers: { "Content-Type": "application/json",
        ...(cfg.iaChave ? { Authorization: "Bearer " + cfg.iaChave } : {}) },
      body: JSON.stringify({ model: modelo,
        messages: [{ role: "user", content: prompt }] }) });
    const d = await r.json();
    return d.choices[0].message.content.trim();
  }
  const r = await fetch("http://127.0.0.1:11434/api/chat", { method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ model: modelo, stream: false, think: false,
      messages: [{ role: "user", content: prompt }] }) });
  const d = await r.json();
  return d.message.content.trim();
}
const pedirIA = async prompt => {
  mostrar("Pensando...");
  try { mostrar(await ia(prompt)); }
  catch (e) { mostrar("A IA não respondeu. Abra o Ollama (127.0.0.1:11434) ou configure uma API abaixo."); }
};

$("perguntar").onclick = () => {
  const q = $("pergunta").value.trim();
  if (q) pedirIA("Você é a Freya, assistente dentro do Orion Email. " +
    "Responda em português, curto e direto, pesquisando no seu conhecimento:\n" + q);
};

$("resumo-dia").onclick = async () => {
  mostrar("Lendo os emails de hoje...");
  try {
    const hoje = new Date(); hoje.setHours(0, 0, 0, 0);
    const lista = await messenger.messages.query({ fromDate: hoje, unread: true });
    const itens = (lista.messages || []).slice(0, 30)
      .map(m => `- ${m.author || ""}: ${m.subject || "(sem assunto)"}`).join("\n");
    if (!itens) return mostrar("Nenhum email não lido de hoje. Dia limpo!");
    pedirIA("Resuma em português, por importância, estes emails de hoje:\n" + itens);
  } catch (e) { mostrar("Não consegui ler os emails: " + e); }
};

async function emailAberto() {
  const abas = await messenger.tabs.query({ active: true, currentWindow: true });
  if (!abas.length || !messenger.messageDisplay) return null;
  const m = await messenger.messageDisplay.getDisplayedMessage(abas[0].id);
  if (!m) return null;
  const completo = await messenger.messages.getFull(m.id);
  const texto = JSON.stringify(completo).slice(0, 6000);
  return { assunto: m.subject || "", texto };
}
$("traduzir").onclick = async () => {
  const m = await emailAberto().catch(() => null);
  if (!m) return mostrar("Abra um email primeiro, depois clique em Traduzir.");
  pedirIA("Traduza para português do Brasil, só a tradução:\nAssunto: " +
    m.assunto + "\n" + m.texto);
};

$("buscar").onclick = async () => {
  const q = $("busca").value.trim();
  if (!q) return;
  mostrar("Buscando...");
  try {
    let lista;
    try { lista = await messenger.messages.query({ fullText: q }); }
    catch (e) { lista = await messenger.messages.query({ subject: q }); }
    const itens = (lista.messages || []).slice(0, 20)
      .map(m => `• ${m.author || ""} — ${m.subject || "(sem assunto)"}`).join("\n");
    mostrar(itens || "Nada encontrado para: " + q);
  } catch (e) { mostrar("Busca falhou: " + e); }
};

$("lembrar").onclick = async () => {
  const texto = $("lembrete-texto").value.trim() || "Responder aquele email";
  await messenger.runtime.sendMessage({ tipo: "lembrete", texto,
    minutos: parseInt($("lembrete-quando").value, 10) });
  mostrar("Lembrete criado: " + texto);
};
$("agendar").onclick = async () => {
  const texto = $("lembrete-texto").value.trim();
  try {
    await messenger.compose.beginNew({ subject: texto || "Email agendado",
      plainTextBody: "\n\n— rascunho criado pela Freya; revise e envie quando o lembrete tocar." });
  } catch (e) { /* janela de escrita pode já estar aberta */ }
  await messenger.runtime.sendMessage({ tipo: "lembrete",
    texto: "Enviar o rascunho agendado: " + (texto || "(sem assunto)"),
    minutos: parseInt($("lembrete-quando").value, 10) });
  mostrar("Rascunho aberto e lembrete de envio criado. Nada é enviado sem você clicar.");
};

const MODELOS = {
  orcamento: ["Pedido de orçamento",
    "Olá,\n\nPoderia me passar um orçamento de ...?\nQuantidade/prazo: ...\n\nObrigado!"],
  agradecimento: ["Obrigado!",
    "Olá,\n\nMuito obrigado pela ajuda/atendimento. Ficou ótimo!\n\nAbraço."],
  cobranca: ["Lembrete amigável de pagamento",
    "Olá,\n\nPassando para lembrar do pagamento de ... com vencimento em ...\nSe já pagou, desconsidere. Obrigado!"],
  reuniao: ["Marcar reunião",
    "Olá,\n\nPodemos marcar uma reunião sobre ...?\nSugiro dia ... às ... (online ou presencial).\n\nAguardo."],
};
$("usar-modelo").onclick = async () => {
  const [assunto, corpo] = MODELOS[$("modelo").value];
  try { await messenger.compose.beginNew({ subject: assunto, plainTextBody: corpo }); }
  catch (e) { mostrar(corpo); }
};

$("assinatura").onclick = () => {
  const nome = $("ass-nome").value.trim() || "Seu Nome";
  const cargo = $("ass-cargo").value.trim();
  const contato = $("ass-contato").value.trim();
  mostrar("Copie e cole em Configurações > conta > Assinatura:\n\n" +
    `Atenciosamente,\n${nome}${cargo ? "\n" + cargo : ""}` +
    `${contato ? "\n📱 " + contato : ""}\n✉ Orion Email`);
};

$("salvar-regras").onclick = async () => {
  const lista = s => s.split(",").map(x => x.trim()).filter(Boolean);
  const regra = $("regra").value.trim();
  await messenger.storage.local.set({
    vip: lista($("vip").value),
    palavrasImportantes: lista($("palavras").value),
    regras: regra ? [{ palavra: regra, acao: "lido" }] : [],
  });
  mostrar("Avisos de email importante e regra salvos.");
};
$("foco").onclick = async () => {
  const { foco } = await messenger.storage.local.get("foco");
  await messenger.storage.local.set({ foco: !foco });
  mostrar(!foco ? "Modo foco LIGADO: sem avisos da Freya."
               : "Modo foco desligado: avisos de volta.");
};
$("tema").onclick = async () => {
  try {
    await messenger.theme.update({ colors: {
      frame: "#14141f", toolbar: "#1c1c28", toolbar_text: "#f2f2f8",
      tab_text: "#f2f2f8", popup: "#1c1c28", popup_text: "#f2f2f8" } });
    mostrar("Tema escuro Orion aplicado.");
  } catch (e) {
    mostrar("Use Configurações > Geral > Tema escuro (já vem como padrão no Orion).");
  }
};

$("importar").onclick = () => mostrar(
  "Importar contas: menu Ferramentas > Importar. Traz contas, pastas e " +
  "emails de outro programa/perfil, sem limite de contas. Depois confira " +
  "cada conta em Configurações de conta.");
$("backup").onclick = () => mostrar(
  "Backup: a Freya lembra toda semana. Faça em Ferramentas > Exportar " +
  "perfil (contas + emails num arquivo só) e guarde na nuvem ou HD externo.");
$("senha").onclick = () => mostrar(
  "Senha de abertura: Configurações > Privacidade e segurança > Senha " +
  "principal. Com ela, ninguém abre suas contas sem a senha. Não perca: " +
  "sem ela as senhas salvas não abrem.");
$("atualizar").onclick = async () => {
  mostrar("Verificando no GitHub...");
  const r = await messenger.runtime.sendMessage({ tipo: "verificar-atualizacao" });
  mostrar(r.erro ? "Não consegui verificar: " + r.erro
    : r.temNova ? `Versão nova: ${r.nova} (atual ${r.atual}). Baixe pelo aviso: a antiga é removida e suas contas ficam.`
    : `Você já está na versão mais nova (${r.atual}).`);
};
$("salvar-ia").onclick = async () => {
  await messenger.storage.local.set({
    iaEndpoint: $("ia-endpoint").value.trim(),
    iaModelo: $("ia-modelo").value.trim(),
    iaChave: $("ia-chave").value.trim(),
  });
  mostrar("IA salva. Endpoint vazio = Ollama local.");
};


// v0.3.1: atualizar e configurar nuvem DENTRO do programa (sem .bat solto)
(function(){
  const api=(typeof browser!=="undefined"?browser:chrome);
  const status=document.getElementById("orion-acoes-status");
  async function chamar(tipo,msg){
    if(status)status.textContent=msg;
    try{
      const r=await api.runtime.sendNativeMessage("orion_nuvem",{tipo});
      if(status)status.textContent=(r&&r.mensagem)?r.mensagem:"Pronto.";
    }catch(e){ if(status)status.textContent="Nao consegui: "+(e&&e.message?e.message:e)+" Reinicie o Orion Email e tente de novo."; }
  }
  const a=document.getElementById("btn-atualizar-orion");
  const c=document.getElementById("btn-configurar-nuvem");
  if(a)a.addEventListener("click",()=>chamar("atualizar-orion","Procurando atualizacao..."));
  if(c)c.addEventListener("click",()=>chamar("configurar-nuvem","Procurando suas pastas sincronizadas..."));
})();
