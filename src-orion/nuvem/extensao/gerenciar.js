// Tela de gerenciamento do Orion Nuvem (cloudFile management_url).
// Dentro desta tela so existem as APIs cloudFile, extension, i18n, runtime
// e storage — e o suficiente: a configuracao fica no storage da extensao.
const $ = id => document.getElementById(id);
const SEM_OAUTH = ["mega", "pcloud", "proton"];

function atualizarBlocos() {
  const oauth = $("modo").value === "oauth";
  $("bloco-pasta").hidden = oauth;
  $("bloco-oauth").hidden = !oauth;
  if (oauth && SEM_OAUTH.includes($("servico").value)) {
    $("estado").textContent = "Este serviço não tem modo OAuth: use a pasta sincronizada.";
  } else {
    $("estado").textContent = "";
  }
}

async function carregar() {
  const tudo = await messenger.storage.local.get("contas");
  const cfg = ((tudo && tudo.contas) || {}).padrao || {};
  if (cfg.servico) $("servico").value = cfg.servico;
  if (cfg.modo) $("modo").value = cfg.modo;
  $("pasta").value = cfg.pasta || "";
  $("linkPasta").value = cfg.linkPasta || "";
  $("clientId").value = cfg.clientId || "";
  atualizarBlocos();
}

$("servico").addEventListener("change", atualizarBlocos);
$("modo").addEventListener("change", atualizarBlocos);
$("salvar").addEventListener("click", async () => {
  const cfg = {
    servico: $("servico").value,
    modo: $("modo").value,
    pasta: $("pasta").value.trim(),
    linkPasta: $("linkPasta").value.trim(),
    clientId: $("clientId").value.trim(),
  };
  if (cfg.modo === "oauth" && SEM_OAUTH.includes(cfg.servico)) {
    $("estado").textContent = "Este serviço não tem modo OAuth: troque para pasta sincronizada.";
    return;
  }
  // "padrao" vale para a conta do Orion Nuvem; se houver varias contas,
  // todas usam esta configuracao ate ganharem tela propria.
  await messenger.storage.local.set({ contas: { padrao: cfg } });
  $("estado").textContent = "Salvo. Anexos grandes já podem ir para a nuvem.";
});

carregar();
