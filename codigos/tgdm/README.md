# TGDM · Aplicação do modelo fixo

O programa recebe atributos já extraídos dos segmentos. Ele verifica o filtro de vegetação, calcula a média das estimativas das 150 árvores de decisão do Extra Trees e atribui a classe árvore para escores acima de 0,50. Até 0,50 a classe é gramínea. Os casos que falham no filtro recebem a saída excluido, com escore vazio.

## Usar os arquivos desta pasta

Com Python 3.10 ou superior, execute na pasta codigos/tgdm

    python verificar.py
    python tgdm.py entrada_443.csv previsoes.csv

O primeiro comando compara os escores com resultado_443.csv. O segundo cria um novo arquivo. Escolha um nome de saída livre. O arquivo extra_trees.json contém um modelo fixo. O teste individual serve para conferir as previsões e o corte do slide 44. Para calcular as médias, use o [programa das 100 execuções](../medias/README.md).

Em [resultado_443.csv](resultado_443.csv), `classe_ref` contém o rótulo que o autor confirmou ao conferir visualmente os 443 segmentos externos nas imagens RGB. As sugestões iniciais tiveram auxílio de IA. A coluna `classe` contém a previsão do TGDM e `tgdm` contém o escore.

## Formato de entrada

Use um CSV em UTF-8 com vírgula entre colunas, ponto decimal e cabeçalho igual ao de [entrada_443.csv](entrada_443.csv).

| Campo | Conteúdo esperado |
|---|---|
| id | Identificador único do segmento |
| brilho | Média do canal V do HSV, na escala dos atributos fornecidos |
| bordas | Fração de pixels de borda no NIR com Canny |
| ndvi | NDVI médio do segmento |
| nir_g | Fração de pixels com NIR acima do verde |
| exg | Fração de pixels com ExG positivo |

Para refazer o ajuste do controle com os CSV incluídos, use Python 3.12, instale as dependências indicadas em requirements.txt e execute python reproduzir.py. A comparação usa o escore integral, antes do arredondamento.

## Filtro e escores da defesa

Na raiz, use `python codigos/tgdm/sensibilidade.py` para as nove combinações do slide 18. O programa usa os mesmos 370 exemplos de treino antes do filtro, 86 referências de validação, modelo fixo e funções de classificação do ensaio arquivado. A [tabela agregada](../../dados/filtro_validacao.csv) permite somar os candidatos das nove combinações nos 14.424 segmentos dos 78 recortes de validação. Por exemplo, 80% para NIR e 50% para ExG exigem `ndvi_ok = 1`, `n_nir >= 2` e `n_exg >= 2`. São 4.425 candidatos. A opção `--segmentos /caminho/out/segmentos.parquet` requer PyArrow e confere tanto a tabela agrupada quanto cada contagem diretamente na matriz.

A adaptação de `sensibilidade.py` do pacote `TGDM_Sensibilidade_NIR_ExG.zip` substitui a leitura das tabelas privadas por tabelas do projeto e uma entrada opcional. O cálculo foi confrontado com as nove linhas de resultados do pacote. O SHA-256 do script de origem é `caa6add88169c9b6bb5d0d14490cbb49e8f795005d26bd2a75e6abdf7a5d3046`.

O novo teste `python codigos/tgdm/escores.py` percorre as 150 árvores e confronta os 443 escores com a tabela de controle. Confere também a soma do exemplo do slide 43, as duas decisões do slide 44 e a distribuição por intervalo do slide 45. Esses exemplos usam o modelo fixo. A [média das 100 execuções](../medias/README.md) é calculada separadamente.
