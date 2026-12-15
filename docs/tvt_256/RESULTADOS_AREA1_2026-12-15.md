# Execução real da Área 1 — treino, validação e teste espacial (15/12/2026)

**Escopo: Área 1, Caxias do Sul.** Os números abaixo foram recalculados a partir do RGB, multiespectral e GeoPackages de pontos originais. Não representam uma reexecução das três regiões externas.

## Proveniência e reprodução

- RGB: `AOI_RGB_NEW.tif`, SHA-256 `07571d1509e831e51e2aec114abb9b4b13a6790d2ccad2ed8fe6e6569204c740`.
- Multiespectral: `AOI_NEW_MULTI.tif`, SHA-256 `7ea21cf98989b2257a58764e8a23e06e2ab3776eb79d27fb738b938131f221db`.
- Anotações: 257 pontos em `Arvores.gpkg` e 253 em `Grama.gpkg`.
- Sistema: EPSG:31982; recortes de 256 × 256 pixels (128 × 128 m).
- Quickshift: `kernel_size=3`, `max_dist=5`, `ratio=0.04`, `rng=42`.
- Atributos: brilho HSV, bordas Canny NIR (`sigma=1`) e NDVI.

Dos 510 pontos originais, 505 foram localizados em 221 recortes completos e aceitos. A consolidação de cinco anotações repetidas de segmentos da mesma classe resultou em **500 segmentos distintos** (257 árvores e 243 gramíneas). A reprodução integral da Regressão Logística sobre esses 500 segmentos resultou em médias, desvios-padrão e coeficientes numericamente idênticos aos de `docs/grade_256/modelo.json`. Essa conferência sustenta a correspondência dos atributos com o código histórico.

## Divisão espacial da Área 1

Os cortes foram fixados por linhas da grade, sem utilizar resultados dos modelos: até a linha 18 para treino, linhas 20–23 para validação e linhas 25 em diante para teste. As linhas 19 e 24 foram excluídas. A separação geográfica entre conjuntos é de pelo menos **128 m** na direção da grade, superior ao embargo mínimo de 25 m. A delimitação usa o índice global da grade cuja origem está no canto superior esquerdo do RGB da Área 1.

| Conjunto | Recortes | Segmentos | Árvores | Gramíneas | % dos 458 utilizados |
|---|---:|---:|---:|---:|---:|
| Treino | 138 | 316 | 146 | 170 | 69,00% |
| Validação | 32 | 70 | 48 | 22 | 15,28% |
| Teste interno | 33 | 72 | 33 | 39 | 15,72% |
| Excluídos pelo embargo | 18 | 42 | 30 | 12 | — |
| **Total original** | **221** | **500** | **257** | **243** | — |

As proporções aproximam a meta 70/15/15 **somente entre os 458 segmentos retidos**. Os excluídos não são utilizados para treinar, selecionar ou avaliar.

## Comparação na validação (não no teste)

Modelos treinados com 316 segmentos. O modelo é escolhido pelo maior F1-macro entre os 70 segmentos de validação.

| Modelo | F1-macro validação |
|---|---:|
| HistGradientBoosting | **0,8879** |
| Extra Trees | 0,8756 |
| KNN (35) | 0,8674 |
| SVM RBF | 0,8299 |
| Random Forest | 0,8299 |
| Regressão Logística L2 (C=0,1) | 0,7619 |
| Gaussian Naive Bayes | 0,7155 |
| Dummy | 0,2391 |

**Modelo selecionado neste novo protocolo interno:** HistGradientBoosting.

## Teste interno reservado

O HistGradientBoosting, treinado exclusivamente com o conjunto de treino e escolhido exclusivamente na validação, produziu:

| Conjunto | Segmentos | F1-macro | AUC-ROC |
|---|---:|---:|---:|
| Validação | 70 | 0,8879 | 0,9418 |
| **Teste interno** | **72** | **0,8050** | **0,9122** |

Matriz de confusão do teste (linhas: árvore, gramínea; colunas: previsão árvore, gramínea): `[[27,6],[8,31]]`.

Esses valores correspondem a **uma partição espacial** e não devem ser comparados diretamente às médias anteriores de 100 reamostragens. São necessários mais experimentos para avaliar estabilidade.

## Limitações e o que não está concluído

1. A seleção por validação indicou HistGradientBoosting **somente na Área 1**. Não há, nesta nova execução, métricas de transferência desse classificador para Sagrada Família, Lomba Grande ou Cristo Rei.
2. Os F1 e AUC anteriormente publicados para transferência com Regressão Logística são resultados **históricos de protocolo diferente**. Não renomear esses valores como resultados do TVT atual.
3. As regiões externas possuem pseudo-rótulos CHMv2; eles não substituem validação humana independente.
4. A integração porte/rede elétrica necessita ser refeita caso o modelo final adotado seja alterado.
5. A edição final dos três materiais Overleaf, do site e do README deve distinguir explicitamente essa execução interna das avaliações geográficas externas pendentes.

**Status científico:** recortes, rótulos e resultados da Área 1 reproduzidos; transferência das três regiões externas ainda não refeita no novo protocolo.
