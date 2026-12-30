# Mapas de integração e mosaicos de vistoria

## O que foi recuperado

| Slides | Verificação realizada |
|---|---|
| 33 a 36 | O verificador recuperado confere os oito exemplos A e B e os 49 segmentos prioritários em 51 partes. A reclassificação dos 768 segmentos dos recortes 99, 871, 2345 e 4252 confirmou 35 interseções e 14 casos laterais. |
| 37 | A rotina de triagem de [verificar.py](../verificar.py) confere as somas dos 5.698 recortes. Foram 7.374 interseções e 4.290 casos laterais, totalizando 11.664 prioridades. |
| 55 | No recorte 2238, A corresponde ao segmento 135, com 6 m e distância zero. B corresponde ao 116, com 16 m e distância de 1,89 m. Entre os dois, apenas B passa pela triagem. |
| 58 | O gerador recuperado reproduziu [mosaico2238.pdf](https://github.com/BrenoBragaGalvao/mestrado-arvores-urbanas/blob/main/defesa/mosaico2238.pdf). A sequência de comandos da página e os 524.288 pixels renderizados em 1.024 × 512 coincidiram com a figura da defesa. |
| 59 | Conferimos as distâncias de 1.965 segmentos arbóreos em Cristo Rei e 2.032 em Sagrada Família. Os dois mapas reproduziram os comandos vetoriais e os pixels da defesa a 72, 144 e 288 dpi. |

A geração dos cinco mapas individuais a partir dos recortes privados reproduziu **byte por byte** os quatro arquivos `prioridades0.pdf` a `prioridades3.pdf` e as duas páginas de [triagem2238.pdf](https://github.com/BrenoBragaGalvao/mestrado-arvores-urbanas/blob/main/defesa/triagem2238.pdf). A base espacial já contém os atributos e as alturas estimadas.

## Conferir os mapas com dados públicos

A partir da raiz do repositório, com Python 3.12, execute

    python -m pip install -r codigos/requirements.txt
    python codigos/mapas/conferir.py

O programa ajusta o Extra Trees com as referências de treino, confere os CSV dos mapas e chama a verificação da triagem regional.

## Usar os recortes e a rede recém-gerados

Os programas [individuais.py](individuais.py) e [mosaico.py](mosaico.py) aceitam `--novos`. Indique a pasta de saída de [desde_imagens.py](../REPRODUCAO.md) como primeiro argumento. Os arquivos são lidos de `recortes/`, `redes/` e `out/`. Na reprodução com a rede nova, quatro PDFs coincidem byte a byte. No mapa de Lomba Grande (`prioridades2.pdf`), a consulta espacial retorna os mesmos trechos em outra ordem. O teste compara os comandos da página permitindo apenas permutar traços de reta consecutivos de mesmo estilo. Também exige igualdade de todos os pixels em 72, 144 e 288 dpi. O modo histórico mantém a comparação binária dos cinco PDFs. As dependências gráficas estão descritas abaixo.

## Reprocessar com os dados de pesquisa

Mantenha os insumos restritos fora do repositório. No diretório indicado pela variável de ambiente `DADOS`, mantenha `out/mapa.csv` e `out/segmentos.parquet` do lote `Dados_espaciais_R256.zip`. Para o mosaico, coloque ali também os arquivos `Recortes_256_Lomba_Grande_1.zip` e `Experimentos_R256.zip` ainda compactados.

    python -m pip install pyarrow==25.0.1
    python codigos/mapas/conferir.py --segmentos "$DADOS/out/segmentos.parquet"
    python codigos/verificar.py --segmentos "$DADOS/out/segmentos.parquet"

O primeiro teste com Parquet reclassifica os quatro recortes. O segundo cobre os 1.179.357 segmentos e incorpora a [atualização da rede aérea](../rge/README.md).

### Geração de figuras

Para gerar as figuras, disponibilize `gdalbuildvrt` e `gdal_translate` no PATH. No teste usamos GDAL 3.10.3. A variável `PYTHON_GDAL` deve apontar para o executável Python com os módulos GDAL e OGR do pacote `osgeo`. Se estiverem no mesmo ambiente, omita a opção `--python-gdal`. A variável `FONTE` deve apontar para o arquivo LiberationSans-Bold.ttf usado no original.

    python -m pip install reportlab==4.4.10 pymupdf==1.26.6 pillow==13.0.0
    python codigos/mapas/mosaico.py "$DADOS" "$DADOS/mosaico2238.pdf" --python-gdal "$PYTHON_GDAL" --fonte "$FONTE"

Execute com as verificações do Python habilitadas. O programa usa uma pasta temporária e só grava um novo PDF fora do repositório após validar a figura. A data e os identificadores do PDF podem variar.

O script lê os recortes 2236–2239 e 2289–2292, calcula os escores com o [modelo fixo](../tgdm/README.md) e testa os 443 controles externos. Nas oito imagens, a poligonização confirmou as áreas e as relações de proximidade de 873 segmentos arbóreos com a rede. Até 3 m da rede, o desenho distingue 24 interseções e 13 casos laterais com altura acima de 6 m, além de 31 segmentos de 1 a 6 m fora da triagem. A camada usada é `auditoria_rge/resultados/redes/lomba_grande_novo_hamburgo.gpkg` de `Experimentos_R256.zip`.

### Mosaicos de Cristo Rei e Sagrada Família no slide 59

Para verificar as quantidades sem abrir imagens, execute `python codigos/recortes_vistoria.py`. A rotina confere a região e a posição de cada recorte na grade antes de somar as duas categorias de vistoria.

| Trecho | Recortes por linha | Interseção | Faixa lateral até 3 m | Prioritários | De 1 a 6 m, fora da triagem |
|---|---|---:|---:|---:|---:|
| Cristo Rei, São Leopoldo | 5214–5217, 5253–5256, 5292–5295 | 51 | 30 | 81 | 12 |
| Sagrada Família, Caxias do Sul | 855–858, 895–898, 935–938 | 22 | 12 | 34 | 79 |

As duas primeiras categorias exigem altura estimada acima de 6 m. Os totais locais fazem parte da soma regional. Cada mosaico reúne 12 recortes de 256 × 256 pixels e cobre 512 × 384 m. A contagem de 1 a 6 m junto à rede exige a matriz de segmentos e não entra na soma dos prioritários.

Para gerar os dois PDFs, use o clone completo, as dependências do mosaico de Lomba Grande e o acervo autorizado. Coloque `Recortes_256_Cristo_Rei_2.zip`, `Recortes_256_Sagrada_Familia.zip` e `Experimentos_R256.zip` em `DADOS`, ao lado da pasta `out/` com a grade e a matriz. O programa usa a camada de rede aérea auditada de cada região e verifica sua assinatura. Com a saída de `desde_imagens.py`, use `--novos` para ler os recortes e as redes sem os ZIPs.

    python codigos/mapas/mosaicos59.py "$DADOS" "$DADOS/mapas59" --python-gdal "$PYTHON_GDAL" --fonte "$FONTE"

O [gerador dos dois mapas](mosaicos59.py) recalcula a classificação, confere os 443 controles externos e compara as contagens de cada recorte com [recortes.csv](../../dados/recortes.csv). A pasta de saída precisa ser nova e fica fora do repositório. Só depois de conferir os mapas com as figuras da defesa o programa grava os dois arquivos.

### Mapas individuais dos slides 33 a 36 e 55

Para reproduzir os painéis, mantenha em `DADOS` os dois arquivos em `out/`, os ZIPs `Recortes_256_Area1.zip`, `Recortes_256_Sagrada_Familia.zip`, `Recortes_256_Lomba_Grande_1.zip` e `Recortes_256_Cristo_Rei_1.zip`. Extraia de `Experimentos_R256.zip` os quatro GeoPackages em `prev/out/rede/` preservando esse caminho dentro de `DADOS`. Essa é a camada utilizada nas figuras individuais originais. A aferição de distância compara o cálculo geométrico e a matriz até 3 m para cada segmento dos cinco recortes.

Use as dependências de geração acima, NumPy no ambiente GDAL e a pasta `LATO` com os dois arquivos TTF abaixo. O teste usou Node.js 24.24.0 e pdf-lib 1.17.1. Os comandos mantêm os pacotes Node.js no diretório privado.

    python -m pip install shapely==2.2.0
    npm install --prefix "$DADOS" --no-save --no-package-lock pdf-lib@1.17.1
    export NODE_PATH="$DADOS/node_modules"
    python codigos/mapas/individuais.py "$DADOS" --lato "$LATO" --python-gdal "$PYTHON_GDAL"

O comando usa uma pasta temporária e compara os cinco PDFs com os da defesa. Para guardar os produtos, acrescente `--saida` seguido do caminho de uma pasta nova fora do repositório. A comparação é binária e depende das versões das bibliotecas e das fontes.

`rastros.py` poligoniza os rótulos e recorta a rede. `vetores.py` ajusta o Extra Trees, aplica o filtro, une as partes, verifica áreas e calcula distâncias. `prioridades.py` monta os painéis e `prioridades.js` insere os contornos com seus identificadores, os totais e os ajustes de legenda. `triagem2238.py` desenha as duas vistas da conclusão. Os caminhos passaram a ser parametrizados e o CSV final de prioridades substituiu os arquivos de revisão intermediária. A rotina processa apenas os cinco recortes escolhidos para os slides. O comando `individuais.py` organiza essas etapas e acrescenta a conferência final.

## Proveniência

Os hashes SHA-256 abaixo identificam os arquivos originais antes da adaptação.

| Fonte | SHA-256 |
|---|---|
| `conclusao/candidatos2/rastros.py` | `fed291472d79c2c571daa2002f0149dec103901b9a103d79846dfc303bb826bd` |
| `conclusao/candidatos2/geometrias.py` | `c94dca0d639d2ec7ce06ff261ad62e253baf0d5f892f17ce97d6b7416ddaa8f7` |
| `postes/mapas.py` | `9d6a5670010b841ef4f6053fab5393721872d2cb9e11e661ecb64adabb2a3ec0` |
| `todos/mapas.js` | `14cf181ad7932d1dacd9a4e503d0b7d56caae56feda3aa5c7af4f9fad40aeeb6` |
| `conclusao/fig/mapa.py` | `5b26b4790125e72cd92eaf8778728d3eca65bd62fcc8cc373534458c95d836ca` |
| `Lato_400Regular.ttf` | `e82542aed8293f49fc83c4aaea566b1f6b4fc7a9ab5da11e6fb9bc0973b5324b` |
| `Lato_700Bold.ttf` | `d7f0b7f2570f2f28b504da1181b4d71b1420b10be2c4fd690927f1c8ee3b19c3` |
| `apoio/ed52/classifica.py` | `f73b928cfdf9c29650c0560bc22e878157772d8daf5ea9483c7e335fee7d1cf7` |
| `apoio/ed52/selecionar.py` | `7674895d90fcba6fc0771f668490c6a1c90142929bc11dedb5c76baf98e362d6` |
| `apoio/ed52/geometrias.py` | `f26437b1cfa908c00d6c794489b5780d38132e8c8e09e1be6afae5a6b707057a` |
| `apoio/ed52/cartografia.py` | `e44a93353dadb7bf22da112e176a0d3bebd28c68724d345c3b61fb7354235426` |
| `apoio/ed52/mosaico2238.pdf` e figura da defesa | `14761aac6af09b6f96aeecb5fe869bc6b99e88bf3d954639fee637068e09bfd3` |
| `auditar_mapas.py` do histórico arquivado | `57c0f0174d2a9ec666ffafdbf24862bcce8c7153fec3db91a9156ba6abf21af4` |
| `dados/README.md` histórico com a identificação de A e B no recorte 2238 | `14a0b80f0be2e1029cbd71bcdb5522f6dbf4f1be559c4985c1a56464d789a997` |
| `LiberationSans-Bold.ttf` | `1b5f2da6f4cadce4c05b9ecebe3a6fcd374eb95ae443605e799f4c3287978939` |

`conferir.py` conserva as verificações dos quatro mapas, atualiza os números dos slides e retira a auditoria de outros recortes. `mosaico.py` reúne a classificação e a seleção originais. A leitura em lotes restringe o cálculo aos recortes e controles necessários. A preparação do VRT e da imagem de fundo, a comparação com os dados do slide 55 e o teste do PDF são etapas de reprodução adicionadas. Em `geometrias.py` e `cartografia.py`, as adaptações abrangem formatação, seleção explícita da camada, tratamento de erros e caminho da fonte.
