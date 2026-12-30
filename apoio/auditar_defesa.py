"""Valida o índice dos slides, os números de uma recompilação e o ZIP público."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import subprocess
from zipfile import ZipFile

BASE = Path(__file__).resolve().parents[1]
ARQUIVOS = BASE / "docs/arquivos"
INDICE = BASE / "codigos/DEFESA.md"
# PDF publicado no repositório com a procedência dos dados e o link do inventário.
ASSINATURA = "8c769a60673eb9f21e315f8f0d7c7f950a44b2c24586f644719ddd402aa79077"


def paginas(pdf):
    texto = subprocess.check_output(["pdftotext", "-layout", pdf, "-"]).decode("utf-8")
    return [pagina.rstrip("\n") for pagina in texto.rstrip("\n\f").split("\f")]


def conferir_pdf(compilado):
    pdf = ARQUIVOS / "defesa.pdf"
    if sha256(pdf.read_bytes()).hexdigest() != ASSINATURA:
        raise ValueError("A versão do PDF mudou. Revise a correspondência dos slides.")
    original = paginas(pdf)
    indice = INDICE.read_text(encoding="utf-8")
    registros = [(int(i), int(p)) for i, p in re.findall(r"^\| (\d+) \| (\d+) \|", indice, re.M)]
    if len(original) != 69 or [i for i, p in registros] != list(range(1, 61)):
        raise ValueError("Paginação ou sequência de slides incompleta")
    rodapes = []
    for numero, pagina in enumerate(original, 1):
        m = re.search(r"(\d+)\s*/\s*60\s*$", pagina)
        if m:
            rodapes.append((int(m[1]), numero))
    if rodapes != registros:
        raise ValueError(f"Conferir páginas na matriz. Rodapés do PDF {rodapes}")
    for destino in re.findall(r"\]\(([^)]+)\)", indice):
        if not destino.startswith("https://") and not (INDICE.parent / destino.split("#")[0]).exists():
            raise FileNotFoundError(destino)
    print(len(registros), "slides numerados,", len(original), "páginas e destinos da matriz conferidos.")
    conferir_apoio({i: original[p - 1] for i, p in registros})
    if compilado:
        copia = paginas(compilado)
        for n, (a, b) in enumerate(zip(original, copia, strict=True), 1):
            if re.findall(r"[0-9]+", a) != re.findall(r"[0-9]+", b):
                raise ValueError(f"Sequência de números diferente na página {n}")
        print("Sequências numéricas iguais por página. A verificação não compara a diagramação.")


def conferir_apoio(originais):
    extratos = {"atlas": [33, 34, 35, 36, 37, 58, 59], "auditoria": [53, 54, 55, 58, 59]}
    for nome, slides in extratos.items():
        extrato = paginas(ARQUIVOS / f"{nome}.pdf")
        if extrato != [originais[n] for n in slides]:
            raise ValueError(f"Confira as páginas do {nome}.pdf com apoio/extratos.py")
    roteiro = paginas(ARQUIVOS / "roteiro.pdf")
    falas = "\n".join(roteiro[:-1])
    sequencia = [int(n) for n in re.findall(r"^SLIDE\s+(\d+)\b", falas, re.M)]
    if sequencia != list(originais) or "20:00" not in roteiro[-2]:
        raise ValueError("Confira a ordem dos slides e o tempo do roteiro.")
    if "Declaração de uso de inteligência artificial" not in roteiro[-1]:
        raise ValueError("Confira a declaração ao final do roteiro.")
    print("Páginas do atlas e da auditoria, sequência do roteiro e declaração conferidas.")


def conferir_zip():
    arquivos = {f"TGDM/{p.relative_to(BASE).as_posix()}": p
                for sub in ("codigos", "dados", "experimentos") for p in (BASE / sub).rglob("*")
                if p.is_file() and "__pycache__" not in p.parts and not p.name.startswith(".")}
    with ZipFile(ARQUIVOS / "TGDM.zip") as z:
        nomes = set(arquivos) | {"TGDM/LEIA-ME.txt"}
        if set(z.namelist()) != nomes or len(z.namelist()) != len(nomes):
            raise ValueError("Arquivos ausentes, duplicados ou adicionais no ZIP. Confira apoio/pacote.py.")
        for nome, caminho in arquivos.items():
            if z.read(nome) != caminho.read_bytes():
                raise ValueError(f"Conteúdo diferente em {nome}")
    print(len(arquivos), "arquivos de código, documentação e dados iguais no ZIP e no projeto.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--compilado", type=Path, help="Cópia local do PDF gerada pelo pdfLaTeX")
    conferir_pdf(cli.parse_args().compilado)
    conferir_zip()
