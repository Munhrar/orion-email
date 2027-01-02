#!/usr/bin/env python3

def aplicar_identidade_binario(raiz="."):
    import os,re as _re
    Q=chr(34);A=chr(39)
    def _ler(fp):
        # Arquivos de texto conhecidos (moz.configure, moz.build, .sh,
        # .js...): UTF-16 nao escapa (B-P3), mas decode estrito sem
        # rede quebra em binario misto (run 24). Aqui a falha e
        # fechada E nomeia o arquivo, nunca traceback mudo.
        d=open(fp,"rb").read()
        try:
            if d[:2] in (b"\xff\xfe",b"\xfe\xff"):
                return d.decode("utf-16"),"utf-16"
            if b"\x00" in d:
                # BE lido como LE (deslocado) vira CJK "plausivel": a
                # codificacao certa e a de maior pontuacao ASCII.
                cands=[]
                for enc,padrao in (("utf-16-le",rb"(?:[ -~]\x00){8,}"),("utf-16-be",rb"(?:\x00[ -~]){8,}")):
                    if len(d)%2 or not _re.search(padrao,d): continue
                    try: t=d.decode(enc)
                    except UnicodeDecodeError: continue
                    if "\x00" in t: continue
                    bons=sum(1 for c in t if c in "\t\r\n" or " "<=c<="~" or c>="\xa0")
                    ascii_=sum(1 for c in t if c in "\t\r\n" or " "<=c<="~")
                    if bons>=len(t)*0.95 and ascii_>=len(t)*0.5: cands.append((ascii_,t,enc))
                if not cands: raise SystemExit("ERRO: conteudo binario onde se esperava texto: "+fp)
                cands.sort(reverse=True); return cands[0][1],cands[0][2]
        except UnicodeDecodeError as e:
            raise SystemExit(f"ERRO: codificacao ilegivel em {fp}: {e}")
        return d.decode("utf-8",errors="ignore"),"utf-8"
    def troca(rel,pares):
        fp=os.path.join(raiz,rel)
        if not os.path.exists(fp): raise SystemExit("ERRO: nao encontrado "+rel)
        t,enc=_ler(fp);o=t
        for a,b in pares: t=_re.sub(a,b,t)
        if t!=o: open(fp,"wb").write(t.encode(enc))
        print("identidade:",rel)
    aspas="["+Q+A+"]"
    troca("comm/mail/moz.configure",[("(MOZ_APP_NAME.*?)"+aspas+"(?:betterbird|thunderbird)"+aspas,lambda m:m.group(1)+Q+"orion-email"+Q),("comm/mail/branding/(?:betterbird|thunderbird)","comm/mail/branding/orion"),("(MOZ_APP_DISPLAYNAME.*?)"+aspas+"(?:Betterbird|Thunderbird)"+aspas,lambda m:m.group(1)+Q+"Orion Email"+Q)])
    troca("comm/mail/moz.configure",[("(MOZ_APP_BASENAME.*?)"+aspas+"(?:Betterbird|Thunderbird)"+aspas,lambda m:m.group(1)+Q+'OrionEmail'+Q),("(MOZ_APP_VENDOR.*?)"+aspas+"(?:Betterbird|Thunderbird)"+aspas,lambda m:m.group(1)+Q+'Orion'+Q)])
    # MOZ_APP_PROFILE (pasta do perfil) e MOZ_APPUPDATE_HOST tambem sao
    # identidade: sem trocar, a trava abaixo derruba a execucao (n. 14),
    # o perfil nasceria como Thunderbird e o atualizador apontaria para
    # o servidor da base. Atualizacao do Orion e pelo GitHub.
    troca('comm/mail/moz.configure',[(r'(MOZ_APP_PROFILE.*?)Thunderbird',r'\g<1>Orion Email'),(r'(MOZ_APP_PROFILE.*?)thunderbird',r'\g<1>orion-email'),(r'(MOZ_APPUPDATE_HOST.*?aus\.)thunderbird\.net',r'\g<1>orion-email.invalid')])
    troca("comm/mail/confvars.sh",[("(?m)^(MOZ_APP_VENDOR=).*$",lambda m:m.group(1)+'Orion')])
    troca("comm/mail/confvars.sh",[("(?m)^(MOZ_APP_NAME=).*$",lambda m:m.group(1)+"orion-email"),("(?m)^(MOZ_APP_BASENAME=).*$",lambda m:m.group(1)+"OrionEmail"),("(?m)^(MOZ_APP_DISPLAYNAME=).*$",lambda m:m.group(1)+Q+"Orion Email"+Q),("(?m)^(MOZ_BRANDING_DIRECTORY=).*$",lambda m:m.group(1)+"comm/mail/branding/orion"),("comm/mail/branding/(?:betterbird|thunderbird)","comm/mail/branding/orion")])
    # Restos que derrubaram a exec. 15 (ERRO FATAL em moz.configure):
    # MOZ_APP_UA_NAME (nome visivel no User-Agent), MOZ_APP_VENDOR da base,
    # a funcao de branding oficial (retorno p/ branding/betterbird), o
    # MOZ_APP_ID eu.betterbird e o reason. Trocar pela identidade Orion;
    # a trava abaixo continua igual, sem afrouxar.
    troca("comm/mail/moz.configure",[("(MOZ_APP_UA_NAME.*?)"+aspas+"(?:Betterbird|Thunderbird)"+aspas,lambda m:m.group(1)+A+"Orion Email"+A),("(MOZ_APP_VENDOR.*?)"+aspas+"(?:Betterbird|Thunderbird)[^"+Q+A+"]*"+aspas,lambda m:m.group(1)+A+"Orion"+A),(r"(?:thunderbird|betterbird)_official_branding","orion_official_branding"),(r"comm/mail/branding/(?:betterbird|thunderbird)","comm/mail/branding/orion"),("return "+Q+"(?:betterbird|thunderbird)"+Q,"return "+Q+"orion"+Q),(r"eu\.betterbird","eu.orion-email"),("(reason="+Q+")[^"+Q+"]*(?:Betterbird|Thunderbird)[^"+Q+"]*("+Q+")",r"\g<1>Orion Email branding\g<2>")])
    # confvars: diretorio OFICIAL de branding tambem apontava p/ a base;
    # sem trocar, a trava derrubaria no arquivo seguinte.
    troca("comm/mail/confvars.sh",[(r"(?m)^(MOZ_OFFICIAL_BRANDING_DIRECTORY=).*$",lambda m:m.group(1)+"comm/mail/branding/orion")])
    # Nome do programa empacotado (exec. 18): na base 153 quem define o
    # nome do executavel e MOZ_PKG_APPNAME, implicado em
    # build/moz.configure (patch 05-branding-moz da base), nao
    # MOZ_APP_NAME. Sem trocar aqui, o binario sai betterbird.exe mesmo
    # com MOZ_APP_NAME=orion-email. Trocar e conferir positivamente.
    # build/moz.configure e PASTA na base 153 (exec. 19: PermissionError ao
    # abrir como arquivo). Quem fixa MOZ_PKG_APPNAME=betterbird sao os
    # Makefile.in do instalador; o nome do .exe vem do GeckoProgram em
    # comm/mail/app/moz.build (o patch 05 fixa os literais GeckoProgram betterbird/betterbird-bin, nao CONFIG; exec. 20); o manifesto cita betterbird.exe.
    troca("comm/mail/installer/Makefile.in",[(r"(?m)^(MOZ_PKG_APPNAME\s*=\s*).*$",lambda m:m.group(1)+"orion-email"),(r"(?m)^(MOZ_PKG_DIR\s*=\s*).*$",lambda m:m.group(1)+"orion-email")])
    troca("comm/mail/installer/windows/Makefile.in",[(r"(?m)^(MOZ_PKG_APPNAME\s*=\s*).*$",lambda m:m.group(1)+"orion-email"),(r"(?m)^(MOZ_PKG_DIR\s*=\s*).*$",lambda m:m.group(1)+"orion-email")])
    troca("comm/mail/installer/package-manifest.in",[(r"betterbird\.exe","orion-email.exe"),(r"betterbird-bin","orion-email-bin"),(r"(@BINPATH@/)(?:betterbird|thunderbird)(\s|,|$)",r"\g<1>orion-email\g<2>")])
    troca("comm/mail/app/moz.build",[(r'GeckoProgram\("betterbird-bin"\)','GeckoProgram("orion-email-bin")'),(r'GeckoProgram\("betterbird"\)','GeckoProgram("orion-email")'),(r'GeckoProgram\(CONFIG\["MOZ_APP_NAME"\]\s*\+\s*"-bin"\)','GeckoProgram("orion-email-bin")'),(r'GeckoProgram\(CONFIG\["MOZ_APP_NAME"\]\)','GeckoProgram("orion-email")')])
    troca("comm/mail/app/no-pie/moz.build",[(r'Program\("betterbird"\)','Program("orion-email")')])     
    troca("comm/mail/installer/windows/moz.build",[(r'(MOZ_TOAST_APP_NAME.*?)"Betterbird"',lambda m:m.group(1)+'"OrionEmail"')])     
    # Comparacoes com MOZ_APP_NAME em qualquer forma usual (==, !=, in,
    # invertida, espacamento livre) e tambem em .build/.in: comparacao
    # esquecida vira condicao falsa silenciosa (menor 6 da frente B).
    _cmp=_re.compile(r"(MOZ_APP_NAME\s*(?:==|!=)\s*["+Q+A+r"])(?:betterbird|thunderbird)(["+Q+A+r"])"
                     r"|(["+Q+A+r"])(?:betterbird|thunderbird)(["+Q+A+r"]\s*(?:==|!=)\s*MOZ_APP_NAME)")
    def _cmp_sub(m):
        return (m.group(1)+"orion-email"+m.group(2)) if m.group(1) else (m.group(3)+"orion-email"+m.group(4))
    _em=_re.compile(r"(MOZ_APP_NAME\s+(?:not\s+)?in\s*[\(\[][^)\]]*?["+Q+A+r"])(?:betterbird|thunderbird)(["+Q+A+r"])",_re.S)
    for base,dirs,files in os.walk(os.path.join(raiz,"comm")):
        dirs[:]=[d for d in dirs if d not in {".git","obj","node_modules"}]
        for f in files:
            if not f.endswith((".py",".configure",".sh",".js",".mjs",".build",".in")): continue
            fp=os.path.join(base,f)
            try: t,enc=_ler(fp)
            except OSError: continue
            n=_em.sub(r"\g<1>orion-email\g<2>",_cmp.sub(_cmp_sub,t))
            if n!=t: open(fp,"wb").write(n.encode(enc));print("MOZ_APP_NAME:",fp)
    # MOZ_THUNDERBIRD e a flag interna de compilacao do modulo mail (o
    # codigo da base testa esse define); nao e nome visivel nem identidade
    # do produto, por isso so esse token exato sai da trava abaixo.
    # Qualquer outro Betterbird/Thunderbird continua derrubando.
    alvos=["comm/mail/app/no-pie/moz.build","comm/mail/installer/windows/moz.build","comm/mail/moz.configure","comm/mail/confvars.sh","comm/mail/branding/orion/configure.sh","comm/mail/branding/orion/locales/en-US/brand.ftl","comm/mail/branding/orion/locales/en-US/brand.properties"]
    achou=0
    for rel in alvos:
        fp=os.path.join(raiz,rel)
        if not os.path.exists(fp): print("AVISO ausente",rel);continue
        achou+=1;t,_enc=_ler(fp)
        # Excecoes classificadas (rebrand controlado): token interno da
        # base e URL funcional de suporte/complementos preservada de
        # proposito (B-P2); qualquer outro resto derruba.
        t=_re.sub(r"https?://[^\s\"']*(?:support\.mozilla\.org|addons\.mozilla\.org)[^\s\"']*","",t)
        linhas=[l.replace("MOZ_THUNDERBIRD","").replace("ThunderbirdBranding","") for l in t.splitlines() if not l.strip().startswith(("#","//",";"))]
        if _re.search("betterbird|thunderbird",chr(10).join(linhas),_re.I): raise SystemExit("ERRO FATAL: sobrou Betterbird/Thunderbird em "+rel)
    if achou==0: raise SystemExit("ERRO FATAL: conferencia branding nao achou arquivos")
    for _mk in ("comm/mail/installer/Makefile.in","comm/mail/installer/windows/Makefile.in"):
        _t=open(os.path.join(raiz,_mk),encoding="utf-8",errors="ignore").read()
        if not _re.search(r"(?m)^MOZ_PKG_APPNAME\s*=\s*orion-email\s*$",_t): raise SystemExit("ERRO FATAL: MOZ_PKG_APPNAME nao virou orion-email em "+_mk)
        if _re.search(r"(?im)^MOZ_PKG_(APPNAME|DIR)\s*=.*(betterbird|thunderbird)",_t): raise SystemExit("ERRO FATAL: MOZ_PKG ainda aponta para a base em "+_mk)
    _app,_e=_ler(os.path.join(raiz,"comm/mail/app/moz.build"))
    _app_limpo=_app.replace("MOZ_THUNDERBIRD","").replace("ThunderbirdBranding","")
    if 'GeckoProgram("orion-email")' not in _app or 'GeckoProgram("orion-email-bin")' not in _app or _re.search("betterbird|thunderbird",_app_limpo,_re.I): raise SystemExit("ERRO FATAL: GeckoProgram orion-email ausente ou nome da base em comm/mail/app/moz.build")
    # package-manifest.in tambem conferido pos-troca (menor 3).
    _pm,_e=_ler(os.path.join(raiz,"comm/mail/installer/package-manifest.in"))
    if "orion-email.exe" not in _pm or _re.search("betterbird|thunderbird",_pm.replace("MOZ_THUNDERBIRD",""),_re.I): raise SystemExit("ERRO FATAL: package-manifest.in sem orion-email.exe ou com nome da base")
    _mc,_e=_ler(os.path.join(raiz,"comm/mail/moz.configure"))
    if not _re.search(r'imply_option\("MOZ_APP_NAME",\s*"orion-email"\)',_mc): raise SystemExit("ERRO FATAL: MOZ_APP_NAME nao virou orion-email em comm/mail/moz.configure")
    print("OK identidade: orion-email/Orion Email branding/orion")
"""Aplica a identidade Orion sobre a árvore Betterbird/Thunderbird 153 já
com os patches aplicados, ANTES do mach configure.

Uso: aplicar-orion.py <raiz-mozilla-esr153> <raiz-do-projeto-orion>
- Copia comm/mail/branding/betterbird -> comm/mail/branding/orion trocando
  nomes Betterbird -> Orion Email e os ícones pelos do Orion.
- O mozconfig do workflow aponta --with-branding=comm/mail/branding/orion.
Não apaga a pasta betterbird (fica como referência, fora do build).
"""
import os, re, shutil, sys

SRC, PROJ = sys.argv[1], sys.argv[2]
BR = os.path.join(SRC, "comm", "mail", "branding")
origem, destino = os.path.join(BR, "betterbird"), os.path.join(BR, "orion")
if not os.path.isdir(origem):
    sys.exit(f"ERRO: branding betterbird nao encontrado em {origem}")
if os.path.isdir(destino):
    shutil.rmtree(destino)
shutil.copytree(origem, destino)

ICONES = os.path.join(PROJ, "assets", "icones")
REPO = b"https://github.com/Munhrar/orion-email"
# Manifesto curto do rebrand controlado (frente B, 0.3.2). Variante
# longa/especifica primeiro; cada variante tem destino proprio:
#   Mozilla Thunderbird/Betterbird -> Orion Email   (nunca "Mozilla Orion Email", B-P1)
#   Thunderbird/Betterbird Project -> Orion Email Project
#   eu.betterbird.Betterbird       -> eu.orion-email.OrionEmail (ID sem espaco)
#   BETTERBIRD_FOO / MOZ_BETTERBIRD-> ORION_EMAIL_FOO / MOZ_ORION_EMAIL
#   betterbird_foo / foo_betterbird-> orion_email_foo / foo_orion_email
#   BetterbirdFoo / FooBetterbird  -> OrionEmailFoo / FooOrionEmail
#   Betterbird/Thunderbird         -> Orion Email (exibicao)
#   betterbird/thunderbird         -> orion-email (caminho/exe)
# Nomes internos fixos da base NAO sao identidade visivel e ficam:
INTERNOS = (b"MOZ_THUNDERBIRD", b"ThunderbirdBranding",
            b"thunderbird-branding.js", b"thunderbird.VisualElementsManifest.xml",
            b"thunderbird-compact-dark@mozilla.org")
# URLs (B-P2): funcional de servico nao vira repo. Suporte Mozilla
# (com %VERSION%/%LOCALE%/%OS%) e complementos sao preservados como
# estao -- a ajuda da base continua funcional para o fork; URL de
# atualizacao aponta para as releases do Orion (atualizacao e pelo
# GitHub); URL so de exibicao (site/doacao da base) vira o repo.

def _classificar_url(url):
    baixo = url.lower()
    if b"support.mozilla.org" in baixo or b"addons.mozilla.org" in baixo:
        return url  # funcional: preserva versao/locale/topico
    if b"aus." in baixo or b"/update/" in baixo or b"update." in baixo:
        return REPO + b"/releases"
    if re.search(rb"%(?:VERSION|LOCALE|OS|APP|CHANNEL)%", url):
        return url  # servico parametrizado: nao destruir
    return REPO

def trocar_nomes_bytes(dados):
    protegidos = []

    def proteger(valor):
        protegidos.append(valor)
        return b"\x00ORIONPROTEGIDO%d\x00" % (len(protegidos) - 1)

    dados = re.sub(rb"https?://[^\s\"'<>\)\]]+",
                   lambda m: proteger(_classificar_url(m.group(0)))
                   if re.search(rb"betterbird|thunderbird", m.group(0), re.I)
                   else m.group(0), dados)
    for interno in INTERNOS:
        dados = dados.replace(interno, proteger(interno))
    # Variantes longas primeiro (B-P1).
    dados = re.sub(rb"(?i)\bMozilla[ \t]+(?:Thunderbird|Betterbird)\b", b"Orion Email", dados)
    dados = re.sub(rb"(?i)\b(?:Thunderbird|Betterbird)[ \t]+Project\b", b"Orion Email Project", dados)
    # ID pontuado: segmento capitalizado nunca ganha espaco (o
    # minusculo vira orion-email na troca de caminho abaixo).
    dados = re.sub(rb"(?<=\.)(?:Betterbird|Thunderbird)(?=\.|[^A-Za-z0-9_-]|$)",
                   b"OrionEmail", dados)
    # MAIUSCULAS coladas ou soltas (antes do identificador generico).
    dados = dados.replace(b"BETTERBIRD", b"ORION_EMAIL").replace(b"THUNDERBIRD", b"ORION_EMAIL")
    # snake_case colado.
    dados = re.sub(rb"(?<![A-Za-z0-9])(?:betterbird|thunderbird)(?=_)", b"orion_email", dados)
    dados = re.sub(rb"(?<=_)(?:betterbird|thunderbird)(?![A-Za-z0-9])", b"orion_email", dados)
    # Identificador colado (CamelCase/digito): sem espaco.
    dados = re.sub(rb"(?i)(?<=[A-Za-z0-9])(?:betterbird|thunderbird)|(?:betterbird|thunderbird)(?=[A-Za-z0-9])",
                   b"OrionEmail", dados)
    # Exibicao e caminho.
    dados = dados.replace(b"Betterbird", b"Orion Email").replace(b"Thunderbird", b"Orion Email")
    dados = dados.replace(b"betterbird", b"orion-email").replace(b"thunderbird", b"orion-email")
    # Qualquer outra caixa (BetterBird etc.).
    dados = re.sub(rb"betterbird|thunderbird", b"Orion Email", dados, flags=re.I)
    # A pasta do branding e "orion", nao "orion-email" (exec. 17);
    # vale tambem para caminho com barra invertida (menor 3).
    dados = dados.replace(b"mail/branding/orion-email", b"mail/branding/orion")
    dados = dados.replace(b"mail\\branding\\orion-email", b"mail\\branding\\orion")
    dados = dados.replace(b"branding/orion-email/", b"branding/orion/")
    dados = dados.replace(b"branding\\orion-email\\", b"branding\\orion\\")
    # Idem com barra escapada em string de codigo (mail\\branding\\...).
    dados = dados.replace(b"branding\\\\orion-email\\\\", b"branding\\\\orion\\\\")
    for i, valor in enumerate(protegidos):
        dados = dados.replace(b"\x00ORIONPROTEGIDO%d\x00" % i, valor)
    return dados

def _utf16_plausivel(texto):
    """Texto UTF-16 real: quase tudo imprimivel/comum, sem NUL embutido
    nem enxurrada de controle. Binario misto com trechos ASCII+NUL
    decodifica 'quase' e cai aqui ou no decode estrito (run 24)."""
    if not texto or "\x00" in texto:
        return False
    bons = sum(1 for c in texto
               if c in "\t\r\n" or " " <= c <= "~" or c >= "\xa0")
    return bons >= len(texto) * 0.95

def _decodificar(dados, caminho):
    """(bytes utf-8, codificacao original). UTF-16 real nao escapa
    (B-P3): decodifica, troca e regrava na mesma codificacao.
    Binario misto/desconhecido e classificado "binario" e NUNCA
    decodificado estrito nem reescrito (run 24: heuristica de NUL
    classificou binario misto como UTF-16 e o decode quebrou depois
    de 52 min de download, sem nomear o arquivo). BOM e sinal forte
    de texto: UTF-16 com BOM corrompido falha fechado nomeando o
    arquivo, em vez de virar binario silencioso."""
    if dados[:2] in (b"\xff\xfe", b"\xfe\xff"):
        enc = "utf-16-le" if dados[:2] == b"\xff\xfe" else "utf-16-be"
        try:
            texto = dados[2:].decode(enc)
        except UnicodeDecodeError as e:
            raise SystemExit(f"ERRO: UTF-16 com BOM ilegivel em {caminho}: {e}")
        if not _utf16_plausivel(texto):
            raise SystemExit("ERRO: UTF-16 com BOM mas conteudo nao e "
                             "texto plausivel (falha fechada): " + caminho)
        return texto.encode("utf-8"), enc + "-bom"
    if b"\x00" in dados:
        # Sem BOM: so e UTF-16 se o arquivo INTEIRO for plausivel,
        # nao um trecho ASCII+NUL no meio de binario. BE lido como LE
        # deslocado vira CJK "plausivel", entao vence a codificacao
        # de maior pontuacao ASCII; sem confianca, e binario.
        candidatos = []
        for enc, padrao in (("utf-16-le", rb"(?:[ -~]\x00){8,}"),
                            ("utf-16-be", rb"(?:\x00[ -~]){8,}")):
            if len(dados) % 2 or not re.search(padrao, dados):
                continue
            try:
                texto = dados.decode(enc)
            except UnicodeDecodeError:
                continue  # surrogate ilegal etc.: nao e texto UTF-16
            if not _utf16_plausivel(texto):
                continue
            ascii_ = sum(1 for c in texto if c in "\t\r\n" or " " <= c <= "~")
            if ascii_ >= len(texto) * 0.5:
                candidatos.append((ascii_, texto, enc))
        if candidatos:
            candidatos.sort(reverse=True)
            return candidatos[0][1].encode("utf-8"), candidatos[0][2]
        return dados, "binario"
    try:
        dados.decode("utf-8")
    except UnicodeDecodeError:
        return dados, "binario"  # ex.: latin-1/binario sem NUL
    return dados, "utf-8"

# Extensoes de texto conhecidas da arvore de branding/locale/instalador.
# Arquivo com uma delas NUNCA e preservado em silencio como "binario":
# foi assim que o brand.ftl da run 25 saiu da copia sem troca e a guarda
# barrou depois do download (texto em latin-1/UTF-8 invalido cai em
# "binario" no _decodificar). Nesses, a troca e nos bytes crus, que
# preserva a codificacao original seja ela qual for.
EXT_TEXTO = (".ftl", ".properties", ".dtd", ".js", ".mjs", ".json",
             ".xml", ".svg", ".sh", ".in", ".build", ".configure",
             ".mn", ".yaml", ".yml", ".txt", ".css", ".html", ".xhtml",
             ".nsi", ".nsh")

def trocar_nomes_arquivo(caminho):
    with open(caminho, "rb") as f:
        dados = f.read()
    texto, enc = _decodificar(dados, caminho)
    if enc == "binario":
        if caminho.lower().endswith(EXT_TEXTO):
            novo = trocar_nomes_bytes(dados)
            if novo != dados:
                with open(caminho, "wb") as f:
                    f.write(novo)
                print("texto nao-UTF8 trocado nos bytes crus:", caminho)
                return True
            return False
        # Sem troca de bytes em binario de verdade (desloca/corrompe).
        # Nome antigo dentro dele continua barrado pela conferencia
        # final, que procura tambem em binario (ler_texto).
        print("binario preservado (sem troca):", caminho)
        return False
    novo_texto = trocar_nomes_bytes(texto)
    if novo_texto != texto:
        if enc == "utf-8":
            saida = novo_texto
        elif enc.endswith("-bom"):
            bom = b"\xff\xfe" if enc.startswith("utf-16-le") else b"\xfe\xff"
            saida = bom + novo_texto.decode("utf-8").encode(enc[:-4])
        else:
            saida = novo_texto.decode("utf-8").encode(enc)
        with open(caminho, "wb") as f:
            f.write(saida)
        return True
    return False

def ler_texto(caminho):
    with open(caminho, "rb") as f:
        dados = f.read()
    texto, enc = _decodificar(dados, caminho)
    if enc == "binario":
        # Conferencia falha fechada tambem em binario: nome antigo em
        # ASCII ou UTF-16 dentro dele aparece para a trava.
        return "\n".join((
            dados.decode("utf-8", errors="ignore"),
            dados.decode("utf-16-le", errors="ignore"),
            dados.decode("utf-16-be", errors="ignore"),
        ))
    return texto.decode("utf-8", errors="ignore")

TAMANHOS_ICONE = (16, 24, 32, 48, 64, 128, 256, 512)

def dimensoes_png(caminho):
    with open(caminho, "rb") as f:
        cab = f.read(24)
    if len(cab) < 24 or cab[:8] != b"\x89PNG\r\n\x1a\n" or cab[12:16] != b"IHDR":
        return None
    return (int.from_bytes(cab[16:20], "big"), int.from_bytes(cab[20:24], "big"))

def icone_para(nome, caminho=None):
    """So icone quadrado vira emblema (B-P5). Arte larga (about-logo,
    wordmark, banner) e preservada na proporcao original; dimensao
    real do PNG manda, nome e so reserva quando o PNG e ilegivel."""
    baixo = nome.lower()
    if "wordmark" in baixo or "banner" in baixo:
        print("PNG preservado (arte larga pelo nome):", nome)
        return None
    dim = dimensoes_png(caminho) if caminho else None
    if dim is not None:
        largura, altura = dim
        if largura != altura:
            print(f"PNG preservado (arte larga {largura}x{altura}):", nome)
            return None
        tam = min(TAMANHOS_ICONE, key=lambda t: (abs(t - largura), -t))
        return os.path.join(ICONES, f"orion-{tam}.png")
    m = re.search(r"(\d+)", nome)
    if m and int(m.group(1)) in TAMANHOS_ICONE:
        print("AVISO: PNG ilegivel, icone pelo tamanho do nome:", nome)
        return os.path.join(ICONES, f"orion-{m.group(1)}.png")
    print("PNG preservado (dimensao desconhecida, nao destruir arte):", nome)
    return None

FIXOS = {"thunderbird-branding.js", "thunderbird.VisualElementsManifest.xml"}
for raiz, dirs, arquivos in os.walk(destino):
    for nome in arquivos:
        caminho = os.path.join(raiz, nome)
        baixo = nome.lower()
        if baixo in ("dsstore", ".ds_store"):
            # Lixo de metadado do macOS (Finder), nao e produto: fora
            # da copia. Preservar como binario e depois reprovar na
            # conferencia final foi a contradicao da run 26. A guarda
            # continua barrando nome antigo em qualquer outro binario.
            os.remove(caminho)
            print("lixo de metadado removido:", caminho)
            continue
        if baixo.endswith(".ico"):
            shutil.copyfile(os.path.join(ICONES, "orion.ico"), caminho); continue
        if baixo.endswith(".png"):
            icone = icone_para(nome, caminho)
            if icone:
                shutil.copyfile(icone, caminho)
            continue
        if baixo.endswith((".icns", ".bmp", ".jpg", ".jpeg", ".gif", ".webp",
                           ".dll", ".exe", ".bin", ".dat", ".xpt", ".res", ".mo")):
            # Binario de imagem: trocar bytes desloca/corrompe (menor 5);
            # substituir a imagem em si fica registrado como adiado.
            continue
        # .svg e texto XML: recebe a troca de nomes (imagem nao trocada).
        trocar_nomes_arquivo(caminho)
# Renomear arquivos/pastas com nome da base, de baixo para cima (pasta
# renomeada nao esconde o conteudo) e com colisao falhando fechado
# antes de sobrescrever (menores 3/4). Nomes internos fixos ficam.
for raiz, dirs, arquivos in os.walk(destino, topdown=False):
    for nome in list(arquivos) + list(dirs):
        if nome in FIXOS:
            continue
        if "betterbird" in nome.lower() or "thunderbird" in nome.lower():
            # ID pontuado: segmento capitalizado vira OrionEmail, sem
            # espaco e igual ao conteudo (eu.orion-email.OrionEmail.*);
            # a troca generica gerava eu.orion-email.orion-email.*,
            # nome de arquivo divergente do ID interno.
            novo_nome = re.sub(r"(?<=\.)(?:Betterbird|Thunderbird)(?=\.)",
                               "OrionEmail", nome)
            novo_nome = re.sub(r"betterbird|thunderbird", "orion-email",
                               novo_nome, flags=re.I)
            de, para = os.path.join(raiz, nome), os.path.join(raiz, novo_nome)
            if os.path.exists(para):
                sys.exit(f"ERRO: colisao de renomeacao {de} -> {para} ja existe; nada sobrescrito")
            os.rename(de, para)

# configure.sh da base traz MOZ_APP_DISPLAYNAME=Betterbird sem aspas; a
# troca generica gera =Orion Email, que em shell vira atribuicao + comando
# "Email". Aspas obrigatorias (defeito achado pela guarda rapida 31/12).
_conf_sh = os.path.join(destino, "configure.sh")
if os.path.isfile(_conf_sh):
    _c = ler_texto(_conf_sh)
    _c = re.sub(r"(?m)^MOZ_APP_DISPLAYNAME=Orion Email$", 'MOZ_APP_DISPLAYNAME="Orion Email"', _c)
    open(_conf_sh, "w", encoding="utf-8").write(_c)

# Conferência: configure.sh do branding tem que dizer Orion Email
conf = ""
for nome in os.listdir(destino):
    if nome.startswith("configure"):
        conf = ler_texto(os.path.join(destino, nome))
print("=== branding/orion ===")
print("\n".join(sorted(os.listdir(destino))))
if "Orion Email" not in conf:
    raise SystemExit("ERRO: configure do branding sem 'Orion Email'; conteudo:")
    print(conf[:2000])
else:
    print("OK: identidade Orion Email no branding")

# v0.3.0: a v0.2.0 saiu com instalador/interface da base porque so a
# pasta de branding era trocada. Agora tambem trocamos o nome nos
# textos de locale e do instalador da base (so arquivos de texto de
# locale/instalador, nunca codigo), e a conferencia no fim FALHA o
# build se sobrar "Betterbird" nesses lugares.
import glob
alvos = []
for padrao in ("comm/mail/locales/en-US/**/*.ftl",
               "comm/mail/locales/en-US/**/*.properties",
               "comm/mail/locales/en-US/**/*.dtd",
               "comm/mail/installer/**/*.nsh",
               "comm/mail/installer/**/*.nsi",
               "comm/mail/installer/**/*.nsi.in",  # so defines; *.in generico quebra manifesto
               "comm/mail/branding/orion/**/*"):
    alvos += [a for a in glob.glob(os.path.join(SRC, padrao), recursive=True)
              if os.path.isfile(a)]
BINARIOS = (".png", ".ico", ".bmp", ".jpg", ".jpeg", ".gif", ".webp", ".icns")
alvos = sorted(set(alvos))
if not alvos:
    sys.exit("ERRO: conferencia de textos nao achou arquivo nenhum (falha fechada)")
trocados = 0
for caminho in alvos:
    if caminho.lower().endswith(BINARIOS):
        continue
    if trocar_nomes_arquivo(caminho):
        trocados += 1
print(f"Textos de locale/instalador com nome Orion: {trocados} arquivos")

# Termos de marca de TODO locale do branding, reescritos explicitamente
# (run 25): a troca generica nao basta como unica linha de defesa --
# variante declinada em expressao Fluent multilinha, valor com simbolo
# ou arquivo nao-UTF8 escapava e a guarda barrava depois do download.
# Aqui cada termo conhecido sai com valor Orion, bloco inteiro, nos
# bytes crus (preserva codificacao); o resto do arquivo ja passou pela
# troca generica acima. Identificador interno upstream nao e termo de
# marca e nao entra aqui.
_TERMOS_FTL = (b"brand-shorter-name", b"brand-short-name",
               b"brand-full-name", b"brand-product-name")
def _reescrever_brand(caminho):
    with open(caminho, "rb") as f:
        dados = f.read()
    original = dados
    if caminho.lower().endswith(".ftl"):
        for termo in _TERMOS_FTL:
            # Bloco Fluent inteiro: linha do termo + continuacoes
            # indentadas (expressao de selecao/declinacao multilinha).
            dados = re.sub(rb"(?m)^-" + termo + rb"[ \t]*=.*(?:\n[ \t]+.*)*",
                           b"-" + termo + b" = Orion Email", dados)
        dados = re.sub(rb"(?m)^-vendor-short-name[ \t]*=.*(?:\n[ \t]+.*)*",
                       b"-vendor-short-name = Orion", dados)
    elif caminho.lower().endswith(".properties"):
        for chave in (b"brandShortName", b"brandShorterName",
                      b"brandFullName", b"brandProductName"):
            dados = re.sub(rb"(?m)^" + chave + rb"[ \t]*=.*$",
                           chave + b"=Orion Email", dados)
        dados = re.sub(rb"(?m)^vendorShortName[ \t]*=.*$",
                       b"vendorShortName=Orion", dados)
    elif caminho.lower().endswith(".dtd"):
        for entidade in (b"brandShortName", b"brandShorterName",
                         b"brandFullName", b"brandProductName"):
            dados = re.sub(rb"(<!ENTITY[ \t]+" + entidade + rb"[ \t]+\")[^\"]*(\">)",
                           rb"\g<1>Orion Email\g<2>", dados)
        dados = re.sub(rb"(<!ENTITY[ \t]+vendorShortName[ \t]+\")[^\"]*(\">)",
                       rb"\g<1>Orion\g<2>", dados)
    if dados != original:
        with open(caminho, "wb") as f:
            f.write(dados)
        return True
    return False

_locales_branding = sorted(glob.glob(os.path.join(
    destino, "locales", "*", "brand.*")))
_locales_branding = [c for c in _locales_branding
                     if c.lower().endswith((".ftl", ".properties", ".dtd"))]
if not _locales_branding:
    sys.exit("ERRO: nenhum brand.ftl/properties/dtd de locale no branding "
             "(falha fechada, run 25)")
for _caminho in _locales_branding:
    _reescrever_brand(_caminho)
print("Termos de marca reescritos em", len(_locales_branding),
      "arquivo(s) de locale do branding")

# Conferencia dura: nenhum dos dois nomes da base nos textos visiveis
# (UTF-16 decodificado, B-P3), fora das excecoes classificadas:
# internos fixos e URL funcional preservada (B-P2). Nome de arquivo/
# pasta restante e caminho branding/orion-email (com / ou \) tambem
# derrubam (menor 3).
sobrou = []
for caminho in alvos:
    if caminho.lower().endswith(BINARIOS):
        continue
    t = ler_texto(caminho)
    for interno in INTERNOS:
        t = t.replace(interno.decode(), "")
    t = re.sub(r"https?://[^\s\"']*(?:support\.mozilla\.org|addons\.mozilla\.org)[^\s\"']*", "", t)
    t = re.sub(r"https?://[^\s\"']*%(?:VERSION|LOCALE|OS|APP|CHANNEL)%[^\s\"']*", "", t)
    if re.search(r"betterbird|thunderbird", t, re.I):
        sobrou.append(os.path.relpath(caminho, SRC))
    if "Mozilla Orion Email" in t:
        sobrou.append(os.path.relpath(caminho, SRC) + " (Mozilla Orion Email)")
    if re.search(r"branding[/\\]+orion-email(?:[/\\]|$)", t):
        sobrou.append(os.path.relpath(caminho, SRC) + " (branding/orion-email)")
for raiz, dirs, arquivos in os.walk(destino):
    for nome in list(dirs) + list(arquivos):
        if nome not in FIXOS and re.search(r"betterbird|thunderbird", nome, re.I):
            sobrou.append("nome restante: " + os.path.relpath(os.path.join(raiz, nome), SRC))
if sobrou:
    sys.exit("ERRO: ainda ha nome da base em textos visiveis: " + ", ".join(sobrou[:20]))
print("OK: nenhum Betterbird/Thunderbird nos textos de locale/instalador/branding")
_makefile_locales = os.path.join(destino, "locales", "Makefile.in")
if not (os.path.isfile(_makefile_locales)
        and "LOCALE_RELATIVEDIR=mail/branding/orion/locales" in ler_texto(_makefile_locales)):
    sys.exit("ERRO: locales/Makefile.in do branding nao aponta para mail/branding/orion/locales (LOCALE_RELATIVEDIR); a pasta do branding e orion, nao orion-email (falha da exec. 17 no alvo misc).")
print("OK: LOCALE_RELATIVEDIR aponta para mail/branding/orion/locales")

# Nomes internos FIXOS da base (nao sao identidade visivel): a troca
# generica de nomes acima quebra referencias que ficam fora da pasta
# branding/orion e nao sao renomeadas:
# - moz.build chama ThunderbirdBranding(), funcao definida em
#   comm/mail/branding/branding-common.mozbuild. Virar OrionEmailBranding
#   derrubou a exec. 16 no mach build (NameError, linha 13 do moz.build).
# - branding-common.mozbuild referencia pelo nome exato
#   pref/thunderbird-branding.js e thunderbird.VisualElementsManifest.xml;
#   renomear esses arquivos derrubaria em seguida (arquivo nao encontrado).
# Restaurar so esses tres nomes internos; o conteudo continua Orion Email
# e as travas/conferencias acima continuam iguais, sem afrouxar.
_mozbuild = os.path.join(destino, "moz.build")
if os.path.isfile(_mozbuild):
    _t = ler_texto(_mozbuild)
    _t = _t.replace("OrionEmailBranding", "ThunderbirdBranding")
    open(_mozbuild, "w", encoding="utf-8").write(_t)
for _renomeado, _fixo in (("pref/orion-email-branding.js", "pref/thunderbird-branding.js"),
                          ("orion-email.VisualElementsManifest.xml",
                           "thunderbird.VisualElementsManifest.xml")):
    _de = os.path.join(destino, *_renomeado.split("/"))
    _para = os.path.join(destino, *_fixo.split("/"))
    if os.path.isfile(_de) and not os.path.exists(_para):
        os.rename(_de, _para)
# Conferencia dos nomes fixos: se a base mudar, falhar aqui com mensagem
# clara em vez de NameError/arquivo ausente no meio do mach build.
_faltando = [r for r in ("moz.build", "pref/thunderbird-branding.js",
                         "thunderbird.VisualElementsManifest.xml")
             if not os.path.isfile(os.path.join(destino, *r.split("/")))]
if _faltando or "ThunderbirdBranding()" not in ler_texto(_mozbuild):
    sys.exit("ERRO: nomes internos fixos do branding ausentes: "
             + ", ".join(_faltando))
print("OK: nomes internos fixos da base preservados (moz.build/pref/manifest)")
aplicar_identidade_binario(SRC)
