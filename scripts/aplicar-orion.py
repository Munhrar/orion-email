#!/usr/bin/env python3

def aplicar_identidade_binario(raiz="."):
    import os,re as _re
    Q=chr(34);A=chr(39)
    def troca(rel,pares):
        fp=os.path.join(raiz,rel)
        if not os.path.exists(fp): raise SystemExit("ERRO: nao encontrado "+rel)
        t=open(fp,encoding="utf-8",errors="ignore").read();o=t
        for a,b in pares: t=_re.sub(a,b,t)
        if t!=o: open(fp,"w",encoding="utf-8").write(t)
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
    for base,dirs,files in os.walk(os.path.join(raiz,"comm")):
        dirs[:]=[d for d in dirs if d not in {".git","obj","node_modules"}]
        for f in files:
            if not f.endswith((".py",".configure",".sh",".js",".mjs")): continue
            fp=os.path.join(base,f)
            try: t=open(fp,encoding="utf-8",errors="ignore").read()
            except OSError: continue
            n=t
            for velho in ("betterbird","thunderbird"):
                n=n.replace("MOZ_APP_NAME == "+Q+velho+Q,"MOZ_APP_NAME == "+Q+"orion-email"+Q)
                n=n.replace("MOZ_APP_NAME == "+A+velho+A,"MOZ_APP_NAME == "+A+"orion-email"+A)
            if n!=t: open(fp,"w",encoding="utf-8").write(n);print("MOZ_APP_NAME:",fp)
    # MOZ_THUNDERBIRD e a flag interna de compilacao do modulo mail (o
    # codigo da base testa esse define); nao e nome visivel nem identidade
    # do produto, por isso so esse token exato sai da trava abaixo.
    # Qualquer outro Betterbird/Thunderbird continua derrubando.
    alvos=["comm/mail/app/no-pie/moz.build","comm/mail/installer/windows/moz.build","comm/mail/moz.configure","comm/mail/confvars.sh","comm/mail/branding/orion/configure.sh","comm/mail/branding/orion/locales/en-US/brand.ftl","comm/mail/branding/orion/locales/en-US/brand.properties"]
    achou=0
    for rel in alvos:
        fp=os.path.join(raiz,rel)
        if not os.path.exists(fp): print("AVISO ausente",rel);continue
        achou+=1;t=open(fp,encoding="utf-8",errors="ignore").read()
        linhas=[l.replace("MOZ_THUNDERBIRD","") for l in t.splitlines() if not l.strip().startswith(("#","//",";"))]
        if _re.search("betterbird|thunderbird",chr(10).join(linhas),_re.I): raise SystemExit("ERRO FATAL: sobrou Betterbird/Thunderbird em "+rel)
    if achou==0: raise SystemExit("ERRO FATAL: conferencia branding nao achou arquivos")
    for _mk in ("comm/mail/installer/Makefile.in","comm/mail/installer/windows/Makefile.in"):
        _t=open(os.path.join(raiz,_mk),encoding="utf-8",errors="ignore").read()
        if not _re.search(r"(?m)^MOZ_PKG_APPNAME\s*=\s*orion-email\s*$",_t): raise SystemExit("ERRO FATAL: MOZ_PKG_APPNAME nao virou orion-email em "+_mk)
        if _re.search(r"(?im)^MOZ_PKG_(APPNAME|DIR)\s*=.*(betterbird|thunderbird)",_t): raise SystemExit("ERRO FATAL: MOZ_PKG ainda aponta para a base em "+_mk)
    _app=open(os.path.join(raiz,"comm/mail/app/moz.build"),encoding="utf-8",errors="ignore").read()
    if 'GeckoProgram("orion-email")' not in _app or 'GeckoProgram("orion-email-bin")' not in _app or "betterbird" in _app.lower(): raise SystemExit("ERRO FATAL: GeckoProgram orion-email ausente em comm/mail/app/moz.build")
    _mc=open(os.path.join(raiz,"comm/mail/moz.configure"),encoding="utf-8",errors="ignore").read()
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

TROCAS = [
    ("Betterbird", "Orion Email"), ("BETTERBIRD", "ORION_EMAIL"), ("THUNDERBIRD", "ORION_EMAIL"),
    ("betterbird", "orion-email"), ("BETTERBIRD", "ORION_EMAIL"), ("THUNDERBIRD", "ORION_EMAIL"),
    ("Thunderbird", "Orion Email"), ("thunderbird", "orion-email"),
]
ICONES = os.path.join(PROJ, "assets", "icones")

def trocar_nomes_bytes(dados):
    # URLs da base primeiro (senao viram dominio inexistente)
    dados = re.sub(rb"https?://[^\s\"']*betterbird[^\s\"']*",
                   b"https://github.com/Munhrar/orion-email", dados, flags=re.I)
    dados = re.sub(rb"https?://[^\s\"']*thunderbird[^\s\"']*",
                   b"https://github.com/Munhrar/orion-email", dados, flags=re.I)
    for a, b in TROCAS:
        dados = re.sub(rb"(?i)(?<=[A-Za-z0-9_])(?:betterbird|thunderbird)|(?:betterbird|thunderbird)(?=[A-Za-z0-9_])", b"OrionEmail", dados).replace(a.encode(), b.encode())  # identificador nao pode ter espaco (quebra NSIS)
    # qualquer outra caixa (BetterBird, BETTERBIRD parcial etc.)
    dados = re.sub(rb"betterbird", b"Orion Email", dados, flags=re.I)
    dados = re.sub(rb"thunderbird", b"Orion Email", dados, flags=re.I); dados = dados.replace(b"mail/branding/orion-email", b"mail/branding/orion")  # a pasta do branding e "orion": LOCALE_RELATIVEDIR=mail/branding/betterbird/locales (locales/Makefile.in) nao pode virar orion-email (falha da exec. 17)
    return dados

def trocar_nomes_arquivo(caminho):
    with open(caminho, "rb") as f:
        dados = f.read()
    novo = trocar_nomes_bytes(dados)
    if novo != dados:
        with open(caminho, "wb") as f:
            f.write(novo)
        return True
    return False

def icone_para(nome):
    m = re.search(r"(\d+)", nome)
    tam = m.group(1) if m else "256"
    if tam not in ("16", "24", "32", "48", "64", "128", "256", "512"):
        tam = "256"
    return os.path.join(ICONES, f"orion-{tam}.png")

for raiz, dirs, arquivos in os.walk(destino):
    for nome in arquivos:
        caminho = os.path.join(raiz, nome)
        baixo = nome.lower()
        if baixo.endswith(".ico"):
            shutil.copyfile(os.path.join(ICONES, "orion.ico"), caminho); continue
        if baixo.endswith(".png"):
            shutil.copyfile(icone_para(nome), caminho); continue
        if baixo.endswith((".svg", ".icns")):
            continue  # Windows nao usa; manter nao quebra o build
        try:
            trocar_nomes_arquivo(caminho)
        except IsADirectoryError:
            continue
    # renomear arquivos/pastas com betterbird/thunderbird no nome
    for nome in list(dirs) + list(arquivos):
        if "betterbird" in nome.lower() or "thunderbird" in nome.lower():
            novo_nome = re.sub(r"betterbird|thunderbird", "orion-email", nome, flags=re.I)
            os.rename(os.path.join(raiz, nome), os.path.join(raiz, novo_nome))

# configure.sh da base traz MOZ_APP_DISPLAYNAME=Betterbird sem aspas; a
# troca generica gera =Orion Email, que em shell vira atribuicao + comando
# "Email". Aspas obrigatorias (defeito achado pela guarda rapida 31/12).
_conf_sh = os.path.join(destino, "configure.sh")
if os.path.isfile(_conf_sh):
    _c = open(_conf_sh, encoding="utf-8", errors="ignore").read()
    _c = re.sub(r"(?m)^MOZ_APP_DISPLAYNAME=Orion Email$", 'MOZ_APP_DISPLAYNAME="Orion Email"', _c)
    open(_conf_sh, "w", encoding="utf-8").write(_c)

# Conferência: configure.sh do branding tem que dizer Orion Email
conf = ""
for nome in os.listdir(destino):
    if nome.startswith("configure"):
        conf = open(os.path.join(destino, nome), encoding="utf-8", errors="ignore").read()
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
trocados = 0
for caminho in alvos:
    if caminho.lower().endswith((".png", ".ico", ".bmp", ".jpg", ".svg", ".icns")):
        continue
    try:
        if trocar_nomes_arquivo(caminho):
            trocados += 1
    except IsADirectoryError:
        continue
print(f"Textos de locale/instalador com nome Orion: {trocados} arquivos")

# Conferencia dura: nada de Betterbird nos textos visiveis.
sobrou = []
for caminho in alvos:
    if caminho.lower().endswith((".png", ".ico", ".bmp", ".jpg", ".svg", ".icns")):
        continue
    try:
        if b"betterbird" in open(caminho, "rb").read().lower():
            sobrou.append(os.path.relpath(caminho, SRC))
    except IsADirectoryError:
        pass
if sobrou:
    sys.exit("ERRO: ainda ha Betterbird em textos visiveis: " + ", ".join(sobrou[:20]))
print("OK: nenhum Betterbird nos textos de locale/instalador/branding"); _makefile_locales = os.path.join(destino, "locales", "Makefile.in"); (os.path.isfile(_makefile_locales) and b"LOCALE_RELATIVEDIR=mail/branding/orion/locales" in open(_makefile_locales, "rb").read()) or sys.exit("ERRO: locales/Makefile.in do branding nao aponta para mail/branding/orion/locales (LOCALE_RELATIVEDIR); a pasta do branding e orion, nao orion-email (falha da exec. 17 no alvo misc)."); _caminhos_ruins = [os.path.relpath(c, SRC) for c in glob.glob(os.path.join(destino, "**", "*"), recursive=True) if os.path.isfile(c) and not c.lower().endswith((".png", ".ico", ".bmp", ".jpg", ".svg", ".icns")) and b"branding/orion-email" in open(c, "rb").read()]; (not _caminhos_ruins) or sys.exit("ERRO: caminho branding/orion-email inexistente em: " + ", ".join(_caminhos_ruins[:20])); print("OK: LOCALE_RELATIVEDIR aponta para mail/branding/orion/locales")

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
    _t = open(_mozbuild, encoding="utf-8", errors="ignore").read()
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
if _faltando or "ThunderbirdBranding()" not in open(
        _mozbuild, encoding="utf-8", errors="ignore").read():
    sys.exit("ERRO: nomes internos fixos do branding ausentes: "
             + ", ".join(_faltando))
print("OK: nomes internos fixos da base preservados (moz.build/pref/manifest)")
aplicar_identidade_binario(SRC)
