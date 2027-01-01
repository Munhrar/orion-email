// Orion Nuvem — provedor Filelink (cloudFile) do Orion Email.
// Anexos grandes vao para a nuvem e a mensagem leva so o link.
//
// Dois modos, escolhidos na tela de gerenciamento (gerenciar.html):
// 1) "pasta"  — pasta sincronizada do servico (Google Drive, OneDrive,
//    Dropbox, MEGA, pCloud, Proton Drive), SEM senha: a extensao manda o
//    arquivo, em pedacos, para o ajudante local "orion_nuvem" (native
//    messaging, configurado pelo botao "Configurar a nuvem de anexos"
//    no painel da Freya), que grava em "Orion Email - Anexos" dentro da pasta
//    sincronizada. O aplicativo do servico sobe o arquivo sozinho.
//    IMPORTANTE (honesto): pasta sincronizada nao gera link publico sozinha;
//    o link que vai na mensagem e o que voce colar na configuracao
//    ("link da pasta compartilhada"). Sem esse link, o envio e BLOQUEADO
//    com aviso claro antes de subir qualquer coisa (C-P1): nunca vai link
//    morto no email. E o caminho do anexo grande de verdade.
// 2) "oauth"  — Google Drive, OneDrive ou Dropbox pela API oficial, com o
//    SEU Client ID (gratis; o endereco de retorno para cadastrar aparece na
//    tela de gerenciamento). Sobe o arquivo, cria link de leitura e devolve
//    o link de verdade. Nenhuma senha passa pelo Orion: o login e na pagina
//    oficial do servico. LIMITE HONESTO (C-F2): o envio simples da API do
//    Drive/OneDrive so aceita arquivo pequeno (ate ~4 MB com margem); o
//    Dropbox aceita ate 150 MB. Acima disso o Orion avisa ANTES de tentar
//    (sem pedir login) e manda usar a pasta sincronizada, que nao tem esse
//    limite. Upload resumivel/em pedacos fica para versao futura testada.
// MEGA, pCloud e Proton Drive nao oferecem API publica simples de upload
// para terceiros: neles o caminho e o modo pasta sincronizada.

const SERVICOS = {
  drive:    { nome: "Google Drive",  oauth: true },
  onedrive: { nome: "OneDrive",      oauth: true },
  dropbox:  { nome: "Dropbox",       oauth: true },
  mega:     { nome: "MEGA",          oauth: false },
  pcloud:   { nome: "pCloud",        oauth: false },
  proton:   { nome: "Proton Drive",  oauth: false },
};

async function configDaConta(accountId) {
  const tudo = await messenger.storage.local.get("contas");
  const contas = (tudo && tudo.contas) || {};
  return contas[accountId] || contas.padrao || null;
}

// ---------- modo pasta sincronizada (native messaging, em pedacos) ----------
function base64DeBuffer(buffer) {
  const bytes = new Uint8Array(buffer);
  let bin = "";
  const PASSO = 0x8000;
  for (let i = 0; i < bytes.length; i += PASSO) {
    bin += String.fromCharCode.apply(null, bytes.subarray(i, i + PASSO));
  }
  return btoa(bin);
}

const SERVICO_POR_NOME = {
  "Google Drive": "drive", "OneDrive": "onedrive", "Dropbox": "dropbox",
  "MEGA": "mega", "pCloud": "pcloud", "Proton Drive": "proton",
};

// F2: a pasta detectada pelo botao "Configurar a nuvem" fica gravada pelo
// ajudante local; a extensao pergunta a ele em vez de pedir caminho digitado.
async function pastaDetectada(cfg) {
  let r;
  try {
    r = await messenger.runtime.sendNativeMessage("orion_nuvem", { tipo: "pastas-detectadas" });
  } catch (e) {
    throw new Error("Orion Nuvem: ajudante local nao respondeu. Abra o painel " +
      "da Freya e clique em 'Configurar a nuvem de anexos'.");
  }
  const pastas = (r && Array.isArray(r.pastas)) ? r.pastas.filter(p => p && p.caminho) : [];
  if (!r || !r.ok || pastas.length === 0) {
    throw new Error("Orion Nuvem ainda nao configurado: abra o painel da Freya " +
      "e clique em 'Configurar a nuvem de anexos'.");
  }
  const doServico = pastas.filter(p => SERVICO_POR_NOME[p.nome] === cfg.servico);
  const escolhida = doServico.length === 1 ? doServico[0]
    : (pastas.length === 1 ? pastas[0] : null);
  if (!escolhida) {
    throw new Error("Orion Nuvem: achei mais de uma pasta sincronizada (" +
      pastas.map(p => p.nome).join(", ") + "). Escolha com um clique em " +
      "Configuracoes > Composicao > Anexos > Orion Nuvem.");
  }
  // Guarda a escolha para nao perguntar de novo a cada anexo.
  try {
    const tudo = await messenger.storage.local.get("contas");
    const contas = (tudo && tudo.contas) || {};
    contas.padrao = Object.assign({}, contas.padrao || {}, cfg,
      { pasta: escolhida.caminho, servico: SERVICO_POR_NOME[escolhida.nome] || cfg.servico });
    await messenger.storage.local.set({ contas });
  } catch (e) { /* sem guardar, o envio continua com a pasta detectada */ }
  return escolhida.caminho;
}

function linkPastaValido(link) {
  return typeof link === "string" && /^https:\/\/\S+$/.test(link.trim());
}

async function enviarParaPasta(cfg, fileInfo, arquivo) {
  // C-P1: sem link compartilhado valido, bloqueia ANTES de subir o arquivo.
  // O Filelink mostra este erro e o anexo nao vira link morto no email.
  if (!linkPastaValido(cfg.linkPasta)) {
    throw new Error("Orion Nuvem: falta o link da pasta compartilhada, " +
      "entao o anexo NAO foi enviado (para nao ir link que nao abre no " +
      "email). Compartilhe a pasta 'Orion Email - Anexos' no site do " +
      "servico como 'qualquer pessoa com o link pode ver', cole o link em " +
      "Configuracoes > Composicao > Anexos > Orion Nuvem e tente de novo.");
  }
  if (!cfg.pasta) cfg = Object.assign({}, cfg, { pasta: await pastaDetectada(cfg) });
  let porta;
  try {
    porta = messenger.runtime.connectNative("orion_nuvem");
  } catch (e) {
    throw new Error("Orion Nuvem: ajudante local nao instalado. Abra o painel " +
      "da Freya, clique em 'Configurar a nuvem de anexos' e tente de novo.");
  }
  const dados = await arquivo.arrayBuffer();
  const PEDACO = 512 * 1024; // mensagens nativas tem limite; vai em pedacos
  const total = Math.max(1, Math.ceil(dados.byteLength / PEDACO));
  const resposta = await new Promise((resolve, reject) => {
    let terminou = false;
    porta.onMessage.addListener(msg => {
      if (terminou) return;
      if (msg && msg.erro) { terminou = true; reject(new Error("Orion Nuvem: " + msg.erro)); }
      else if (msg && msg.pronto) { terminou = true; resolve(msg); }
    });
    porta.onDisconnect.addListener(() => {
      if (!terminou) {
        terminou = true;
        const erro = messenger.runtime.lastError;
        reject(new Error("Orion Nuvem: ajudante local nao respondeu" +
          (erro ? " (" + erro.message + ")" : "") +
          ". Abra o painel da Freya e clique em 'Configurar a nuvem de anexos'."));
      }
    });
    // total + bytes: o ajudante confere os dois antes de dizer "pronto" (C-P6).
    porta.postMessage({ tipo: "inicio", pasta: cfg.pasta, nome: fileInfo.name,
      total, bytes: dados.byteLength });
    for (let i = 0; i < total; i++) {
      porta.postMessage({
        tipo: "pedaco", indice: i,
        dados: base64DeBuffer(dados.slice(i * PEDACO, (i + 1) * PEDACO)),
      });
    }
    porta.postMessage({ tipo: "fim" });
  });
  try { porta.disconnect(); } catch (e) { /* ja fechou */ }
  const servico = (SERVICOS[cfg.servico] || {}).nome || "nuvem";
  return {
    // Link conferido no inicio de enviarParaPasta (C-P1): aqui ele existe.
    url: cfg.linkPasta.trim(),
    templateInfo: {
      service_name: "Orion Nuvem (" + servico + ")",
      download_expiry_date: null,
      download_password_protected: false,
      download_limit: null,
    },
    caminhoLocal: resposta.caminho || null,
  };
}

// ---------- modo OAuth (Drive / OneDrive / Dropbox) ----------
const OAUTH = {
  drive: {
    urlAuth: "https://accounts.google.com/o/oauth2/v2/auth",
    escopo: "https://www.googleapis.com/auth/drive.file",
    extra: "&access_type=online&prompt=consent",
  },
  onedrive: {
    urlAuth: "https://login.microsoftonline.com/common/oauth2/v2.0/authorize",
    escopo: "Files.ReadWrite",
    extra: "&response_mode=fragment",
  },
  dropbox: {
    urlAuth: "https://www.dropbox.com/oauth2/authorize",
    escopo: "files.content.write sharing.write",
    extra: "&token_access_type=online",
  },
};

async function tokenOAuth(cfg) {
  if (cfg.tokenManual) return cfg.tokenManual; // avancado, colado pelo usuario
  if (!cfg.clientId) {
    throw new Error("Orion Nuvem: falta o seu Client ID do " +
      ((SERVICOS[cfg.servico] || {}).nome || "servico") +
      ". Abra Configuracoes > Composicao > Anexos > Orion Nuvem: la esta o " +
      "endereco de retorno para cadastrar no servico e o campo do Client ID. " +
      "Ou use o modo pasta sincronizada (sem senha, recomendado para anexo grande).");
  }
  const def = OAUTH[cfg.servico];
  if (!def) throw new Error("Orion Nuvem: este servico nao tem modo OAuth; use pasta sincronizada.");
  const retorno = messenger.identity.getRedirectURL();
  const url = def.urlAuth +
    "?client_id=" + encodeURIComponent(cfg.clientId) +
    "&response_type=token" +
    "&redirect_uri=" + encodeURIComponent(retorno) +
    "&scope=" + encodeURIComponent(def.escopo) + def.extra;
  const resposta = await messenger.identity.launchWebAuthFlow({ url, interactive: true });
  const trecho = (resposta.split("#")[1] || resposta.split("?")[1] || "");
  const params = new URLSearchParams(trecho);
  const token = params.get("access_token");
  if (!token) throw new Error("Orion Nuvem: o servico nao devolveu o acesso. Confira o Client ID e se o endereco de retorno cadastrado e exatamente o mostrado na tela do Orion Nuvem (" + retorno + ").");
  return token;
}

async function subirDrive(token, fileInfo, arquivo) {
  const meta = { name: fileInfo.name, mimeType: arquivo.type || "application/octet-stream" };
  const form = new FormData();
  form.append("metadata", new Blob([JSON.stringify(meta)], { type: "application/json" }));
  form.append("file", arquivo);
  const r = await fetch("https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&fields=id,webViewLink",
    { method: "POST", headers: { Authorization: "Bearer " + token }, body: form });
  if (!r.ok) throw new Error("Google Drive recusou o envio (" + r.status + ").");
  const arq = await r.json();
  // Link de leitura para quem receber o email.
  await fetch("https://www.googleapis.com/drive/v3/files/" + arq.id + "/permissions",
    { method: "POST", headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
      body: JSON.stringify({ role: "reader", type: "anyone" }) });
  const r2 = await fetch("https://www.googleapis.com/drive/v3/files/" + arq.id + "?fields=webViewLink",
    { headers: { Authorization: "Bearer " + token } });
  const info = r2.ok ? await r2.json() : arq;
  return info.webViewLink || arq.webViewLink;
}

async function subirOneDrive(token, fileInfo, arquivo) {
  const caminho = encodeURIComponent(fileInfo.name);
  const r = await fetch("https://graph.microsoft.com/v1.0/me/drive/root:/Orion%20Email%20-%20Anexos/" + caminho + ":/content",
    { method: "PUT", headers: { Authorization: "Bearer " + token,
        "Content-Type": arquivo.type || "application/octet-stream" }, body: arquivo });
  if (!r.ok) throw new Error("OneDrive recusou o envio (" + r.status + ").");
  const arq = await r.json();
  const r2 = await fetch("https://graph.microsoft.com/v1.0/me/drive/items/" + arq.id + "/createLink",
    { method: "POST", headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
      body: JSON.stringify({ type: "view", scope: "anonymous" }) });
  if (!r2.ok) throw new Error("OneDrive nao criou o link (" + r2.status + ").");
  const link = await r2.json();
  return link.link && link.link.webUrl;
}

async function subirDropbox(token, fileInfo, arquivo) {
  const r = await fetch("https://content.dropboxapi.com/2/files/upload", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/octet-stream",
      "Dropbox-API-Arg": JSON.stringify({ path: "/Orion Email - Anexos/" + fileInfo.name,
        mode: "add", autorename: true, mute: false }) },
    body: arquivo,
  });
  if (!r.ok) throw new Error("Dropbox recusou o envio (" + r.status + ").");
  const arq = await r.json();
  const r2 = await fetch("https://api.dropboxapi.com/2/sharing/create_shared_link_with_settings", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: JSON.stringify({ path: arq.path_lower, settings: { requested_visibility: "public" } }),
  });
  if (r2.ok) { const link = await r2.json(); return link.url; }
  const r3 = await fetch("https://api.dropboxapi.com/2/sharing/list_shared_links", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: JSON.stringify({ path: arq.path_lower, direct_only: true }),
  });
  const lista = r3.ok ? await r3.json() : null;
  if (lista && lista.links && lista.links[0]) return lista.links[0].url;
  throw new Error("Dropbox nao criou o link compartilhado.");
}

// C-F2 (decisao segura): limites do envio simples de cada API, conferidos
// ANTES de pedir login ou subir qualquer byte. Drive multipart: 5 MB na
// API; OneDrive PUT simples: 4 MB; usamos 4 MB com margem nos dois.
// Dropbox envio unico: 150 MB. Acima do limite, o caminho e a pasta
// sincronizada (sem esse limite), nao uma tentativa condenada a falhar.
const LIMITE_OAUTH_BYTES = {
  drive: 4 * 1024 * 1024,
  onedrive: 4 * 1024 * 1024,
  dropbox: 150 * 1024 * 1024,
};
function conferirLimiteOAuth(cfg, fileInfo, arquivo) {
  const limite = LIMITE_OAUTH_BYTES[cfg.servico];
  if (!limite) return;
  const tamanho = (arquivo && typeof arquivo.size === "number")
    ? arquivo.size
    : (fileInfo && typeof fileInfo.size === "number" ? fileInfo.size : null);
  if (tamanho !== null && tamanho > limite) {
    const nome = (SERVICOS[cfg.servico] || {}).nome || cfg.servico;
    const mb = (tamanho / (1024 * 1024)).toFixed(1).replace(".", ",");
    const limiteMb = Math.round(limite / (1024 * 1024));
    throw new Error("Orion Nuvem: este arquivo tem " + mb + " MB e o modo " +
      "OAuth do " + nome + " so aceita ate " + limiteMb + " MB (limite da " +
      "API do servico). Nada foi enviado e nenhum login foi pedido. Para " +
      "anexo grande, use o modo pasta sincronizada (sem senha) em " +
      "Configuracoes > Composicao > Anexos > Orion Nuvem.");
  }
}

async function enviarOAuth(cfg, fileInfo, arquivo) {
  conferirLimiteOAuth(cfg, fileInfo, arquivo);
  const token = await tokenOAuth(cfg);
  let url;
  if (cfg.servico === "drive") url = await subirDrive(token, fileInfo, arquivo);
  else if (cfg.servico === "onedrive") url = await subirOneDrive(token, fileInfo, arquivo);
  else if (cfg.servico === "dropbox") url = await subirDropbox(token, fileInfo, arquivo);
  else throw new Error("Orion Nuvem: servico sem OAuth; use pasta sincronizada.");
  if (!url) throw new Error("Orion Nuvem: envio feito, mas o servico nao devolveu link.");
  return {
    url,
    templateInfo: {
      service_name: "Orion Nuvem (" + ((SERVICOS[cfg.servico] || {}).nome || cfg.servico) + ")",
      download_expiry_date: null,
      download_password_protected: false,
      download_limit: null,
    },
  };
}

// C-P3: a tela de gerenciamento nao tem a API identity; quem publica o
// endereco de retorno OAuth no storage para ela mostrar (copiavel) e este
// fundo. Sem isso, o passo a passo era um beco sem saida.
try {
  const retorno = messenger.identity.getRedirectURL();
  if (retorno) {
    messenger.storage.local.set({ enderecoRetornoOAuth: retorno });
  }
} catch (e) { /* tela mostra instrucao de reabrir se faltar */ }

// ---------- eventos do Filelink ----------
messenger.cloudFile.onFileUpload.addListener(async (account, fileInfo, arquivo) => {
  const cfg = await configDaConta(account && account.id);
  if (!cfg || !cfg.servico) {
    throw new Error("Orion Nuvem ainda nao configurado: abra Configuracoes > " +
      "Composicao > Anexos, adicione o Orion Nuvem e escolha o servico " +
      "(pasta sincronizada, sem senha, e o caminho mais simples).");
  }
  const resultado = cfg.modo === "oauth"
    ? await enviarOAuth(cfg, fileInfo, arquivo)
    : await enviarParaPasta(cfg, fileInfo, arquivo);
  return { url: resultado.url, templateInfo: resultado.templateInfo };
});

messenger.cloudFile.onFileDeleted.addListener(async () => {
  // Nao apaga nada na nuvem por conta propria: o arquivo fica la ate voce
  // apagar. Apagar sozinho poderia quebrar o link de um email ja enviado.
});

messenger.cloudFile.onAccountAdded.addListener(async account => {
  messenger.notifications.create("orion-nuvem-conta", {
    type: "basic", iconUrl: "orion-64.png",
    title: "Orion Nuvem adicionado",
    message: "Escolha o servico (Drive, OneDrive, Dropbox, MEGA, pCloud ou Proton) " +
      "e o modo: pasta sincronizada sem senha e o mais simples.",
  });
});
