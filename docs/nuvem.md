# Orion Nuvem — anexos grandes (Filelink)

Anexo grande não precisa ir dentro do email: o Orion Email sobe o arquivo
para a sua nuvem e coloca só o link na mensagem. Serviços: **Google Drive,
OneDrive, Dropbox, MEGA, pCloud e Proton Drive**.

## Jeito 1 — pasta sincronizada (sem senha, recomendado)

Funciona com os seis serviços, usando o aplicativo oficial de cada um
(Google Drive para desktop, OneDrive, Dropbox, MEGAsync, pCloud Drive,
Proton Drive), já logado por você no próprio aplicativo.

1. Rode uma vez o **"Configurar Orion Nuvem.bat"** da pasta do Orion Email.
   Ele detecta as pastas sincronizadas, cria **"Orion Email - Anexos"**
   dentro de cada uma e registra o ajudante local.
2. No Orion Email: **Configurações > Composição > Anexos**, adicione o
   **Orion Nuvem**, escolha o serviço, modo "pasta sincronizada" e cole o
   caminho da pasta (ex.: `C:\Users\voce\OneDrive`).
3. (Opcional, recomendado) No site do serviço, compartilhe a pasta
   "Orion Email - Anexos" como "qualquer pessoa com o link pode ver" e cole
   esse link na configuração: é ele que vai nas mensagens.

Limite honesto: pasta sincronizada **não gera link público de cada arquivo
sozinha** — quem cria link é o site/aplicativo do serviço. Por isso o link
da pasta compartilhada, ou o Jeito 2.

## Jeito 2 — OAuth pela API oficial (link automático por arquivo)

Google Drive, OneDrive e Dropbox. O Orion usa o **seu** Client ID (grátis,
criado por você; nenhum segredo nosso, nenhuma senha sua passa pelo Orion —
o login é na página oficial do serviço).

### Google Drive
1. console.cloud.google.com → criar projeto → ativar a **Google Drive API**.
2. "APIs e serviços > Credenciais > Criar credenciais > ID do cliente OAuth"
   → tipo **Aplicativo da Web**.
3. Em "URIs de redirecionamento autorizados", adicione o endereço que a
   extensão mostra ao tentar conectar (formato
   `https://<id>.extensions.allizom.org/`).
4. Copie o **Client ID** e cole na configuração do Orion Nuvem (modo OAuth).
   Escopo usado: `drive.file` (só arquivos criados pelo Orion).

### OneDrive (Microsoft)
1. portal.azure.com → "Registros de aplicativo > Novo registro".
2. Plataforma **Web**, URI de redirecionamento igual ao item 3 acima.
3. Permissões delegadas do Microsoft Graph: `Files.ReadWrite`.
4. Copie o **ID do aplicativo (cliente)** para a configuração.

### Dropbox
1. dropbox.com/developers/apps → "Create app" → **Scoped access**,
   **App folder** (ou Full Dropbox, se preferir).
2. Permissões: `files.content.write` e `sharing.write`.
3. Em "OAuth 2 > Redirect URIs", adicione o endereço do item 3 acima.
4. Copie a **App key** (é o Client ID) para a configuração.

### MEGA, pCloud e Proton Drive
Não oferecem API pública simples de upload para aplicativos de terceiros
(Proton e MEGA são criptografados de ponta a ponta). Neles, use o Jeito 1
(pasta sincronizada) — funciona igual, sem senha.

## Privacidade

- Nada é apagado da sua nuvem pelo Orion: remover o anexo da mensagem não
  apaga o arquivo (apagar sozinho quebraria links de emails já enviados).
- No modo OAuth, o link criado é "qualquer pessoa com o link pode ver".
  Não use para documento sigiloso sem pensar: quem tem o link, abre.
- Tokens não são gravados em arquivo do projeto; o acesso é pedido ao
  serviço na hora do envio.
