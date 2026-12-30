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
ASSINATURA = "5917f9b1a5fcd4e5de9c818bc9df7e34f8ebd52842816fb130bbf6ed30448fba"


def paginas(pdf):
    texto = subprocess.check_output(["pdftotext", "-layout", pdf, "-"]).decode("utf-8")
    return texto.rstrip("\n\f").split("\f")


def conferir_pdf(compilado):
    pdf = ARQUIVOS / "defesa.pdf"
    if sha256(pdf.read_bytes()).hexdigest() != ASSINATURA:
        raise ValueError("A versão do PDF mudou. Revise a correspondência dos slides.")
    original = paginas(pdf)
    indice = INDICE.read_text(encoding="utf-8")
    registros = [(int(i), int(p)) for i, p in re.findall(r"^\| (\d+) \| (\d+) \|", indice, re.M)]
    if len(original) != 68 or [i for i, p in registros] != list(range(1, 60)):
        raise ValueError("Paginação ou sequência de slides incompleta")
    rodapes = []
    for numero, pagina in enumerate(original, 1):
        m = re.search(r"(\d+)\s*/\s*59\s*$", pagina)
        if m:
            rodapes.append((int(m[1]), numero))
    if rodapes != registros:
        raise ValueError(f"Conferir páginas na matriz. Rodapés do PDF {rodapes}")
    for destino in re.findall(r"\]\(([^)]+)\)", indice):
        if not destino.startswith("https://") and not (INDICE.parent / destino.split("#")[0]).exists():
            raise FileNotFoundError(destino)
    print(len(registros), "slides numerados,", len(original), "páginas e destinos da matriz conferidos.")
    if compilado:
        copia = paginas(compilado)
        for n, (a, b) in enumerate(zip(original, copia, strict=True), 1):
            if re.findall(r"[0-9]+", a) != re.findall(r"[0-9]+", b):
                raise ValueError(f"Sequência de números diferente na página {n}")
        print("Sequências numéricas iguais por página. A verificação não compara a diagramação.")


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
