"""Extrai o atlas, a auditoria e as imagens do site a partir da defesa.
Dependências gráficas: PyMuPDF e os programas pdftoppm e pdftocairo do Poppler.
"""
import argparse
from pathlib import Path
import re
import subprocess

import fitz

RAIZ = Path(__file__).resolve().parents[1]
PDFS = RAIZ / "docs/arquivos"
FIGURAS = RAIZ / "docs/figuras"
EXTRATOS = {
    "atlas": ([33, 34, 35, 36, 37, 58, 59], "Atlas das quatro regiões e mosaicos de vistoria"),
    "auditoria": ([53, 54, 55, 58, 59], "Aplicação dos critérios de vistoria"),
}
MOSAICOS = {
    "Cristo_Rei_5214.pdf": "cristo-rei-5214",
    "Sagrada_Familia_855.pdf": "sagrada-familia-855",
}
DEFESA = "https://brenobragagalvao.github.io/mestrado-arvores-urbanas/arquivos/defesa.pdf"


def localizar_slides(doc):
    paginas = {}
    for pagina in doc:
        match = re.search(r"(\d+)\s*/\s*60\b", pagina.get_text())
        if match:
            paginas[int(match[1])] = pagina.number
    if list(paginas) != list(range(1, 61)) or len(doc) != 69:
        raise ValueError("Confira a numeração da defesa antes de gerar os extratos.")
    return paginas


def extrair(doc, paginas, nome, slides, titulo):
    with fitz.open() as saida:
        sumario = []
        for slide in slides:
            i = paginas[slide]
            saida.insert_pdf(doc, from_page=i, to_page=i, links=False)
            pagina = saida[-1]
            # O índice de cada seção está na defesa completa, fora do extrato.
            for link in doc[i].get_links():
                url = link.get("uri", "")
                if link.get("nameddest", "").startswith("indice") and link.get("page", -1) >= 0:
                    url = f"{DEFESA}#page={link['page'] + 1}"
                if url.startswith("https://"):
                    pagina.insert_link({"kind": fitz.LINK_URI, "uri": url, "from": link["from"]})
            assunto = doc[i].get_text().strip().splitlines()[0]
            sumario.append([1, f"Slide {slide} · {assunto}", len(saida)])
        saida.set_toc(sumario)
        saida.set_metadata({
            "title": titulo,
            "author": "Breno Braga Galvão",
            "subject": "Páginas selecionadas da apresentação de defesa da Universidade de Brasília",
        })
        saida.save(PDFS / f"{nome}.pdf", garbage=4, deflate=True, no_new_id=True)


def imagens(paginas):
    subprocess.run([
        "pdftoppm", "-scale-to", "1800", "-singlefile", "-png",
        RAIZ / "defesa/mosaico2238.pdf", FIGURAS / "mosaico",
    ], check=True)
    for i in range(4):
        p = str(paginas[33 + i] + 1)
        subprocess.run([
            "pdftoppm", "-f", p, "-l", p, "-scale-to", "1920", "-singlefile", "-jpeg",
            "-jpegopt", "quality=93", PDFS / "defesa.pdf", FIGURAS / f"integracao-{i}",
        ], check=True)
    for nome, destino in MOSAICOS.items():
        subprocess.run([
            "pdftocairo", "-singlefile", "-jpeg", "-jpegopt", "quality=95", "-scale-to",
            "1536", RAIZ / "defesa" / nome, FIGURAS / destino,
        ], check=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--somente-pdfs", action="store_true", help="Preserva as imagens do site")
    args = cli.parse_args()
    with fitz.open(PDFS / "defesa.pdf") as documento:
        paginas = localizar_slides(documento)
        for nome, (slides, titulo) in EXTRATOS.items():
            extrair(documento, paginas, nome, slides, titulo)
    if not args.somente_pdfs:
        imagens(paginas)
