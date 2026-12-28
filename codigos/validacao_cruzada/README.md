# Validação cruzada por recorte

Os slides 47 a 50 avaliam novos recortes das quatro regiões. O [teste externo original](../medias/README.md) faz outra pergunta. Ele treina somente na Área 1 e mede o desempenho nas outras três regiões.

## Reproduzir com as tabelas públicas

Use Python 3.12 em um ambiente virtual, na raiz do projeto ou na pasta `TGDM` do pacote público. Escolha uma pasta nova para as saídas.

```sh
python -m pip install -r codigos/requirements.txt
python experimentos/testes_validacao_cruzada.py -v
python experimentos/validacao_cruzada.py --saida ../cv10
```

O [programa](../../experimentos/validacao_cruzada.py) une por identificador os [894 segmentos da comparação original](../../dados/tgdi.csv) e as [197 referências complementares](../../dados/tgdi_complemento.csv). Estas incluem os 188 segmentos do teste interno e os nove rejeitados pelo filtro original. As duas tabelas contêm estatísticas por segmento, sem imagens ou coordenadas.

## Conferir os resultados da defesa

Use o protocolo `por_treino`, a etapa `teste` e a coluna `ET_com_ndvi` para o TGDM. A saída `base_defesa` serve para comparar o filtro histórico, com 1.082 segmentos.

| Slide | Arquivos de saída | O que conferir |
|---|---|---|
| 47 | `recortes.csv`, `rodadas.csv` | Os 5.698 recortes foram distribuídos em dez grupos por região e presença de rótulos, com semente 42. Os 413 recortes rotulados contêm 1.091 segmentos. |
| 48 | `metricas.csv`, `resumo.csv` | O TGDM superou o TGDI ajustado nas dez rodadas. A acurácia média foi de 85,91% contra 76,13%. As 11 rejeições do filtro contam como erros. |
| 49 | `resumo.csv` | A SVM com NDVI atingiu 87,03% de acurácia média e F1-macro de 0,8446. O TGDM atingiu F1-macro de 0,8447. Cada rodada tem o mesmo peso. |
| 50 | `previsoes.csv`, `teste_por_regiao.csv` | O programa reúne as previsões dos mesmos 443 segmentos externos e imprime 405 acertos, 91,42% de acurácia e F1-macro de 0,8717. |

Em cada rodada, oito grupos serviram para treino, um para validação e um para teste. O filtro de NDVI e o limiar do TGDI foram ajustados apenas no treino. Os segmentos de um mesmo recorte permanecem juntos. Cada grupo entra no teste uma vez.

Na validação cruzada, o treino pode incluir outros recortes das mesmas regiões. Por isso, os 91,42% do slide 50 devem ser lidos separadamente dos 91,50% do teste geográfico original, que correspondem à média de 100 execuções.

## Conferir a origem dos atributos

O complemento preserva os decimais da extração PAN e MSS das quatro cenas Jilin-1. Para recriá-lo, use o `atributos.csv` da etapa `pan` do [processamento desde as imagens](../INSUMOS.md). O primeiro comando verifica a assinatura da extração e grava as 197 linhas em um arquivo novo. O segundo confronta os atributos dos 1.091 segmentos com as duas tabelas públicas e repete as dez rodadas.

```sh
python experimentos/validacao_cruzada.py --atributos-tgdi ../saidas/pan/atributos.csv --gerar-complemento ../tgdi_complemento.csv
python experimentos/validacao_cruzada.py --atributos-tgdi ../saidas/pan/atributos.csv --saida ../cv10_pan
```
