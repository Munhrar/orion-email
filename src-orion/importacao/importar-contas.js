// Importação de contas e emails de outros aplicativos — Orion Email
// Fontes suportadas:
//  - Thunderbird / Betterbird: perfil existente (contas, pastas, emails, contatos)
//  - Outlook: arquivo .pst (emails e pastas) e lista de contas
//  - Gmail / Google Takeout: arquivo .mbox
//  - Qualquer aplicativo: arquivo .mbox ou .eml soltos
//  - Lista de contas em CSV: email, servidor IMAP, porta, usuário
// Regras: sem limite de contas importadas; senhas nunca são importadas em texto puro —
// o Orion pede login seguro (OAuth2 ou senha de aplicativo) na primeira sincronização.

export const FONTES_IMPORTACAO = [
  { id: "thunderbird", nome: "Thunderbird / Betterbird", descricao: "Importa contas, pastas e emails do perfil existente." },
  { id: "outlook-pst", nome: "Outlook (.pst)", descricao: "Importa emails e pastas de um arquivo PST do Outlook." },
  { id: "mbox", nome: "Arquivo .mbox (Gmail/Takeout e outros)", descricao: "Importa emails de um arquivo mbox." },
  { id: "eml", nome: "Arquivos .eml", descricao: "Importa emails soltos salvos como .eml." },
  { id: "csv-contas", nome: "Lista de contas (CSV)", descricao: "Cadastra várias contas de uma vez a partir de uma planilha CSV." },
];

export async function importar(fonte, caminho, gerenciadorContas, progresso = () => {}) {
  switch (fonte) {
    case "thunderbird": return importarPerfilThunderbird(caminho, gerenciadorContas, progresso);
    case "outlook-pst": return importarPst(caminho, progresso);
    case "mbox": return importarMbox(caminho, progresso);
    case "eml": return importarEml(caminho, progresso);
    case "csv-contas": return importarContasCsv(caminho, gerenciadorContas, progresso);
    default: throw new Error("Fonte de importação desconhecida: " + fonte);
  }
}

async function importarPerfilThunderbird(pastaPerfil, gerenciadorContas, progresso) {
  // Lê prefs.js do perfil: mail.account.* e mail.server.* -> contas IMAP/POP3/SMTP.
  // Copia pastas locais (Mail/ e ImapMail/) para o perfil do Orion.
  // Senhas ficam de fora: login seguro é pedido na primeira sincronização.
  progresso({ etapa: "lendo-perfil", mensagem: "Lendo contas do Thunderbird/Betterbird..." });
  throw new Error("Implementação ligada ao núcleo do cliente (base Betterbird).");
}

async function importarPst(caminho, progresso) {
  progresso({ etapa: "lendo-pst", mensagem: "Lendo arquivo PST do Outlook..." });
  throw new Error("Implementação ligada ao núcleo do cliente (base Betterbird).");
}

async function importarMbox(caminho, progresso) {
  progresso({ etapa: "lendo-mbox", mensagem: "Importando emails do arquivo mbox..." });
  throw new Error("Implementação ligada ao núcleo do cliente (base Betterbird).");
}

async function importarEml(caminho, progresso) {
  progresso({ etapa: "lendo-eml", mensagem: "Importando emails .eml..." });
  throw new Error("Implementação ligada ao núcleo do cliente (base Betterbird).");
}

async function importarContasCsv(caminho, gerenciadorContas, progresso) {
  // CSV: email,servidor,porta,usuario  (uma conta por linha, sem limite de linhas)
  progresso({ etapa: "lendo-csv", mensagem: "Cadastrando contas da lista CSV..." });
  throw new Error("Implementação ligada ao núcleo do cliente (base Betterbird).");
}
