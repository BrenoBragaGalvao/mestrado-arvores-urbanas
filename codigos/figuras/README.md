# Figuras da Defesa

Estes geradores reconstroem exemplos a partir das medições, ortoimagens e bases espaciais. O código foi escrito para a auditoria. Os arquivos da apresentação permanecem em [defesa](../../defesa/). A composição gráfica original serve de referência para os testes.

## Executar

Use Python 3.12 na raiz do repositório completo. A conferência lê as figuras e o TeX da Defesa. Cada execução exige um diretório de saída novo, fora do projeto e do acervo.

Para gerar o gráfico das dez árvores apenas com os dados públicos, execute

```sh
python -m pip install -r codigos/requirements.txt
python codigos/figuras/gerar.py --saida ../figuras-campo
```

Para incluir as imagens, instale também `pdftex` e as ferramentas `pdfimages` e `pdftoppm` do Poppler. O exemplo usa os [dados de origem](../README.md#dados-de-origem) em `../acervo` e os resultados de [desde_imagens.py](../desde_imagens.py) em `../processamento`.

```sh
python -m pip install -r codigos/requirements-acervo.txt
python codigos/figuras/gerar.py --acervo ../acervo --saida ../figuras-recalculadas --grade ../processamento/recortes/grade.csv --redes ../processamento/redes
```

- Com `--grade`, os recortes recebem os IDs da ordem de aceitação da nova grade. Sem essa opção, o programa lê as posições e as assinaturas em `lotes/Dados_espaciais_R256.zip`, arquivo `out/mapa.csv`.
- Com `--redes`, o programa lê as camadas de linhas e postes de `area1_caxias.gpkg`. Sem essa opção, a figura do recorte 285 termina na estimativa de altura.
- O mapa da CAN-03 exige o pacote `lotes/PACOTE_PROPOSTA2_RESULTADOS_MAX5M_20261128.zip`. Se tiver apenas os insumos do RS, acrescente `--sem-mapa-df`. O gráfico das dez medições continua disponível.
- Mantenha as saídas com imagens licenciadas no acervo autorizado. Para o mapa da CAN-03, preserve o crédito a Esri World Imagery, Vantor, Earthstar Geographics e comunidade GIS.

## O que cada teste demonstra

| Slides | Resultado e limite da conferência |
|---|---|
| 4 a 6 | [introducao.py](introducao.py) compara os pixels RGB com os incorporados nos PDFs. A primeira prancha usa os recortes 240, 708, 2197 e 4575. A grade de nove recortes amplia o 240. A prancha de transferência usa 107, 871, 2345 e 4252. Os textos e as molduras são redesenhados. |
| 10, 15, 16 e 18 | [recortes_defesa.py](recortes_defesa.py) refaz os PNGs RGB de 611, 84, 506 e 529 e exige igualdade de pixels. O TeX acrescenta as anotações. |
| 12 | O recorte 285 é segmentado e classificado novamente. O CHMv2 fornece a altura máxima em 5 m. O teste exige igualdade de pixels com a imagem, a classificação e as faixas de altura do PDF. Quando a rede é fornecida, confere uma interseção e uma prioridade lateral. Os dois painéis da rede têm desenho novo. |
| 14, 19 e 26 | O Quickshift e o TGDM produzem 70 segmentos arbóreos e 45 de gramínea no recorte 84, e 55 e 115 no 3379. Os painéis são redesenhados sobre o RGB das ortoimagens. No slide 26, o teste compara os comandos vetoriais e a renderização da máscara a 144 dpi. Os 82 contornos representam 70 segmentos porque há partes desconectadas. |
| 20 e 39 | O arquivo do Canny deve coincidir pixel a pixel. A escala do brilho e a paleta interpolada do NDVI foram reconstituídas pelos PNGs da Defesa, com tolerância de uma unidade por canal em 255. Essas escolhas visuais não entram na classificação. |
| 28 | [gerar.py](gerar.py) usa a posição da CAN-03 e o GeoTIFF Esri para criar um novo enquadramento centralizado. O recorte e o rótulo podem diferir dos originais. A [ilustração](../../defesa/can03_ilustracao.png) é uma peça gráfica preservada. A [verificação de campo](../altura/campo.py) recalcula a consulta ao CHMv2. |
| 29 | O programa lê [campo.csv](../../dados/campo.csv) e confere os vinte valores, posições e cores dos marcadores no gráfico refeito, no PNG da apresentação e nos rótulos do TeX. |

As verificações dos outros mapas estão no [guia de mapas](../mapas/README.md) e no [guia de altura](../altura/README.md). Consulte também o [índice por slide](../DEFESA.md).
