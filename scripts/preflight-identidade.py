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
        with open(caminho, encoding="utf-8", errors="ignore") as f:
            return f.read()

    # 1. Nenhum betterbird/thunderbird fora das excecoes internas.
    for base, dirs, arquivos in os.walk(src):
        rel_base = os.path.relpath(base, src)
        if rel_base.startswith(IGNORAR_ARVORE):
            dirs[:] = []
            continue
        for nome in arquivos:
            caminho = os.path.join(base, nome)
            rel = os.path.relpath(caminho, src)
            with open(caminho, "rb") as f:
                conteudo = f.read().decode("utf-8", "ignore")
            for excecao in EXCECOES:
                conteudo = conteudo.replace(excecao, "")
            if re.search(r"betterbird|thunderbird", conteudo, re.I):
                erros.append(f"sobrou nome da base em {rel}")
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
    ):
        texto(rel)
    locales = texto("comm/mail/branding/orion/locales/Makefile.in")
    if "LOCALE_RELATIVEDIR=mail/branding/orion/locales" not in locales:
        erros.append("LOCALE_RELATIVEDIR nao aponta para branding/orion/locales")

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
                for linha in f.read().decode("utf-8", "ignore").splitlines():
                    if nome.endswith(".sh") and re.search(r"^[A-Za-z_][A-Za-z0-9_]*=Orion Email(\s|$)", linha):
                        erros.append(f"atribuicao shell sem aspas: {linha.strip()}")
                    if re.search(r"(?<=[A-Za-z0-9_])Orion Email|Orion Email(?=[A-Za-z0-9_])", linha):
                        erros.append(f"espaco em identificador: {linha.strip()}")
                    if "branding/orion-email" in linha:
                        erros.append(f"caminho inexistente branding/orion-email: {linha.strip()}")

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
                compile(open(caminho, encoding="utf-8").read(), rel, "exec")
            except SyntaxError as e:
                erros.append(f"sintaxe Python quebrada em {rel}: {e}")
    return erros


def preflight(quebrar=False):
    with tempfile.TemporaryDirectory(prefix="orion-preflight-") as tmp:
        src = os.path.join(tmp, "base153")
        shutil.copytree(FIXTURE, src)
        if quebrar:
            # Literal desconhecido: a trava do aplicar-orion tem que barrar.
            alvo = os.path.join(src, "comm/mail/app/moz.build")
            with open(alvo, encoding="utf-8") as f:
                t = f.read()
            with open(alvo, "w", encoding="utf-8") as f:
                f.write(t.replace('GeckoProgram("betterbird")',
                                  'GeckoProgram("betterbird-x")'))
        r = rodar_aplicar(src)
        if r.returncode != 0:
            print(r.stdout[-2000:], r.stderr[-2000:])
            return falhar("aplicar-orion.py nao passou na fixture")
        erros = conferir(src)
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
        codigo = preflight(quebrar=True)
        if codigo == 0:
            print("TESTE NEGATIVO FALHOU: fixture quebrada passou na guarda!")
            return 1
        print("TESTE NEGATIVO OK: fixture quebrada foi barrada.")
        return 0
    return preflight()


if __name__ == "__main__":
    sys.exit(main())
