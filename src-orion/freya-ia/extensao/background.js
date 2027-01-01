// Freya IA — fundo do Orion Email v0.3.2.
// - Avisa atualização do GitHub (antiga removida na instalação, nunca duas).
// - Lembretes de responder / envio agendado (alarmes).
// - Aviso de email importante (remetentes VIP e palavras-chave).
// - Regras automáticas simples (palavra-chave -> marcar lido/avisar).
// - Modo foco: silencia os avisos da Freya.
// - Lembrete semanal de backup das contas.
// A Freya nunca envia email sozinha.
const REPO = "Munhrar/orion-email";
const VERSAO_ATUAL = "0.3.2";

function comparar(a, b) {
  const pa = a.replace(/^v/, "").split(/[.-]/).map(x => parseInt(x) || 0);
  const pb = b.replace(/^v/, "").split(/[.-]/).map(x => parseInt(x) || 0);
  for (let i = 0; i < Math.max(pa.length, pb.length); i++) {
    if ((pa[i] || 0) !== (pb[i] || 0)) return (pa[i] || 0) - (pb[i] || 0);
  }
  return 0;
}

async function avisar(id, titulo, mensagem) {
  const { foco } = await messenger.storage.local.get("foco");
  if (foco) return; // modo foco: sem distrações
  messenger.notifications.create(id, {
    type: "basic", iconUrl: "freya-avatar.png", title: titulo, message: mensagem,
  });
}

async function verificarAtualizacao(avisarSempre) {
  try {
    const r = await fetch(`https://api.github.com/repos/${REPO}/releases/latest`,
      { headers: { "Accept": "application/vnd.github+json" } });
    if (!r.ok) throw new Error("GitHub respondeu " + r.status);
    const rel = await r.json();
    const nova = (rel.tag_name || "").replace(/^v/, "").replace(/-windows$/, "");
    const instalador = (rel.assets || []).find(a => /instalador.*\.exe$/i.test(a.name))
      || (rel.assets || []).find(a => a.name.endsWith(".exe"));
    const resultado = { atual: VERSAO_ATUAL, nova, temNova: comparar(nova, VERSAO_ATUAL) > 0,
      url: instalador ? instalador.browser_download_url : rel.html_url, pagina: rel.html_url };
    await messenger.storage.local.set({ ultimaVerificacao: resultado });
    if (resultado.temNova || avisarSempre) {
      avisar("orion-atualizacao",
        resultado.temNova ? "Orion Email: versão nova!" : "Orion Email atualizado",
        resultado.temNova
          ? `Saiu a ${nova} (você está na ${VERSAO_ATUAL}). Clique para baixar; a antiga é removida na instalação, suas contas ficam.`
          : `Você já está na versão mais nova (${VERSAO_ATUAL}).`);
    }
    return resultado;
  } catch (e) {
    return { atual: VERSAO_ATUAL, erro: String(e) };
  }
}

messenger.notifications.onClicked.addListener(async id => {
  if (id !== "orion-atualizacao") return;
  const { ultimaVerificacao } = await messenger.storage.local.get("ultimaVerificacao");
  if (ultimaVerificacao && ultimaVerificacao.url)
    messenger.tabs.create({ url: ultimaVerificacao.url });
});

async function agendarLembrete(texto, minutos) {
  const id = "lembrete-" + Date.now();
  const { lembretes = [] } = await messenger.storage.local.get("lembretes");
  lembretes.push({ id, texto, quando: Date.now() + minutos * 60000 });
  await messenger.storage.local.set({ lembretes });
  messenger.alarms.create(id, { delayInMinutes: Math.max(1, minutos) });
  return { ok: true, id };
}

// C-P9: alarme so e criado se ainda nao existir. Recriar a cada abertura
// reiniciava a contagem de 7 dias e o backup semanal nunca disparava para
// quem abre o Orion todo dia.
async function garantirAlarme(nome, periodoMinutos) {
  try {
    const existente = await messenger.alarms.get(nome);
    if (!existente) {
      messenger.alarms.create(nome, { periodInMinutes: periodoMinutos });
    }
  } catch (e) { /* sem alarme, a conferencia na abertura abaixo cobre */ }
}

const SEMANA_MS = 7 * 24 * 60 * 60 * 1000;
async function avisarBackupSemanal() {
  await messenger.storage.local.set({ ultimoAvisoBackup: Date.now() });
  avisar("orion-backup", "Orion Email: backup das contas",
    "Hora do backup semanal: Ferramentas > Exportar perfil. Suas contas agradecem.");
}
// Conferencia na abertura: cobre alarme perdido e PC desligado na hora certa.
async function conferirBackupSemanal() {
  try {
    const { ultimoAvisoBackup } =
      await messenger.storage.local.get("ultimoAvisoBackup");
    if (!ultimoAvisoBackup) {
      await messenger.storage.local.set({ ultimoAvisoBackup: Date.now() });
    } else if (Date.now() - ultimoAvisoBackup >= SEMANA_MS) {
      await avisarBackupSemanal();
    }
  } catch (e) { /* nunca travar a abertura */ }
}
// Lembretes avulsos: rearma os futuros e entrega/limpa os vencidos.
async function rearmarLembretes() {
  try {
    const { lembretes = [] } = await messenger.storage.local.get("lembretes");
    const agora = Date.now();
    const futuros = [];
    for (const l of lembretes || []) {
      if (l.quando > agora) {
        futuros.push(l);
        messenger.alarms.create(l.id, { when: l.quando });
      } else {
        avisar(l.id, "Orion Email: lembrete da Freya", l.texto);
      }
    }
    if (futuros.length !== (lembretes || []).length) {
      await messenger.storage.local.set({ lembretes: futuros });
    }
  } catch (e) { /* nunca travar a abertura */ }
}

garantirAlarme("verificar-atualizacao", 720);
garantirAlarme("lembrete-backup", 10080);
messenger.alarms.onAlarm.addListener(async a => {
  if (a.name === "verificar-atualizacao") return verificarAtualizacao(false);
  if (a.name === "lembrete-backup") return avisarBackupSemanal();
  const { lembretes = [] } = await messenger.storage.local.get("lembretes");
  const l = lembretes.find(x => x.id === a.name);
  if (l) {
    avisar(l.id, "Orion Email: lembrete da Freya", l.texto);
    await messenger.storage.local.set({ lembretes: lembretes.filter(x => x.id !== a.name) });
  }
});
verificarAtualizacao(false);
conferirBackupSemanal();
rearmarLembretes();

async function aoChegarEmail(mensagem) {
  try {
    const cfg = await messenger.storage.local.get(["vip", "palavrasImportantes", "regras"]);
    const de = (mensagem.author || "").toLowerCase();
    const assunto = (mensagem.subject || "").toLowerCase();
    const vip = (cfg.vip || []).some(v => v && de.includes(v.toLowerCase()));
    const palavra = (cfg.palavrasImportantes || [])
      .some(p => p && assunto.includes(p.toLowerCase()));
    if (vip || palavra) {
      avisar("importante-" + mensagem.id, "Orion Email: email importante",
        `${mensagem.author || ""} — ${mensagem.subject || "(sem assunto)"}`);
    }
    for (const regra of cfg.regras || []) {
      if (!regra.palavra) continue;
      if (!(de + " " + assunto).includes(regra.palavra.toLowerCase())) continue;
      if (regra.acao === "lido" && messenger.messages.update)
        await messenger.messages.update(mensagem.id, { read: true });
      if (regra.acao === "avisar")
        avisar("regra-" + mensagem.id, "Orion Email: regra aplicada",
          `"${regra.palavra}" — ${mensagem.subject || "(sem assunto)"}`);
    }
  } catch (e) { /* nunca travar a chegada de email */ }
}
if (messenger.messages && messenger.messages.onNewMailReceived) {
  messenger.messages.onNewMailReceived.addListener((pasta, lista) => {
    for (const m of (lista && lista.messages) || []) aoChegarEmail(m);
  });
}

messenger.runtime.onMessage.addListener(msg => {
  if (!msg) return;
  if (msg.tipo === "verificar-atualizacao") return verificarAtualizacao(true);
  if (msg.tipo === "lembrete") return agendarLembrete(msg.texto, msg.minutos || 60);
});
