// Tela de gerenciamento do Orion Nuvem (cloudFile management_url).
// Dentro desta tela so existem as APIs cloudFile, extension, i18n, runtime
// e storage — e o suficiente: a configuracao fica no storage da extensao.
// A pasta sincronizada NUNCA e digitada: o ajudante local detecta e a
// pessoa escolhe na lista com um clique (regra do Daniel).
const $ = id => document.getElementById(id);
const SEM_OAUTH = ["mega", "pcloud", "proton"];
const SERVICO_POR_NOME = {
  "Google Drive": "drive", "OneDrive": "onedrive", "Dropbox": "dropbox",
  "MEGA": "mega", "pCloud": "pcloud", "Proton Drive": "proton",
};
let pastaSalva = "";

function atualizarBlocos() {
  const oauth = $("modo").value === "oauth";
  $("bloco-pasta").hidden = oauth;
  $("bloco-oauth").hidden = !oauth;
  if (oauth && SEM_OAUTH.includes($("servico").value)) {
    $("estado").textContent = "Este serviço não tem modo OAuth: use a pasta sincronizada.";
  } else if (oauth && $("servico").value === "dropbox") {
    $("estado").textContent = "Modo OAuth do Dropbox: arquivo de até 150 MB. " +
      "Maior que isso, use a pasta sincronizada.";
  } else if (oauth) {
    $("estado").textContent = "Modo OAuth deste serviço: arquivo de até 4 MB. " +
      "Anexo grande vai pela pasta sincronizada (sem senha).";
  } else {
    $("estado").textContent = "";
  }
}

function preencherPastas(pastas) {
  const lista = $("pasta");
  lista.textContent = "";
  const validas = (pastas || []).filter(p => p && p.caminho);
  if (validas.length === 0) {
    const op = document.createElement("option");
    op.value = ""; op.textContent = "Nenhuma pasta detectada ainda";
    lista.appendChild(op);
    return 0;
  }
  for (const p of validas) {
    const op = document.createElement("option");
    op.value = p.caminho;
    op.textContent = p.nome + " — " + p.caminho;
    op.dataset.servico = SERVICO_POR_NOME[p.nome] || "";
    lista.appendChild(op);
  }
  // C-P8/P11: a pasta ja salva continua na lista e selecionada, mesmo que a
  // deteccao de agora nao a encontre; Salvar sem tocar nao troca a pasta.
  if (pastaSalva && !validas.some(p => p.caminho === pastaSalva)) {
    const op = document.createElement("option");
    op.value = pastaSalva;
    op.textContent = "Pasta já configurada — " + pastaSalva;
    op.dataset.servico = "";
    lista.appendChild(op);
  }
  // Mantem a escolha salva; senao, a do servico selecionado; senao a primeira.
  const opcoes = Array.from(lista.options);
  const preferida = opcoes.find(o => o.value === pastaSalva)
    || opcoes.find(o => o.dataset.servico === $("servico").value)
    || opcoes[0];
  lista.value = preferida.value;
  if (preferida.dataset.servico) $("servico").value = preferida.dataset.servico;
  return validas.length;
}

async function perguntarAjudante(tipo) {
  return messenger.runtime.sendNativeMessage("orion_nuvem", { tipo });
}

async function detectar(configurar) {
  $("estado").textContent = "Procurando suas pastas sincronizadas...";
  try {
    const r = await perguntarAjudante(configurar ? "configurar-nuvem" : "pastas-detectadas");
    const quantas = preencherPastas(r && r.pastas);
    if (r && r.ok && quantas > 0) {
      $("estado").textContent = quantas === 1
        ? "Achei sua pasta sincronizada. Confira e clique em Salvar."
        : "Achei " + quantas + " pastas. Escolha uma na lista e clique em Salvar.";
    } else if (configurar) {
      $("estado").textContent = (r && r.mensagem) ||
        "Não achei pasta sincronizada. Instale/entre no OneDrive, Google Drive, Dropbox, MEGA, pCloud ou Proton Drive e tente de novo.";
    } else {
      $("estado").textContent = "Clique em 'Detectar minhas pastas automaticamente' para eu procurar.";
    }
  } catch (e) {
    // C-P4: ajudante nao registrado (ex.: versao portatil em zip).
    $("estado").textContent = configurar
      ? "Não consegui falar com o ajudante local do Orion Email. Ele é " +
        "registrado pela versão instalada (instalador): se você está usando " +
        "a versão portátil (zip), instale pelo instalador para detectar " +
        "pastas e enviar anexo grande. Se já instalou, reinicie o Orion " +
        "Email e clique em Detectar de novo."
      : "Clique em 'Detectar minhas pastas automaticamente' para eu procurar.";
  }
}

async function carregar() {
  const tudo = await messenger.storage.local.get(
    ["contas", "enderecoRetornoOAuth"]);
  const cfg = ((tudo && tudo.contas) || {}).padrao || {};
  // C-P3: endereco de retorno publicado pelo fundo da extensao.
  $("enderecoRetorno").value = (tudo && tudo.enderecoRetornoOAuth) || "";
  if (!$("enderecoRetorno").value) {
    $("enderecoRetorno").placeholder =
      "Ainda não gerado: feche e reabra esta tela; se continuar, reinicie o Orion Email.";
  }
  if (cfg.servico) $("servico").value = cfg.servico;
  if (cfg.modo) $("modo").value = cfg.modo;
  pastaSalva = cfg.pasta || "";
  if (pastaSalva) preencherPastas([{ nome: "Pasta já configurada", caminho: pastaSalva }]);
  $("linkPasta").value = cfg.linkPasta || "";
  $("clientId").value = cfg.clientId || "";
  atualizarBlocos();
  if ($("modo").value === "pasta") detectar(false);
}

$("servico").addEventListener("change", atualizarBlocos);
$("modo").addEventListener("change", atualizarBlocos);
$("pasta").addEventListener("change", () => {
  const op = $("pasta").selectedOptions[0];
  if (op && op.dataset.servico) $("servico").value = op.dataset.servico;
});
$("detectar").addEventListener("click", () => detectar(true));
$("copiar-retorno").addEventListener("click", async () => {
  const campo = $("enderecoRetorno");
  if (!campo.value) {
    $("estado").textContent = "O endereço de retorno ainda não foi gerado: " +
      "feche e reabra esta tela; se continuar, reinicie o Orion Email.";
    return;
  }
  try {
    await navigator.clipboard.writeText(campo.value);
    $("estado").textContent = "Endereço de retorno copiado. Cole no cadastro do aplicativo no serviço.";
  } catch (e) {
    campo.select();
    $("estado").textContent = "Endereço selecionado: aperte Ctrl+C para copiar.";
  }
});

$("salvar").addEventListener("click", async () => {
  // Salvar espera o carregamento: nunca grava por cima do que nao leu.
  if (!(await carregamento)) return;
  const cfg = {
    servico: $("servico").value,
    modo: $("modo").value,
    pasta: $("pasta").value,
    linkPasta: $("linkPasta").value.trim(),
    clientId: $("clientId").value.trim(),
  };
  // C-P11: configuracao incompleta/invalida NAO salva como sucesso.
  if (cfg.modo === "oauth" && SEM_OAUTH.includes(cfg.servico)) {
    $("estado").textContent = "Não salvei: este serviço não tem modo OAuth. Troque para pasta sincronizada.";
    return;
  }
  if (cfg.modo === "pasta" && !cfg.pasta) {
    $("estado").textContent = "Não salvei: primeiro clique em 'Detectar minhas pastas automaticamente' e escolha uma pasta na lista.";
    return;
  }
  if (cfg.modo === "pasta" && !/^https:\/\/\S+$/.test(cfg.linkPasta)) {
    $("estado").textContent = "Não salvei: cole o link da pasta compartilhada " +
      "(começando com https://). Sem ele, o anexo grande seria bloqueado " +
      "para não ir link que não abre no email. Compartilhe a pasta " +
      "'Orion Email - Anexos' no site do serviço e cole o link aqui.";
    return;
  }
  if (cfg.modo === "oauth" && !cfg.clientId) {
    $("estado").textContent = "Não salvei: cole o seu Client ID, ou troque " +
      "para o modo pasta sincronizada (sem senha, recomendado para anexo grande).";
    return;
  }
  // C-P8/P11: mescla com o que ja existe — outras contas, tokenManual e
  // qualquer campo futuro ficam; so os campos desta tela mudam.
  const tudo = await messenger.storage.local.get("contas");
  const contas = (tudo && tudo.contas) || {};
  contas.padrao = Object.assign({}, contas.padrao || {}, cfg);
  await messenger.storage.local.set({ contas });
  pastaSalva = cfg.pasta;
  $("estado").textContent = cfg.modo === "oauth"
    ? "Salvo. Lembrete: neste modo o arquivo precisa caber no limite do serviço (Drive/OneDrive 4 MB, Dropbox 150 MB); anexo grande vai pela pasta sincronizada."
    : "Salvo. Anexos grandes já podem ir para a nuvem pela pasta sincronizada.";
});

const carregamento = carregar().then(() => true).catch(e => {
  $("estado").textContent = "Não consegui carregar a configuração salva (" + e +
    "). Não vou salvar por cima para não apagar nada; feche e abra esta tela.";
  return false;
});
