# Dados da defesa

Os 11 arquivos CSV desta pasta usam codificação UTF-8, vírgula para separar as colunas e ponto decimal. A [defesa](../docs/arquivos/defesa.pdf) tem 50 slides numerados, sete retornos ao índice e uma declaração final de IA. As indicações de slide seguem o rodapé. Os links apontam para as páginas correspondentes do PDF.

## Regiões e amostragem

A coluna `reg` identifica a região e `tile` identifica o recorte. Cada recorte tem 256 × 256 pixels e cobre uma área de 128 × 128 m.

| reg | Região | Município (RS) | Recortes | Com referência | Rótulos finais |
|---|---|---|---:|---:|---:|
| 0 | Área 1 | Caxias do Sul | 675 | 265 | 639 |
| 1 | Sagrada Família | Caxias do Sul | 816 | 50 | 142 |
| 2 | Lomba Grande | Novo Hamburgo | 2.686 | 50 | 170 |
| 3 | Cristo Rei | São Leopoldo | 1.521 | 47 | 131 |
| **Total** | | | **5.698** | **412** | **1.082** |

Na Área 1, a coluna `uso` distingue treino (`T`), validação (`V`), teste interno (`E`) e faixas de separação (`B`). O mapa inclui os 52 recortes dessas faixas. Nas três regiões externas, `uso` recebe o código `X`. O mapa cobre os 5.023 recortes externos, dos quais 147 fornecem as **443 referências da avaliação externa**.

As colunas `linha` e `coluna` situam cada recorte na grade comum. A numeração começa em zero no canto noroeste. As linhas avançam para o sul e as colunas para o leste, em intervalos de 128 m.

## Referências e seleção

[referencias.csv](referencias.csv) reúne 1.091 segmentos antes do filtro. O par `tile` e `sid` identifica cada segmento. A coluna `id` corresponde a `10000 × tile + sid`. A classe de referência `y` vale 1 para árvore e 0 para gramínea.

A coluna `origem` distingue as anotações iniciais feitas pelo pesquisador (`pesquisador`) das que contaram com o auxílio do ChatGPT na leitura das imagens RGB (`IA_RGB`). A decisão final sobre cada rótulo coube ao autor. Os registros não identificam as versões do ChatGPT usadas na leitura inicial. Todas as referências de origem `IA_RGB` passaram pelo filtro, inclusive as 443 externas.

A avaliação mede a concordância das previsões com esses rótulos de imagem. A verificação em campo no Distrito Federal avaliou a altura das árvores.

Para reproduzir a base final, selecione `passa=True`. Restam 741 segmentos de árvore e 341 de gramínea. Das 480 referências com origem `pesquisador`, 471 passaram pelo filtro. Das nove excluídas, cinco pertencem ao treino e quatro ao teste interno.

| Campo | Significado |
|---|---|
| `ndvi` | NDVI médio do segmento |
| `nir_g` | Fração dos pixels em que o infravermelho próximo supera o verde |
| `exg` | Fração dos pixels em que duas vezes o verde supera a soma de vermelho e azul |
| `brilho`, `bordas` | Brilho médio em HSV e fração de bordas Canny no infravermelho próximo |
| `passa` | Resultado conjunto de NDVI ≥ corte, `nir_g` ≥ 0,80 e `exg` ≥ 0,50 |

[percentis.csv](percentis.csv) registra os seis cortes do slide 17. A coluna `regra` indica o quantil do NDVI calculado sobre 316 referências de treino com origem `pesquisador`. Para o quantil de 1,5%, use o valor completo `0.27775748527724714` no filtro. O slide exibe 0,2778. A coluna `preservados` conta quantas dessas 316 referências passaram pelo filtro. A coluna `treino` conta as referências de treino que passaram pelo filtro, considerando as duas origens.

Na validação, `n` representa as 86 referências. A coluna `selecionados` conta as que passaram pelo filtro e `acertos` conta as classificações corretas. A coluna `condicional` informa o F1-macro dos segmentos selecionados. A coluna `macro` inclui as 86 referências no cálculo e contabiliza cada rejeição como erro da classe de referência.

## Classificadores

[parametros.csv](parametros.csv) identifica cada modelo pelo código `k` e registra sua configuração em JSON. Todos usam brilho e bordas. A coluna `ndvi` indica se o classificador também usa o NDVI. O filtro espectral vale para as duas variantes. A opção `escala` ativa a padronização ajustada nos dados de treino.

[classificacao.csv](classificacao.csv) registra 96 avaliações dos oito classificadores em seis grupos, com NDVI (`j = 1`) e sem NDVI (`j = 0`). A coluna `grupo` distingue a validação (`V`), o teste interno (`E`), o conjunto das regiões externas (`X`) e cada região externa em separado (`1`, `2` e `3`).

O campo `n` indica quantos segmentos entraram na avaliação. Na matriz de confusão, as linhas correspondem às classes de referência e as colunas às previsões, ambas na ordem gramínea e árvore. A primeira linha contém `tn, fp` e a segunda, `fn, tp`. As colunas `pr` e `rc` registram a precisão e a revocação da classe árvore. As colunas `f1` e `f0` registram o F1 de árvores e de gramíneas, respectivamente.

Para reproduzir o **slide 21**, selecione `j = 1` (com NDVI) e `grupo = X` (443 segmentos das três regiões externas). Use as quatro colunas abaixo e arredonde apenas os resultados finais para quatro casas decimais.

| Métrica | Coluna | Cálculo |
|---|---|---|
| Acurácia global | `acc` | `(tp + tn) / n` |
| Precisão macro | `pr_macro` | `(pr + tn / (tn + fn)) / 2` |
| Revocação macro | `rc_macro` | `(rc + tn / (tn + fp)) / 2` |
| F1-macro | `macro` | `(f1 + f0) / 2` |

A revocação macro equivale à acurácia balanceada. Se o modelo não prevê nenhum segmento de uma classe, a precisão dessa classe vale zero. Para reproduzir essa convenção, defina `zero_division=0` em `precision_score`.

## TGDM e comparação com o TGDI

O [TGDM nos slides 39 a 44](../docs/arquivos/defesa.pdf#page=45) ocupa as páginas 45 a 50 do PDF. O *Tree–Grass Discrimination Method* (Método de Diferenciação entre Árvores e Gramíneas) combina Quickshift, filtro de vegetação e Extra Trees com brilho, bordas no infravermelho próximo e NDVI. Em [classificacao.csv](classificacao.csv), selecione `k = ET`, `j = 1` e `grupo = X` para o teste externo do TGDM.

O [código e modelo](../analise/tgdm/) também estão no [pacote TGDM.zip](../docs/arquivos/TGDM.zip). Os arquivos a seguir permitem conferir o modelo treinado nos 365 segmentos da Área 1.

| Arquivo | Conteúdo |
| --- | --- |
| [entrada_443.csv](../analise/tgdm/entrada_443.csv) | `id` e os cinco atributos pré-calculados por segmento. O filtro usa `ndvi`, `nir_g` e `exg`. O classificador usa `brilho`, `bordas` e `ndvi`. |
| [extra_trees.json](../analise/tgdm/extra_trees.json) | Corte de NDVI, ordem dos atributos, parâmetros e estrutura das 150 árvores de decisão. |
| [resultado_443.csv](../analise/tgdm/resultado_443.csv) | `id`, região, recorte, segmento, classe de referência (`classe_ref`), escore (`tgdm`) e classe prevista (`classe`). |

O escore é a média das proporções ponderadas da classe árvore nas folhas alcançadas. Valores superiores a 0,50 indicam `arvore`. Os demais indicam `graminea`, inclusive no empate. Um segmento rejeitado pelo filtro recebe `excluido` e escore vazio. Use o escore completo antes de arredondar. Para reproduzir o [slide 43](../docs/arquivos/defesa.pdf#page=49), selecione `0.40 < tgdm <= 0.60`. Entre os 58 segmentos dessa faixa, 18 têm `classe != classe_ref`.

No teste externo, 412 dos 443 segmentos coincidiram com a referência (93,00% de acurácia global e F1-macro de 0,8896). A [comparação com Qian et al. (2020)](../docs/arquivos/defesa.pdf#page=41) distingue a adaptação da segmentação multirresolução do teste nos mesmos segmentos Quickshift. Nesse segundo teste, o TGDI calculado com a banda pancromática acertou 192 segmentos com o limiar original de 380 e 345 com o limiar de 486,29 ajustado no treino. Esses controles e os ensaios espaciais ficam fora das 96 avaliações de `classificacao.csv`.

Nos ensaios espaciais, o filtro e os modelos foram reajustados apenas nos locais de treino. O F1-macro médio foi de 0,8082 para o TGDM e 0,6702 para o TGDI local ao reservar uma região, e de 0,7863 e 0,6771 ao reservar um município. Cada média atribui o mesmo peso aos destinos. O TGDM superou o TGDI local nas quatro regiões, nos três municípios e em 8 dos 12 pares com treino em uma região e teste em outra. Essas divisões compartilham referências da mesma aquisição e medem a classificação entre os segmentos que passaram pelo filtro.

## Porte e rede elétrica

[recortes.csv](recortes.csv) registra as contagens por recorte. [triagem.csv](triagem.csv) reúne as contagens por região e o total geral. Ao somar as quatro regiões, exclua a linha `total`.

| Campo | Unidade e critério |
|---|---|
| `seg`, `cand` | Segmentos Quickshift e candidatos que passaram no filtro |
| `g`, `a` | Candidatos classificados como gramínea e árvore |
| `nula`, `baixa`, `alta` | Segmentos classificados como árvore, separados pela maior altura do CHMv2 em um raio de 5 m. As faixas são 0 m, mais de 0 até 6 m e mais de 6 m, respectivamente |
| `inter`, `lat` | Segmentos acima de 6 m que tocam ou cruzam a linha aérea no mapa (`inter`) ou ficam a uma distância lateral positiva de até 3 m (`lat`) |
| `pri` | Soma de `inter` e `lat` por região. O percentual do slide 33 usa `alta` no denominador |

A distância horizontal é a menor distância entre o segmento e a linha aérea cadastrada na BDGD da ANEEL/RGE em 31/12/2025. Uma copa pode ocupar vários segmentos. As contagens orientam as vistorias. Só a verificação em campo confirma o contato com a rede.

[campo.csv](campo.csv) reúne medições de dez árvores na Candangolândia (DF). A coluna `arvore` identifica o exemplar e `manual_informado_m` registra a altura observada com o HeightCzech. A leitura do CHMv2 no ponto fica em `r0`. As colunas `r1` a `r5` contêm os máximos nos raios de 1 a 5 m. O erro do slide 26 é `r5 − manual_informado_m`, em metros.

[alometria.csv](alometria.csv) registra o ensaio complementar de 257 pontos da Área 1. O campo `ponto_id` identifica cada ponto. A largura circular equivalente e as alturas estão em metros. As colunas `altura_meta_pixel_m` e `altura_meta_max_5m_m` registram o CHMv2 no ponto e o máximo em 5 m. As previsões `raio5_250m_*` e `raio5_500m_*` usam blocos espaciais de 250 e 500 m, incluindo o controle constante. O slide 27 usa o ponto 37 e as 11 equações com blocos de 250 m. Essas previsões vêm do arquivo `prev/out/alometria/v3_11_familias_meta_257_previsoes.csv` do acervo Experimentos_R256.

## Segmentos para vistoria nos slides 29 a 32

[prioridades_integracao.csv](prioridades_integracao.csv) registra **todos os 49 segmentos selecionados para vistoria** nos quatro recortes da defesa. Cada linha identifica um segmento pelo par `tile` e `sid`. Todos passaram pelo filtro espectral, receberam a classe árvore do TGDM e apresentaram altura estimada acima de 6 m (`h5`). A coluna `classe_mapa` distingue as duas situações representadas nas figuras.

* **1 · Interseção em planta** (vermelho). A projeção da linha aérea toca ou cruza o polígono do segmento (`d_m = 0`).
* **2 · Proximidade lateral** (laranja). A menor distância horizontal entre o polígono e a linha é positiva e de até 3 m (`0 < d_m ≤ 3`).

| Slide e mapa | Região | Recorte | Interseção | Lateral | Total |
|---|---|---:|---:|---:|---:|
| [29](../defesa/fig/prioridades0.pdf) | Área 1 | 99 | 12 | 2 | 14 |
| [30](../defesa/fig/prioridades1.pdf) | Sagrada Família | 871 | 10 | 5 | 15 |
| [31](../defesa/fig/prioridades2.pdf) | Lomba Grande | 2345 | 3 | 2 | 5 |
| [32](../defesa/fig/prioridades3.pdf) | Cristo Rei | 4252 | 10 | 5 | 15 |
| **Total** | | | **35** | **14** | **49** |

A coluna `partes` conta os polígonos de cada segmento. O segmento 87 do recorte 99 e o 98 do recorte 4252 têm duas partes separadas cada um. Por isso, os 49 segmentos ocupam 51 polígonos nos mapas.

As coordenadas `x_m` e `y_m` localizam o ponto de consulta ao CHMv2 dentro do segmento. A origem fica no canto superior esquerdo do recorte. As coordenadas crescem para a direita e para baixo, respectivamente, em metros. Cada metro corresponde a dois pixels. A coluna `h0` registra a altura nesse ponto e `h5`, o máximo no raio de 5 m. O cálculo de `d_m` considera todas as partes do segmento. A tabela da auditoria, abaixo, descreve os demais atributos.

### Exemplos A e B

[exemplos_integracao.csv](exemplos_integracao.csv) reúne os oito exemplos identificados nos mapas. Na tabela completa, a coluna `letra` marca um exemplo de interseção (A) e um de proximidade lateral (B) por recorte. Os outros 41 segmentos têm esse campo vazio.

| Slide e mapa | Região | Recorte | A · segmento e altura | B · segmento e altura | Distância de B |
|---|---|---:|---|---|---:|
| [29](../defesa/fig/prioridades0.pdf) | Área 1 | 99 | 87 · 7 m | 84 · 18 m | 2,22 m |
| [30](../defesa/fig/prioridades1.pdf) | Sagrada Família | 871 | 100 · 8 m | 43 · 7 m | 1,71 m |
| [31](../defesa/fig/prioridades2.pdf) | Lomba Grande | 2345 | 132 · 10 m | 81 · 11 m | 0,47 m |
| [32](../defesa/fig/prioridades3.pdf) | Cristo Rei | 4252 | 48 · 12 m | 70 · 10 m | 1,60 m |

As figuras mostram a rede e os postes do cadastro da distribuidora. As distâncias são arredondadas para duas casas decimais apenas na exibição.

## Conferência visual da integração

[auditoria_mapas.csv](auditoria_mapas.csv) reúne os 272 segmentos classificados como árvore nos recortes 107, 871, 2345, 4252 e 4705. Cada segmento ocupa uma linha, mesmo quando tem várias partes. Nenhum dos cinco recortes contém referências rotuladas.

Os recortes 871, 2345 e 4252 aparecem tanto na auditoria quanto nos mapas dos slides 29 a 32. Na Área 1, a auditoria usou o recorte 107 e o slide 29 mostra o 99. A auditoria também incluiu o recorte 4705 de Cristo Rei. Para comparar os arquivos, use o par `tile` e `sid`. A coluna `letra` guarda os exemplos da auditoria original, cuja seleção difere da que aparece nos slides.

O [exemplo da conclusão](../defesa/triagem2238.pdf), no [slide 49, página 55](../docs/arquivos/defesa.pdf#page=55), usa o recorte 2238 de Lomba Grande, fora dessa amostra de auditoria. A corresponde ao segmento 135 (6 m, interseção) e B ao segmento 116 (16 m, distância horizontal de 1,89 m). A altura é o máximo do CHMv2 num raio de 5 m. Dos dois, apenas B supera 6 m e fica a até 3 m da rede. No recorte completo, 12 segmentos selecionados interceptam a linha e cinco ficam na faixa lateral.

| Coluna | Leitura |
| --- | --- |
| `pixels` | Número de pixels de 0,5 m de lado no segmento |
| `brilho`, `bordas`, `ndvi`, `nir_g`, `exg` | Atributos originais descritos em Referências e seleção |
| `h0`, `h5` | Altura no ponto interno e maior altura no raio de 5 m, em metros |
| `d_m` | Menor distância horizontal entre o polígono e a linha aérea, em metros, inclusive acima de 3 m |
| `classe_mapa` | 1 para interseção acima de 6 m, 2 para faixa lateral acima de 6 m, 3 para altura positiva até 6 m junto à linha, 4 para altura positiva a mais de 3 m, 5 para altura nula ou ausente |
| `revisao` | Principal motivo de dúvida na leitura visual da imagem RGB com o contorno original, ou `sem_alerta` |

### Códigos de revisão

- `via` indica possível sobreposição com a rua ou seu entorno imediato.
- `construcao` indica telhados ou outras superfícies construídas.
- `sombra` indica dificuldade para distinguir a copa de uma superfície escura.
- `borda` marca uma transição incerta entre superfícies ou o limite da imagem.
- `sem_alerta` indica que a inspeção visual não levantou dúvidas.

A [auditoria visual](../docs/arquivos/auditoria.pdf) ocorreu após o teste. Os alertas são qualitativos, estão sujeitos à revisão humana e não permitem estimar a taxa de erro regional. A auditoria preserva o treino, as métricas e as contagens automáticas.

O programa [auditar_mapas.py](../analise/auditar_mapas.py) confere os identificadores, as classes e as contagens dos 49 segmentos prioritários, compara os oito exemplos A e B e reproduz as previsões e as contagens da auditoria original.

Com a opção `--segmentos`, o programa refaz a seleção entre os 768 segmentos dos quatro mapas e a classificação dos 953 segmentos dos cinco recortes auditados. Também compara os atributos e as distâncias de até 3 m com a matriz original.

## Verificação

Na raiz do repositório, com Python 3.12 em ambiente virtual, execute

```sh
python -m pip install -r analise/requirements.txt
python analise/tgdm/verificar.py
python analise/tgdm/reproduzir.py --dados dados
python analise/verificar.py
python analise/auditar_mapas.py
```

O [teste do TGDM](../analise/tgdm/verificar.py) confere os 443 escores e classes, os limites do filtro e o desempate. A [reprodução do treino](../analise/tgdm/reproduzir.py) usa `referencias.csv` e `parametros.csv` e compara os escores do modelo reajustado aos do modelo fixo nos 1.082 segmentos elegíveis.

O programa [verificar.py](../analise/verificar.py) recalcula os cortes, treina os oito classificadores com o scikit-learn 1.8.0, compara as matrizes e as métricas, verifica as alturas e soma as contagens por região. Os arquivos CSV contêm os atributos extraídos das imagens e as previsões dos modelos alométricos já ajustados. As imagens Jilin-1 completas e as geometrias originais permanecem no acervo da pesquisa.

Para refazer a classificação de todos os segmentos, use o arquivo original `out/segmentos.parquet` do acervo privado `Dados_espaciais_R256.zip`. Extraia a matriz fora do repositório e execute

```sh
python -m pip install pyarrow==27.0.0
python analise/verificar.py --segmentos /caminho/out/segmentos.parquet
python analise/auditar_mapas.py --segmentos /caminho/out/segmentos.parquet
```

O programa `verificar.py` aceita também a matriz em NPZ, com os vetores `tile`, `reg`, `sid`, `brilho`, `bordas`, `ndvi`, `nir_g`, `exg`, `h5` e `dist_ate3`. O valor infinito em `dist_ate3` indica ausência de linha no raio pesquisado de 3 m. Os atributos e as relações espaciais são pré-calculados. O programa aplica o filtro e o classificador aos atributos e compara os resultados de porte e distância com as contagens dos 5.698 recortes.

## Declaração de uso de inteligência artificial

A [declaração do projeto](https://brenobragagalvao.github.io/mestrado-arvores-urbanas/#uso-de-ia) detalha os usos de IA com base nas Portarias CNPq nº 2.664/2026 e nº 3.004/2026.

O ChatGPT (OpenAI) auxiliou na elaboração e na revisão do código em Python. Também contei com seu apoio na leitura inicial das imagens RGB, na revisão dos mapas e na redação e revisão deste dicionário. O Codex (GPT-6) auxiliou na revisão deste material.

Nenhuma ferramenta de IA é autora ou coautora.

A responsabilidade pela originalidade, precisão e integridade do trabalho é minha.
