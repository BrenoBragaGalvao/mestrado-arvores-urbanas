# Transferência geográfica em recortes de 256 × 256 pixels

[Apresentação da defesa](https://www.overleaf.com/project/6b28513a9cf884782452b1ba) · [Fonte em LaTeX](https://github.com/BrenoBragaGalvao/4-Defesa-Mestrado-FINAL-Overleaf/tree/03ec2ad2b9de91ee2b9a76b01b3426ff11cf8d29) · [Etapas da pesquisa](fig/pipeline.pdf) · [Bibliografia](referencias.md)

Este diretório registra a análise complementar da defesa de dezembro de 2026. O artigo, a dissertação e outros registros históricos conservam suas versões. Para a defesa, valem as tabelas desta pasta. A análise é retrospectiva e exploratória. As métricas históricas já eram conhecidas. Nenhum parâmetro foi otimizado nas três regiões externas.

## Decisão experimental

Os 5.698 recortes sem área repetida cobrem 93,356032 km². A Área 1 tem 675 recortes, Sagrada Família tem 816, Lomba Grande tem 2.686 e Cristo Rei tem 1.521. Cada recorte mede 128 × 128 m. A área da união coincide com a soma das áreas. Não houve repetição de hash dos pixels. Mantivemos as exclusões por borda, dados insuficientes, sobreposição e a proteção de 25 m em relação à Área 1. As funções de treino, validação e teste têm pelo menos 128 m de separação. Consulte o [protocolo e o código R256 de origem](https://github.com/BrenoBragaGalvao/mestrado-arvores-urbanas/tree/674d90b5f7eb5599ec9dcbf12d5300d250000422/r256) e os [intervalos medidos](resultados/separacao_m.json).

O Quickshift já havia agrupado os pixels RGB por recorte, com kernel 3, distância máxima 5, razão 0,04 e semente 42. Reutilizamos os 1.179.357 segmentos e os atributos existentes. As bandas de cor e o infravermelho próximo estão disponíveis. A unidade de referência é um segmento único. Os códigos regionais 0 a 3 seguem a ordem do parágrafo anterior. Na Área 1, T representa treino, V validação, E teste interno e B a faixa de separação. X reúne as três regiões de teste externo. A faixa de separação só aparece no mapeamento. Nenhum bloco rotulado acumula funções.

| Estratégia | Candidatos | Perdas de árvores / gramíneas | Retenção manual | F1-macro médio do Extra Trees em V |
|---|---:|---:|---:|---:|
| A · Máscara original | 861.435 | 11 / 1 | 468 de 480 | 0,8676 |
| B · Grupos inteiros | 853.380 | 137 / 14 | 430 de 480 | 0,8110 |
| C · Híbrida | 861.491 | 11 / 1 | 468 de 480 | 0,8676 |

**A.** O NDVI médio do segmento deve atingir o percentil 2,5 das 316 referências manuais de treino antes da máscara (0,2903999). Pelo menos 80% dos pixels devem satisfazer NIR > verde e pelo menos 50% devem satisfazer 2 × verde > vermelho + azul. O NDVI de cada pixel é a diferença entre NIR e vermelho dividida pela soma, com estabilização numérica no cálculo arquivado.

**B.** Adaptamos o K-means do [notebook histórico](https://github.com/BrenoBragaGalvao/mestrado-arvores-urbanas/blob/7e5e43988bbc6ad859369cf4d7b0dd6d9060e78b/Segmentacao_area_completa_v2_experimentos.ipynb) com semente 42, dez inicializações, algoritmo de Lloyd e K inicial 6. Padronizamos as médias R, G, B e NIR e o atributo arquivado de textura pela média e pelo desvio padrão de 81.192 segmentos dos 442 recortes de treino. Comparamos K = 6, 4 e 8 usando os mesmos 3.000 segmentos aleatórios de treino para a silhueta. Os valores foram 0,3070, 0,3382 e 0,3044. Escolhemos quatro entre os três valores testados. A separação é modesta. A silhueta mede a estrutura dos grupos e não garante significado biológico. Somente o grupo 3 atingiu os cortes de A nas três medianas de treino. A numeração depende da execução. Os centros, a escala e a interpretação foram fixados antes de avaliar os destinos. A coluna B na saída booleana indica o filtro, enquanto B nos atributos originais é a banda azul.

**C.** Conservamos A em qualquer grupo. No grupo com suporte espectral permitimos NDVI a partir do percentil 1 do mesmo treino (0,2702221). Isso admite sinais mais fracos sem excluir segmentos de outros grupos que já passavam em A. Não há rótulos específicos de sombra que permitam medir o benefício em copas sombreadas. Os 56 segmentos adicionais não têm referência. O efeito sobre a precisão da seleção é desconhecido.

As três estratégias foram comparadas sobre 1.091 referências. As 480 manuais incluem as 12 que A rejeitou. As 611 leituras provisórias de IA foram feitas sobre RGB, em amostra já condicionada a A. Das 1.079 que passaram em A, há 362 no treino, 86 na validação, 188 no teste interno ampliado e 443 no teste externo. O subconjunto manual do teste tem 107 referências antes do filtro e 103 depois. A avaliação da retenção manual é a comparação menos afetada pelo condicionamento. Não existem negativos independentes de superfícies sem vegetação. A análise não quantifica falsos positivos do filtro nem o desempenho sobre todos os pixels da cena.

## Classificadores e medição

Preservamos as [configurações R256](resultados/parametros_fixos.csv) dos oito classificadores, incluindo o controle por maioria. O regime ampliado original usa brilho e fração de bordas Canny do NIR com e sem NDVI. A comparação manteve os hiperparâmetros da máscara original, o que evita uma nova busca, mas pode favorecer A. Reutilizamos suas previsões e resultados de validação. Para B e C, ajustamos os mesmos oito classificadores nas duas variantes, com as respectivas amostras de treino. A igualdade dos rótulos retidos por A e C resultou em previsões idênticas no conjunto compartilhado. Não ajustamos modelos por destino.

A seleção usa o maior F1-macro médio das duas variantes do processo completo na validação. O desempate considera o maior mínimo e então a ordem A, B, C e a ordem das famílias do protocolo. Extra Trees venceu com A e C, e a regra manteve A pela simplicidade. A variante com NDVI segue a escolha anterior para os mapas. Na transferência, o Extra Trees obteve 0,8954 de concordância agregada com IA. O maior valor externo observado foi 0,9047 da SVM. O teste não altera a seleção. Há apenas nove gramíneas de referência em Cristo Rei. O intervalo do ganho do NDVI foi reaproveitado da análise pareada em 1.000 reamostragens por blocos. A diferença de 6,41 pontos vale para Extra Trees com A, sem mudança das amostras.

- [Validação e matrizes](resultados/validacao.csv) e [ordem da seleção](resultados/ranking_validacao.csv).
- [Teste completo](resultados/teste.csv) e [previsões](resultados/previsoes.csv). No campo base, 0 representa o teste ampliado da Área 1, manuais restringe ao pesquisador, externas agrega os três destinos e todos reúne teste interno ampliado e destinos. O campo ndvi é a presença do atributo no classificador.
- Cada matriz tem linhas de referência gramínea e árvore e colunas de saída gramínea, árvore e rejeição. Leia vn, fp, rejeita_G na primeira e fn, vp, rejeita_A na segunda. A predição −1 identifica rejeição, 0 gramínea e 1 árvore. No modo condicional, entram só as referências aceitas. No fluxo completo, rejeitar conta como falso negativo da classe verdadeira e como erro de acurácia. O F1-macro é a média aritmética dos dois F1. Precisão e revocação se referem à classe árvore. Denominador nulo resulta em zero.
- [Custo dos filtros](resultados/custo_selecao.json) e [custo dos classificadores](resultados/custo_modelos.csv). As durações em segundos são observações locais de uma execução. B e C incluem a comparação dos três valores de K. As etapas compartilhadas foram executadas uma vez. Os tempos históricos de ajuste de A são de outra sessão. Os valores não constituem benchmark de produção.

## Como interpretar os mapas

[Área 1](fig/mapa0.pdf) · [Sagrada Família](fig/mapa1.pdf) · [Lomba Grande](fig/mapa2.pdf) · [Cristo Rei](fig/mapa3.pdf) · [Tabela por região](resultados/rede.csv) · [Oito destaques](resultados/destaques.csv)

O resultado contém 643.402 segmentos arbóreos e 218.033 de gramínea. Uma copa pode originar mais de um segmento. Mantivemos o máximo do CHMv2 em 5 m de um ponto interno para continuidade com os mapas anteriores. A busca pode incluir outra copa. Nas dez árvores do DF, o MAE foi de 1,60 m, contra 2,76 m do ETH. O menor MAE ocorreu em 2 m e o menor RMSE em 3 m. A altura nula em 146.249 segmentos impede atribuir porte. O produto não foi validado em campo nas regiões gaúchas.

A distância horizontal vai do polígono à linha aérea mais próxima da BDGD da RGE de 31/12/2025. Os dados estão em SIRGAS 2000 / UTM 22S, EPSG 31982. No arquivo original, infinito sinaliza ausência de linha a até 3 m. Para os mapas reconstruímos os polígonos pelas máscaras Quickshift arquivadas, conferimos áreas e pontos internos e medimos a distância às linhas, inclusive além de 3 m. Os recortes são ilustrações intencionais com situações distintas, sem pretensão de representar uma média regional.

Das 19.116 indicações do critério anterior de pelo menos 2 m a até 3 m da rede, 10.613 superam 6 m. Há 6.686 interseções e 3.927 vizinhanças laterais nessa faixa de porte. Isso equivale a 2,85% dos 372.115 altos. A legenda dos mapas inclui também segmentos de altura positiva inferior a 2 m. O critério é exploratório. A planta não determina folga vertical ou contato com cabos.

## Reprodução

O acervo R256 é necessário para reproduzir a partir dos atributos. Nenhuma imagem integral de satélite foi incorporada ao repositório. Para conferir resultados, consulte as tabelas sem executar os scripts.

1. Em Python 3.12, use as versões de requirements.txt. Extraia Experimentos_R256.zip e Dados_espaciais_R256.zip na mesma pasta base. As entradas esperadas são base/out e base/prev/out/rede. As variáveis R256 e REDE permitem indicar essas pastas diretamente.
2. Para gráficos com recortes, aponte LOTES para a pasta que contém Recortes_256_Area1.zip, Recortes_256_Sagrada_Familia.zip, Recortes_256_Lomba_Grande_1.zip e Recortes_256_Cristo_Rei_1.zip, sem descompactá-los.
3. A partir da pasta desta análise execute, se precisar reproduzir, os comandos abaixo. O primeiro grava o cache das atribuições, o segundo usa esse cache para montar os mapas. Os dois últimos não treinam modelos. Para conferir o acervo antes de nova execução, compare os hashes com [entradas.json](resultados/entradas.json).

    python -m pip install -r requirements.txt
    python comparar.py
    python cartografia.py
    python figuras.py
    python conferir.py

O arquivo familias.py é a cópia verificada do módulo original da revisão R256. A [auditoria](resultados/auditoria.json) confere as 30.480 saídas de teste, as 672 linhas de métricas, a atribuição por menor distância aos centroides, os destaques e os dados de altura. Os arquivos altura_campo.csv e contraste_ndvi.csv são extratos históricos preservados, independentes da nova execução. O roteiro da defesa e os arquivos editáveis são entregues separadamente.
