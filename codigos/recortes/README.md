# Das ortoimagens aos 5.698 recortes

[grade_256.py](grade_256.py) define uma grade comum de 256 × 256 pixels a 0,50 m por pixel. [recortar_256.py](recortar_256.py) lê os arquivos RGB e multiespectrais, aplica as máscaras, registra as exclusões e executa o Quickshift nos recortes aceitos. Cada quadrado mede 128 × 128 m.

| Região | Recortes aceitos |
|---|---:|
| Área 1 | 675 |
| Sagrada Família | 816 |
| Lomba Grande | 2.686 |
| Cristo Rei | 1.521 |
| **Total** | **5.698** |

A grade considera 8.867 posições nas quatro áreas. O inventário registra o motivo de exclusão das 3.169 restantes. A proteção de 25 m afasta as áreas externas da Área 1. As faixas internas de 128 m separam treino, validação e teste na Área 1.

Para que os rótulos novos alimentem o cálculo de altura, as distâncias, o TGDI e os mapas, siga o [guia de execução desde as imagens](../REPRODUCAO.md). O roteiro abaixo permite testar apenas a grade ou comparar com os lotes históricos.

## Testar sem imagens privadas

Na raiz do repositório ou do pacote TGDM, use um ambiente virtual com Python 3.12.

```sh
python -m pip install -r codigos/requirements-acervo.txt
python codigos/recortes/testes.py -v
python codigos/recortes/testes_area1.py -v
```

Os testes conferem as assinaturas do código, as bandas, a grade relativa de [recortes.csv](../../dados/recortes.csv) e as regras de exclusão. Uma imagem constante testa a extração de atributos com valores conhecidos. Para reproduzir o experimento com as imagens da pesquisa, siga a próxima seção.

## De onde vieram as ortoimagens?

As **seis ortoimagens foram entregues prontas**, duas por região. O [inventário dos 18 arquivos](../INSUMOS.md) contém os links do Drive para os pacotes de Sagrada Família, Lomba Grande e Cristo Rei e para os cinco arquivos do limite da Área 1. A pasta `IMG_ORTHO` trazia o GeoTIFF de quatro bandas e `IMG_ORTHO_CORES-NATURAIS/GEOTIFF`, o RGB. As ortoimagens multiespectrais registram `PCI Geomatica` na etiqueta de software. Essa informação não identifica a sequência de processamento, o modelo de elevação, os pontos de controle ou os parâmetros da ortorretificação.

As quatro cenas Jilin-1 de nível L1 fornecem as bandas PAN e MSS para a [comparação com o TGDI](../medias/pan/README.md). Os pacotes preservados também documentam produtos de fusão PSH. O registro das bandas nas imagens de referência permite verificar o alinhamento. A pesquisa usa os produtos ortorretificados recebidos. Não é necessário produzi-los novamente a partir das cenas L1.

## Como reconstruir as duas imagens da Área 1

A [rotina da Área 1](area1.py) reconstitui um recorte das imagens de Sagrada Família. A equivalência foi verificada com os produtos preservados. O programa histórico que gerou os dois TIFFs não foi identificado.

A rotina lê sete arquivos do [inventário](ortos.sha256) em `../acervo/imagens/` e verifica suas assinaturas antes de calcular o recorte.

- `sagrada_familia_caxias/rgb.tif` e `sagrada_familia_caxias/multi.tif`
- `area1/AOI_new` com as extensões `.shp`, `.shx`, `.dbf`, `.prj` e `.cpg`

Para verificar a transformação espacial e os valores dos pixels sem gravar imagens, execute o comando abaixo. Os dois TIFFs de saída não são usados como entrada.

```sh
python codigos/recortes/area1.py ../acervo/imagens
```

Se **os dois TIFFs da Área 1 estiverem ausentes**, complete uma cópia privada do acervo com este comando.

```sh
python codigos/recortes/area1.py ../acervo/imagens --completar
```

A opção `--completar` exige pastas reais em `imagens/` e `imagens/area1/`. O programa grava os dois arquivos em um diretório temporário no mesmo disco e só cria os nomes finais depois de comparar as duas assinaturas SHA-256 integrais. Ele recusa substituir arquivos existentes. Se já tiver um ou ambos os TIFFs, grave uma cópia separada com `--saida ../area1_reconstruida` em lugar de `--completar`. Use uma pasta nova, um sistema de arquivos que aceite links físicos e pelo menos 350 MB livres.

O recorte alinha os limites do retângulo envolvente do polígono para dentro da grade de cada imagem, sem interpolação. Mantém as bandas na ordem original e usa zero fora da imagem ou do polígono, conforme o centro de cada pixel. Cada saída mede 6.942 × 7.294 pixels. A verificação usa a transformação afim da grade e os pixels na ordem linha, coluna e banda, com o byte menos significativo primeiro.

No teste com Python 3.12 e zlib 1.4, `AOI_RGB_NEW.tif` e `AOI_NEW_MULTI.tif` coincidiram byte a byte com os arquivos do inventário. A gravação preserva as etiquetas da fonte multiespectral e usa DEFLATE nível 9 com preditor horizontal por linha. Outras versões de compressão podem gerar bytes diferentes. Nessa situação, a verificação do arquivo integral impede a instalação.

Com as seis ortoimagens regionais, os cinco componentes do limite e os sete [arquivos nativos](../README.md#dados-de-origem), essa etapa permite partir de 18 arquivos e preparar os 20 exigidos pelo [processamento do RS](../REPRODUCAO.md). Os pacotes históricos usados na auditoria são adicionais.

## Gerar e conferir os recortes

Coloque os insumos autorizados fora do projeto. Mantenha os ZIPs compactados.

- Em `../acervo/imagens/`, mantenha os caminhos do [inventário das ortoimagens](ortos.sha256). São oito TIFFs e os cinco componentes de `area1/AOI_new` que delimitam a Área 1.
- Em `../acervo/lotes/`, coloque os sete lotes de recortes e `Dados_espaciais_R256.zip` listados em [LOTES.sha256](../rge/LOTES.sha256). Esses dados servem de controle para a comparação.

```sh
python codigos/acervo.py ../acervo --etapa recortes --processos 2
```

Essa etapa exige todos os 21 arquivos acima. O programa confere os hashes, cria a grade e os recortes em uma pasta temporária e chama [conferir.py](conferir.py). Reserve pelo menos 4 GB livres para os arquivos temporários. Para guardar os resultados, execute os dois programas separadamente, com um diretório de saída novo.

```sh
python codigos/recortes/recortar_256.py ../acervo/imagens ../saidas/recortes --processos 2
python codigos/recortes/conferir.py ../saidas/recortes ../acervo/lotes --processos 2
```

O primeiro comando independe dos recortes antigos. Lê as ortoimagens em SIRGAS 2000 / UTM 22S (EPSG 31982) e coloca as bandas 3, 2, 1 e 4 na ordem vermelho, verde, azul e infravermelho próximo. Grava as imagens, os rótulos e os atributos por recorte, além do inventário e da geometria da grade. Os arquivos de saída contêm coordenadas e dados de imagem.

O segundo comando compara a geometria, as exclusões, os identificadores e os hashes dos pixels com os controles históricos. Compara cada rótulo do Quickshift e os cinco atributos dos 1.179.357 segmentos. Em seguida, [verificar.py](../verificar.py) aplica o filtro e o classificador aos atributos recalculados e confere os totais por recorte. Nessa etapa a altura e a distância vêm da matriz arquivada, com a revisão da rede aplicada pelo verificador. As etapas `altura` e `rede` recalculam essas medidas de forma independente.

Para incluir as cenas Jilin-1 L1, o CHMv2, a rede RGE e os controles do treino, siga o [guia do acervo completo](../README.md#dados-de-origem). As quatro cenas L1 fornecem os dados PAN e MSS do TGDI. O recorte parte das ortoimagens já fornecidas à pesquisa. A ortorretificação anterior fica fora dessas rotinas.

## Origem dos programas

Os programas `grade_256.py` e `recortar_256.py` têm os mesmos bytes do diretório `v256/codigo/experimentos/validacao_externa_regioes/` de `Experimentos_R256.zip`. O manifesto do experimento e o registro de 15/12/2026 do repositório anterior à consolidação identificam essas versões. As [assinaturas SHA-256](origens.sha256) permitem conferir as cópias. Os dados de origem e o inventário dos sete lotes vinculam essa etapa aos recortes usados na defesa.

[aplicar_regiao.py](aplicar_regiao.py) conserva apenas as funções originais `feature_means` e `features_originales` e suas importações. O [arquivo de bandas](bandas_verificadas_jilin.json) contém os campos necessários das quatro regiões estudadas. [conferir.py](conferir.py) e [testes.py](testes.py) são verificadores acrescentados para esta reprodução.

Para começar nos recortes já preparados, consulte o [guia de segmentação](../segmentacao/README.md).
