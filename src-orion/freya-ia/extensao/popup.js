const resp = document.getElementById("resposta");
document.getElementById("atualizar").onclick = async () => {
  resp.textContent = "Verificando no GitHub...";
  const r = await messenger.runtime.sendMessage({ tipo: "verificar-atualizacao" });
  resp.textContent = r.erro ? "Nao consegui verificar: " + r.erro
    : r.temNova ? `Versao nova: ${r.nova} (atual ${r.atual}). Baixe pelo aviso ou rode "Atualizar Orion Email.bat" na pasta do programa: ele remove a antiga e instala a nova, mantendo suas contas.`
    : `Voce ja esta na versao mais nova (${r.atual}).`;
};
document.getElementById("perguntar").onclick = async () => {
  const q = document.getElementById("pergunta").value.trim();
  if (!q) return;
  resp.textContent = "Pensando (Ollama local)...";
  try {
    const r = await fetch("http://127.0.0.1:11434/api/chat", { method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ model: "huihui-16k-rapido", stream: false, think: false,
        messages: [{ role: "user", content: "Responda em portugues, curto e direto:\n" + q }] }) });
    const d = await r.json();
    resp.textContent = d.message.content.trim();
  } catch (e) {
    resp.textContent = "Ollama local nao respondeu em 127.0.0.1:11434. Abra o Ollama e tente de novo.";
  }
};
