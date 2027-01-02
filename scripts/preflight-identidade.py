#!/usr/bin/env python3
"""Guarda rapida de identidade do Orion Email (preflight, minutos).

Roda scripts/aplicar-orion.py sobre a fixture minima da base 153
(tests/fixture-base153, estado ANTES da troca) numa pasta temporaria e
confere o resultado. Nao baixa a base, nao compila nada.

Uso:
  python3 scripts/preflight-identidade.py                 # positivo
  python3 scripts/preflight-identidade.py --teste-negativo

O teste negativo quebra um literal da fixture de proposito e exige que
o preflight FALHE; se passar, a guarda esta cega e este script sai != 0.
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile

RAIZ_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXTURE = os.path.join(RAIZ_REPO, "tests", "fixture-base153")
APLICAR = os.path.join(RAIZ_REPO, "scripts", "aplicar-orion.py")

# Nomes internos fixos da base: nao sao identidade visivel e devem ficar.
EXCECOES = (
    "MOZ_THUNDERBIRD",
    "ThunderbirdBranding",
    "thunderbird-branding.js",
    "thunderbird.VisualElementsManifest.xml",
    "thunderbird-compact-dark@mozilla.org",
)
# A pasta de branding da base fica como referencia fora do build.
IGNORAR_ARVORE = os.path.join("comm", "mail", "branding", "betterbird")


def falhar(msg):
    print("PREFLIGHT FALHOU:", msg)
    return 1


def decodificar(dados):
    """UTF-16 nao e ponto cego da guarda (B-P3): BOM ou texto UTF-16
    plausivel decodifica. Binario misto/desconhecido (run 24) nao
    quebra a guarda: procura nome antigo em ASCII e UTF-16 dentro
    dele, falhando fechado se achar."""
    if dados[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return dados.decode("utf-16", errors="ignore")
    if b"\x00" in dados:
        candidatos = []
        for enc, padrao in (("utf-16-le", rb"(?:[ -~]\x00){8,}"),
                            ("utf-16-be", rb"(?:\x00[ -~]){8,}")):
            if len(dados) % 2 or not re.search(padrao, dados):
                continue
            try:
                texto = dados.decode(enc)
            except UnicodeDecodeError:
                continue
            bons = sum(1 for c in texto
                       if c in "\t\r\n" or " " <= c <= "~" or c >= "\xa0")
            ascii_ = sum(1 for c in texto if c in "\t\r\n" or " " <= c <= "~")
            if "\x00" not in texto and bons >= len(texto) * 0.95 \
                    and ascii_ >= len(texto) * 0.5:
                candidatos.append((ascii_, texto))
        if candidatos:
            candidatos.sort(reverse=True)
            return candidatos[0][1]
        return "\n".join((dados.decode("utf-8", "ignore"),
                          dados.decode("utf-16-le", "ignore"),
                          dados.decode("utf-16-be", "ignore")))
    return dados.decode("utf-8", "ignore")


def limpar_excecoes(conteudo):
    for excecao in EXCECOES:
        conteudo = conteudo.replace(excecao, "")
    # URL funcional preservada de proposito (B-P2): suporte/complementos
    # e servico parametrizado com %VERSION%/%LOCALE% etc.
    conteudo = re.sub(r"https?://[^\s\"']*(?:support\.mozilla\.org|addons\.mozilla\.org)[^\s\"']*", "", conteudo)
    conteudo = re.sub(r"https?://[^\s\"']*%(?:VERSION|LOCALE|OS|APP|CHANNEL)%[^\s\"']*", "", conteudo)
    return conteudo


def hash_arvore(raiz):
    h = hashlib.sha256()
    for base, dirs, arquivos in os.walk(raiz):
        dirs.sort()
        for nome in sorted(arquivos):
            caminho = os.path.join(base, nome)
            h.update(os.path.relpath(caminho, raiz).encode())
            with open(caminho, "rb") as f:
                h.update(f.read())
    return h.hexdigest()


def rodar_aplicar(src):
    return subprocess.run(
        [sys.executable, APLICAR, src, RAIZ_REPO],
        capture_output=True, text=True, timeout=120,
    )


def conferir(src):
    erros = []

    def texto(rel):
        caminho = os.path.join(src, rel)
        if not os.path.isfile(caminho):
            erros.append(f"arquivo esperado ausente: {rel}")
            return ""
        with open(caminho, "rb") as f:
            return decodificar(f.read())

    # 1. Nenhum betterbird/thunderbird fora das excecoes internas
    #    (conteudo UTF-16 incluido; nome de arquivo E de pasta).
    for base, dirs, arquivos in os.walk(src):
        rel_base = os.path.relpath(base, src)
        if rel_base.startswith(IGNORAR_ARVORE):
            dirs[:] = []
            continue
        for nome in dirs:
            if os.path.join(rel_base, nome) == IGNORAR_ARVORE:
                continue  # branding da base fica como referencia fora do build
            if re.search(r"betterbird|thunderbird", nome, re.I):
                erros.append(f"nome de pasta da base: {os.path.join(rel_base, nome)}")
        for nome in arquivos:
            caminho = os.path.join(base, nome)
            rel = os.path.relpath(caminho, src)
            with open(caminho, "rb") as f:
                conteudo = limpar_excecoes(decodificar(f.read()))
            if re.search(r"betterbird|thunderbird", conteudo, re.I):
                erros.append(f"sobrou nome da base em {rel}")
            if "Mozilla Orion Email" in conteudo:
                erros.append(f"marca errada 'Mozilla Orion Email' em {rel}")
            if re.search(r"support\.baseURL[^\n]*github\.com", conteudo):
                erros.append(f"URL de suporte destruida (virou repo) em {rel}")
            if re.search(r"betterbird|thunderbird", nome, re.I) and nome not in (
                "thunderbird-branding.js",
                "thunderbird.VisualElementsManifest.xml",
            ):
                erros.append(f"nome de arquivo da base: {rel}")

    # 2. Caminhos referenciados existem (classe LOCALE_RELATIVEDIR).
    for rel in (
        "comm/mail/branding/orion/configure.sh",
        "comm/mail/branding/orion/moz.build",
        "comm/mail/branding/orion/pref/thunderbird-branding.js",
        "comm/mail/branding/orion/thunderbird.VisualElementsManifest.xml",
        "comm/mail/branding/orion/locales/Makefile.in",
        "comm/mail/branding/orion/locales/en-US/brand.ftl",
        "comm/mail/branding/orion/eu.orion-email.OrionEmail.appdata.xml",
        "comm/mail/branding/orion/branding.nsi",
        "comm/mail/branding/orion/content/aboutDialog.css",
    ):
        texto(rel)
    locales = texto("comm/mail/branding/orion/locales/Makefile.in")
    if "LOCALE_RELATIVEDIR=mail/branding/orion/locales" not in locales:
        erros.append("LOCALE_RELATIVEDIR nao aponta para branding/orion/locales")

    # 2b. Termos de marca de TODO locale do branding (run 25): a fixture
    #     tem a arvore realista (en-US/pt-BR/de/es-ES, declinacao
    #     multilinha e arquivo latin-1); cada brand.ftl/properties/dtd
    #     tem que sair com Orion, sem nome antigo nem bloco orfao.
    import glob as _glob
    brand_locales = sorted(_glob.glob(os.path.join(
        src, "comm/mail/branding/orion/locales/*/brand.*")))
    brand_locales = [c for c in brand_locales
                     if c.lower().endswith((".ftl", ".properties", ".dtd"))]
    if len(brand_locales) < 4:
        erros.append(f"fixture de locales do branding incompleta: "
                     f"{len(brand_locales)} arquivo(s) brand.*")
    for caminho in brand_locales:
        rel = os.path.relpath(caminho, src)
        with open(caminho, "rb") as f:
            conteudo = limpar_excecoes(decodificar(f.read()))
        if re.search(r"betterbird|thunderbird", conteudo, re.I):
            erros.append(f"nome antigo em termo de marca: {rel}")
        if caminho.lower().endswith(".ftl"):
            for termo in ("brand-shorter-name", "brand-short-name",
                          "brand-full-name", "brand-product-name"):
                if not re.search(r"(?m)^-" + termo + r"\s*=\s*Orion Email\s*$",
                                 conteudo):
                    erros.append(f"-{termo} nao e Orion Email em {rel}")
        if caminho.lower().endswith(".properties"):
            for chave in ("brandShortName", "brandShorterName", "brandFullName"):
                if not re.search(r"(?m)^" + chave + r"=Orion Email\s*$", conteudo):
                    erros.append(f"{chave} nao e Orion Email em {rel}")

    # 3. Nome do executavel/pacote nos lugares certos.
    for rel in ("comm/mail/installer/Makefile.in",
                "comm/mail/installer/windows/Makefile.in"):
        t = texto(rel)
        if not re.search(r"(?m)^MOZ_PKG_APPNAME\s*=\s*orion-email\s*$", t):
            erros.append(f"MOZ_PKG_APPNAME nao e orion-email em {rel}")
        if not re.search(r"(?m)^MOZ_PKG_DIR\s*=\s*orion-email\s*$", t):
            erros.append(f"MOZ_PKG_DIR nao e orion-email em {rel}")
    app = texto("comm/mail/app/moz.build")
    if 'GeckoProgram("orion-email")' not in app or 'GeckoProgram("orion-email-bin")' not in app:
        erros.append("GeckoProgram orion-email/orion-email-bin ausente")
    if 'Program("orion-email")' not in texto("comm/mail/app/no-pie/moz.build"):
        erros.append('Program("orion-email") ausente no no-pie')
    if '"OrionEmail"' not in texto("comm/mail/installer/windows/moz.build"):
        erros.append("MOZ_TOAST_APP_NAME nao virou OrionEmail")
    manifesto = texto("comm/mail/installer/package-manifest.in")
    if "orion-email.exe" not in manifesto:
        erros.append("package-manifest.in sem orion-email.exe")
    mozconf = texto("comm/mail/moz.configure")
    if not re.search(r'imply_option\("MOZ_APP_NAME",\s*"orion-email"\)', mozconf):
        erros.append("MOZ_APP_NAME nao virou orion-email no moz.configure")

    # 4. Nenhum "Orion Email" com espaco em identificador/caminho/shell.
    for base, dirs, arquivos in os.walk(src):
        if os.path.relpath(base, src).startswith(IGNORAR_ARVORE):
            dirs[:] = []
            continue
        for nome in arquivos:
            if " " in nome:
                erros.append(f"nome de arquivo com espaco: {nome}")
            caminho = os.path.join(base, nome)
            with open(caminho, "rb") as f:
                for linha in decodificar(f.read()).splitlines():
                    if nome.endswith(".sh") and re.search(r"^[A-Za-z_][A-Za-z0-9_]*=Orion Email(\s|$)", linha):
                        erros.append(f"atribuicao shell sem aspas: {linha.strip()}")
                    # Inclui ID pontuado (eu.orion-email.Orion Email).
                    if re.search(r"(?<=[A-Za-z0-9_.])Orion Email|Orion Email(?=[A-Za-z0-9_])", linha):
                        erros.append(f"espaco em identificador: {linha.strip()}")
                    if re.search(r"branding[/\\]+orion-email(?:[/\\]|$)", linha):
                        erros.append(f"caminho inexistente branding/orion-email: {linha.strip()}")

    # 4b. PNG do branding: quadrado vira emblema do tamanho; arte larga
    #     NAO pode virar emblema quadrado (B-P5).
    branding = os.path.join(src, "comm", "mail", "branding", "orion")
    emblemas = {}
    for tam in (16, 24, 32, 48, 64, 128, 256, 512):
        p = os.path.join(RAIZ_REPO, "assets", "icones", f"orion-{tam}.png")
        if os.path.isfile(p):
            with open(p, "rb") as f:
                emblemas[tam] = f.read()
    for base, _dirs, arquivos in os.walk(branding):
        for nome in arquivos:
            if not nome.lower().endswith(".png"):
                continue
            caminho = os.path.join(base, nome)
            with open(caminho, "rb") as f:
                dados = f.read()
            if len(dados) < 24 or dados[:8] != b"\x89PNG\r\n\x1a\n":
                continue
            larg = int.from_bytes(dados[16:20], "big")
            alt = int.from_bytes(dados[20:24], "big")
            rel = os.path.relpath(caminho, src)
            if larg != alt and (dados[:16] + dados[24:]) in {
                    e[:16] + e[24:] for e in emblemas.values()}:
                erros.append(f"arte larga virou emblema quadrado: {rel}")
            if larg == alt and larg in emblemas and dados != emblemas[larg]:
                erros.append(f"icone quadrado {larg}px nao e o emblema Orion: {rel}")

    # 5. Sintaxe: shell dos .sh e Python dos .configure/moz.build.
    for rel in ("comm/mail/confvars.sh",
                "comm/mail/branding/orion/configure.sh"):
        caminho = os.path.join(src, rel)
        if os.path.isfile(caminho):
            r = subprocess.run(["bash", "-n", caminho],
                               capture_output=True, text=True)
            if r.returncode != 0:
                erros.append(f"sintaxe shell quebrada em {rel}: {r.stderr.strip()}")
    for rel in ("comm/mail/moz.configure", "comm/mail/app/moz.build",
                "comm/mail/app/no-pie/moz.build",
                "comm/mail/installer/windows/moz.build",
                "comm/mail/branding/orion/moz.build"):
        caminho = os.path.join(src, rel)
        if os.path.isfile(caminho):
            try:
                with open(caminho, "rb") as f:
                    compile(decodificar(f.read()), rel, "exec")
            except SyntaxError as e:
                erros.append(f"sintaxe Python quebrada em {rel}: {e}")
    return erros


def _quebrar(src, cenario):
    if cenario == "gecko":
        # Literal desconhecido: a trava do aplicar-orion tem que barrar.
        alvo = os.path.join(src, "comm/mail/app/moz.build")
        with open(alvo, encoding="utf-8") as f:
            t = f.read()
        with open(alvo, "w", encoding="utf-8") as f:
            f.write(t.replace('GeckoProgram("betterbird")',
                              'GeckoProgram("betterbird-x")'))
    elif cenario == "utf16":
        # Nome da base em UTF-16 injetado DEPOIS da troca: a conferencia
        # tem que enxergar (B-P3), nao aprovar cega.
        alvo = os.path.join(src, "comm/mail/branding/orion/injetado.ftl")
        with open(alvo, "wb") as f:
            f.write("-brand-full-name = Mozilla Thunderbird\n".encode("utf-16"))
    elif cenario == "mozilla-orion":
        alvo = os.path.join(src, "comm/mail/branding/orion/injetado.ftl")
        with open(alvo, "w", encoding="utf-8") as f:
            f.write("-brand-full-name = Mozilla Orion Email\n")
    elif cenario == "binario-nome-antigo":
        # Nome antigo dentro de binario injetado DEPOIS da troca: a
        # conferencia tem que enxergar e barrar (falha fechada).
        alvo = os.path.join(src, "comm/mail/branding/orion/binario-nome.dat")
        with open(alvo, "wb") as f:
            f.write(b"\x7fELF" + "Betterbird".encode("utf-16-le") + bytes(range(256)))
    elif cenario == "brand-locale-antigo":
        # Nome antigo reinjetado num locale DEPOIS da troca (run 25):
        # a conferencia por locale tem que barrar nomeando o arquivo.
        alvo = os.path.join(src, "comm/mail/branding/orion/locales/pt-BR/brand.ftl")
        with open(alvo, "a", encoding="utf-8") as f:
            f.write("-brand-short-name = Betterbird\n")
    elif cenario == "png-largo":
        # Arte larga substituida pelo emblema quadrado (B-P5).
        alvo = os.path.join(src, "comm/mail/branding/orion/about-logo.png")
        with open(os.path.join(RAIZ_REPO, "assets/icones/orion-256.png"), "rb") as f:
            emblema = f.read()
        # Cabecalho diz 600x200, conteudo e o emblema: guarda tem que pegar.
        falso = emblema[:16] + (600).to_bytes(4, "big") + (200).to_bytes(4, "big") + emblema[24:]
        with open(alvo, "wb") as f:
            f.write(falso)


def _injetar_adversarial(src):
    """Fixture adversarial de codificacao (run 24), injetada ANTES do
    aplicar-orion em toda rodada do preflight: a classe de erro que
    custou 52 min de download passa a custar segundos aqui.
    Devolve {nome: hash} dos arquivos que tem que sair intactos."""
    branding = os.path.join(src, "comm/mail/branding/betterbird")
    # Binario misto: ASCII+NUL passa na heuristica UTF-16 sem BOM e o
    # surrogate ilegal na posicao 5276-5277 quebrava o decode estrito.
    misto = bytearray()
    trecho = "recurso binario de branding padding ".encode("utf-16-le")
    while len(misto) < 5276:
        misto += trecho
    misto = bytes(misto[:5276]) + b"\x00\xd8" + bytes(range(256)) * 4
    arquivos = {
        "binario-misto.dat": misto,
        # Binario desconhecido sem NUL, UTF-8 invalido.
        "desconhecido.bin": bytes([0x89, 0x50, 0x4E, 0x47, 0xFF, 0xFE,
                                   0x80, 0x81, 0xC3, 0x28]) * 20,
        # UTF-16 real com BOM, ja limpo: sai byte a byte igual.
        "limpo-utf16.properties": "brand=Orion Email\n".encode("utf-16"),
        # UTF-16 real sem BOM com nome antigo: troca preservando LE.
        "texto-utf16.ftl": "-brand = Mozilla Thunderbird\n".encode("utf-16-le"),
        # UTF-16-BE sem BOM: lido como LE deslocado vira CJK; a
        # pontuacao ASCII tem que escolher BE e preservar.
        "texto-utf16-be.ftl": "-brand = Thunderbird\n".encode("utf-16-be"),
        # Lixo de metadado do macOS na arvore de branding (run 26):
        # binario com o nome antigo dentro; nao e produto, tem que
        # sair na copia em vez de preservar e depois reprovar.
        "dsstore": b"\x00\x01Betterbird\x00" + bytes(range(256)),
        ".DS_Store": b"\x00\x01Thunderbird\x00" + bytes(range(256)),
    }
    hashes = {}
    for nome, dados in arquivos.items():
        with open(os.path.join(branding, nome), "wb") as f:
            f.write(dados)
        if not nome.startswith("texto-utf16") and nome.lower() not in ("dsstore", ".ds_store"):
            hashes[nome] = hashlib.sha256(dados).hexdigest()
    return hashes


def _conferir_adversarial(src, hashes):
    erros = []
    branding = os.path.join(src, "comm/mail/branding/orion")
    for nome, esperado in hashes.items():
        caminho = os.path.join(branding, nome)
        if not os.path.isfile(caminho):
            erros.append(f"adversarial sumiu: {nome}")
            continue
        with open(caminho, "rb") as f:
            if hashlib.sha256(f.read()).hexdigest() != esperado:
                erros.append(f"adversarial alterado indevidamente: {nome}")
    for nome in ("dsstore", ".DS_Store"):
        if os.path.exists(os.path.join(branding, nome)):
            erros.append(f"lixo de metadado nao removido: {nome}")
    for nome, enc in (("texto-utf16.ftl", "utf-16-le"),
                      ("texto-utf16-be.ftl", "utf-16-be")):
        caminho = os.path.join(branding, nome)
        if not os.path.isfile(caminho):
            erros.append(f"adversarial sumiu: {nome}")
            continue
        with open(caminho, "rb") as f:
            dados = f.read()
        if dados[:2] in (b"\xff\xfe", b"\xfe\xff"):
            erros.append(f"{nome} ganhou BOM (codificacao mudou)")
        elif dados.decode(enc, errors="ignore") != "-brand = Orion Email\n":
            erros.append(f"{nome} nao trocou preservando {enc}")
    return erros


def preflight(quebrar=False):
    with tempfile.TemporaryDirectory(prefix="orion-preflight-") as tmp:
        src = os.path.join(tmp, "base153")
        shutil.copytree(FIXTURE, src)
        hashes = _injetar_adversarial(src)
        if quebrar == "gecko":
            _quebrar(src, quebrar)
        r = rodar_aplicar(src)
        if r.returncode != 0:
            print(r.stdout[-2000:], r.stderr[-2000:])
            return falhar("aplicar-orion.py nao passou na fixture")
        if quebrar and quebrar != "gecko":
            _quebrar(src, quebrar)
        erros = conferir(src) + _conferir_adversarial(src, hashes)
        if erros:
            for e in erros:
                print(" -", e)
            return falhar(f"{len(erros)} problema(s) de identidade")
        # 6. Idempotencia: rodar de novo nao quebra nem muda a arvore.
        antes = hash_arvore(src)
        r2 = rodar_aplicar(src)
        if r2.returncode != 0:
            print(r2.stdout[-2000:], r2.stderr[-2000:])
            return falhar("segunda rodada do aplicar-orion.py quebrou")
        if hash_arvore(src) != antes:
            return falhar("aplicar-orion.py nao e idempotente na fixture")
    print("PREFLIGHT OK: identidade Orion completa na fixture, idempotente.")
    return 0


def main():
    if "--teste-negativo" in sys.argv:
        for cenario in ("gecko", "utf16", "mozilla-orion", "png-largo",
                        "binario-nome-antigo", "brand-locale-antigo"):
            if preflight(quebrar=cenario) == 0:
                print(f"TESTE NEGATIVO FALHOU: cenario {cenario} passou na guarda!")
                return 1
            print(f"TESTE NEGATIVO OK: cenario {cenario} foi barrado.")
        return 0
    return preflight()


if __name__ == "__main__":
    sys.exit(main())
