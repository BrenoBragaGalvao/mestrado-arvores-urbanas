"""Reúne a análise e as tabelas públicas rastreadas pelo Git. Atualiza os downloads."""

import hashlib
import re
import subprocess
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DOCS = REPO / "docs"
ARQ = DOCS / "arquivos"
LEIA = """TGDM | Universidade de Brasília | Breno Braga Galvão
Descompacte o ZIP. Na pasta TGDM, com Python 3.12 em ambiente virtual, execute

    python -m pip install -r codigos/requirements.txt
    python codigos/conferir.py
    python experimentos/validacao_cruzada.py --saida ../cv10

O modo público recalcula as médias e compara TGDI e TGDM sem imagens.
Consulte codigos/DEFESA.md para conferir cada slide.
A pesquisa recebeu seis ortoimagens Jilin-1 prontas.
Veja codigos/INSUMOS.md para localizar os 18 arquivos de origem do RS.
Solicite acesso ao limite privado da Área 1 e observe a licença das imagens.
A lista codigos/insumos.csv contém os caminhos, as fontes e as assinaturas SHA-256.
Siga codigos/REPRODUCAO.md para preparar a Área 1 e executar as etapas.
Para abrir os links da defesa e ver as figuras, use o repositório completo.
https://github.com/BrenoBragaGalvao/mestrado-arvores-urbanas
"""


def versao(m):
    digest = hashlib.sha256((ARQ / m[1]).read_bytes()).hexdigest()
    return "arquivos/" + m[1] + "?v=" + digest[:10]


def main():
    fontes = (
        subprocess.check_output(
            ["git", "ls-files", "-z", "--", "codigos", "dados", "experimentos"], cwd=REPO
        )
        .decode()
        .strip("\0")
        .split("\0")
    )
    if "codigos/conferir.py" not in fontes or "dados/recortes.csv" not in fontes:
        raise ValueError("Confira os arquivos de análise rastreados pelo Git.")
    saida = ARQ / "TGDM.zip"
    dados = {"LEIA-ME.txt": LEIA.encode()}
    for rel in fontes:
        p = REPO / rel
        if p.is_symlink() or p.suffix not in {
            ".py",
            ".md",
            ".csv",
            ".json",
            ".txt",
            ".sha256",
            ".js",
        }:
            raise ValueError(f"Revise o arquivo para publicação: {rel}")
        dados[rel] = p.read_bytes()
    with zipfile.ZipFile(saida, "w") as z:
        for rel, conteudo in dados.items():
            z.writestr(
                zipfile.ZipInfo("TGDM/" + rel),
                conteudo,
                compress_type=zipfile.ZIP_DEFLATED,
            )
    html = DOCS / "index.html"
    pagina = re.sub(r"arquivos/([A-Za-z]+\.(?:pdf|zip))(?:\?v=\w+)?", versao, html.read_text())

    def imagem(m):
        digest = hashlib.sha256((DOCS / m[1]).read_bytes()).hexdigest()
        return f"{m[1]}?v={digest[:10]}"

    html.write_text(re.sub(
        r"(figuras/(?:integracao-\d+|cristo-rei-5214|sagrada-familia-855)\.jpg)(?:\?v=\w+)?",
        imagem, pagina,
    ))


if __name__ == "__main__":
    main()
