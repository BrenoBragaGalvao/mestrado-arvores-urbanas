# TGDM — Tree–Grass Discrimination Method

**Método de Diferenciação entre Árvores e Gramíneas** · Breno Braga Galvão · Universidade de Brasília

O TGDM combina segmentação Quickshift, filtro de vegetação e classificação por Extra Trees. Este pacote recebe atributos por segmento já calculados. O modelo em `extra_trees.json` permite aplicar o filtro e o classificador sem repetir o treino. As imagens originais e a etapa de extração de atributos ficam fora do pacote.

## Uso imediato

Execute os comandos nesta pasta com Python 3.10 ou posterior. A aplicação e os testes utilizam apenas a biblioteca padrão.

```sh
python verificar.py
python tgdm.py entrada_443.csv previsoes.csv
```

O primeiro comando confere os 443 escores, as classes, os limites do filtro e o desempate. O segundo cria um arquivo com as colunas `id,tgdm,classe`. Escolha um nome de saída novo a cada execução. Para conferir um caso em Python, use os dados do segmento 1 do recorte 677.

```python
from tgdm import tgdm, decision

s = tgdm(brilho=0.009255679290432315, bordas=0.07612456747404844,
         ndvi=0.5673132077839135, nir_g=1.0, exg=1.0)
print(round(s, 4), decision(s))  # 0.7098 arvore
```

## Atributos de entrada

Forneça um CSV em UTF-8 com cabeçalho, vírgulas entre colunas e ponto decimal. Use uma linha por segmento. No estudo, aplicamos Quickshift ao RGB de cada recorte Jilin-1 de 256 × 256 pixels, com resolução de 0,5 m, largura de núcleo 3, distância máxima 5, razão 0,04 e semente 42.

| Coluna | Definição no produto fusionado |
|---|---|
| `id` | Identificador único. No exemplo, 10.000 × número do recorte + número local do segmento |
| `brilho` | Média de max(R, G, B) / 65535 na escala de 16 bits do estudo |
| `bordas` | Fração de pixels de borda. Canny no NIR / 10000, sigma de 1 pixel e limiares 0,1 e 0,2 |
| `ndvi` | Média do NDVI calculado por pixel como (NIR − R) / (NIR + R + 10⁻⁸) |
| `nir_g` | Fração dos pixels com NIR maior que G |
| `exg` | Fração dos pixels com 2G maior que R + B |

O segmento passa pelo filtro se satisfizer as três condições simultaneamente, com `ndvi` ≥ 0,27775748527724714, `nir_g` ≥ 0,80 e `exg` ≥ 0,50. O Extra Trees recebe brilho, bordas e NDVI. As outras duas frações entram apenas no filtro.

## Interpretação e avaliação

A coluna `tgdm` contém o escore nativo do Extra Trees para a classe árvore, a média das proporções ponderadas dessa classe nas folhas alcançadas em 150 árvores de decisão. O escore expressa a preferência do classificador, sem calibração probabilística. A decisão considera o valor integral antes do arredondamento.

| Condição | Saída |
|---|---|
| Escore maior que 0,50 | `arvore` |
| Escore menor ou igual a 0,50 | `graminea` |
| Rejeição pelo filtro | `excluido`, com escore vazio |

O modelo treinado com 365 segmentos da Área 1, em Caxias do Sul, acertou **412 de 443 segmentos externos (93,00% de acurácia global e F1-macro de 0,8896)**. O arquivo `resultado_443.csv` permite conferir cada decisão.

| Referência | Previsão de gramínea | Previsão de árvore |
|---|---:|---:|
| Gramínea | 72 | 15 |
| Árvore | 16 | 340 |

Os 147 recortes externos são de Sagrada Família, Lomba Grande e Cristo Rei. A avaliação mede concordância com rótulos visuais definidos pelo pesquisador com auxílio de IA. Os dados provêm da mesma aquisição de 10 de fevereiro de 2025. Para outra data ou sensor, confira a escala radiométrica e avalie o modelo fixo com referências independentes antes de qualquer reajuste.

## Reprodução opcional do treino

Em ambiente Python 3.12, execute os comandos na pasta deste arquivo. O programa localiza as tabelas `referencias.csv` e `parametros.csv` na pasta [dados da pesquisa](https://github.com/BrenoBragaGalvao/mestrado-arvores-urbanas/tree/main/dados), incluída no ZIP. Para escolher outra pasta, use `--dados`.

```sh
python -m pip install -r requirements.txt
python reproduzir.py
```

O script recalcula o corte do percentil 1,5 selecionado na validação, treina o modelo de semente 42 e verifica a equivalência dos escores nos 1.082 segmentos elegíveis. Mantém o JSON original intacto.

## English quick start

Run the first two commands with Python 3.10+ from this directory. Supply precomputed features for one Quickshift segment per CSV row, using the column names and numerical scales in the table above. The filter uses mean NDVI, the fraction of pixels with NIR above green and the fraction with twice green above red plus blue. The fixed Extra Trees model uses mean brightness, NIR edge density and mean NDVI.

The native, uncalibrated tree score exceeds 0.50 for `arvore` (tree). A tie or lower score gives `graminea` (grass). A rejected segment has a blank score and label `excluido`. This model matched 412 of 443 external image labels across three regions in southern Brazil. All images were acquired on the same date. Check independent labels before applying the model to a different acquisition. To reproduce the fit, install the optional requirements and run `python reproduzir.py`.

O ChatGPT (OpenAI, Codex) auxiliou na programação, nos testes e na documentação. A validação científica cabe ao pesquisador.
