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
    dados = re.sub(rb"thunderbird", b"Orion Email", dados, flags=re.I)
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
print("OK: nenhum Betterbird nos textos de locale/instalador/branding")
