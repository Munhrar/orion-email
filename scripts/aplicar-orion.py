#!/usr/bin/env python3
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
    ("Betterbird", "Orion Email"), ("BETTERBIRD", "ORION EMAIL"),
    ("betterbird", "orion-email"), ("BetterBird", "Orion Email"),
    ("Thunderbird", "Orion Email"), ("thunderbird", "orion-email"),
]
ICONES = os.path.join(PROJ, "assets", "icones")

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
            with open(caminho, encoding="utf-8", errors="strict") as f:
                texto = f.read()
        except (UnicodeDecodeError, IsADirectoryError):
            continue
        novo = texto
        for a, b in TROCAS:
            novo = novo.replace(a, b)
        # URLs do Betterbird nao devem aparecer na interface
        novo = re.sub(r"https?://[^\s\"']*betterbird[^\s\"']*",
                      "https://github.com/Munhrar/orion-email", novo, flags=re.I)
        if novo != texto:
            with open(caminho, "w", encoding="utf-8", newline="\n") as f:
                f.write(novo)
    # renomear arquivos/pastas com betterbird/thunderbird no nome
    for nome in list(dirs) + list(arquivos):
        if "betterbird" in nome.lower() or "thunderbird" in nome.lower():
            novo_nome = re.sub(r"betterbird|thunderbird", "orion-email", nome, flags=re.I)
            os.rename(os.path.join(raiz, nome), os.path.join(raiz, novo_nome))

# Conferência: configure.sh do branding tem que dizer Orion Email
conf = ""
for nome in os.listdir(destino):
    if nome.startswith("configure"):
        conf = open(os.path.join(destino, nome), encoding="utf-8", errors="ignore").read()
print("=== branding/orion ===")
print("\n".join(sorted(os.listdir(destino))))
if "Orion Email" not in conf:
    print("ERRO: configure do branding sem 'Orion Email'; conteudo:")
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
               "comm/mail/installer/**/*.in",
               "comm/mail/branding/orion/**/*"):
    alvos += [a for a in glob.glob(os.path.join(SRC, padrao), recursive=True)
              if os.path.isfile(a)]
trocados = 0
for caminho in alvos:
    if caminho.lower().endswith((".png", ".ico", ".bmp", ".jpg", ".svg", ".icns")):
        continue
    try:
        texto = open(caminho, encoding="utf-8").read()
    except (UnicodeDecodeError, IsADirectoryError):
        continue
    novo = texto
    for a, b in TROCAS:
        novo = novo.replace(a, b)
    if novo != texto:
        open(caminho, "w", encoding="utf-8", newline="\n").write(novo)
        trocados += 1
print(f"Textos de locale/instalador com nome Orion: {trocados} arquivos")

# Conferencia dura: nada de Betterbird nos textos visiveis.
sobrou = []
for caminho in alvos:
    if caminho.lower().endswith((".png", ".ico", ".bmp", ".jpg", ".svg", ".icns")):
        continue
    try:
        if "betterbird" in open(caminho, encoding="utf-8", errors="ignore").read().lower():
            sobrou.append(os.path.relpath(caminho, SRC))
    except IsADirectoryError:
        pass
if sobrou:
    sys.exit("ERRO: ainda ha Betterbird em textos visiveis: " + ", ".join(sobrou[:20]))
print("OK: nenhum Betterbird nos textos de locale/instalador/branding")
