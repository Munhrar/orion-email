// Freya IA — painel do Orion Email v0.3.2 (pt-BR).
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

// C-P8: abrir o painel carrega o que ja esta salvo nos campos. Sem isso,
// clicar Salvar sem redigitar apagava regras, endpoint, modelo e chave.
// Salvar espera o carregamento terminar; se ele falhar, nao salva por cima.
let regraCarregada = "";
function rotuloFoco(foco) {
  $("foco").textContent = foco
    ? "Modo foco: LIGADO (clique para desligar)"
    : "Modo foco: desligado (clique para ligar)";
}
const carregamento = (async () => {
  const cfg = await messenger.storage.local.get(
    ["vip", "palavrasImportantes", "regras", "foco",
     "iaEndpoint", "iaModelo", "iaChave"]);
  $("vip").value = (cfg.vip || []).join(", ");
  $("palavras").value = (cfg.palavrasImportantes || []).join(", ");
  const regraTela = (cfg.regras || []).find(r => r && r.acao === "lido");
  regraCarregada = regraTela ? (regraTela.palavra || "") : "";
  $("regra").value = regraCarregada;
  $("ia-endpoint").value = cfg.iaEndpoint || "";
  $("ia-modelo").value = cfg.iaModelo || "";
  $("ia-chave").value = cfg.iaChave || "";
  rotuloFoco(!!cfg.foco);
  return true;
})().catch(e => {
  mostrar("Não consegui carregar suas configurações salvas (" + e +
    "). Não vou salvar por cima para não apagar nada; feche e abra o painel.");
  return false;
});

$("salvar-regras").onclick = async () => {
  if (!(await carregamento)) return;
  const lista = s => s.split(",").map(x => x.trim()).filter(Boolean);
  const regra = $("regra").value.trim();
  // Preserva regras que nao sao a desta tela (ex.: acao "avisar").
  const { regras: regrasAtuais = [] } =
    await messenger.storage.local.get("regras");
  const outras = (regrasAtuais || []).filter(r =>
    !(r && r.acao === "lido" && r.palavra === regraCarregada));
  await messenger.storage.local.set({
    vip: lista($("vip").value),
    palavrasImportantes: lista($("palavras").value),
    regras: regra ? outras.concat([{ palavra: regra, acao: "lido" }]) : outras,
  });
  regraCarregada = regra;
  mostrar("Avisos de email importante e regra salvos.");
};
$("foco").onclick = async () => {
  const { foco } = await messenger.storage.local.get("foco");
  await messenger.storage.local.set({ foco: !foco });
  rotuloFoco(!foco);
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
  if (!(await carregamento)) return;
  const endpoint = $("ia-endpoint").value.trim();
  const chave = $("ia-chave").value.trim();
  // Endpoint preenchido sem ser endereco valido nao salva como sucesso.
  if (endpoint && !/^https?:\/\/\S+$/.test(endpoint)) {
    mostrar("Endpoint inválido: cole o endereço completo da API " +
      "(começando com https://) ou deixe vazio para usar o Ollama local. Nada foi salvo.");
    return;
  }
  await messenger.storage.local.set({
    iaEndpoint: endpoint,
    iaModelo: $("ia-modelo").value.trim(),
    iaChave: chave,
  });
  mostrar("IA salva. Endpoint vazio = Ollama local.");
};


// v0.3.2: atualizar e configurar nuvem DENTRO do programa (sem .bat solto).
// C-F1: o <script> fica depois dos botoes no popup.html; mesmo assim, se um
// botao nao for encontrado, o erro aparece na tela (nunca falha calado).
(function () {
  const api = (typeof browser !== "undefined" ? browser : chrome);
  const status = document.getElementById("orion-acoes-status");
  function avisar(texto) {
    if (status) status.textContent = texto;
    else mostrar(texto);
  }
  async function chamar(tipo, msg) {
    avisar(msg);
    try {
      const r = await api.runtime.sendNativeMessage("orion_nuvem", { tipo });
      avisar((r && (r.mensagem || r.erro)) ? (r.mensagem || r.erro) : "Pronto.");
    } catch (e) {
      const detalhe = String((e && e.message) || e || "");
      // C-P4: sem ajudante registrado (ex.: versao portatil em zip, que nao
      // registra nada), o botao explica o caminho em vez de so falhar.
      if (/native|host|ajudante|not found|no such|inexistente/i.test(detalhe)) {
        avisar("O ajudante local do Orion Email não foi encontrado neste " +
          "computador. Ele é registrado pela versão instalada (instalador). " +
          "Se você está usando a versão portátil (zip), instale pelo " +
          "instalador para os botões Atualizar/Configurar nuvem e os anexos " +
          "grandes pela pasta sincronizada funcionarem. Se já instalou, " +
          "reinicie o Orion Email e tente de novo.");
      } else {
        avisar("Não consegui: " + detalhe +
          " Reinicie o Orion Email e tente de novo.");
      }
    }
  }
  function ligar() {
    const a = document.getElementById("btn-atualizar-orion");
    const c = document.getElementById("btn-configurar-nuvem");
    if (!a || !c) {
      avisar("Erro interno do painel: os botões Atualizar/Configurar nuvem " +
        "não foram encontrados na tela. Feche e abra o painel; se continuar, " +
        "reinstale o Orion Email pelo instalador (suas contas ficam).");
      return;
    }
    a.addEventListener("click", () =>
      chamar("atualizar-orion", "Procurando atualização..."));
    c.addEventListener("click", () =>
      chamar("configurar-nuvem", "Procurando suas pastas sincronizadas..."));
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", ligar);
  } else {
    ligar();
  }
})();
