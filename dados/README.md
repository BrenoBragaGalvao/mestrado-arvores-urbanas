# Dados da defesa

Os onze arquivos CSV usam UTF-8, vírgula entre colunas e ponto decimal. Os números de slide correspondem ao rodapé da [defesa](../docs/arquivos/defesa.pdf). As páginas de transição do índice ficam fora dessa numeração.

## Regiões e amostragem

O campo `reg` identifica a região. O campo `tile` identifica um recorte único de 256 × 256 pixels, equivalente a 128 × 128 m.

| reg | Região | Município (RS) | Recortes | Com referência | Rótulos finais |
|---|---|---|---:|---:|---:|
| 0 | Área 1 | Caxias do Sul | 675 | 265 | 639 |
| 1 | Sagrada Família | Caxias do Sul | 816 | 50 | 142 |
| 2 | Lomba Grande | Novo Hamburgo | 2.686 | 50 | 170 |
| 3 | Cristo Rei | São Leopoldo | 1.521 | 47 | 131 |
| **Total** | | | **5.698** | **412** | **1.082** |

O campo `uso` distingue treino (`T`), validação (`V`), teste interno (`E`) e faixas de separação (`B`) na Área 1. Os 52 recortes de separação participam do mapa. O código `X` identifica as regiões externas. As colunas `linha` e `coluna` situam os recortes na grade comum. A contagem parte de zero nas extremidades norte e oeste e cresce para sul e leste. Cada passo equivale a 128 m. A avaliação externa reúne **443 referências de 147 recortes**. O mapa cobre todos os 5.023 recortes externos.

## Referências e seleção

[referencias.csv](referencias.csv) contém 1.091 segmentos antes do filtro. O par `tile`, `sid` distingue o segmento dentro do recorte. O identificador `id` equivale a `10000 × tile + sid`. O rótulo `y` vale 1 para árvore e 0 para gramínea.

O campo `origem` registra a procedência da anotação inicial. O slide 9 atribui a decisão final dos rótulos ao autor. Das 480 referências com origem `pesquisador`, 471 passaram no filtro. As 611 de origem `IA_RGB` vieram de interpretação assistida por IA sobre imagens RGB e passaram no filtro. Esse grupo inclui as 443 referências externas. A avaliação mede concordância com esses rótulos de imagem. A conferência de campo no DF trata da altura.

Para reproduzir a base final, selecione `passa=True`. Restam 741 segmentos de árvore e 341 de gramínea. Os nove rejeitados incluem cinco do treino e quatro do teste interno.

| Campo | Significado |
|---|---|
| `ndvi` | NDVI médio do segmento |
| `nir_g` | Fração dos pixels em que o infravermelho próximo supera o verde |
| `exg` | Fração dos pixels em que duas vezes o verde supera a soma de vermelho e azul |
| `brilho`, `bordas` | Brilho médio em HSV e fração de bordas Canny no infravermelho próximo |
| `passa` | Resultado conjunto de NDVI ≥ corte, `nir_g` ≥ 0,80 e `exg` ≥ 0,50 |

[percentis.csv](percentis.csv) documenta os seis cortes do slide 17. A fração `regra` define o quantil de NDVI em 316 referências de treino com origem `pesquisador`. O quantil de 1,5% corresponde a `0.27775748527724714`, exibido como 0,2778. Use o valor integral no filtro. As colunas `preservados` e `treino` contam, respectivamente, as referências retidas entre as 316 e o conjunto de treino retido de ambas as origens.

Na validação, `n` é o total de 86 referências, `selecionados` é a quantidade admitida pelo filtro e `acertos` é a quantidade corretamente classificada. O F1-macro `condicional` usa apenas os selecionados. O indicador `macro` considera os 86, com rejeição como erro da classe de origem.

## Classificadores

[parametros.csv](parametros.csv) traz o código `k`, o nome do modelo e a configuração em JSON. Todos usam brilho e bordas. A coluna `ndvi` indica se o NDVI entra também como atributo do classificador. O filtro se aplica às duas variantes. A opção `escala` ativa a padronização ajustada no treino.

[classificacao.csv](classificacao.csv) registra 96 avaliações dos oito classificadores, com e sem NDVI (`j` igual a 1 ou 0), em seis grupos. O campo `grupo` distingue `V`, `E`, `X` e os três destinos individuais `1`, `2` e `3`. A linha `X` já agrega os destinos. Para o resultado conjunto, use essa linha diretamente.

`n` é o tamanho do conjunto. A matriz de confusão tem linhas de referência e colunas de previsão, na ordem gramínea e árvore. A primeira linha é `tn, fp` e a segunda é `fn, tp`. As colunas `pr` e `rc` guardam a precisão e a revocação de árvores. As colunas `f1` e `f0` guardam o F1 de árvores e de gramíneas, respectivamente.

Para reproduzir o **slide 21**, selecione `j = 1` (com NDVI) e `grupo = X` (443 segmentos das três regiões externas). Use as quatro colunas abaixo e arredonde apenas os resultados finais para quatro casas decimais.

| Métrica | Coluna | Cálculo |
|---|---|---|
| Acurácia global | `acc` | `(tp + tn) / n` |
| Precisão macro | `pr_macro` | `(pr + tn / (tn + fn)) / 2` |
| Revocação macro | `rc_macro` | `(rc + tn / (tn + fp)) / 2` |
| F1-macro | `macro` | `(f1 + f0) / 2` |

A revocação macro equivale à acurácia balanceada. Para reproduzir o cálculo quando não há previsões de uma classe, use `zero_division=0` na função `precision_score`.

## Porte e rede elétrica

[recortes.csv](recortes.csv) registra as contagens por recorte. [triagem.csv](triagem.csv) as agrega por região e inclui o total geral. Ao somar as quatro regiões, exclua a linha `total`.

| Campo | Unidade e critério |
|---|---|
| `seg`, `cand` | Segmentos Quickshift e candidatos que passaram no filtro |
| `g`, `a` | Candidatos classificados como gramínea e árvore |
| `nula`, `baixa`, `alta` | Segmentos de árvore com máximo do CHMv2 em raio de 5 m igual a zero, acima de zero até 6 m ou acima de 6 m |
| `inter`, `lat` | Segmentos acima de 6 m em interseção com a linha aérea em planta ou a distância lateral positiva de até 3 m |
| `pri` | Soma de `inter` e `lat` por região. O percentual do slide 33 usa `alta` no denominador |

A distância horizontal refere-se à rede da BDGD da ANEEL/RGE de 31/12/2025. Uma mesma copa pode gerar vários segmentos. A contagem indica prioridades de vistoria. Somente a avaliação em campo pode confirmar contato com a rede.

[campo.csv](campo.csv) reúne dez medições na Candangolândia (DF). A coluna `arvore` identifica cada exemplar. A altura observada com HeightCzech está em `manual_informado_m`. A leitura pontual do CHMv2 está em `r0` e os máximos em raios de 1 a 5 m estão em `r1` a `r5`. O erro do slide 26 é `r5 − manual_informado_m`, em metros.

[alometria.csv](alometria.csv) registra o ensaio complementar de 257 pontos da Área 1. O campo `ponto_id` identifica cada ponto. A largura circular equivalente e as alturas estão em metros. As colunas `altura_meta_pixel_m` e `altura_meta_max_5m_m` registram o CHMv2 no ponto e o máximo em 5 m. As previsões `raio5_250m_*` e `raio5_500m_*` usam blocos espaciais de 250 e 500 m, incluindo o controle constante. O slide 27 usa o ponto 37 e as 11 equações com blocos de 250 m. Essas previsões vêm do arquivo `prev/out/alometria/v3_11_familias_meta_257_previsoes.csv` do acervo Experimentos_R256.

## Segmentos para vistoria nos slides 29 a 32

[prioridades_integracao.csv](prioridades_integracao.csv) registra **todos os 49 segmentos selecionados para vistoria** nos quatro recortes da defesa. Cada linha identifica um segmento pelo par `tile` e `sid`. Todos passaram pelo filtro espectral, receberam a classe árvore do Extra Trees com NDVI e apresentaram altura estimada acima de 6 m (`h5`). A coluna `classe_mapa` distingue as duas situações representadas nas figuras.

* **1 · Interseção em planta** (vermelho). A projeção da linha aérea toca ou cruza o polígono do segmento (`d_m = 0`).
* **2 · Proximidade lateral** (laranja). A menor distância horizontal entre o polígono e a linha é positiva e de até 3 m (`0 < d_m ≤ 3`).

| Slide e mapa | Região | Recorte | Interseção | Lateral | Total |
|---|---|---:|---:|---:|---:|
| [29](../defesa/fig/prioridades0.pdf) | Área 1 | 99 | 12 | 2 | 14 |
| [30](../defesa/fig/prioridades1.pdf) | Sagrada Família | 871 | 10 | 5 | 15 |
| [31](../defesa/fig/prioridades2.pdf) | Lomba Grande | 2345 | 3 | 2 | 5 |
| [32](../defesa/fig/prioridades3.pdf) | Cristo Rei | 4252 | 10 | 5 | 15 |
| **Total** | | | **35** | **14** | **49** |

O campo `partes` conta os polígonos que compõem o segmento. O segmento 87 do recorte 99 e o 98 do recorte 4252 têm duas partes separadas cada um. Por isso, os 49 segmentos aparecem em 51 partes no conjunto dos mapas. Para conferir as contagens por recorte e por região, consulte [recortes.csv](recortes.csv) e [triagem.csv](triagem.csv).

As coordenadas `x_m` e `y_m` localizam o ponto interno de consulta ao CHMv2 a partir do canto superior esquerdo do recorte, em metros para a direita e para baixo. Cada metro corresponde a dois pixels. O campo `h0` registra a altura nesse ponto e `h5` o máximo no raio de 5 m. O cálculo de `d_m` considera todas as partes do polígono. As colunas de área e atributos seguem o dicionário da auditoria abaixo.

### Exemplos A e B

[exemplos_integracao.csv](exemplos_integracao.csv) preserva as medidas dos oito exemplos identificados nas figuras. No arquivo completo, `letra` identifica um exemplo de interseção (A) e um de proximidade lateral (B) por recorte. O campo fica vazio nos outros 41 segmentos.

| Slide e mapa | Região | Recorte | A · segmento e altura | B · segmento e altura | Distância de B |
|---|---|---:|---|---|---:|
| [29](../defesa/fig/prioridades0.pdf) | Área 1 | 99 | 87 · 7 m | 84 · 18 m | 2,22 m |
| [30](../defesa/fig/prioridades1.pdf) | Sagrada Família | 871 | 100 · 8 m | 43 · 7 m | 1,71 m |
| [31](../defesa/fig/prioridades2.pdf) | Lomba Grande | 2345 | 132 · 10 m | 81 · 11 m | 0,47 m |
| [32](../defesa/fig/prioridades3.pdf) | Cristo Rei | 4252 | 48 · 12 m | 70 · 10 m | 1,60 m |

A linha e os postes vêm do cadastro da distribuidora. As distâncias são arredondadas a duas casas decimais apenas na exibição.

## Conferência visual da integração

[auditoria_mapas.csv](auditoria_mapas.csv) registra uma linha por segmento classificado como árvore nos recortes 107, 871, 2345, 4252 e 4705. São 272 linhas. A chave é o par `tile` e `sid`. Contornos separados do mesmo segmento contam uma vez. Nenhum desses recortes contém referências rotuladas. O campo `letra` preserva os pares da auditoria original. Essa conferência incluiu o recorte 107 da Área 1 e o caso 4705 de Cristo Rei. No mapa do slide 29, o exemplo vem do recorte 99. Nos recortes em comum, a escolha dos pares também mudou. Use `tile` e `sid` para relacionar os registros.

| Coluna | Leitura |
| --- | --- |
| `pixels` | Número de pixels de 0,5 m de lado no segmento |
| `brilho`, `bordas`, `ndvi`, `nir_g`, `exg` | Atributos originais descritos em Referências e seleção |
| `h0`, `h5` | Altura no ponto interno e maior altura no raio de 5 m, em metros |
| `d_m` | Menor distância horizontal entre o polígono e a linha aérea, em metros, inclusive acima de 3 m |
| `classe_mapa` | 1 para interseção acima de 6 m, 2 para faixa lateral acima de 6 m, 3 para altura positiva até 6 m junto à linha, 4 para altura positiva a mais de 3 m, 5 para altura nula ou ausente |
| `revisao` | Principal motivo de dúvida na leitura visual da imagem RGB com o contorno original, ou `sem_alerta` |

O código `via` indica possível sobreposição com a rua ou seu entorno imediato. O código `construcao` aponta telhados ou outras superfícies construídas. `sombra` indica dificuldade de distinguir a copa de uma superfície escura. `borda` marca a transição incerta entre superfícies ou o limite da imagem. `sem_alerta` significa apenas que a inspeção não destacou dúvida. A anotação é qualitativa, posterior ao teste e sujeita a revisão humana. A [auditoria](../docs/arquivos/auditoria.pdf) documenta os exemplos. Nenhuma dessas marcas altera o treino, as métricas ou os totais automáticos.

O script [auditar_mapas.py](../analise/auditar_mapas.py) confere os identificadores, as classes e as contagens dos 49 segmentos para vistoria, compara os oito exemplos A e B e reproduz as previsões e as contagens da auditoria original. Com a opção `--segmentos`, o programa refaz a seleção a partir dos 768 segmentos dos quatro mapas e a classificação dos 953 segmentos dos cinco recortes da auditoria. Os dois conjuntos compartilham três recortes. O programa compara os atributos e as distâncias disponíveis até 3 m com a matriz original. As geometrias completas permanecem no acervo.

## Verificação

Na raiz do repositório, com Python 3.12 em ambiente virtual, execute

```sh
python -m pip install -r analise/requirements.txt
python analise/verificar.py
python analise/auditar_mapas.py
```

O [programa](../analise/verificar.py) recalcula os cortes, treina os modelos, confronta as matrizes e métricas, verifica as alturas e agrega os recortes. Os CSV trazem atributos já extraídos e previsões alométricas já ajustadas. As imagens Jilin-1 completas e as geometrias originais permanecem no acervo da pesquisa.

Para refazer a classificação de todos os segmentos, use o arquivo original `out/segmentos.parquet` do acervo privado `Dados_espaciais_R256.zip`. Extraia a matriz fora do repositório e execute

```sh
python -m pip install pyarrow==27.0.0
python analise/verificar.py --segmentos /caminho/out/segmentos.parquet
python analise/auditar_mapas.py --segmentos /caminho/out/segmentos.parquet
```

O programa `verificar.py` aceita também a matriz em NPZ, com os vetores `tile`, `reg`, `sid`, `brilho`, `bordas`, `ndvi`, `nir_g`, `exg`, `h5` e `dist_ate3`. O valor infinito em `dist_ate3` indica ausência de linha no raio pesquisado de 3 m. Os atributos e as relações espaciais são pré-calculados. O programa aplica o filtro e o classificador aos atributos e compara os resultados de porte e distância com as contagens dos 5.698 recortes.

## Declaração de uso de inteligência artificial

O autor usou o ChatGPT (OpenAI) na leitura preliminar das imagens RGB de 611 segmentos, incluindo os 443 externos. O valor `IA_RGB` identifica essa procedência na coluna `origem`. Os rótulos finais foram definidos pelo autor. O ChatGPT também apoiou a redação deste dicionário e gerou código para organizar as tabelas, reproduzir métricas e conferir a consistência dos registros. A inspeção visual dos mapas contou com apoio do ChatGPT. Nesta revisão foi utilizado o recurso Codex (GPT-6). As versões usadas nas leituras anteriores não constam dos registros.

A análise preditiva inclui os oito classificadores reproduzidos com scikit-learn 1.8.0 e a consulta ao produto CHMv2. A validação científica final é de responsabilidade humana. A [declaração do projeto](https://brenobragagalvao.github.io/mestrado-arvores-urbanas/#uso-de-ia) detalha as etapas e as finalidades com base nas Portarias CNPq nº 2.664/2026 e nº 3.004/2026.
