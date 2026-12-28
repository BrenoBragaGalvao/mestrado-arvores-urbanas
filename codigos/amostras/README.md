# Divisão espacial e referências da Defesa

[Sortear 1.200 posições](sorteio.py) · [Reconstruir as amostras](reconstruir.py) · [Gerar os mapas](mapas.py) · [Testes](testes.py) · [Guia dos códigos](../README.md)

## Com as tabelas públicas

Execute na raiz do projeto com as [dependências públicas](../requirements.txt).

```sh
python codigos/amostras/sorteio.py --saida ../amostra_previa.csv
python codigos/amostras/testes_sorteio.py -v
python codigos/amostras/reconstruir.py --saida ../amostras-publicas
python codigos/amostras/mapas.py --saida ../mapas-publicos
python codigos/amostras/testes.py -v
```

O primeiro comando gera a lista anterior à leitura RGB. A reconstrução das referências usa os identificadores, as classes e os atributos de [referencias.csv](../../dados/referencias.csv). Recalcula o uso de cada recorte pela posição na grade, o limiar de NDVI e a seleção. Confere cada linha da tabela publicada e gera `amostra_previa.csv`, `particoes.csv`, `referencias.csv` e `resumo.csv`. Sem `--saida`, faz apenas a conferência. O mapa `part.pdf` marca os 265 recortes da Área 1 que têm referência.

## Como reproduzir o sorteio

O [programa reconstruído](sorteio.py) gera **1.200 posições em 420 recortes**. O acervo preservou o CSV sorteado, sem o código-fonte original do sorteio ou um registro explícito das sementes. Foi possível inferir as duas sementes a partir da lista preservada. A inversão da permutação com 42 revelou os grupos por recorte e os 21 estratos. A busca pelas escolhas iniciais de recortes identificou 341927. A validação usou o CSV completo, incluindo segmentos, pesos e ordem de leitura. A igualdade confirma a seleção e a sequência. Ela não identifica de forma única o programa histórico.

1. A [grade](../../dados/recortes.csv) usa índices relativos. Subtraia 12 da linha e some 1 à coluna para obter os índices originais. O programa reconstrói a divisão E1 e o identificador de bloco de 2 × 2 recortes.
2. No modo público, a [tabela de elegibilidade](../../dados/elegibilidade.csv) indica os segmentos que concorrem ao sorteio. Com `--segmentos`, a rotina recalcula todos os indicadores a partir do Parquet e compara a tabela inteira. O limite de NDVI dessa etapa é **0,29039990275872274**. As frações mínimas são 80% para NIR maior que verde e 50% para ExG positivo. Excluem-se os 480 segmentos vinculados aos pontos do pesquisador e as faixas de separação da Área 1, que contêm os outros 20.
3. Um único gerador `numpy.random.default_rng(341927)` percorre as regiões de 0 a 3. Em cada região, sorteia primeiro a ampliação em T e V, depois o núcleo em E. Nas regiões de 1 a 3, acrescenta a etapa externa em T, V e B. Os recortes elegíveis estão em ordem crescente de `tile`. Cada sorteio de recortes é seguido pelo sorteio dos segmentos de cada recorte, em ordem de seleção, com candidatos em ordem crescente de `sid`. Ambas as escolhas ocorrem sem reposição.
4. O comando `DataFrame.sample(frac=1, random_state=42)` embaralha as posições. A numeração de 1 a 1.200 define a ordem de leitura. A rotina compara o SHA-256 do CSV em UTF-8, com fim de linha LF, com o registro anterior às leituras.

O controle de `out/amostra_previa.csv` é `999c245f1950dd52e16f36a600ad8a447aa6db2bdacbca2d41ea78834e408526`. Consta em `out/registro_previo.sha256` nos pacotes históricos e em `r256/out/registro_previo.sha256` no histórico arquivado de 18/12/2026, revisão `2aa26ff`. A execução com `--experimentos` também confronta os **80.534 bytes** com o CSV arquivado, depois de gerar a lista.

```sh
python codigos/amostras/sorteio.py --segmentos ../saidas/out/segmentos.parquet --experimentos ../acervo/lotes/Experimentos_R256.zip
```

## Como a divisão foi reproduzida

Os slides 6 a 9 descrevem a divisão fixa. O código aplica as faixas registradas na coluna `E2` de `out/particoes.csv` do pacote histórico. A fonte LaTeX do slide 7 identifica as linhas 19 e 23. Na [grade pública](../../dados/recortes.csv), a linha mínima da grade original, −12, foi deslocada para zero.

| Uso na Área 1 | Linhas originais aceitas | Linhas públicas | Recortes | Referências após o filtro |
|---|---|---|---:|---:|
| Treino | 1 a 18 | 13 a 30 | 442 | 365 |
| Separação | 19 | 31 | 26 | 0 |
| Validação | 20 a 22 | 32 a 34 | 78 | 86 |
| Separação | 23 | 35 | 26 | 0 |
| Teste interno | 24 a 27 | 36 a 39 | 103 | 188 |

A menor distância entre as bordas dos recortes é de 128 m entre treino e validação, 128 m entre validação e teste interno e 640 m entre treino e teste interno. Os 5.023 recortes das outras três regiões recebem o código X. Entre eles, 147 têm as 443 referências de teste externo.

## Com as imagens e os registros de origem

Use as [dependências espaciais](../requirements-acervo.txt) e os resultados das etapas de recorte e medição de [desde_imagens.py](../desde_imagens.py). Os comandos abaixo usam diretórios novos fora do projeto.

```sh
python codigos/amostras/reconstruir.py --recortes ../saidas/recortes --segmentos ../saidas/out/segmentos.parquet --experimentos ../acervo/lotes/Experimentos_R256.zip --saida ../amostras-origem
python codigos/amostras/mapas.py --amostras ../amostras-origem --recortes ../saidas/recortes --segmentos ../saidas/out/segmentos.parquet --saida ../mapas-origem
```

- **Grade e atributos.** O programa usa a ordem dos recortes aceitos em `grade.csv`. A matriz em Parquet precisa estar em ordem de `tile` e `sid`. As linhas fornecem brilho, bordas, NDVI e frações de pixels com NIR maior que verde e ExG positivo. Para usar as classes públicas e recalcular os atributos e a divisão sem o ZIP histórico, omita `--experimentos`.
- **Pontos do pesquisador.** O arquivo `out/rastreio.csv` contém 510 pontos. A rotina reprojeta as coordenadas para SIRGAS 2000 / UTM 22S e localiza cada ponto na grade. Quatro ficam fora da cobertura e um na borda incompleta. Nos rasters do Quickshift, os 505 vínculos correspondem a 500 segmentos únicos. Excluir 20 nas faixas de separação deixa 480 segmentos.
- **Leituras RGB.** O programa associa as 1.200 posições geradas e conferidas contra `out/amostra_previa.csv` às leituras de `suporte/leitura_rgb.txt` pela ordem registrada. Descarta 286 dúvidas e 19 casos inelegíveis. Entre as 895 leituras com classe, a regra de `uso2` em `src/modelar.py` reserva 284 de ampliação fora da Área 1. Restam 611 registros de origem `IA_RGB`.
- **Filtro da Defesa.** Os 316 registros do pesquisador na faixa de treino dão o percentil 1,5 de NDVI, igual a 0,27775748527724714. O programa combina esse limite com as frações mínimas de 80% para NIR maior que verde e 50% para ExG positivo. Dos 1.091 registros, saem cinco de treino e quatro de teste interno. A tabela final reúne 741 árvores e 341 gramíneas em 412 recortes. A [comparação de seis percentis](../verificar.py) e a [sensibilidade do filtro](../tgdm/sensibilidade.py) têm verificações próprias.
- **Mapas.** O segundo comando gera `part.pdf` e `referencias.pdf`. O primeiro mostra um ponto por recorte da Área 1 com referência. O segundo usa as coordenadas do ponto interno de cada segmento elegível e a classe de referência nas quatro regiões. A barra de escala de cada região representa 1 km.

## Conferir a amostra visual antes da classificação

O [verificador dos estratos](estratos.py) confronta as 1.200 posições registradas no protocolo de leitura visual com os atributos recalculados. Consulte `out/protocolo.md`, `out/particoes.csv`, `out/rastreio.csv` e `out/amostra_previa.csv` em `Experimentos_R256.zip`.

```sh
python codigos/amostras/estratos.py --experimentos ../acervo/lotes/Experimentos_R256.zip --segmentos ../saidas/out/segmentos.parquet --saida ../estratos.csv
```

Na fase de leitura RGB, o protocolo histórico usou o percentil **2,5** dos 316 registros de treino do pesquisador. O programa recalcula esse limite, confere a quantidade de candidatos de cada recorte e retira os segmentos já associados aos pontos do pesquisador. O percentil **1,5** é o escolhido depois, na comparação que embasa o filtro da Defesa.

| Fase registrada | Regiões | Recortes por região | Segmentos por recorte | Posições |
|---|---:|---:|---:|---:|
| Ampliação | 4 | 40 de treino e 20 de validação | 2 | 480 |
| Núcleo | 4 | 30 de teste | 4 | 480 |
| Adicional externa | 3 | 14 de treino, 4 de validação e 2 de separação | 4 | 240 |

Os nomes dos estratos acima seguem o desenho histórico E1. No experimento de transferência E2 da Defesa, todas as referências externas selecionadas têm uso X. A etapa adicional exclui os recortes já escolhidos na ampliação. A rotina verifica as 1.200 posições em 420 recortes distintos, divididos em 21 estratos. Confere se cada posição era elegível, quantos recortes e segmentos estavam disponíveis e se o peso registrado corresponde ao inverso da probabilidade de inclusão em dois estágios. Esses pesos servem à conferência da amostragem.

## O que os arquivos permitem verificar

O sorteio reproduz a seleção e a ordem de leitura. Os rótulos continuam sendo observações do estudo. No modo público, a rotina verifica se todas as 611 referências RGB usadas constam no sorteio. Com o acervo, ela refaz os vínculos dos pontos, associa as leituras às posições geradas e confere os rótulos. Os mapas são reconstruções dos dados e podem apresentar pequenas diferenças de diagramação.

## Conferência visual dos 443 segmentos externos

O autor conferiu visualmente os **443 segmentos do teste externo** nas imagens RGB do Jilin-1 e confirmou as classes sugeridas com auxílio de IA. As classes usadas nas 100 execuções coincidem com as sugestões iniciais em todos os 443 casos.

| Região | Recortes | Árvore | Gramínea | Segmentos |
|---|---:|---:|---:|---:|
| Sagrada Família | 50 | 120 | 22 | 142 |
| Lomba Grande | 50 | 114 | 56 | 170 |
| Cristo Rei | 47 | 122 | 9 | 131 |
| **Total** | **147** | **356** | **87** | **443** |

A coluna `origem` da [tabela de referências](../../dados/referencias.csv) descreve a primeira leitura. Entre os 1.082 registros selecionados, há 471 com origem `pesquisador` e 611 com origem `IA_RGB`. Os 443 externos fazem parte do segundo grupo. Para identificá-los, filtre por `uso = X`. A classe de referência está em `y`, com 1 para árvore e 0 para gramínea.

O arquivo histórico `out/leitura_visual.csv` preserva as propostas iniciais com `revisao_humana=False`. O autor relatou a conferência visual posterior. O acervo consultado não contém um formulário preenchido por segmento. O cruzamento por `id` permite verificar a concordância entre as sugestões e as classes usadas nos cálculos. A conferência do autor não equivale a uma avaliação por um segundo revisor nem a uma vistoria de campo.
