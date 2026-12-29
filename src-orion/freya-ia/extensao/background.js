// Freya IA — fundo: verifica atualização do Orion Email no GitHub Releases.
// Regra do Daniel: atualizar por cima / remover a antiga — nunca duas versões.
// Quem instala é o "Atualizar Orion Email.bat" que vai na pasta do programa
// (ele desinstala a versão antiga de outro nome/pasta antes de instalar a nova,
// preservando o perfil com as contas). Aqui a Freya avisa e abre o download.
const REPO = "Munhrar/orion-email";
const VERSAO_ATUAL = "0.2.0";

function comparar(a, b) {
  const pa = a.replace(/^v/, "").split(/[.-]/).map(x => parseInt(x) || 0);
  const pb = b.replace(/^v/, "").split(/[.-]/).map(x => parseInt(x) || 0);
  for (let i = 0; i < Math.max(pa.length, pb.length); i++) {
    if ((pa[i] || 0) !== (pb[i] || 0)) return (pa[i] || 0) - (pb[i] || 0);
  }
  return 0;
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
      messenger.notifications.create("orion-atualizacao", {
        type: "basic", iconUrl: "freya-avatar.png",
        title: resultado.temNova ? "Orion Email: versão nova!" : "Orion Email atualizado",
        message: resultado.temNova
          ? `Saiu a ${nova} (você está na ${VERSAO_ATUAL}). Clique para baixar; a antiga é removida na instalação, suas contas ficam.`
          : `Você já está na versão mais nova (${VERSAO_ATUAL}).`,
      });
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

messenger.alarms.create("verificar-atualizacao", { periodInMinutes: 720 });
messenger.alarms.onAlarm.addListener(a => {
  if (a.name === "verificar-atualizacao") verificarAtualizacao(false);
});
verificarAtualizacao(false);

// Popup conversa com o fundo por mensagem.
messenger.runtime.onMessage.addListener(msg => {
  if (msg && msg.tipo === "verificar-atualizacao") return verificarAtualizacao(true);
});
