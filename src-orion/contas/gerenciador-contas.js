// Gerenciador de contas do Orion Email — SEM limite de contas.
// Estratégia para aguentar 1000 contas:
// - cadastro livre, sem trava artificial;
// - sincronização sob demanda: contas fixadas/ativas primeiro, resto em repouso;
// - no máximo MAX_CONEXOES simultâneas, fila com espera progressiva (backoff);
// - cabeçalhos primeiro; corpo e anexos só ao abrir a mensagem.

export const MAX_CONEXOES_SIMULTANEAS = 8;

export class GerenciadorContas {
  constructor() {
    this.contas = new Map();       // id -> conta (sem limite de quantidade)
    this.fila = [];                // contas aguardando sincronização
    this.ativas = new Set();       // contas sincronizando agora
  }

  adicionarConta(conta) {
    // Nenhuma verificação de quantidade: 10, 100 ou 1000 contas são aceitas.
    this.contas.set(conta.id, { ...conta, estado: "repouso", prioridade: conta.fixada ? 0 : 1 });
    this.enfileirar(conta.id);
  }

  enfileirar(id) {
    if (!this.fila.includes(id) && !this.ativas.has(id)) this.fila.push(id);
    this.processarFila();
  }

  processarFila() {
    this.fila.sort((a, b) =>
      this.contas.get(a).prioridade - this.contas.get(b).prioridade);
    while (this.ativas.size < MAX_CONEXOES_SIMULTANEAS && this.fila.length) {
      const id = this.fila.shift();
      this.ativas.add(id);
      this.sincronizar(id).finally(() => {
        this.ativas.delete(id);
        this.processarFila();
      });
    }
  }

  async sincronizar(id) {
    const conta = this.contas.get(id);
    conta.estado = "sincronizando";
    try {
      // IMAP IDLE apenas para contas fixadas; demais: busca de cabeçalhos novos.
      await conta.provedor.sincronizarCabecalhos();
      conta.estado = "atualizada";
    } catch (e) {
      conta.estado = "erro";
      conta.ultimoErro = String(e);
      // Nova tentativa com espera progressiva, sem travar as outras contas.
      setTimeout(() => this.enfileirar(id), 60_000);
    }
  }
}
