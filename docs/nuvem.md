# Orion Nuvem — anexos grandes (Filelink)

Anexo grande não precisa ir dentro do email: o Orion Email sobe o arquivo
para a sua nuvem e coloca só o link na mensagem. Serviços: **Google Drive,
OneDrive, Dropbox, MEGA, pCloud e Proton Drive**.

## Jeito 1 — pasta sincronizada (sem senha, recomendado)

Funciona com os seis serviços, usando o aplicativo oficial de cada um
(Google Drive para desktop, OneDrive, Dropbox, MEGAsync, pCloud Drive,
Proton Drive), já logado por você no próprio aplicativo.

1. No painel da Freya, clique em **"Configurar a nuvem de anexos"**.
   Ele detecta as pastas sincronizadas sozinho e registra o ajudante local.
2. No Orion Email: **Configurações > Composição > Anexos**, adicione o
   **Orion Nuvem**, escolha o serviço e o modo "pasta sincronizada". A pasta
   detectada já vem escolhida; se houver mais de uma, escolha na lista com
   um clique — não precisa digitar caminho nenhum.
3. **Obrigatório neste modo:** no site do serviço, compartilhe a pasta
   "Orion Email - Anexos" como "qualquer pessoa com o link pode ver" e cole
   esse link na configuração: é ele que vai nas mensagens.

Limite honesto: pasta sincronizada **não gera link público de cada arquivo
sozinha** — quem cria link é o site/aplicativo do serviço. Por isso o link
da pasta compartilhada é obrigatório: sem ele, o Orion **bloqueia o anexo
grande com aviso antes de subir qualquer coisa** (nunca manda link que não
abre no email). Este é o caminho do anexo grande de verdade: não tem o
limite de tamanho do Jeito 2.

Versão portátil (zip): os botões "Atualizar"/"Configurar a nuvem" e este
modo pasta precisam do ajudante local registrado pela **versão instalada
(instalador)**. No zip portátil eles avisam isso na tela; instale pelo
instalador para usar.

## Jeito 2 — OAuth pela API oficial (link automático por arquivo pequeno)

Google Drive, OneDrive e Dropbox. O Orion usa o **seu** Client ID (grátis,
criado por você; nenhum segredo nosso, nenhuma senha sua passa pelo Orion —
o login é na página oficial do serviço e pode ser pedido a cada envio,
porque o Orion não guarda seu token).

**Limite honesto de tamanho (limite da API de cada serviço no envio
simples): Google Drive e OneDrive até 4 MB; Dropbox até 150 MB.** Acima
disso o Orion avisa antes de tentar (sem pedir login à toa) e o caminho é o
Jeito 1 (pasta sincronizada), que não tem esse limite. Ou seja: para o
anexo grande que motivou o Filelink, use o Jeito 1.

**Antes de criar o aplicativo no serviço**, abra a tela do Orion Nuvem
(Configurações > Composição > Anexos > Orion Nuvem, modo OAuth): ela mostra
o **endereço de retorno** exato (com botão de copiar) para cadastrar como
URI de redirecionamento. É esse endereço, copiado da tela, que vai nos
passos abaixo — não tente adivinhar nem montar na mão.

### Google Drive
1. console.cloud.google.com → criar projeto → ativar a **Google Drive API**.
2. "APIs e serviços > Credenciais > Criar credenciais > ID do cliente OAuth"
   → tipo **Aplicativo da Web**.
3. Em "URIs de redirecionamento autorizados", adicione o **endereço de
   retorno mostrado na tela do Orion Nuvem** (copie de lá; formato
   `https://<id>.extensions.allizom.org/`).
4. Se o Google pedir tela de consentimento OAuth, preencha o básico e
   adicione seu próprio email como usuário de teste enquanto o aplicativo
   estiver em modo de teste.
5. Copie o **Client ID** e cole na configuração do Orion Nuvem (modo OAuth).
   Escopo usado: `drive.file` (só arquivos criados pelo Orion).
   Lembrete: neste modo, arquivo de até 4 MB.

### OneDrive (Microsoft)
1. portal.azure.com → "Microsoft Entra ID > Registros de aplicativo >
   Novo registro". Em contas com suporte, escolha a opção que inclui contas
   pessoais da Microsoft (se for usar OneDrive pessoal).
2. Plataforma **Web**, URI de redirecionamento igual ao **endereço de
   retorno mostrado na tela do Orion Nuvem**.
3. Ainda em **Autenticação**, marque **"Tokens de acesso (usados para
   fluxos implícitos)"** e salve. Sem marcar isso, a Microsoft recusa o
   login do Orion (é o fluxo que ele usa).
4. Permissões delegadas do Microsoft Graph: `Files.ReadWrite`.
5. Copie o **ID do aplicativo (cliente)** para a configuração.
   Lembrete: neste modo, arquivo de até 4 MB.

### Dropbox
1. dropbox.com/developers/apps → "Create app" → **Scoped access**,
   **App folder** (ou Full Dropbox, se preferir).
2. Permissões: `files.content.write` e `sharing.write`.
3. Em "OAuth 2 > Redirect URIs", adicione o **endereço de retorno mostrado
   na tela do Orion Nuvem** (copie de lá).
4. Copie a **App key** (é o Client ID) para a configuração.
   Neste modo, arquivo de até 150 MB.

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
  serviço na hora do envio (o login pode ser pedido a cada anexo neste
  modo — é o preço de não guardar token; para anexo grande e frequente, o
  Jeito 1 não pede login nenhum).
