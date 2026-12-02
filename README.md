# Projeto de Mestrado — Identificação de Árvores Urbanas e Análise Exploratória de Porte e Proximidade com a Rede Elétrica

**Pesquisador:** Breno Braga Galvão  
**Área de treinamento:** Area1, Caxias do Sul (RS)  
**Repositório:** `BrenoBragaGalvao/mestrado-arvores-urbanas`  
**Documento:** apresentação científica do projeto — branch principal `main`  
**Atualização documental:** 1º de dezembro de 2026 — harmonização com a apresentação de qualificação

<a id="resumo"></a>
## Resumo executivo

Esta pesquisa investiga como imagens de sensoriamento remoto podem contribuir para caracterizar a vegetação urbana e produzir indicadores espaciais úteis ao planejamento. O trabalho tem **duas propostas distintas e complementares**:

| Proposta | Pergunta científica | Situação documentada |
|---|---|---|
| **🌳 Proposta 1 — Identificação de árvores e gramíneas** | Um classificador treinado em uma única área consegue discriminar essas duas classes e apresentar concordância com referências automáticas em outras regiões? | **Fase experimental computacional concluída e reproduzida**; validação visual humana independente **pendente** |
| **⚡ Proposta 2 — Porte e proximidade com a rede elétrica** | Que segmentos previstos como árvore têm porte alto e ficam a até 3 m do traçado aéreo? | Dez estimativas de campo na Candangolândia orientaram a escolha do CHMv2 máximo em 5 m. O porte e a proximidade horizontal foram mapeados nas quatro imagens. A folga até os condutores depende de vistoria. |

Na **Proposta 1**, utilizamos Quickshift, brilho HSV, Canny e NDVI. Experimento 1 — treinamento regional: 100 divisões por recorte, blocos de 500 m, cerca de 20% dos grupos reservados e embargo geométrico de 25 m. São 800 avaliações com e sem NDVI nos mesmos testes. Nas regiões externas, pseudo-rótulos também no treino. Experimento 2 — transferência geográfica: a Área 1 usa as mesmas 100 divisões internas. O modelo e o padronizador são ajustados nos 505 segmentos originais e congelados. Nas regiões externas, 100 reamostragens de blocos de 500 m com reposição, previsões fixas, sem retreinamento. As reamostragens não são independentes.

### Resultados principais da Proposta 1 — 505 segmentos e 100 avaliações

**Experimento 2 — transferência geográfica (principal)**

| Região | Segmentos | Avaliações | F1-macro | DP F1 | AUC-ROC |
| --- | --- | --- | --- | --- | --- |
| Área 1 | 505 | 100 | 0,8503 | 0,0441 | 0,9247 |
| Sagrada Família | 505 | 100 | 0,7392 | 0,0193 | 0,7742 |
| Lomba Grande | 505 | 100 | 0,8180 | 0,0187 | 0,8692 |
| Cristo Rei | 505 | 100 | 0,8012 | 0,0162 | 0,8522 |

**Experimento 1 — treinamento regional (complementar)**

| Região | Segmentos | Avaliações | F1-macro | DP F1 | AUC-ROC |
| --- | --- | --- | --- | --- | --- |
| Área 1 | 505 | 100 | 0,8503 | 0,0441 | 0,9247 |
| Sagrada Família | 505 | 100 | 0,7752 | 0,0308 | 0,8422 |
| Lomba Grande | 505 | 100 | 0,8232 | 0,0374 | 0,8917 |
| Cristo Rei | 505 | 100 | 0,8565 | 0,0304 | 0,9187 |

As referências externas são pseudo-rótulos CHMv2, não rótulos humanos ou de campo. A máscara ESA WorldCover ainda não foi aplicada; alturas zero podem incluir superfícies não vegetadas. A amostragem balanceada não estima a prevalência de classes na imagem inteira.

### Síntese integrada conforme a apresentação revisada

![Da classificação de 54.520 segmentos como árvore à estimativa de altura CHMv2 na Área 1](docs/fluxograma_area1_corpo_para_slide.jpg)

**Proposta 1 — Identificação da vegetação.** A comparação incluiu oito classificadores. Na Área 1, o SVM RBF obteve o maior F1-macro interno em blocos de 500 m (0,8578), mas a regressão logística (0,8503) apresentou o melhor F1-macro nas três regiões externas e foi adotada para o produto de transferência. O acréscimo de NDVI elevou o F1-macro interno da regressão logística na Área 1 de 0,7811 para 0,8503 (+6,92 pontos percentuais). A concordância externa permanece baseada em pseudo-rótulos CHMv2, sem validação humana independente.

**Proposta 2 — Estimativa de altura.** Em dez árvores medidas com HeightCzech, o CHMv2 original obteve MAE de 1,80 m, RMSE de 2,50 m e viés de -1,56 m; o **CHMv2 máximo em raio de 5 m**, adotado nos mapas, obteve **MAE de 1,60 m, RMSE de 1,99 m e viés de +0,14 m**. Onze famílias de equações alométricas não superaram a referência constante na avaliação registrada da Área 1. O raio de 5 m é empregado exclusivamente para consultar a **altura**, não como distância de proximidade elétrica.

**Integração — Porte e proximidade com a rede elétrica.** Os segmentos previstos como árvore recebem P1 ($0 < H < 3$ m), P2 ($3 \leq H \leq 6$ m) ou P3 ($H > 6$ m). Valores máximos CHMv2 iguais a zero não recebem porte. Na Área 1, dos **54.520 segmentos previstos como árvore**, **29.475** receberam altura positiva e **25.045** apresentaram máximo zero. A triagem da rede considera **somente P3**: interseção cartográfica ($d = 0$ m) ou proximidade lateral ($0 < d \leq 3$ m). O limiar é horizontal e não comprova interferência elétrica.

| Região | P3 (>6 m) | Interseção (d = 0 m) | Lateral (0 < d ≤ 3 m) | Selecionados | % dos P3 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Área 1 — Caxias do Sul | 13.987 | 1.533 | 725 | **2.258** | **16,14%** |
| Sagrada Família — Caxias do Sul | 79.444 | 3.063 | 1.595 | **4.658** | 5,86% |
| Lomba Grande — Novo Hamburgo | 168.665 | 1.678 | 1.002 | **2.680** | 1,59% |
| Cristo Rei — São Leopoldo | 145.019 | 3.425 | 1.954 | **5.379** | 3,71% |

O denominador da última coluna é o total de segmentos P3 de cada imagem. **Cristo Rei** possui o maior número absoluto selecionado e **Área 1** a maior proporção. Área 1 e Sagrada Família se sobrepõem parcialmente; não somar diretamente os totais como uma contagem territorial única.

**Contribuição final:** a metodologia integrada permite identificar **áreas prioritárias para vistoria**. Ela não substitui a observação da folga real entre copa e condutor.

![Esquema de interseção e proximidade lateral junto à rede elétrica, idêntico ao usado na qualificação](docs/triagem_rede_eletrica_latex.png)

[Resumo numérico da Proposta 1](docs/proposta1_505_100/resumo.csv).

---

## Índice

- [Resumo executivo](#resumo)
- [1. Introdução e objetivos da pesquisa](#sec-1)
  - [1.1. Contextualização e problema de pesquisa](#sec-1-1)
  - [1.2. Objetivo geral e objetivos específicos](#sec-1-2)
  - [1.3. As duas propostas e suas contribuições](#sec-1-3)
- [2. Áreas de estudo e dados utilizados](#sec-2)
  - [2.1. Localização e função das quatro regiões](#sec-2-1)
  - [2.2. Imagens multiespectrais de quatro bandas (RGB + NIR)](#sec-2-2)
  - [2.3. Amostras de árvores e gramíneas](#sec-2-3)
  - [2.4. Dados auxiliares: CHMv2 e postes](#sec-2-4)
- [3. Visão geral da metodologia](#sec-3)
  - [3.1. Fluxograma completo](#sec-3-1)
- [4. Proposta 1 — Identificação de árvores e gramíneas](#sec-4)
  - [4.1. Objetivo e justificativa](#sec-4-1)
  - [4.2. Segmentação Quickshift](#sec-4-2)
  - [4.3. NDVI, brilho HSV e Canny](#sec-4-3)
  - [4.4. Regressão Logística e treinamento na Area1](#sec-4-4)
  - [4.5. Validação espacial: 500 m e 30 avaliações](#sec-4-5)
  - [4.6. Resultados nas quatro regiões](#sec-4-6)
  - [4.7. Matrizes de confusão e F1-macro](#sec-4-7)
  - [4.8. Discussão da transferência geográfica](#sec-4-8)
  - [4.9. Reprodutibilidade, limitações e conclusão](#sec-4-9)
- [5. Proposta 2 — Porte das árvores e proximidade com a rede elétrica](#sec-5)
  - [5.1. Objetivo e fundamentação](#sec-5-1)
  - [5.2. Candangolândia — 10 árvores, cálculos manuais e comparação exploratória](#sec-5-2)
  - [5.3. Alturas modeladas pelo CHMv2 na Area1](#sec-5-3)
    - [5.3.1. Porte nas quatro regiões — RGB original e classificação lado a lado](#sec-5-3-1)
  - [5.4. Equações alométricas](#sec-5-4)
  - [5.5. Resultados e comparações — desempenho alométrico](#sec-5-5)
  - [5.6. Proximidade horizontal com postes e linhas aéreas](#sec-5-6)
    - [5.6.1. Area1 — postes e árvores acima de 6 m](#sec-5-6-1)
    - [5.6.2. Area1 — rede aérea cadastral ANEEL/RGE](#sec-5-6-2)
    - [5.6.3. Area1 — árvores altas próximas à rede aérea](#sec-5-6-3)
    - [5.6.4. Triagem nas quatro regiões](#sec-5-6-4)
  - [5.7. Limitações e situação atual](#sec-5-7)
- [6. Discussão geral e contribuições científicas](#sec-6)
  - [6.1. Principais resultados](#sec-6-1)
  - [6.2. Contribuições e limites](#sec-6-2)
- [7. Conclusões e trabalhos futuros](#sec-7)
- [8. Reprodutibilidade e código-fonte](#sec-8)
  - [8.1. Organização do repositório](#sec-8-1)
  - [8.2. Notebooks e scripts](#sec-8-2)
  - [8.3. Evidências e documentos](#sec-8-3)
- [9. Referências científicas e fontes dos dados](#sec-9)
- [Apêndice — Experimentos históricos e análises complementares](#apendice)

---

<a id="sec-1"></a>
## 1. Introdução e objetivos da pesquisa

<a id="sec-1-1"></a>
### 1.1. Contextualização e problema de pesquisa

A identificação da vegetação urbana por imagem pode apoiar diagnósticos de arborização, mas é difícil separar **copas arbóreas** de **vegetação herbácea** quando há variações de sombra, iluminação, textura, limites de copa e características radiométricas. Além disso, um classificador pode funcionar bem na área de treinamento e apresentar desempenho distinto em outra imagem ou cidade.

A segunda frente reúne observações em duas escalas. Na Candangolândia, comparamos a altura modelada e a estimativa de campo para a mesma árvore. Nos recortes gaúchos, atribuímos uma altura a cada segmento previsto como árvore e medimos sua distância horizontal ao traçado aéreo. Uma copa pode ocupar vários segmentos. A separação vertical entre ramos e cabos exige dados de campo.

**Problemas investigados:** (i) em que medida um modelo supervisionado de duas classes se transfere entre imagens; e (ii) o que é possível — e o que não é — inferir sobre porte e proximidade usando as informações disponíveis.

<a id="sec-1-2"></a>
### 1.2. Objetivo geral e objetivos específicos

**Objetivo geral:** investigar o uso de segmentação de imagens e atributos espectrais/espaciais para caracterizar a vegetação urbana, além de avaliar exploratoriamente indicadores de porte e proximidade com elementos da infraestrutura elétrica.

**Objetivos específicos:**

1. Segmentar a imagem RGB da Area1 em janelas computacionalmente viáveis, por **Quickshift**.
2. Associar pontos conhecidos de árvores e gramíneas aos segmentos e extrair **NDVI, brilho HSV e bordas Canny**.
3. Treinar e validar espacialmente **a Regressão Logística** com os dados exclusivos da Area1.
4. Examinar a **concordância** das previsões do modelo em três regiões externas com pseudo-rótulos Meta/WRI CHMv2, incluindo análise de variabilidade espacial.
5. Comparar as consultas de altura com dez estimativas de campo, testar a alometria contra o CHMv2 e mapear o porte e a proximidade horizontal à rede aérea nas quatro regiões.
6. Documentar limites, rastreabilidade e condições necessárias para validação independente.

<a id="sec-1-3"></a>
### 1.3. As duas propostas e suas contribuições

A **Proposta 1** fornece as máscaras de segmentos previstos como árvore. A **Proposta 2** usa essas máscaras nas quatro imagens, atribui o porte pelo CHMv2 e cruza os polígonos de porte alto com as linhas aéreas da BDGD. A alometria e as distâncias históricas a postes têm resultados próprios. A saída integrada indica locais para vistoria. [Mapas e contagens por região](#sec-5-6-4).

A fase computacional da Proposta 1 está encerrada. A Proposta 2 reúne a comparação com **10 estimativas HeightCzech informadas** e a aplicação do **CHMv2 máximo em 5 m às árvores previstas nas quatro regiões**. A qualificação da referência de campo, a validação das três faixas de altura e a comprovação de interferência com fios permanecem pendentes.

<a id="sec-2"></a>
## 2. Áreas de estudo e dados utilizados

<a id="sec-2-1"></a>
### 2.1. Localização e função das quatro regiões

| Região | Município / estado | Função no protocolo final |
|---|---|---|
| **Area1** | Caxias do Sul — RS | Origem dos pontos humanos de referência, treinamento do modelo e 100 divisões espaciais internas; treino regional |
| **Sagrada Família** | Caxias do Sul — RS | Avaliação externa; pontos de teste selecionados **fora da Area1 e do buffer de 25 m** |
| **Lomba Grande** | Novo Hamburgo — RS | Avaliação externa em outra região |
| **Cristo Rei** | São Leopoldo — RS | Avaliação externa em outra cidade |

<a id="sec-2-2"></a>
### 2.2. Imagens multiespectrais de quatro bandas (RGB + NIR)

**Padrão adotado para as próximas execuções:** utilizar **uma única imagem de quatro bandas em cada região** como fonte dos dados. Quando uma operação exigir apenas RGB, serão lidas **somente as três bandas visíveis desse mesmo arquivo**, sem recorrer ao GeoTIFF RGB separado. O canal NIR será utilizado nas etapas que precisarem dele.

| Operação | Canais utilizados no GeoTIFF de quatro bandas |
|---|---|
| **Quickshift** (segmentação) | **R, G e B** derivados das bandas **3, 2 e 1**, nessa ordem |
| **Brilho HSV** | **R, G e B** extraídos do mesmo GeoTIFF |
| **NDVI** | **NIR (banda 4)** e **vermelho (banda 3)** |
| **Bordas Canny** | Canal previsto no protocolo de atributos; na implementação histórica da transferência, foi usado **NIR (banda 4)** |

As bandas espectrais utilizadas são: **R (Red)** – vermelho (banda 3); **G (Green)** – verde (banda 2); **B (Blue)** – azul (banda 1); e **NIR (Near Infrared)** – infravermelho próximo (banda 4).

#### Dimensões dos quatro rasters multiespectrais

| Região | Quatro bandas — altura × largura | Resolução nominal | Referência espacial | Retângulo do raster (km², aprox.) |
|---|---:|---|---|---:|
| **Area1 — Caxias do Sul** | **6.942 × 7.294 pixels** | 0,50 m/pixel | EPSG:31982 | **12,66** |
| **Sagrada Família — Caxias do Sul** | **14.643 × 14.566 pixels** | 0,50 m/pixel | EPSG:31982 | **53,32** |
| **Lomba Grande — Novo Hamburgo** | **20.074 × 18.349 pixels** | 0,50 m/pixel | EPSG:31982 | **92,08** |
| **Cristo Rei — São Leopoldo** | **14.602 × 14.460 pixels** | 0,50 m/pixel | EPSG:31982 | **52,79** |


<a id="sec-2-3"></a>
### 2.3. Amostras de árvores e gramíneas

| Base da Area1 | Pontos de origem | Segmentos únicos usados na avaliação |
|---|---:|---:|
| `Arvores.gpkg` | 257 | 257 |
| `Grama.gpkg` | 253 | 248 |
| **Total** | **510** | **505** |

A diferença decorre da **associação espacial dos pontos aos segmentos e da deduplicação**: mais de um ponto pode referenciar o mesmo objeto segmentado. Os pontos originais não foram transferidos para outras cidades, nem substituídos pelos rótulos CHMv2 para treinar o modelo principal.

A Área 1 preserva os 510 pontos originais (257 árvores e 253 gramíneas), correspondentes a 505 segmentos únicos. Em cada recorte externo, foram sorteados 4.000 segmentos candidatos distribuídos em blocos de 250 m, sem seleção por HSV, Canny, NDVI ou previsão. O máximo CHMv2 em raio de 5 m definiu candidatos: até 0,5 m para gramínea e a partir de 5 m para árvore; alturas intermediárias e dados inválidos excluídos. O sorteio por classe completou 257 árvores e 248 gramíneas candidatas por recorte. Em Sagrada Família, excluíram-se a sobreposição com a Área 1 e o entorno de 25 m.

| Região | Árvore* | Gramínea* | Total |
| --- | --- | --- | --- |
| Área 1 | 257 | 248 | 505 |
| Sagrada Família | 257 | 248 | 505 |
| Lomba Grande | 257 | 248 | 505 |
| Cristo Rei | 257 | 248 | 505 |

*Nas externas, classes candidatas.*

| Região | Candidatos | Árvores candidatas | Gramíneas candidatas | Incertos |
| --- | --- | --- | --- | --- |
| Sagrada Família | 4.000 | 1.601 | 1.994 | 405 |
| Lomba Grande | 4.000 | 1.535 | 2.095 | 370 |
| Cristo Rei | 4.000 | 1.950 | 1.599 | 451 |

As referências externas são pseudo-rótulos CHMv2, não rótulos humanos ou de campo. A máscara ESA WorldCover ainda não foi aplicada; alturas zero podem incluir superfícies não vegetadas. A amostragem balanceada não estima a prevalência de classes na imagem inteira.

<a id="sec-2-4"></a>
### 2.4. Dados auxiliares: CHMv2 e postes

O **Meta/WRI Canopy Height Map v2 (CHMv2)** fornece a referência automática da avaliação externa da Proposta 1 e os pseudo-rótulos do ensaio de treino local. O classificador que produz as quatro máscaras é treinado somente com os rótulos da Area1. Na Proposta 2, o CHMv2 é uma fonte de altura modelada. A referência de campo provém das dez árvores da Candangolândia.

O `postes.gpkg` contém **pontos de postes** da Area1, utilizados no estudo histórico de proximidade horizontal. Não existe, nos dados de entrada descritos no [inventário da Area1](data/README.md), uma camada que represente a posição tridimensional dos **cabos condutores**.

**Ampliação posterior da Proposta 2:** foi obtida a **BDGD oficial da ANEEL/RGE, base 31/12/2025**, com geometrias **horizontais** de trechos da rede e seus pontos de conexão. O recorte, a separação de instalações aéreas/subterrâneas e a comparação com os postes originais estão documentados na [seção 5.6.2](#sec-5-6-2). Essa camada complementa o inventário original e não fornece a geometria tridimensional dos condutores.

<a id="sec-3"></a>
## 3. Visão geral da metodologia

**Métricas de avaliação: classificação e regressão.** A Proposta 1 resolve um problema de classificação binária (árvore ou gramínea), apesar do nome Regressão Logística; avalia-se a decisão com acurácia, precisão, revocação e F1-macro, e a discriminação com AUC-ROC. A Proposta 2 avalia estimativas quantitativas de altura (em metros), incluindo regressões alométricas e produtos de dossel, com MAE, RMSE e viés; o R² complementa a comparação exploratória das dez árvores. As definições e resultados estão nas seções 4.7 e 5.2.

<a id="sec-3-1"></a>
### 3.1. Fluxograma completo da pesquisa

A máscara de árvores produzida na primeira proposta define **quais segmentos recebem estimativa de porte** na segunda. A seleção junto à rede usa a geometria desses segmentos nas quatro imagens.

[![Da imagem à rede elétrica — as duas propostas, os experimentos regional e de transferência e a triagem de porte e proximidade.](docs/fluxograma_svm_505_100.jpg)](docs/fluxograma_svm_505_100.jpg)

*Figura 2 — Da imagem à rede elétrica. A Proposta 1 distingue treinamento regional e transferência geográfica (principal), com 505 segmentos por região e 100 avaliações espaciais por protocolo. Nas regiões externas, as referências são pseudo-rótulos CHMv2. O fluxograma apresenta a comparação entre oito classificadores e a adoção da Regressão Logística (C = 0,1), que teve o maior F1-macro médio nas três regiões externas. O SVM RBF liderou apenas a comparação interna na Área 1. A etapa cartográfica existente utiliza a máscara da Regressão Logística e o CHMv2 máximo em raio de 5 m para o porte.* [Abrir a figura atualizada](docs/fluxograma_svm_505_100.jpg) · [Consultar a versão anterior em PDF](docs/fluxograma_arvores_e_rede_fundo_branco_2026.pdf).

- **Classificação.** Os 510 pontos originais (257 árvores e 253 gramíneas) correspondem a 505 segmentos únicos. A padronização precede a regressão logística (C = 0,1). O modelo ajustado na Area1 gera as máscaras de Area1, Sagrada Família, Lomba Grande e Cristo Rei. A avaliação externa exclui a Area1 e seu entorno de 25 m em Sagrada Família. São 505 referências candidatas CHMv2 por imagem externa; 2.020 segmentos nas quatro bases. A validação com anotação humana independente segue pendente. [Protocolo de transferência](#sec-4-5) · [Ablação com treino local](#sec-4-6).
- **Altura.** Na Candangolândia, o CHMv2 máximo em 5 m apresentou MAE de 1,60 m frente às estimativas HeightCzech. Nos mapas do RS, o centro de busca é um ponto interno do segmento previsto como árvore. Gramíneas ficam fora da atribuição de porte. Zeros e ausência de dado são registrados separadamente das três classes. [Comparação de campo](#sec-5-2) · [Classes de porte](#sec-5-3-1).
- **Rede aérea.** Para cada polígono P3 (H > 6 m), calcula-se a distância mínima em planta ao traçado cadastrado da BDGD ANEEL/RGE. Interseção corresponde a d = 0 e proximidade lateral a 0 < d ≤ 3 m. Os postes contextualizam a infraestrutura. O levantamento histórico a 1, 3 e 5 m de postes e o teste de alometria pertencem a análises separadas. [Triagem nas quatro regiões](#sec-5-6-4) · [Testes alométricos](#sec-5-5).

<a id="sec-4"></a>
## 4. Proposta 1 — Identificação de árvores e gramíneas

<a id="sec-4-1"></a>
### 4.1. Objetivo e justificativa da metodologia

A proposta busca distinguir **árvores** e **gramíneas** com um classificador treinado em exemplos previamente conhecidos na Area1 e investigar se as previsões permanecem coerentes fora da área de origem.

<a id="sec-4-2"></a>
### 4.2. Segmentação Quickshift — por que 812 janelas?

O **Quickshift** agrupa pixels visualmente semelhantes em **segmentos** ou *superpixels*. Ele **não reconhece árvores sozinho**: a classe é aprendida posteriormente, com os pontos de referência e seus atributos.

A imagem RGB da Area1 tem **6.942 × 7.294 pixels**; uma tentativa de segmentar tudo de uma vez esbarrou em limitação de memória. O processamento adotado divide a grade em **812 janelas de até 256 × 256 pixels** (28 × 29 posições, com bordas menores), aplicando Quickshift separadamente. A resolução dos pixels originais é preservada.

| Conceito | Significado no experimento |
|---|---|
| **Pixel** | Unidade da imagem; aproximadamente 0,5 × 0,5 m na Area1 |
| **Janela de 256 × 256 pixels** | Unidade computacional em que o Quickshift segmenta |
| **Segmento** | Grupo de pixels semelhantes; não equivale necessariamente a uma árvore |
| **Bloco de 500 m** | Unidade geográfica para separar ou reamostrar avaliações; **não** é o recorte Quickshift |
| **Embargo de 25 m** | Exclusão, no treino, de segmentos geometricamente próximos aos de teste |

<a id="sec-4-3"></a>
### 4.3. Atributos NDVI, brilho HSV e bordas Canny

Para cada segmento, extraímos um vetor com três médias, nesta ordem:

| Nome na base | Atributo | Informação representada |
|---|---|---|
| `mean_intensity` | **Brilho HSV (V)** | Intensidade/brilho dos pixels |
| `mean_edges` | **Bordas Canny** | Frequência local de bordas e transições |
| `mean_ndvi` | **NDVI** | Contraste relativo entre infravermelho próximo e vermelho |

**NDVI** (*Normalized Difference Vegetation Index*) é calculado por:

$$
NDVI = \frac{NIR - R}{NIR + R}
$$

em que **NIR** é o canal do infravermelho próximo e **R** o vermelho. Na fonte multiespectral Jilin-1 documentada, vermelho é a **banda 3** e NIR a **banda 4**. A relação foi calculada sobre **valores digitais não convertidos para reflectância**, o que exige cuidado em interpretações físicas e comparações radiométricas.

**HSV** transforma a representação das cores para matiz (*Hue*), saturação (*Saturation*) e valor (*Value*). O experimento usa a componente **V**, ligada ao brilho. **Canny** identifica transições locais de intensidade/bordas. Juntos, os três atributos fornecem sinais complementares, mas **nenhum garante, isoladamente, a identificação botânica**.

<a id="sec-4-4"></a>
### 4.4. Regressão Logística e treinamento na Area1

A configuração do **modelo original congelado, usado na transferência geográfica**, é:

```python
make_pipeline(
    StandardScaler(),
    LogisticRegression(
        C=0.1,
        penalty="l2",
        max_iter=3000,
        random_state=42,
    ),
)
```

| Comando | O que significa | Para que serve |
|---|---|---|
| `make_pipeline()` | Cria uma sequência de processamento | Executa as etapas na ordem correta |
| `StandardScaler()` | Padroniza os atributos | Coloca NDVI, HSV e Canny em escalas comparáveis |
| `LogisticRegression()` | Modelo de classificação | Distingue árvores de gramíneas |
| `C=0.1` | Intensidade inversa da regularização | Aplica regularização relativamente forte para controlar o sobreajuste |
| `penalty="l2"` | Regularização L2 | Penaliza coeficientes elevados |
| `max_iter=3000` | Limite de 3.000 iterações | Permite mais tentativas para o algoritmo convergir |
| `random_state=42` | Semente aleatória fixa | Favorece a reprodutibilidade quando há aleatoriedade |

**Por que mantê-la?** É uma abordagem relativamente simples, reproduzível e interpretável, adequada a uma base rotulada pequena e a três atributos numéricos. Ela foi mantida após as comparações e tentativas complementares, **não** porque todos os experimentos alternativos tenham demonstrado ganhos.

- **Treinamento:** exclusivamente nos **505 segmentos únicos da Area1**, derivados de **510 pontos originais**.
- **Padronização:** o `StandardScaler` estima média e escala **somente a partir do treino**, inclusive dentro de cada divisão espacial.
- **Regularização L2 do modelo original de transferência:** controla a magnitude dos coeficientes; neste protocolo o parâmetro permanece **fixo em C=0,1**.
- **Inferência externa no experimento original:** usa o **modelo final congelado**, sem reajustar parâmetros, padronizador ou classes com os pontos das regiões externas.

Experimento 1 — treinamento regional: 100 divisões por recorte, blocos de 500 m, cerca de 20% dos grupos reservados e embargo geométrico de 25 m. São 800 avaliações com e sem NDVI nos mesmos testes. Nas regiões externas, pseudo-rótulos também no treino.

<a id="sec-4-5"></a>
### 4.5. Validação espacial — 100 avaliações

Na Área 1, os oito classificadores foram confrontados em 100 divisões por escala (250 e 500 m) com hiperparâmetros fixos, os mesmos testes nas duas configurações e embargo geométrico de 25 m. O padronizador foi ajustado no treino. São 3.200 avaliações. A regressão logística (L2, C=0,1, 3.000 iterações, semente 42) foi adotada para a transferência e o mapeamento: embora o SVM RBF tenha liderado internamente nas duas escalas, a regressão logística apresentou maior F1-macro nas três regiões externas e também oferece simplicidade e interpretabilidade. Essa comparação externa usa pseudo-rótulos CHMv2, ainda sem validação humana independente.

Experimento 1 — treinamento regional: 100 divisões por recorte, blocos de 500 m, cerca de 20% dos grupos reservados e embargo geométrico de 25 m. São 800 avaliações com e sem NDVI nos mesmos testes. Nas regiões externas, pseudo-rótulos também no treino.

Experimento 2 — transferência geográfica: a Área 1 usa as mesmas 100 divisões internas. O modelo e o padronizador são ajustados nos 505 segmentos originais e congelados. Nas regiões externas, 100 reamostragens de blocos de 500 m com reposição, previsões fixas, sem retreinamento. As reamostragens não são independentes.

<a id="sec-4-6"></a>

### 4.6. Resultados nas quatro regiões — treino regional e transferência

#### 4.6.1. Oito classificadores na Área 1

| Classificador | 250 m — Base | 250 m — + NDVI | 500 m — Base | 500 m — + NDVI |
| --- | --- | --- | --- | --- |
| Regressão logística | 0,7739 | 0,8495 | 0,7811 | 0,8503 |
| SVM RBF | 0,7704 | 0,8563 | 0,7799 | 0,8578 |
| KNN (25/35) | 0,7702 | 0,8448 | 0,7787 | 0,8348 |
| Extra Trees | 0,7489 | 0,7722 | 0,7493 | 0,7743 |
| HistGradientBoosting | 0,7467 | 0,7538 | 0,7529 | 0,7577 |
| Random Forest | 0,7479 | 0,7769 | 0,7543 | 0,7791 |
| Gaussian Naive Bayes | 0,7000 | 0,7075 | 0,7031 | 0,7082 |
| Dummy (maioria) | 0,2984 | 0,2984 | 0,2971 | 0,2971 |

Base = HSV + Canny. SVM liderou nas duas escalas; diferença de 0,75 p.p. frente à regressão logística em 500 m.

#### 4.6.2. Experimento 1 — treinamento regional

| Região | Segmentos | Avaliações | F1-macro | DP F1 | AUC-ROC |
| --- | --- | --- | --- | --- | --- |
| Área 1 | 505 | 100 | 0,8503 | 0,0441 | 0,9247 |
| Sagrada Família | 505 | 100 | 0,7752 | 0,0308 | 0,8422 |
| Lomba Grande | 505 | 100 | 0,8232 | 0,0374 | 0,8917 |
| Cristo Rei | 505 | 100 | 0,8565 | 0,0304 | 0,9187 |

| Região | Sem NDVI | DP | Com NDVI | DP | Ganho (p.p.) |
| --- | --- | --- | --- | --- | --- |
| Área 1 | 0,7811 | 0,0503 | 0,8503 | 0,0441 | +6,92 |
| Sagrada Família | 0,7606 | 0,0393 | 0,7752 | 0,0308 | +1,46 |
| Lomba Grande | 0,8462 | 0,0344 | 0,8232 | 0,0374 | −2,30 |
| Cristo Rei | 0,8286 | 0,0353 | 0,8565 | 0,0304 | +2,78 |

![Comparação regional com e sem NDVI](docs/proposta1_505_100/ablacao_regional.svg)

#### 4.6.3. Experimento 2 — transferência geográfica

| Região | Segmentos | Avaliações | F1-macro | DP F1 | AUC-ROC |
| --- | --- | --- | --- | --- | --- |
| Área 1 | 505 | 100 | 0,8503 | 0,0441 | 0,9247 |
| Sagrada Família | 505 | 100 | 0,7392 | 0,0193 | 0,7742 |
| Lomba Grande | 505 | 100 | 0,8180 | 0,0187 | 0,8692 |
| Cristo Rei | 505 | 100 | 0,8012 | 0,0162 | 0,8522 |

![Comparação dos dois experimentos](docs/proposta1_505_100/f1_experimentos.svg)

NDVI aumentou o F1 regional em três recortes, mas reduziu em Lomba Grande. Na transferência, Lomba Grande liderou F1 e AUC externos. Nos mesmos testes regionais, a transferência obteve 0,7400, 0,8177 e 0,7975 contra 0,7752, 0,8232 e 0,8565 no treinamento local. Não se confundem médias de reamostragem e F1 agregado.

#### 4.6.4. Oito modelos nas regiões externas — média de 100 reamostragens

| Classificador | Sagrada Família | Lomba Grande | Cristo Rei |
| --- | ---: | ---: | ---: |
| **Regressão logística** | **0,7392** | **0,8180** | **0,8012** |
| Extra Trees | 0,5197 | 0,8081 | 0,5542 |
| HistGradientBoosting | 0,5934 | 0,6626 | 0,6299 |
| KNN (35) | 0,6258 | 0,7734 | 0,6558 |
| Gaussian Naive Bayes | 0,4202 | 0,7284 | 0,3916 |
| SVM RBF | 0,4701 | 0,6640 | 0,4476 |
| Random Forest | 0,4623 | 0,6092 | 0,4093 |
| Dummy (maioria) | 0,3370 | 0,3358 | 0,3369 |

**F1-macro médio em 100 reamostragens espaciais de blocos de 500 m por região externa**, com treino exclusivamente na Área 1, classificador congelado e pseudo-rótulos CHMv2 como referência. A regressão logística apresentou o maior F1-macro entre os oito modelos nas três regiões. Esses valores são distintos dos F1 agregados em uma avaliação única, preservados apenas nos registros históricos.

<a id="brilho-canny-ndvi-qian"></a>
##### Brilho, bordas e NDVI na Área 1

![Recorte ilustrativo histórico](docs/proposta1_brilho_canny_ndvi_area1.png)

A figura preserva o gráfico histórico de 30 divisões; resultado atual: 0,7811 sem NDVI e 0,8503 com NDVI. Qian et al. (2020): 0,8392, 0,8797 e 0,9050. Os protocolos diferem.

[Resultados históricos de 30 avaliações](experimentos/validacao_externa_regioes/PROPOSTA1_ENCERRAMENTO_EXPERIMENTAL_30_AVALIACOES_500M.md).

<a id="sec-4-7"></a>
### 4.7. Matrizes de confusão e interpretação do F1-macro

F1-macro: média dos F1 de árvore e gramínea; P = VP/(VP+FP), R = VP/(VP+FN), F1 = 2PR/(P+R). ROC: TPR = VP/(VP+FN) e FPR = FP/(FP+VN) em todos os limiares. AUC não é acurácia.

| Região | AA | AG | GA | GG | F1 agregado |
| --- | --- | --- | --- | --- | --- |
| Sagrada Família | 207 | 50 | 81 | 167 | 0,7390 |
| Lomba Grande | 228 | 29 | 61 | 187 | 0,8206 |
| Cristo Rei | 217 | 40 | 60 | 188 | 0,8013 |

Matrizes agregadas dos 505 pontos externos, uma previsão por segmento, com o modelo congelado. A = árvore; G = gramínea candidata.

#### Curvas ROC e AUC-ROC — transferência geográfica

| Região | Segmentos | Avaliações | F1-macro | DP F1 | AUC-ROC |
| --- | --- | --- | --- | --- | --- |
| Área 1 | 505 | 100 | 0,8503 | 0,0441 | 0,9247 |
| Sagrada Família | 505 | 100 | 0,7392 | 0,0193 | 0,7742 |
| Lomba Grande | 505 | 100 | 0,8180 | 0,0187 | 0,8692 |
| Cristo Rei | 505 | 100 | 0,8012 | 0,0162 | 0,8522 |

![Curvas ROC médias das quatro regiões](docs/proposta1_505_100/roc_comparativa.svg)

Curvas médias interpoladas em 101 valores de FPR das 100 divisões/reamostragens; faixa azul de ±1 DP amostral da TPR da Área 1. A AUC é a média das AUCs individuais. Área 1: AUC 0,9247; DP 0,0353; mínimo 0,8348; máximo 0,9920. Sagrada Família apresenta AUC abaixo de 0,80. Curvas externas: concordância com pseudo-rótulos.

<details>
<summary>Curvas ROC individuais</summary>

![Área 1](docs/proposta1_505_100/roc_area1.svg)

![Sagrada Família](docs/proposta1_505_100/roc_sagrada.svg)

![Lomba Grande](docs/proposta1_505_100/roc_lomba.svg)

![Cristo Rei](docs/proposta1_505_100/roc_cristo.svg)

</details>

<a id="sec-4-8"></a>
### 4.8. Discussão da transferência geográfica

NDVI aumentou o F1 regional em três recortes, mas reduziu em Lomba Grande. Na transferência, Lomba Grande liderou F1 e AUC externos. Nos mesmos testes regionais, a transferência obteve 0,7400, 0,8177 e 0,7975 contra 0,7752, 0,8232 e 0,8565 no treinamento local. Não se confundem médias de reamostragem e F1 agregado.

As referências externas são pseudo-rótulos CHMv2, não rótulos humanos ou de campo. A máscara ESA WorldCover ainda não foi aplicada; alturas zero podem incluir superfícies não vegetadas. A amostragem balanceada não estima a prevalência de classes na imagem inteira.

Em Sagrada Família, a menor distância geométrica aos segmentos de treino foi 108,79 m. Não se estabelece superioridade estatística entre regiões.

<a id="sec-4-9"></a>
### 4.9. Reprodutibilidade, limitações e conclusão

[Resumo dos resultados 505/100](docs/proposta1_505_100/resumo.csv). Recortes CHMv2 recuperados em [GitHub Actions](https://github.com/BrenoBragaGalvao/mestrado-arvores-urbanas/actions/runs/46679943354). As baterias de 30 e cinco divisões permanecem históricas. As referências externas são pseudo-rótulos CHMv2, não rótulos humanos ou de campo. A máscara ESA WorldCover ainda não foi aplicada; alturas zero podem incluir superfícies não vegetadas. A amostragem balanceada não estima a prevalência de classes na imagem inteira.

A transferência é o experimento principal; o treinamento regional complementa a interpretação. A Proposta 2 e seus mapas não foram recalculados.

<a id="sec-5"></a>
## 5. Proposta 2 — Porte das árvores e proximidade com a rede elétrica

<a id="sec-5-1"></a>
### 5.1. Objetivo e fundamentação

A Proposta 2 reúne quatro etapas.

1. **Comparação empírica exploratória (Candangolândia, DF):** reunir, para as mesmas **10 árvores**, previsões **CHMv2/ETH 2020** e os cálculos manuais informados pelo pesquisador, quantificando sua concordância e documentando a qualidade da referência.
2. **Análise alométrica computacional (Caxias do Sul, RS):** investigar se a área dos segmentos Quickshift, convertida em diâmetro circular equivalente, aproxima as **alturas modeladas pelo CHMv2**. Onze famílias são confrontadas com um controle constante e avaliadas fora do treinamento, com separação espacial.
3. **Integração das propostas nas quatro regiões:** aplicar o **CHMv2 máximo em raio métrico de 5 m** somente aos segmentos previstos como **árvore** pela Regressão Logística da Proposta 1 e classificá-los em porte baixo, intermediário e alto. Os mapas mantêm o modelo de identificação congelado e os dados originais.
4. **Triagem nas quatro imagens.** Medir dos polígonos P3 ao traçado aéreo da BDGD ANEEL/RGE e distinguir interseção de distância lateral até 3 m. [Resultados por região](#sec-5-6-4).

A avaliação alométrica utiliza **CHMv2 como alvo**, não alturas reais. A comparação de Candangolândia utiliza **estimativas de campo informadas pelo pesquisador com o aplicativo HeightCzech**; os metadados de aquisição e a incerteza ainda precisam ser documentados. As duas referências e os dois conjuntos de árvores são distintos; seus resultados devem ser interpretados no respectivo protocolo.

**Pergunta científica operacional:** *Qual é a concordância de CHMv2 e ETH 2020 com os cálculos manuais fornecidos para as dez árvores, e o que os testes alométricos mostram sobre a limitação de prever altura modelada a partir de área de superpixel?*

**Alometria** estuda relações matemáticas entre dimensões. Aqui é indispensável distinguir:

- A área **A de um superpixel Quickshift**, que pode conter parte de uma copa, mais de uma copa ou outros objetos.
- A **largura real de copa**, medida em estudos dendrométricos, **não disponível** nos 257 pontos.
- A **altura de dossel modelada pelo CHMv2**, **não equivalente** à altura real individual.

As seis configurações empíricas **C1–C6** do notebook original são hipóteses próprias do experimento, e **não** coeficientes transferidos de literatura já calibrada para Caxias do Sul. A distância horizontal até postes permanece uma linha histórica exploratória, sem diagnóstico de risco elétrico.

<a id="sec-5-2"></a>
### 5.2. Candangolândia (DF) — 10 árvores, cálculos manuais e comparação exploratória

**Atualização de 28/11/2026.** A Proposta 2 incorpora agora uma amostra de **10 árvores**, com as previsões **Meta/WRI CHMv2**, **ETH 2020** e os **valores calculados manualmente e informados pelo pesquisador**. A folha de anotações foi transcrita sem ajustar os modelos ou escolher novos pixels para melhorar a concordância. Esta etapa complementa os experimentos com 257 pontos da Area1, em Caxias do Sul.

**Seleção e identificação.** A seleção foi revista pelo pesquisador por acessibilidade e exclusões expressamente solicitadas. Na folha com 12 árvores, foram excluídas as antigas **CAN-04 e CAN-07**; as dez mantidas foram renumeradas de **CAN-01 a CAN-10**, na mesma ordem. O conjunto atual inclui pontos CAND da seleção inicial e pontos VERM provenientes das marcações nas imagens. A [correspondência com os códigos da folha](docs/proposta2_candangolandia/correspondencia_ids_folha_10_can.csv) e os [IDs de origem](docs/proposta2_candangolandia/proveniencia_10_can.json) preservam a rastreabilidade; as coordenadas e alturas de cada ponto foram mantidas.

As três colunas de altura têm naturezas diferentes:

1. **Meta/WRI CHMv2:** previsão de altura do dossel extraída anteriormente do [produto público Meta/WRI](https://registry.opendata.aws/dataforgood-fb-forestsv2/).
2. **ETH 2020:** previsão extraída anteriormente do [modelo de altura da ETH Zürich](https://langnico.github.io/globalcanopyheight/). Assim como CHMv2, representa um produto modelado, com suporte espacial e época próprios.
3. **Manual informado:** estimativa de altura transcrita da folha de levantamento. Em **28/11/2026**, o pesquisador informou que utilizou o **HeightCzech**, inserindo a distância à árvore e realizando o apontamento com a mira do aplicativo. A data efetiva de cada medição, o aparelho, a versão do aplicativo, as repetições e a incerteza permanecem sem documentação. Esses valores são estimativas de campo por smartphone, sem precisão instrumental estabelecida neste levantamento.

#### 5.2.1. Tabela e mapa das dez árvores analisadas

**Coordenadas WGS84 (EPSG:4326); alturas em metros.** Os links dos identificadores abrem o Google Maps. A coluna manual contém os valores transcritos, incluindo a escrita **10,20 m** (numericamente 10,2 m). Nas linhas com rasuras, a leitura adotada foi **13 m para CAN-01** e **12,5 m para a atual CAN-06**, antiga CAN-08 da folha.

| Árvore / localização | Latitude | Longitude | CHMv2 (m) | ETH 2020 (m) | Manual informado (m) |
|---|---:|---:|---:|---:|---:|
| [CAN-01](https://www.google.com/maps/search/?api=1&query=-15.85344927%2C-47.94901704) | -15.85344927 | -47.94901704 | 12 | 12 | 13 |
| [CAN-02](https://www.google.com/maps/search/?api=1&query=-15.85640769%2C-47.95126177) | -15.85640769 | -47.95126177 | 22 | 17 | 22,6 |
| [CAN-03](https://www.google.com/maps/search/?api=1&query=-15.85572076%2C-47.94998299) | -15.85572076 | -47.94998299 | 15 | 14 | 15,5 |
| [CAN-04](https://www.google.com/maps/search/?api=1&query=-15.85250612%2C-47.95129829) | -15.85250612 | -47.95129829 | 8 | 4 | 9 |
| [CAN-05](https://www.google.com/maps/search/?api=1&query=-15.85652138%2C-47.95153397) | -15.85652138 | -47.95153397 | 15 | 16 | 14,3 |
| [CAN-06](https://www.google.com/maps/search/?api=1&query=-15.85839138%2C-47.95460572) | -15.85839138 | -47.95460572 | 13 | 11 | 12,5 |
| [CAN-07](https://www.google.com/maps/search/?api=1&query=-15.85885286%2C-47.95479144) | -15.85885286 | -47.95479144 | 6 | 11 | 9,5 |
| [CAN-08](https://www.google.com/maps/search/?api=1&query=-15.85894650%2C-47.95490313) | -15.85894650 | -47.95490313 | 4 | 11 | 10,20 |
| [CAN-09](https://www.google.com/maps/search/?api=1&query=-15.85762112%2C-47.95137356) | -15.85762112 | -47.95137356 | 5 | 2 | 7,5 |
| [CAN-10](https://www.google.com/maps/search/?api=1&query=-15.85828115%2C-47.95077427) | -15.85828115 | -47.95077427 | 5 | 10 | 6,5 |

![Mapa das dez árvores analisadas na Candangolândia, com numeração CAN-01 a CAN-10](docs/proposta2_candangolandia/mapa_10_can.webp)

*Mapa — As mesmas dez posições da tabela. Os rótulos apontam para as coordenadas; seu deslocamento gráfico não move a árvore. CAN-06 a CAN-10 têm posições aproximadas derivadas de marcações em imagens, sem levantamento de tronco por GNSS. Fundo Esri World Imagery, consultado em 28/11/2026; aquisição da imagem de fundo não verificada. Créditos: Esri, Vantor, Earthstar Geographics e comunidade GIS.*

**Arquivos da amostra atual:** [CSV com alturas e localizações](docs/proposta2_candangolandia/alturas_10_can_chmv2_eth_manual.csv) · [Mapa](docs/proposta2_candangolandia/mapa_10_can.webp) · [KML](docs/proposta2_candangolandia/localizacoes_10_can.kml) · [GeoJSON](docs/proposta2_candangolandia/localizacoes_10_can.geojson) · [Procedência e correspondência dos IDs](docs/proposta2_candangolandia/proveniencia_10_can.json).

#### 5.2.2. HeightCzech, exemplo da CAN-08 e limites do protocolo

**Método informado pelo pesquisador.** O levantamento utilizou o **HeightCzech**: informa-se a distância à árvore e utiliza-se a mira para realizar o apontamento e obter a estimativa de altura. Segundo a [documentação oficial do HeightCzech, iScanForest/CZU](https://iscanforest.fld.czu.cz/heightczech/), o aplicativo combina câmera e sensores de movimento do smartphone com uma distância conhecida. Essa descrição do funcionamento não estabelece, por si só, a exatidão das leituras deste levantamento.

**Exemplo — atual CAN-08.** O pesquisador identificou a árvore das imagens abaixo como **CAN-08**, correspondente à antiga **CAN-10 da folha** e ao ponto **VERM-05**. Seu valor manual informado permanece **10,20 m**, na localização **-15.85894650, -47.95490313**. A interface ilustrada exibe distância de **20 m**; esse valor não comprova como a distância foi obtida nem documenta as distâncias das demais árvores.

<img src="docs/proposta2_candangolandia/heightczech_can08_ilustracao.webp" alt="Ilustração editada do procedimento informado para CAN-08, com altura exibida de 10,20 m e distância de 20 m" width="420">

*Figura — Ilustração editada do procedimento na CAN-08, fornecida pelo pesquisador. A mira e o valor exibido foram ajustados em edição para apresentação; esta figura não é uma captura bruta de aquisição. O valor de 10,20 m utilizado na tabela provém da anotação manual informada e não foi extraído da imagem editada.*

<img src="docs/proposta2_candangolandia/heightczech_icone.jpg" alt="Ícone e nome do aplicativo HeightCzech, em imagem fornecida pelo pesquisador" width="160">

*Figura — Identificação do aplicativo HeightCzech em imagem fornecida pelo pesquisador; não representa uma medição adicional.*

O planejamento anterior previa **três leituras independentes por indivíduo**. O conjunto recebido contém **um valor manual por árvore**, sem série de leituras ou mediana documentada. O texto **AVG 3s** exibido na ilustração não comprova três repetições independentes. A identificação do aplicativo e do exemplo foi acrescentada a partir do relato do pesquisador, sem modificar as dez alturas ou presumir repetições.

A [ficha inicial de 12 candidatos CAND](experimentos/proposta2_candangolandia/pontos_12_coleta_heightczech.csv) e o [validador do protocolo planejado](experimentos/proposta2_candangolandia/README.md) permanecem como documentação da etapa anterior. Esse validador exige os IDs e metadados daquela ficha; a comparação descritiva atual utiliza os dez registros CAN e o script específico abaixo.

**Ressalvas para interpretação:**

- A amostra é **intencional**, definida pelo pesquisador; não é uma amostra aleatória da cidade. As exclusões e a renumeração estão registradas.
- A folha fornecida mostra as previsões junto aos valores manuais; **não está demonstrado que o levantamento tenha sido cego às previsões**.
- O aplicativo foi identificado pelo pesquisador; ainda precisam ser documentados o aparelho e a versão, a data efetiva, a obtenção da distância por árvore, as condições de visada, a identificação do indivíduo, as repetições e a incerteza. A data desta atualização documental não é a data comprovada das medições.
- A ilustração editada da CAN-08 tem finalidade explicativa; os arquivos brutos de aquisição, quando disponíveis, devem ser preservados separadamente e vinculados aos respectivos indivíduos.
- As diferenças de época e suporte espacial dos mapas, além da correspondência entre copa, pixel e tronco, limitam a interpretação individual. Resolução espacial não equivale a erro vertical.
- Os novos valores manuais não substituem os registros originais nem os resultados históricos de alometria da Area1.

#### 5.2.3. Comparação descritiva com os cálculos manuais informados

Foram comparados os **mesmos dez registros pareados**, sem treinamento, calibração ou alteração de coordenadas. A diferença assinada é **altura do modelo − altura manual informada**; valor positivo indica previsão acima do cálculo manual. MAE é a média das diferenças absolutas; RMSE é a raiz da média das diferenças quadráticas; viés é a média das diferenças assinadas.

| Método | MAE | RMSE | Viés | R² |
|---|---:|---:|---:|---:|
| CHMv2 original (série histórica) | 1,80 m | 2,50 m | −1,56 m | 0,6875 |
| **CHMv2 máximo em 5 m** | **1,60 m** | **1,99 m** | **+0,14 m** | **0,8014** |
| ETH 2020 | 2,76 m | 3,32 m | −1,26 m | 0,4496 |

O R² exploratório foi calculado nas mesmas dez referências HeightCzech, sem ajuste dos estimadores, por 1 − SSE/SST (SST = 200,104 m²). Não é porcentagem de acertos nem validação independente: a própria amostra orientou a escolha do máximo de 5 m. [Dados pareados e cálculo reproduzível](docs/proposta2_candangolandia/r2_exploratorio_10_can.csv) · [Script](docs/proposta2_candangolandia/calcular_r2_exploratorio.py).

**Extração máxima em 5 m.** Por solicitação do pesquisador, foi acrescentada a maior altura CHMv2 entre centros de pixels nativos a até **5 m da coordenada original**, com distância calculada em projeção UTM local. Essa nova série complementa a consulta original, preservando as dez coordenadas, os valores históricos e as estimativas manuais. O máximo pode corresponder a uma copa vizinha; a redução de zeros não comprova, isoladamente, maior exatidão individual.

**Método adotado para a Proposta 2 (28/11/2026).** Por decisão do pesquisador, o **CHMv2 máximo em raio métrico de 5 m** passa a ser a **estimativa principal de altura para as análises exploratórias de porte e proximidade**. CHMv2 original e ETH 2020 permanecem como referências de comparação, com seus valores preservados. A escolha foi formalizada após a comparação destas dez árvores e mantém as limitações de amostra, referência de campo e atribuição do máximo à copa. Valores modelados zero e ausência de dado continuam identificados separadamente, sem interpretação automática de ausência de árvore ou de risco.

As dez medições da Candangolândia orientaram a escolha do estimador. O CHMv2 máximo em 5 m teve o menor erro absoluto médio frente ao campo (1,60 m). Em um segundo experimento, usamos esse máximo como alvo para avaliar se a geometria dos segmentos permitiria reproduzi-lo. Na Área 1, nenhuma das onze famílias alométricas superou o controle constante nos blocos de 500 m. A melhor família, a curva S, apresentou erro absoluto médio de 4,731 m em relação ao CHMv2, ante 4,665 m do controle. Em um teste separado por município, a regressão com atributos da vizinhança superou a mediana de treino em três dos quatro recortes e teve erro maior em Lomba Grande. Assim, os mapas finais de porte usam diretamente o CHMv2 máximo em 5 m nos segmentos classificados como árvore.

Na comparação dos **valores originais**, CHMv2 ficou mais próximo do valor manual em **7 árvores**, ETH 2020 em **2**, com **1 empate**; ETH apresentou menor magnitude de viés que o CHMv2 original. Acrescentando a extração máxima em 5 m, essa série apresentou o menor MAE, RMSE e magnitude de viés entre os três protocolos **nesta amostra e em relação às estimativas HeightCzech informadas**. Isso não estabelece superioridade geral, significância estatística ou precisão contra altura real conhecida. Todas as dez referências de campo ultrapassam 6 m; portanto, esta amostra não valida as faixas inferiores de altura.

**Reprodução da comparação original CHMv2/ETH 2020:** [diferenças por árvore](docs/proposta2_candangolandia/comparacao_pareada_10_can_manual.csv) · [resumo numérico](docs/proposta2_candangolandia/resumo_comparacao_manual_10_can.json) · [script executado, somente biblioteca padrão Python](docs/proposta2_candangolandia/comparar_alturas_manuais.py).

```bash
python3 docs/proposta2_candangolandia/comparar_alturas_manuais.py
```

**Extração máxima em 5 m e auditoria da execução:** a tabela por árvore, os recortes de entrada, os programas e os registros da reprodução integral estão na [pasta de resultados da Proposta 2 no Google Drive](https://drive.google.com/drive/folders/1Z23854rx-uI-wdZIizn41syPlCSJxdC4). O script acima reproduz a comparação original; a nova extração geoespacial está documentada no pacote de execução dessa pasta.

**Situação atual:** seleção, mapa, dez valores manuais e comparação descritiva estão documentados. A **validação independente de altura real continua dependente da qualificação do método e da referência de campo**. As três faixas de altura já foram aplicadas aos mapas das quatro regiões ([seção 5.3.1](#sec-5-3-1)); sua validação de campo, especialmente abaixo de 6 m, permanece pendente. Altura isolada ou distância 2D a postes não demonstra risco elétrico.


#### Fundamentação científica e avaliação da confiabilidade do CHMv2

O CHMv2 (Canopy Height Map version 2), da Meta/WRI, anunciado em 10/03/2026, estima alturas por imagens ópticas com DINOv3 supervisionado por mapas LiDAR aerotransportados (ALS). O produto global tem resolução nominal de aproximadamente 1 m (1,2 m no equador; varia com a latitude) e valores em metros inteiros. Resolução horizontal não é exatidão vertical. Brandt et al. (2026), Scientific Data 13:1613, publicaram a validação técnica em 28/07/2026.

A versão 2 foi confirmada documentalmente nos scripts de extração de 600/2010 pontos, que consultam `forests/v2/global/dinov3_global_chm_v2_ml3/chm/`, e no registro `docs/v3_alturas_publicas/v3_meta_chmv2_resumo.json` (quadkey 2103121330, EPSG:3857, uint8, consulta de 02/11/2026). O relatório de reprodução da Proposta 2 documenta o máximo entre centros de pixels nativos em raio métrico de 5 m. Trata-se de confirmação de procedência por código e registros, não de nova auditoria integral dos GeoTIFFs originais.

Na Candangolândia, conferiu-se adicionalmente o notebook original, o JSON de metadados da fonte (quadkey 2101312313, caminho oficial v2, EPSG:3857, uint8) e o GeoTIFF derivado `chmv2_candangolandia_600m.tif` (532 × 529 pixels, EPSG:3857, espaçamento de grade projetado de 1,1943286 m; float32, NoData −9999; tags Meta/WRI CHMv2, altura prevista em metros). A auditoria de 28/11/2026 registra 40 consultas verificadas por máscara independente sem divergência e MAE de 1,60 m no máximo de 5 m. Isso confirma a procedência documental e a coerência do recorte, não a exatidão vertical de todos os pixels nem a identidade de cada copa.

**Evolução no SatLidar v2 (Tabela 3)**

| Indicador | CHMv1 | CHMv2 |
| --- | --- | --- |
| Resolução nominal | 1 m | 1 m |
| R² por blocos | 0,53 | 0,86 |
| MAE (m) | 4,30 | 3,00 |
| Viés (m) | 2,60 | 0,00 |

**Avaliações publicadas do CHMv2 (Tabela 3 e comparação orbital)**

| Referência | MAE (m) | RMSE (m) | R² | Viés (m) |
| --- | --- | --- | --- | --- |
| SatLidar v2 | 3,00 | — | 0,86 | 0,00 |
| NAIP-3DEP | 1,40 | — | 0,93 | — |
| GEDI | 3,10 | 6,40 | 0,70 | — |
| ICESat-2 | 2,90 | 5,63 | 0,60 | — |

**Produtos globais — SatLidar v2 (Tabela 2)**

| Produto | Resolução nominal | MAE (m) |
| --- | --- | --- |
| CHMv2 | 1 m | 3,00 |
| CHMv1 | 1 m | 4,30 |
| Potapov et al. | 30 m | 4,90 |
| Pauls et al. | 10 m | 7,50 |
| ETH/Lang et al. | 10 m | 8,40 |

**Candangolândia — dez estimativas HeightCzech (resultados preservados)**

Os resultados locais completos (MAE, RMSE, viés e R² exploratório) estão na tabela da seção 5.2.3, acima. A consulta posterior ao pixel nativo (auditoria) teve MAE 2,06 m, RMSE 2,69 m e viés −1,96 m; não foi incluída no novo cálculo de R², restrito às três séries pareadas disponíveis no CSV.

— = não informado nas tabelas/seção citadas. SatLidar v2 e NAIP-3DEP comparam estimativas com CHMs derivados de ALS; NAIP-3DEP cobre os EUA contíguos e utiliza imagens aéreas. O R² da Tabela 3 usa blocos de 50 × 50 pixels, não acertos por árvore. GEDI (37 milhões de observações) e ICESat-2 (11 milhões) comparam RH98 com o percentil 98 do CHMv2 em raios de 12 m e 7 m, respectivamente, após filtros; 66% e 78% das amostras foram excluídas. Os autores zeraram a referência em classes urbanas, solo exposto e água: esse teste global não valida diretamente árvores urbanas. As datas das imagens, a geometria de aquisição e o alinhamento também afetam a qualidade. O viés 0,0 m é arredondado e não implica ausência de erros.

![Comparação de MAE](docs/chmv2_confiabilidade/chmv2_mae_satlidar.svg)

![Comparação de MAE](docs/chmv2_confiabilidade/chmv2_mae_candangolandia.svg)

O MAE do CHMv2 no SatLidar v2 diminuiu 30,2% em relação ao CHMv1. O CHMv2 teve menor MAE entre os produtos comparados nessa referência ALS; a comparação local também favorece o CHMv2 máximo em 5 m perante ETH 2020, sem estabelecer superioridade universal. A série histórica de 1,80 m foi preservada; a consulta posterior ao pixel nativo (MAE 2,06 m) está documentada no relatório de reprodução e não deve ser confundida com ela. Não se recalcularam alturas nem métricas.

Para eᵢ = Ĥᵢ − Hᵢ, MAE = Σ|eᵢ|/n, RMSE = √(Σeᵢ²/n), viés = Σeᵢ/n; R² = 1 − Σeᵢ²/Σ(Hᵢ − H̄)², na escala de avaliação especificada. Ĥ é a altura estimada, H é a referência e n é o número de observações. Exatidão é proximidade à referência; precisão metrológica é repetibilidade (não demonstrada por um MAE ou viés isolado). Acurácia de classificação = (VP+VN)/n e precisão de classe = VP/(VP+FP); F1-macro e AUC-ROC medem classificação/discriminação, não erro vertical.

Tolan et al. (2024), para CHMv1, relataram RMSE 4,25 m e viés +0,72 m perante dados do Inventário Florestal Nacional no Espírito Santo. Alonzo e Corton (2026) avaliaram a cobertura arbórea (não altura vertical) da versão de 2024 em 15 cidades: acurácia geral 86,2% e balanceada 79,7%. Dong et al. (2025) documentaram limitações de produtos de altura em ambientes construídos, incluindo viés em copas baixas e altas. Não são validações do CHMv2.

Na Proposta 1, CHMv2 fornece pseudo-rótulos externos (não referência humana); na Proposta 2, fornece alturas modeladas, alvo dos testes alométricos e porte para triagem horizontal. O máximo de 5 m é uma operação nossa, não um algoritmo de extração validado pela Meta. As dez referências HeightCzech são dirigidas, sem incerteza instrumental quantificada, todas acima de 6 m. O máximo pode incluir copa vizinha, e erros podem alterar as classes próximas a 3 e 6 m. Não comprova contato ou risco elétrico. As magnitudes dos erros globais e locais não são diretamente comparáveis. Não foi localizada validação independente específica do CHMv2 para nossos recortes e método de 5 m.

**Fontes:** [Brandt et al. (2026) — artigo final](https://doi.org/10.1038/s41597-026-07882-0) · [Meta — anúncio de 10/03/2026](https://ai.meta.com/blog/world-resources-institute-dino-canopy-height-maps-v2/) · [AWS — catálogo oficial CHMv2](https://registry.opendata.aws/dataforgood-fb-forestsv2/) · [Tolan et al. (2024)](https://doi.org/10.1016/j.rse.2023.113888) · [Alonzo e Corton (2026)](https://doi.org/10.1016/j.ufug.2026.129503) · [Dong et al. (2025)](https://doi.org/10.1016/j.jag.2025.104791).

[Relatório de reprodução da Proposta 2](https://drive.google.com/file/d/1V2MypHObQYTqFXdxC9nOtJLVAs9s_1X_/view).

<a id="sec-5-3"></a>
### 5.3. Estimativas de altura pelo Meta/WRI CHMv2

O registro inicial abaixo preserva o experimento com **257 pontos de árvores da Area1**. A aplicação posterior aos **segmentos previstos como árvore nas quatro regiões** está na [seção 5.3.1](#sec-5-3-1). São conjuntos e protocolos documentados separadamente.

O raster público de referência foi `2103121330.tif`, pertencente ao [conjunto CHMv2 de Meta/WRI](https://registry.opendata.aws/dataforgood-fb-forestsv2/). Os **257 pontos de árvores** da Area1 foram consultados de duas maneiras: valor **do pixel exato** e **máximo modelado em raio de 5 m**.

| Indicador documentado | Resultado |
|---|---:|
| Referências de árvores amostradas | **257/257** |
| Mediana da estimativa no pixel exato | **2 m** |
| Mediana do máximo estimado em raio de 5 m | **6 m** |
| Pixels com valor modelado zero | **107/257** |
| Pontos com máximo zero em todo o raio de 5 m | **42/257** |

**Interpretar com cautela:** zero no pixel não prova ausência da árvore, e o máximo a 5 m pode pertencer a outro indivíduo. A resolução espacial do mapa **não é uma medida de erro vertical**. O procedimento e os [257 valores originais](docs/v3_alturas_publicas/v3_meta_chmv2_estimativas_257_arvores.csv) são documentados em [alometria V3](docs/v3_alometria_caxias.md).

**Comparação complementar ETH Zürich:** somente **139/257** pontos possuíam previsão disponível no raster ETH de aproximadamente 10 m; nos mesmos 139 pontos, as medianas eram **6 m no pixel Meta** e **14 m no pixel ETH**. Isso demonstra **divergência entre modelos**, e não que algum deles seja mais preciso. Consulte a [análise pareada](docs/v3_alturas_publicas/v3_meta_eth_comparacao_257.md).

<a id="sec-5-3-1"></a>
#### 5.3.1. Porte nas quatro regiões — integração com a Proposta 1

**Execução de 28/11/2026.** O método adotado é o **CHMv2 máximo em raio métrico de 5 m**, aplicado a **Area1, Sagrada Família, Lomba Grande e Cristo Rei**. A **Proposta 1 fornece a máscara de árvores**; a **Proposta 2 atribui o porte somente a esses segmentos**. A identificação utiliza os mapas completos da **Regressão Logística congelada, treinada na Area1**, dos pacotes de 16/11/2026. As gramíneas previstas ficam fora do cálculo de porte; os quatro manifestos de execução referem-se ao mesmo modelo.

Para cada segmento previsto como árvore, foi mantida a geometria Quickshift original, calculado um **ponto representativo interno** e selecionada a **maior altura entre centros de pixels CHMv2 nativos a até 5 m**, medidos em **SIRGAS 2000 / UTM 22S (EPSG:31982)**. Em caso de empate, escolheu-se o centro de pixel mais próximo. Os recortes CHMv2 foram obtidos dos tiles `2103121330` e `2103123110`, com máscara de validade e **sem reamostragem da altura**. Não houve novo treinamento, uso de rótulos externos para ajuste ou calibração adicional da altura.

**Classes operacionais e cores adotadas:**

| Classe | Nome operacional | Altura modelada | Cor no mapa |
|---|---|---|---|
| **P1** | Porte baixo | **0 < H < 3 m** | **Amarelo** |
| **P2** | Porte intermediário | **3 ≤ H ≤ 6 m** | **Verde** |
| **P3** | Porte alto | **H > 6 m** | **Vermelho** |

O valor **zero modelado** é mantido como qualidade indeterminada, separado de P1. Zero, ausência de dado e gramíneas não recebem cor nestas figuras; os respectivos registros continuam nos CSVs e GeoPackages.

**Resultados — quantidades de segmentos previstos como árvore:**

| Região | Total previsto como árvore | P1 — amarelo | P2 — verde | P3 — vermelho | Máximo zero | Sem dado |
|---|---:|---:|---:|---:|---:|---:|
| **Area1 — Caxias do Sul** | 54.520 | **6.196** | **9.292** | **13.987** | 25.045 | 0 |
| **Sagrada Família — Caxias do Sul** | 161.057 | **11.328** | **20.728** | **79.444** | 49.557 | 0 |
| **Lomba Grande — Novo Hamburgo** | 317.655 | **15.008** | **60.065** | **168.665** | 73.917 | 0 |
| **Cristo Rei — São Leopoldo** | 202.965 | **8.074** | **19.065** | **145.019** | 30.807 | 0 |

As quantidades são **segmentos, não indivíduos arbóreos confirmados**. Segmentos podem representar partes de uma copa, mais de uma copa ou outras coberturas. As regiões têm extensões diferentes; as contagens não estabelecem desempenho comparativo nem generalização validada. Area1 e Sagrada Família se sobrepõem, portanto seus resultados não devem ser somados como árvores independentes.

**RGB original e mapa de porte lado a lado.** Em cada figura, **A, à esquerda**, mostra a imagem RGB de contexto do próprio projeto; **B, à direita**, mostra o mesmo recorte em tons de cinza, com cores somente nas árvores previstas com porte definido. Os dois quadros têm **mesmos limites, orientação e escala**. São visualizações reduzidas; a data de aquisição do RGB não foi confirmada nesta etapa. As cores indicam **porte modelado**, não níveis de risco elétrico.

**Area1 — Caxias do Sul**

![Area1: à esquerda a ortoimagem RGB original do projeto; à direita as árvores previstas com P1 em amarelo, P2 em verde e P3 em vermelho](docs/proposta2_porte_quatro_regioes/area1_caxias_rgb_porte.webp)

*Figura — Area1: 6.196 segmentos P1, 9.292 P2 e 13.987 P3; 25.045 máximos zero preservados fora da camada colorida.*

**Sagrada Família — Caxias do Sul**

![Sagrada Família: à esquerda a ortoimagem RGB original do projeto; à direita as árvores previstas divididas em P1, P2 e P3](docs/proposta2_porte_quatro_regioes/sagrada_familia_caxias_rgb_porte.webp)

*Figura — Sagrada Família: 11.328 segmentos P1, 20.728 P2 e 79.444 P3; 49.557 máximos zero preservados fora da camada colorida. O mapa completo é aplicação descritiva; a exclusão da Area1 e do buffer de 25 m continua sendo exigida no protocolo de avaliação externa.*

**Lomba Grande — Novo Hamburgo**

![Lomba Grande: à esquerda a ortoimagem RGB original do projeto; à direita as árvores previstas divididas em P1, P2 e P3](docs/proposta2_porte_quatro_regioes/lomba_grande_novo_hamburgo_rgb_porte.webp)

*Figura — Lomba Grande: 15.008 segmentos P1, 60.065 P2 e 168.665 P3; 73.917 máximos zero preservados fora da camada colorida.*

**Cristo Rei — São Leopoldo**

![Cristo Rei: à esquerda a ortoimagem RGB original do projeto; à direita as árvores previstas divididas em P1, P2 e P3](docs/proposta2_porte_quatro_regioes/cristo_rei_sao_leopoldo_rgb_porte.webp)

*Figura — Cristo Rei: 8.074 segmentos P1, 19.065 P2 e 145.019 P3; 30.807 máximos zero preservados fora da camada colorida.*

**Auditoria e limitações.** As contagens e áreas foram reconciliadas com os rasters; a checagem independente de **69 círculos nas três novas regiões** não apresentou divergência na verificação final. Outros **194 pixels nativos na sobreposição Area1/Sagrada** coincidiram com a consulta anterior. Isso verifica o processamento, sem substituir validação de campo. O classificador binário pode atribuir árvore ou gramínea a construções e vias; o máximo de 5 m pode pertencer a uma copa vizinha. A amostra HeightCzech contém dez referências, todas acima de 6 m, e não valida as três faixas ou a transferência de exatidão para estas regiões.

**Arquivos e reprodução:** [CSV-resumo](docs/proposta2_porte_quatro_regioes/resumo_quatro_regioes.csv) · [Contagens e áreas por classe](docs/proposta2_porte_quatro_regioes/classes_areas_quatro_regioes.csv) · [Metodologia, fontes, verificações e pendências](docs/proposta2_porte_quatro_regioes/relatorio_quatro_regioes_porte.md) · [Auditoria estruturada](docs/proposta2_porte_quatro_regioes/verificacao_quatro_regioes.json) · [Metadados das comparações RGB](docs/proposta2_porte_quatro_regioes/metadados_comparacoes_rgb_porte.json) · [Programa que gera as figuras](docs/proposta2_porte_quatro_regioes/gerar_comparacoes_rgb_porte.py).

Os pacotes abaixo preservam **GeoTIFF, CSV de todos os segmentos previstos como árvore, pontos internos em GeoPackage, recortes CHMv2/RGB, programas e verificações**. O acesso ao Drive segue as permissões existentes:

| Região | Pacote georreferenciado |
|---|---|
| Area1 | [Arquivos da Area1](https://drive.google.com/file/d/1A8yG9GcMr0QRGsGShehPvcNtitZgs45_/view) |
| Sagrada Família | [Arquivos de Sagrada Família](https://drive.google.com/file/d/14Xz5qDKb-WXPEEOoby-3WPn0kvC8GVEf/view) |
| Lomba Grande | [Arquivos de Lomba Grande](https://drive.google.com/file/d/1MSOzmnsuNnDmC0lrzSoOuk040XdJKtNP/view) |
| Cristo Rei | [Arquivos de Cristo Rei](https://drive.google.com/file/d/1sbaRN8NXRQZANRgKMuH9sTbtEifNgF8P/view) |

O [diretório de resultados no Drive](https://drive.google.com/drive/folders/1Z23854rx-uI-wdZIizn41syPlCSJxdC4) também contém os mapas individuais e o painel das quatro regiões. Os cálculos e artefatos históricos foram preservados. **A aplicação às quatro imagens está executada; a validação das três faixas contra alturas reais permanece pendente.**

<a id="sec-5-4"></a>
### 5.4. Equações alométricas e modelos avaliados

Foram estudadas **onze famílias de curvas**: linear, logarítmica, inversa, quadrática, cúbica, potencial, composta, curva-S, logística, crescimento e exponencial. As **formas matemáticas** foram adaptadas do estudo de **Chatziathanasiou, Kitikidou e Milios (2024)**, considerando também a **correção editorial de 2026**. Não foram aplicados os coeficientes das árvores gregas como se fossem calibrados para a Area1.

A transformação geométrica de entrada foi o **diâmetro circular equivalente**:

$$
D_{eq} = 2\sqrt{\frac{A}{\pi}}
$$

em que **A** é a área projetada de um **superpixel**. **`D_eq` não é uma largura de copa individual medida.** As curvas foram ajustadas para prever as **estimativas do CHMv2**, não alturas reais.

![Onze famílias de equações adaptadas em comparação com o CHMv2](docs/v3_alturas_publicas/figura_11_familias_equacoes_legivel_v2.svg)

*Figura 4 — Famílias funcionais investigadas; algumas são reparametrizações da mesma forma exponencial. Os coeficientes originais das espécies estudadas na Grécia não foram transpostos.*

O notebook histórico também definiu índices **C1–C6** nas formas potencial e linear. Um exemplo é **C3 potencial = 2,5 × A^0,4**. Seu valor, inclusive quando ultrapassa 7, é **índice empírico**, não altura individual comprovada em metros. Consulte [as configurações originais](docs/allometria.md).

<a id="sec-5-5"></a>
### 5.5. Resultados e comparações — limitações da estimativa alométrica

Os testes das **onze famílias** usaram validação espacial de **cinco divisões por escala** (250 e 500 m) e embargo de 25 m, comparando previsões fora do treinamento com o CHMv2. O erro foi medido por **MAE em metros em relação à referência modelada**, não em relação a uma altura medida em campo.

| Referência CHMv2 | Blocos de teste | Controle constante (MAE) | Melhor família adaptada observada (MAE) | Resultado |
|---|---:|---:|---:|---|
| Pixel exato | 250 m | **4,578 m** | Cúbica: 4,584 m | Controle melhor |
| Pixel exato | 500 m | **4,451 m** | Curva-S: 4,505 m | Controle melhor |
| Máximo em 5 m | 250 m | **4,778 m** | Inversa: 4,802 m | Controle melhor |
| Máximo em 5 m | 500 m | **4,665 m** | Curva-S: 4,731 m | Controle melhor |

A [tabela auditada com todos os cenários](docs/v3_alturas_publicas/v3_11_familias_meta_relatorio.md) registra as demais famílias, a seleção interna e as limitações. **Nenhuma das onze famílias superou o controle constante** em qualquer um dos quatro cenários resumidos. Portanto, **as formulações alométricas avaliadas, tendo somente a área de superpixel como informação geométrica, não demonstraram capacidade preditiva suficiente para recuperar a variação das alturas modeladas pelo CHMv2 neste conjunto**. Isso **não prova que equações alométricas em geral não funcionem**: não foram fornecidos diâmetro do tronco (DAP), largura de copa individual, espécie ou altura real para calibrar uma relação dendrométrica convencional.

**Exemplo individual, sem escolha retrospectiva pelo desempenho:** para a primeira árvore da tabela original, o CHMv2 estimou **16 m no pixel** e **17 m no máximo em 5 m**; a previsão espacial fora do treino da curva-S foi **2,98 m** para o alvo de pixel. A discrepância é **em relação ao CHMv2**, não à altura real. Os valores das [257 árvores e 74 colunas](docs/v3_alturas_publicas/v3_todos_modelos_meta_257_completo.csv) permitem examinar cada caso sem depender de amostras escolhidas à mão.


#### 5.5.1. Tabela comparativa — primeiras 15 árvores da Area1

A tabela a seguir apresenta **as 15 primeiras árvores de Caxias do Sul na ordem original do arquivo**, sem seleção pelos resultados. Os valores de **Meta pixel** e **Meta 5 m** correspondem às estimativas CHMv2. As previsões das famílias **logarítmica, inversa, curva-S e cúbica** são resultados **fora do treinamento (OOF)** com separação espacial em blocos de **250 m**, nas versões ajustadas para cada alvo. Os índices **C1 potencial** e **C3 potencial** foram preservados, mas **não representam alturas calibradas em metros**.

| Árvore | **Meta pixel (m)** | **Meta 5 m (m)** | Log. pixel (m) | Log. 5 m (m) | Inversa pixel (m) | Inversa 5 m (m) | Curva-S pixel (m) | Curva-S 5 m (m) | Cúbica pixel (m) | Cúbica 5 m (m) | C1 potencial (índice) | C3 potencial (índice) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 16,00 | 17,00 | 3,02 | 5,97 | 2,98 | 5,97 | 2,98 | 5,97 | 3,21 | 5,97 | 23,95 | 22,81 |
| 2 | 0,00 | 6,00 | 3,02 | 5,97 | 2,98 | 5,97 | 2,98 | 5,97 | 3,24 | 5,97 | 24,62 | 23,17 |
| 3 | 10,00 | 13,00 | 3,40 | 6,50 | 3,56 | 6,58 | 3,46 | 6,57 | 3,25 | 6,39 | 9,66 | 13,58 |
| 4 | 19,00 | 20,00 | 3,04 | 5,97 | 2,98 | 5,97 | 2,98 | 5,97 | 3,51 | 5,97 | 31,34 | 26,60 |
| 5 | 0,00 | 2,00 | 3,86 | 6,87 | 3,87 | 6,89 | 3,87 | 6,89 | 3,66 | 6,72 | 15,13 | 17,55 |
| 6 | 0,00 | 2,00 | 2,93 | 6,11 | 3,11 | 6,13 | 2,94 | 6,13 | 3,08 | 6,26 | 6,02 | 10,36 |
| 7 | 0,00 | 0,00 | 3,98 | 6,98 | 3,93 | 6,96 | 3,97 | 6,96 | 3,87 | 6,89 | 17,15 | 18,84 |
| 8 | 0,00 | 0,00 | 3,98 | 6,97 | 3,93 | 6,96 | 3,97 | 6,96 | 3,86 | 6,88 | 17,09 | 18,81 |
| 9 | 3,00 | 6,00 | 4,17 | 7,13 | 4,03 | 7,05 | 4,11 | 7,06 | 4,30 | 7,23 | 20,65 | 20,96 |
| 10 | 6,00 | 9,00 | 3,73 | 6,77 | 3,79 | 6,82 | 3,77 | 6,81 | 3,51 | 6,60 | 13,38 | 16,36 |
| 11 | 0,00 | 3,00 | 4,14 | 7,11 | 4,01 | 7,04 | 4,09 | 7,05 | 4,21 | 7,16 | 19,99 | 20,57 |
| 12 | 5,00 | 6,00 | 3,35 | 6,45 | 3,52 | 6,54 | 3,41 | 6,53 | 3,22 | 6,37 | 9,14 | 13,15 |
| 13 | 10,00 | 10,00 | 2,15 | 5,14 | 2,24 | 5,13 | 2,17 | 5,13 | 2,22 | 5,33 | 5,72 | 10,06 |
| 14 | 1,00 | 8,00 | 2,39 | 5,40 | 2,50 | 5,47 | 2,44 | 5,46 | 2,29 | 5,39 | 8,13 | 12,31 |
| 15 | 6,00 | 9,00 | 2,77 | 5,83 | 2,79 | 5,86 | 2,79 | 5,85 | 2,60 | 5,67 | 14,23 | 16,94 |

*Tabela — As colunas de pixel e raio de 5 m correspondem a alvos distintos. Uma diferença em relação ao CHMv2 **não é um erro contra altura medida em campo**. A tabela pertence à **Area1, em Caxias do Sul**, e não à amostra atual de 10 árvores da Candangolândia.*

**Base integral:** [257 árvores e 74 colunas](docs/v3_alturas_publicas/v3_todos_modelos_meta_257_completo.csv).

#### 5.5.2. Evidências individuais das demais famílias — cinco primeiras árvores da Area1

Para mostrar concretamente o motivo da etapa de campo, são reproduzidas abaixo **as cinco primeiras árvores na ordem original do experimento com 257 pontos de Caxias do Sul**, sem escolher exemplos por maior ou menor erro. As previsões das onze famílias foram obtidas **fora do treinamento (OOF), com blocos espaciais de 250 m**, usando como referência o **CHMv2 no pixel exato**; a coluna de **máximo em 5 m** é mostrada apenas para contexto. **Estas árvores não são as 10 árvores CAN da Candangolândia.**

**Tabela 5A — CHMv2 e primeiras seis famílias (m):**

| Árvore da Area1 | CHMv2 pixel | CHMv2 máx. 5 m | Linear | Logarítmica | Inversa | Quadrática | Cúbica | Potencial |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 16,00 | 17,00 | 3,08 | 3,02 | 2,98 | 3,15 | 3,21 | 3,02 |
| 2 | 0,00 | 6,00 | 3,09 | 3,02 | 2,98 | 3,17 | 3,24 | 3,02 |
| 3 | 10,00 | 13,00 | 3,28 | 3,40 | 3,56 | 3,23 | 3,25 | 3,27 |
| 4 | 19,00 | 20,00 | 3,15 | 3,04 | 2,98 | 3,32 | 3,51 | 3,04 |
| 5 | 0,00 | 2,00 | 3,81 | 3,86 | 3,87 | 3,73 | 3,66 | 3,84 |

**Tabela 5B — Mesmas árvores e outras cinco famílias (m):**

| Árvore da Area1 | CHMv2 pixel | CHMv2 máx. 5 m | Composta | Curva-S | Logística | Crescimento | Exponencial |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 16,00 | 17,00 | 3,09 | 2,98 | 3,09 | 3,09 | 3,09 |
| 2 | 0,00 | 6,00 | 3,10 | 2,98 | 3,10 | 3,10 | 3,10 |
| 3 | 10,00 | 13,00 | 3,19 | 3,46 | 3,20 | 3,19 | 3,19 |
| 4 | 19,00 | 20,00 | 3,17 | 2,98 | 3,17 | 3,17 | 3,17 |
| 5 | 0,00 | 2,00 | 3,75 | 3,87 | 3,76 | 3,75 | 3,75 |

**Exemplo interpretativo:** na **árvore 1 da Area1**, o pixel CHMv2 registra **16,00 m**, mas a previsão espacial OOF pela curva-S é **2,98 m** (diferença **13,02 m em relação ao CHMv2**, e **não** à altura real). Na árvore 4, o CHMv2 registra **19,00 m**, enquanto a curva-S retorna **2,98 m**. A concentração das previsões alométricas em uma faixa estreita contrasta com a maior amplitude das alturas-alvo e ajuda a explicar por que a avaliação espacial não mostrou ganho sobre a previsão constante.

A [tabela comparativa de 15 árvores](#sec-5-5) está reproduzida diretamente nesta seção, com colunas OOF para Meta pixel e Meta 5 m, mais índices C1/C3 que **não são alturas calibradas**. Os [257 registros e 74 colunas](docs/v3_alturas_publicas/v3_todos_modelos_meta_257_completo.csv) permitem verificar todas as previsões sem seleção retrospectiva de casos.

**Ponte com a validação de campo:** os resultados mostram a **fragilidade da aproximação alométrica testada** para reproduzir um produto modelado. **Não autorizam dizer que CHMv2 representa melhor a realidade que ETH 2020**, pois ambos precisam ser comparados com uma referência presencial independente. A seção [5.2](#sec-5-2) apresenta a amostra selecionada para testar essa questão.

<a id="sec-5-6"></a>
### 5.6. Proximidade horizontal com postes e linhas aéreas

Na implementação histórica, candidatos selecionados a partir de **Quickshift + K-Means (cluster 3)** receberam índices empíricos C1–C6. O filtro **C3 potencial > 7** foi usado para selecionar candidatos; **não exigia necessariamente** uma previsão “árvore” do Random Forest.

A análise empregou os pontos `postes.gpkg` para examinar distâncias **horizontais** de **1, 3 e 5 m**. São medidas planimétricas (2D) entre geometrias; **não medem distância ao cabo elétrico, folga vertical, nível de tensão ou risco operacional**. Sem geometria dos condutores, alturas individuais confiáveis e critérios técnicos apropriados, a análise é **exploratória**, não um laudo sobre interferência na rede.

A metodologia histórica está preservada no [notebook original](Segmentacao_area_completa.ipynb) e na [descrição dos índices empíricos](docs/allometria.md).

**Aplicação atual na Area1 — máscara de árvores da Proposta 1.** A análise posterior utiliza os **54.520 segmentos previstos como árvore pela Regressão Logística**, o **CHMv2 máximo em 5 m** e a distância mínima 2D da geometria do segmento ao poste cadastrado mais próximo, em CRS métrico. Foram encontrados **1.541 segmentos com máximo >6 m e distância ao poste ≤5 m**. É um cenário exploratório de prioridade de inspeção; os 5 m de proximidade são um critério distinto do raio de 5 m usado para extrair a altura. Os pontos de postes foram verificados e utilizados na Area1; este cruzamento não foi extrapolado às outras três regiões. Sem a geometria tridimensional dos cabos, a combinação de porte e proximidade não comprova interferência elétrica.

<a id="sec-5-6-1"></a>
#### 5.6.1. Area1 — postes e árvores com altura modelada acima de 6 m

O mapa integra a **máscara de árvores da Proposta 1, produzida pela Regressão Logística**, com o **CHMv2 máximo em raio métrico de 5 m** e os pontos de postes cadastrados. São destacados **todos os segmentos previstos como árvore com altura estritamente >6 m**, sem filtro de distância ao poste.

[![Area1 — postes cadastrados em azul-ciano e segmentos previstos como árvores com CHMv2 máximo em 5 m acima de 6 m em vermelho](docs/proposta2_postes_arvores_altas/area1_postes_arvores_acima_6m.webp)](https://drive.google.com/file/d/1-4eF5e2tAkkbG9RmdyRFyVeFQpodTKHs/view)

*Vermelho: segmentos previstos como árvore com altura modelada >6 m. Azul-ciano: pontos de postes. O RGB permanece como fundo de referência; gramíneas, demais alturas, zeros modelados e outras coberturas não recebem destaque temático.*

| Elemento no mapa | Quantidade / critério |
|---|---|
| Segmentos previstos como árvore destacados | **13.987**, com CHMv2 máximo em 5 m **>6 m** |
| Postes dentro do enquadramento retangular da imagem | **7.722 pontos cadastrados** |
| Fonte dos postes no contexto de 100 m | 8.219 pontos; 497 estão fora do enquadramento |
| Intervalo das alturas modeladas destacadas | 7–57 m; valores preservados |
| Área dos segmentos destacados | 108,51555 ha; não equivale a área de copas confirmadas |
| Referência espacial | SIRGAS 2000 / UTM 22S — EPSG:31982 |

**Escopo:** os 13.987 registros são **segmentos**, não indivíduos arbóreos confirmados. O máximo em 5 m pode pertencer a uma copa vizinha. Este mapa mantém todas as árvores previstas >6 m, próximas ou distantes dos postes; portanto, seu total difere da triagem de **1.541 segmentos com H>6 m e distância ao poste ≤5 m**, descrita acima.

**Conectividade elétrica nesta figura:** esta versão mostra somente os postes e a vegetação selecionada. A versão posterior com o traçado aéreo cadastral da ANEEL/RGE está na [seção 5.6.2](#sec-5-6-2). Os mapas não medem distância tridimensional aos cabos nem comprovam risco elétrico.

**Arquivos verificados:**

- [Imagem JPG — 1,47 MB](https://drive.google.com/file/d/1-4eF5e2tAkkbG9RmdyRFyVeFQpodTKHs/view).
- [PDF leve, uma página — 0,94 MB](https://drive.google.com/file/d/1YaTxJml2bUZsWPoBQ37EfinhKtDfHOpJ/view).
- [Pacote de dados e mapas — 28,28 MB](https://drive.google.com/file/d/1DRvaU7tb_LJi5oeB9-sJvPXnp53rumrK/view): GeoPackage com árvores >6 m e postes, GeoTIFF de máscara a 0,5 m, CSVs, RGB de contexto, PNG integral, código e verificações.
- [Metadados da publicação e critérios](docs/proposta2_postes_arvores_altas/metadados_mapa.json).


<a id="sec-5-6-2"></a>
#### 5.6.2. Area1 — rede aérea cadastral ANEEL/RGE, postes e árvores acima de 6 m

Foi obtido e processado o arquivo oficial **RGE_396_2025-12-31_V11_20260821-0032.gdb.zip**, disponibilizado pela ANEEL. A tabela interna `BASE` confirma a distribuidora **396**, o período de **01/01/2025 a 31/12/2025** e `DAT_EXT=01/01/2026`. O ano-base da rede não representa a data de aquisição do RGB ou do CHMv2.

As linhas desta versão são as **geometrias registradas na BDGD**, com os campos de conexão `PN_CON_1` e `PN_CON_2` preservados. O traçado não foi reconstruído ligando postes vizinhos. Foram mantidos os **7.722 pontos de postes do arquivo original**, nas mesmas coordenadas, e os **13.987 segmentos previstos como árvores com CHMv2 máximo em 5 m >6 m**, sem novo treinamento, ajuste de altura ou filtro por distância à rede.

**Comparação das duas versões — Area1 completa:**

| Imagem anterior — postes e árvores >6 m | Imagem atual — rede aérea, postes e árvores >6 m |
|---|---|
| [![Area1 — versão anterior com postes em azul-ciano e segmentos previstos como árvores acima de 6 m em vermelho](docs/proposta2_postes_arvores_altas/area1_postes_arvores_acima_6m.webp)](https://drive.google.com/file/d/1-4eF5e2tAkkbG9RmdyRFyVeFQpodTKHs/view) | [![Area1 — versão atual com rede aérea cadastrada em amarelo, postes em azul-ciano e segmentos previstos como árvores acima de 6 m em vermelho](docs/proposta2_rede_cadastral_area1/area1_rede_aerea_geral.webp)](https://drive.google.com/file/d/1e5oGzV88q4VgVF085OmwU0pgPKjSN9hS/view) |

*As duas versões mantêm os mesmos **13.987 segmentos previstos como árvore com CHMv2 máximo em 5 m >6 m** e os mesmos **7.722 pontos de postes**. A imagem à direita acrescenta os **12.893 trechos aéreos cadastrados na BDGD/ANEEL-RGE, base 31/12/2025**. Clique em cada imagem para abrir sua versão ampliada.*

| Camada cadastral da rede no enquadramento | Trechos aéreos desenhados | Trechos subterrâneos preservados nos dados |
|---|---:|---:|
| SSDBT — baixa tensão | 7.766 | 67 |
| SSDMT — média tensão | 5.051 | 482 |
| SSDAT — alta tensão da distribuição | 76 | 0 |
| **Total** | **12.893** | **549** |

Os tipos foram identificados explicitamente pelo campo `TIP_INST`: `RD_AER_URB` e `LD_AER_AT` para os trechos aéreos, e `RD_SUBT_URB` para os subterrâneos. Os **13.442 registros totais** permanecem no GeoPackage e nos CSVs. As contagens são de trechos cadastrais, não de circuitos ou pares únicos de postes; os 549 subterrâneos não são desenhados como cabos aéreos.

**Compatibilidade entre os cadastros:** **7.427 dos 7.722 postes** possuem o mesmo `COD_ID` no PONNOT de 2025; **295** não têm correspondência por esse identificador. Entre os IDs correspondentes, 7.317 têm diferença de posição de até 0,01 m, 109 apresentam diferença >1 m e 88, >5 m; a mediana é 0 m e o máximo, aproximadamente 33,39 m. As posições originais foram preservadas, inclusive nas divergências. Ausência de correspondência por ID não comprova desaparecimento físico nem ausência de conexão elétrica.

**Limite científico:** esta é uma **representação cadastral horizontal**. A sobreposição não mede altura ou flecha dos condutores, distância tridimensional de segurança, contato com copas ou risco elétrico validado. Os segmentos de vegetação continuam sendo predições e não copas individuais confirmadas; o máximo CHMv2 em 5 m pode captar uma árvore vizinha. Os códigos `SITCONT` foram preservados, sem inferir energização atual.

**Arquivos e proveniência:**

- [Mapa geral em JPG — 1,58 MB](https://drive.google.com/file/d/1e5oGzV88q4VgVF085OmwU0pgPKjSN9hS/view).
- [Detalhe central em JPG — 1,00 MB](https://drive.google.com/file/d/1PFRXvq_uA8cruIUBeM65q0cHdjhUtvnT/view).
- [PDF leve, mapa geral e detalhe — duas páginas, 1,58 MB](https://drive.google.com/file/d/1p63uYzeLaV8XRSD8FA5E5oDj9okWW7fq/view).
- [Pacote de dados e mapas — 39,95 MB](https://drive.google.com/file/d/1hwueZq1BLgUL9jIwJVb0UV4fuo6x6A9G/view): GeoPackages de rede/postes/árvores, tabelas de conexões e compatibilidade, RGB, figuras, código, versões e hashes.
- [Metodologia, resultados e limitações](docs/proposta2_rede_cadastral_area1/metodologia_e_limitacoes.md).
- [Auditoria do recorte, correspondência dos postes e fonte](docs/proposta2_rede_cadastral_area1/metadados_rede_area1.json).
- [Catálogo oficial ANEEL — BDGD](https://dadosabertos.aneel.gov.br/dataset/base-de-dados-geografica-da-distribuidora-bdgd) e [metadados do arquivo RGE utilizado](https://www.arcgis.com/sharing/rest/content/items/19380ec7194a49409c429a149e2c50be?f=pjson).

*Fonte da rede: ANEEL/RGE, BDGD, base 31/12/2025; licença ODbL indicada no catálogo oficial. SHA-256 do ZIP original: `48b86175c59683f5639dd013e1708a2ef64648ede7771bf91302d7d40f000c68`. O arquivo original e os resultados anteriores permanecem preservados.*

<a id="sec-5-6-3"></a>

#### 5.6.3. Area1 — árvores altas próximas à rede aérea

Na Area1, em Caxias do Sul, **2.258 dos 13.987 segmentos classificados como árvore com altura estimada acima de 6 m (16,1%)** ficam a até 3 m da rede aérea cadastrada pela ANEEL/RGE na BDGD de 31/12/2025.

A Regressão Logística da Proposta 1 identificou os segmentos de árvore. Para estimar a altura, usamos o maior valor do Meta/WRI CHMv2 em um raio de **5 m** do ponto representativo de cada segmento. Para avaliar a proximidade, calculamos a menor distância horizontal entre **o polígono do segmento e o traçado aéreo** em SIRGAS 2000 / UTM 22S. Adotamos **3 m** como critério exploratório para selecionar locais de vistoria.

**Como funciona a triagem: duas classificações sucessivas**

**Etapa 1 — Classificação pelo porte.** Para os segmentos previstos como árvore pela Regressão Logística, define-se a altura (H) pelo máximo do CHMv2 em um raio de 5 m do ponto representativo.

| Classe | Altura estimada | Cor |
| --- | --- | --- |
| P1 — Baixo | 0 < H < 3 m | 🟡 Amarelo |
| P2 — Intermediário | 3 ≤ H ≤ 6 m | 🟢 Verde |
| P3 — Alto | H > 6 m | 🔴 Vermelho |

Alturas iguais a zero ou sem dados permanecem sem classe de porte.

**Etapa 2 — Triagem junto à rede aérea.** Somente os segmentos P3 (H > 6 m) entram nesta etapa. Calcula-se a distância horizontal mínima (d) entre o polígono do segmento e o traçado aéreo cadastrado (BDGD/ANEEL/RGE).

| Categoria | Critério | Cor no mapa de triagem |
| --- | --- | --- |
| Interseção em planta | d = 0 m: toca ou cruza o traçado na vista superior | 🔴 Vermelho |
| Proximidade lateral | 0 < d ≤ 3 m | 🟠 Amarelo-alaranjado |
| Fora da triagem | d > 3 m | Não destacado |

As cores da segunda etapa representam proximidade, não porte: um segmento amarelo-alaranjado nesta etapa continua sendo P3. O resultado orienta vistorias e não comprova contato físico ou risco elétrico.

![Esquema validado da triagem espacial de segmentos P3 próximos à rede elétrica, com interseção e proximidade lateral](docs/triagem_rede_eletrica_latex.png)

*Figura — Triagem espacial junto à rede elétrica, conforme a apresentação aprovada: H = 3 m pertence a P2. Os segmentos P3 (H > 6 m) são selecionados por interseção em planta (d = 0 m) ou proximidade lateral (0 < d ≤ 3 m). O raio de 5 m é aplicado ao CHMv2 na estimativa da altura, não na distância até a rede. A triagem orienta vistoria e não comprova folga vertical ou risco elétrico.*

| Classe no mapa | Distância horizontal ao traçado aéreo | Segmentos |
| --- | --- | ---: |
| 🔴 **Interseção em planta** | 0 m. O polígono toca ou cruza o traçado na vista de cima. | 1.533 |
| 🟠 **Proximidade lateral** | Maior que 0 m e até 3 m, inclusive. | 725 |
| **Total selecionado** | **Até 3 m** | **2.258** |

**Mapa atualizado de triagem — somente segmentos de porte alto (CHMv2 >6 m) a até 3 m do traçado aéreo, com postes e linhas cadastradas:**

[![Area1: somente os 2.258 segmentos acima de 6 m e a até 3 m da rede aérea em vermelho, postes cadastrados em azul-ciano e linhas aéreas em amarelo.](docs/proposta2_rede_cadastral_area1/area1_triagem_arvores_rede_3m.webp)](docs/proposta2_rede_cadastral_area1/area1_triagem_arvores_rede_3m.webp)

*Figura — Triagem espacial: 1.533 segmentos intersectam o traçado em planta e 725 ficam a mais de 0 m e até 3 m. A cor vermelha identifica seleção para vistoria, não risco elétrico comprovado.*

<details>
<summary><strong>Ver mapa complementar: interseção em planta (vermelho) e proximidade lateral (laranja)</strong></summary>

[![Area1 com os segmentos em interseção em planta em vermelho e os segmentos em proximidade lateral em laranja.](docs/proposta2_rede_cadastral_area1/area1_intersecao_e_proximidade_lateral.webp)](docs/proposta2_rede_cadastral_area1/area1_intersecao_e_proximidade_lateral.webp)

</details>

Um segmento Quickshift pode representar parte de uma copa ou abranger mais de uma árvore. A sobreposição em planta orienta a vistoria. A confirmação de interferência exige verificar a distância real entre a vegetação e os cabos em campo.

[Mapa anterior com as classes agrupadas](https://drive.google.com/file/d/1XpdzPm0vpz34Yt2jcUs6AHFh573-iS1N/view) · [PDF do mapa com as classes agrupadas](https://drive.google.com/file/d/1GJ6SYUoHKDIGn0jSIsmGM9DHKDlvu3fs/view)

<a id="sec-5-6-4"></a>

#### 5.6.4. Triagem de árvores altas próximas à rede aérea nas quatro regiões

Aplicamos às quatro imagens o critério da [seção 5.6.3](#sec-5-6-3). Entre os segmentos classificados como árvore pela Regressão Logística da Proposta 1, selecionamos aqueles com altura estimada **acima de 6 m pelo CHMv2 máximo em um raio de 5 m** e distância horizontal mínima **de até 3 m** entre o polígono e a rede aérea cadastrada na BDGD ANEEL/RGE de 31/12/2025. Cada segmento entra uma vez por região, mesmo quando está próximo de vários trechos de rede.

| Região | Segmentos acima de 6 m | 🔴 Interseção em planta (0 m) | 🟠 Proximidade lateral (> 0 a 3 m, inclusive) | Selecionados | % dos segmentos acima de 6 m |
| --- | ---: | ---: | ---: | ---: | ---: |
| Area1 — Caxias do Sul | 13.987 | 1.533 | 725 | 2.258 | 16,14% |
| Sagrada Família — Caxias do Sul | 79.444 | 3.063 | 1.595 | 4.658 | 5,86% |
| Lomba Grande — Novo Hamburgo | 168.665 | 1.678 | 1.002 | 2.680 | 1,59% |
| Cristo Rei — São Leopoldo | 145.019 | 3.425 | 1.954 | 5.379 | 3,71% |

[![Mapas de Area1, Sagrada Família, Lomba Grande e Cristo Rei. Vermelho indica segmentos que tocam ou cruzam o traçado em planta. Laranja indica separação horizontal de até 3 m.](docs/proposta2_triagem_quatro_regioes/comparacao_quatro_regioes.jpg)](https://drive.google.com/file/d/1aUutIxEtlKFTcgFidmxOyyBIyFUNsLgF/view?usp=drivesdk)

Cristo Rei apresentou a maior contagem de segmentos selecionados (5.379). A Area1 apresentou a maior proporção entre os segmentos acima de 6 m (16,14%). Como a Area1 e Sagrada Família se sobrepõem parcialmente, uma contagem conjunta exige descontar a área comum. Um segmento pode representar parte de uma copa ou abranger mais de uma árvore. A confirmação de contato físico com os cabos exige vistoria em campo.

[PDF com um mapa por página](https://drive.google.com/file/d/1aUutIxEtlKFTcgFidmxOyyBIyFUNsLgF/view?usp=drivesdk) · [Pacote com mapas individuais, tabelas CSV, camadas para QGIS, metodologia e código](https://drive.google.com/file/d/17d46BmNakxazJprRXxz3YvXSb5PHX4e-/view?usp=drivesdk)

<a id="sec-5-7"></a>
### 5.7. Limitações e situação atual da Proposta 2

**Nova camada cadastral executada na Area1:** o traçado aéreo da BDGD/ANEEL-RGE foi obtido, recortado e sobreposto aos postes e às árvores previstas acima de 6 m ([seção 5.6.2](#sec-5-6-2)). As divergências entre cadastros foram preservadas e quantificadas; a geometria horizontal não resolve as pendências de altura dos cabos, folga tridimensional ou validação de risco.

**O que foi efetivamente feito:** índices geométricos, amostragem de **257** alturas modeladas Meta/WRI, comparação de **onze famílias** com controles, análises históricas de distância a postes e, na **Candangolândia**, organização de **10 árvores**, mapa, coordenadas, previsões CHMv2/ETH 2020, transcrição dos cálculos manuais fornecidos e comparação descritiva pareada. A etapa atual também aplicou o CHMv2 máximo em 5 m às máscaras de árvores da Proposta 1 nas **quatro regiões**, produziu as três classes de porte, mapas comparativos RGB/classificação, tabelas, GeoTIFFs, GeoPackages e verificações; a triagem final mediu a distância à rede aérea nas quatro regiões. A análise de distância aos postes originais foi realizada na Area1.

**O que permanece sem comprovação:** exatidão contra altura real individual de referência instrumental conhecida, delimitação botânica de copas, precisão local geral dos mapas, superioridade alométrica sobre o controle ou risco elétrico. Menor MAE perante os valores manuais fornecidos não demonstra essas propriedades.

**Situação:** o registro manual e sua comparação exploratória já estão disponíveis. O pesquisador identificou o **HeightCzech** como aplicativo utilizado e a **CAN-08** como exemplo ilustrado. A qualificação da referência depende dos registros de aquisição, aparelho/versão, data, distância por árvore, repetibilidade, incerteza e correspondência do indivíduo. A seleção é intencional e o cegamento às previsões não foi demonstrado. As faixas **P1 (<3 m positiva), P2 (3–6 m) e P3 (>6 m)** já estão implementadas nas quatro regiões. Ainda faltam referências de campo nas duas faixas inferiores, revisão das predições de árvores, confirmação da atribuição dos máximos às copas e qualificação da incerteza de altura. As classes representam porte modelado; a análise elétrica permanece exploratória.

<a id="sec-6"></a>
## 6. Discussão geral e contribuições científicas

<a id="sec-6-1"></a>
### 6.1. Principais resultados

- **Proposta 1:** 505 segmentos por recorte e 100 avaliações. F1 da transferência: 0,8503 / 0,7392 / 0,8180 / 0,8012. F1 regional: 0,8503 / 0,7752 / 0,8232 / 0,8565. As referências externas são pseudo-rótulos CHMv2, não rótulos humanos ou de campo. A máscara ESA WorldCover ainda não foi aplicada; alturas zero podem incluir superfícies não vegetadas. A amostragem balanceada não estima a prevalência de classes na imagem inteira.
- **Proposta 2:** na **Candangolândia (DF)**, foram registrados **10 pares CHMv2/ETH 2020 e cálculos manuais informados**. Frente a esses cálculos, o MAE é **1,80 m para CHMv2 original**, **1,60 m para CHMv2 máximo em 5 m** e **2,76 m para ETH 2020**; a interpretação é descritiva e depende da qualificação do método manual e da atribuição do máximo à árvore ([seção 5.2](#sec-5-2)). Na **Area1**, onze famílias alométricas baseadas em área de superpixel não superaram o controle constante ao prever CHMv2 ([seção 5.5](#sec-5-5)). Essas evidências não demonstram risco elétrico. A integração com a Proposta 1 gerou **quatro mapas de porte**, somente nas árvores previstas, com RGB original e classificação lado a lado ([seção 5.3.1](#sec-5-3-1)).

<a id="sec-6-2"></a>
### 6.2. Contribuições e limites

**Contribuições metodológicas:** segmentação em janelas sem reduzir a resolução dos pixels, explicitação da origem e deduplicação das referências, controle espacial na Area1, manutenção de um modelo único congelado no **experimento de transferência**, auditoria de bandas e descrição reproduzível da variabilidade de métricas. A documentação separa **transferência original**, **ablação com treinamento regional** e **explorações históricas**, indicando suas diferentes fontes de referência.

**Limites:** a comparação externa mediu concordância com **pseudo-rótulos CHMv2**, a radiometria das imagens não passou por calibração física comum, a classe binária não abrange todas as coberturas urbanas e o estudo alométrico não possui medidas de altura de campo.

<a id="sec-7"></a>
## 7. Conclusões e trabalhos futuros

A Proposta 1 foi recalculada com 505 segmentos por região, 100 divisões regionais e 100 reamostragens externas. As referências externas são pseudo-rótulos CHMv2, não rótulos humanos ou de campo. A máscara ESA WorldCover ainda não foi aplicada; alturas zero podem incluir superfícies não vegetadas. A amostragem balanceada não estima a prevalência de classes na imagem inteira.

A **Proposta 2** reúne a comparação das previsões CHMv2 e ETH 2020 com **dez cálculos manuais informados na Candangolândia**, além dos testes alométricos históricos da Area1. O **CHMv2 máximo em 5 m** apresentou menor MAE, RMSE e magnitude de viés entre os três protocolos comparados; os valores originais foram preservados. O resultado se restringe à amostra dirigida e à referência manual disponível, com incerteza de atribuição do máximo ao indivíduo, sem validação independente da altura real ou extrapolação para outras regiões. As onze famílias baseadas em superpixel não superaram o controle constante na Area1. Índices de porte e distâncias horizontais a postes não constituem diagnóstico de risco elétrico. A etapa cartográfica aplicou o máximo em 5 m às máscaras de árvores das quatro regiões e documentou P1/P2/P3, zeros e arquivos georreferenciados. A triagem selecionou polígonos de porte alto por interseção ou proximidade lateral até 3 m às linhas cadastradas em cada imagem ([seção 5.6.4](#sec-5-6-4)). A validação das classes de porte ainda requer observações independentes, sobretudo até 6 m.

**Trabalhos futuros pertinentes**, sem alterar os resultados atuais: completar a anotação cega; considerar novas referências independentes de vegetação; documentar calibração radiométrica se houver novos ensaios; **qualificar o método e a incerteza dos cálculos manuais das dez árvores da Candangolândia, complementar referências independentes e validar em campo as três faixas de altura já implementadas**; e, para qualquer análise elétrica operacional, obter a geometria dos cabos e os critérios técnicos aplicáveis.

<a id="sec-8"></a>
## 8. Reprodutibilidade e código-fonte

<a id="sec-8-1"></a>
### 8.1. Organização do repositório

```text
mestrado-arvores-urbanas/
├── README.md
├── README_versao_outubro.md           # documentação histórica preservada
├── data/README.md                     # inventário e acesso aos dados brutos
├── docs/                              # figuras, relatórios e resultados derivados
│   ├── proposta1_f1_macro_30_avaliacoes_500m.svg
│   ├── v3_alometria_caxias.md
│   └── v3_alturas_publicas/           # resultados e figuras da Proposta 2
├── experimentos/
│   ├── validacao_externa_regioes/
│   │   ├── PROPOSTA1_ENCERRAMENTO_EXPERIMENTAL_30_AVALIACOES_500M.md
│   │   ├── README.md
│   │   ├── chmv2_verificacao/
│   │   └── ...                        # scripts de treinamento, aplicação e auditoria
│   └── v3_testar_11_modelos_artigo_meta.py
├── Segmentacao_area_completa.ipynb    # notebook histórico original
├── Segmentacao_area_completa_v2_experimentos.ipynb
└── Alometria_caxias_v3.ipynb
```

Os **ortomosaicos de grande volume e os arquivos privados** da Area1 não estão incluídos como blobs no GitHub. O [inventário técnico dos dados](data/README.md) informa os arquivos necessários e seus caminhos usuais no Google Drive.

<a id="sec-8-2"></a>
### 8.2. Notebooks, scripts e execução

| Artefato | Finalidade | Situação |
|---|---|---|
| [Encerramento histórico da Proposta 1](experimentos/validacao_externa_regioes/PROPOSTA1_ENCERRAMENTO_EXPERIMENTAL_30_AVALIACOES_500M.md) | Registro anterior de 30 + 90 avaliações; não representa a bateria principal de 100 avaliações | **Histórico** |
| [Resumo consolidado 505 segmentos / 100 avaliações](docs/proposta1_505_100/resumo.csv) | F1-macro, DP e AUC-ROC por região, alinhados à apresentação | **Referência atual** |
| [README técnico da validação externa](experimentos/validacao_externa_regioes/README.md) | Histórico das rotinas e da transferência entre regiões | Complementar |
| [Execução integrada das cinco imagens](experimentos/validacao_externa_regioes/proposta1_cinco_areas_colab.ipynb) | Preparação, treinamento e aplicação de múltiplos modelos | **Histórico**, não alterar resultados finais |
| [Auditoria das bandas](experimentos/validacao_externa_regioes/AUDITORIA_BANDAS_JILIN.md) | Proveniência da ordem B, G, R e NIR | Evidência |
| [Verificação dos 600 pontos CHMv2](experimentos/validacao_externa_regioes/chmv2_verificacao/600_pontos_cegos_CHMv2_congelados.csv) | Pontos congelados e identificadores para referência externa | Dados derivados |
| [Validação de Regressão Logística com revisão humana](experimentos/validacao_externa_regioes/validar_logistica_quatro_regioes_500m.py) | **Somente após preenchimento humano** de rótulos cegos; não produz automaticamente os F1 CHMv2 finais | Protocolo independente pendente |
| [Notebook de alometria V3](Alometria_caxias_v3.ipynb) | Índices de superpixel e consulta a alturas modeladas | Proposta 2 |
| [Onze famílias e comparação com controle](experimentos/v3_testar_11_modelos_artigo_meta.py) | Validação espacial das formas alométricas | Proposta 2 |

**Condição de reprodução:** os F1 da bateria histórica de 30 avaliações são derivados de **atributos e referências já extraídos**; o fechamento atual de 100 avaliações está identificado separadamente. A reprodução portátil foi confirmada com um pacote específico de código, geometria, modelo e CSVs congelados, **distribuído separadamente**; o presente repositório não deve ser apresentado como se incluísse automaticamente todo esse pacote ou os ortomosaicos originais. O [relatório de encerramento](experimentos/validacao_externa_regioes/PROPOSTA1_ENCERRAMENTO_EXPERIMENTAL_30_AVALIACOES_500M.md) distingue as etapas efetivamente reproduzidas das que dependem de imagens brutas.

**Segurança e privacidade:** não compartilhar no repositório credenciais do Google Drive/Colab, senhas, tokens, chaves ou dados privados de localização que não foram autorizados à publicação.

<a id="sec-8-3"></a>
### 8.3. Arquivos de resultados e documentação

| Material | Consulta |
|---|---|
| Relatório principal e métricas finais | [Proposta 1 — encerramento experimental](experimentos/validacao_externa_regioes/PROPOSTA1_ENCERRAMENTO_EXPERIMENTAL_30_AVALIACOES_500M.md) |
| **120 valores individuais do experimento histórico de transferência** | [CSV original preservado](docs/proposta1_f1_30_avaliacoes_4_regioes.csv) |
| **240 avaliações da nova ablação regional: 2 configurações × 4 áreas × 30 testes** | [CSV dos F1 individuais](docs/proposta1_ablacao_regional_240_avaliacoes_20261120.csv) |
| **Oito médias, oito desvios-padrão e ganhos associados ao NDVI** | [CSV-resumo da ablação](docs/proposta1_ablacao_regional_resumo_20261120.csv) |
| **Gráfico com médias e desvio-padrão da ablação regional** | [SVG comparativo](docs/proposta1_ablacao_regional_30_avaliacoes_20261120.svg) |
| Estudo dos 257 pontos e CHMv2 | [Alometria V3](docs/v3_alometria_caxias.md) |
| Tabela completa das 257 árvores e modelos | [CSV de 74 colunas](docs/v3_alturas_publicas/v3_todos_modelos_meta_257_completo.csv) |
| Onze famílias, controles e resultados | [Relatório científico de comparação](docs/v3_alturas_publicas/v3_11_familias_meta_relatorio.md) |
| Comparação Meta/WRI × ETH nos mesmos pontos | [Análise dos 139 pares](docs/v3_alturas_publicas/v3_meta_eth_comparacao_257.md) |
| Porte nas quatro regiões e RGB/classificação lado a lado | [Mapas e resultados](#sec-5-3-1) |
| Area1 — postes e árvores com CHMv2 máximo em 5 m >6 m | [Mapa e arquivos](#sec-5-6-1) |
| Area1 — rede aérea cadastral ANEEL/RGE, postes e árvores >6 m | [Mapa geral, detalhe e dados](#sec-5-6-2) |
| Quantidades, áreas e auditorias do porte | [Relatório das quatro regiões](docs/proposta2_porte_quatro_regioes/relatorio_quatro_regioes_porte.md) |
| Documentação histórica integral | [README anterior](README_versao_outubro.md) |
| Histórico de cinco imagens | [README técnico da validação externa](experimentos/validacao_externa_regioes/README.md) |

<a id="sec-9"></a>
## 9. Referências científicas e fontes dos dados

**Fonte da altura modelada:**

- Brandt, J. et al. (2026). *CHMv2: Improvements in Global Canopy Height Mapping using DINOv3*. **Scientific Data**. DOI: [10.1038/s41597-026-07882-0](https://doi.org/10.1038/s41597-026-07882-0).
- Meta / World Resources Institute. *Version 2 High Resolution Canopy Height Maps*. [AWS Registry of Open Data](https://registry.opendata.aws/dataforgood-fb-forestsv2/).
- ETH Zürich. *Global Canopy Height 2020*. [Documentação do conjunto de dados](https://langnico.github.io/globalcanopyheight/). Usado apenas em comparação complementar de duas fontes modeladas.

**Modelagem alométrica e contexto local:**

- Chatziathanasiou, S.; Kitikidou, K.; Milios, E. (2024). *Crown Width–Tree Height Models for Magnolia grandiflora, Prunus cerasifera, and Acer negundo Growing in Cities in Northeastern Greece*. **Land**, 13(10), 1579. DOI: [10.3390/land13101579](https://doi.org/10.3390/land13101579).
- Chatziathanasiou, S.; Kitikidou, K.; Milios, E. (2026). *Correction* ao artigo de 2024. **Land**, 15(3), 473. DOI: [10.3390/land15030473](https://doi.org/10.3390/land15030473).
- Prefeitura de Caxias do Sul. [Plano Diretor de Arborização Urbana — PDAU](https://caxias.rs.gov.br/servicos/meio-ambiente/plano-diretor-de-arborizacao-urbana-pdau). As faixas de porte de espécies são referências bibliográficas, **não rótulos botânicos nem alturas medidas nos 257 pontos**.

**Documentação técnica e fontes primárias do próprio estudo:** [rastreabilidade espectral Jilin-1](experimentos/validacao_externa_regioes/AUDITORIA_BANDAS_JILIN.md), [dados e projeções da Area1](data/README.md), [arquivo de experimentos anteriores](README_versao_outubro.md), [resultados da Proposta 2](docs/v3_alturas_publicas/v3_11_familias_meta_relatorio.md).

<a id="apendice"></a>
## Apêndice — Experimentos anteriores e análises complementares

As abordagens abaixo foram **investigadas e preservadas para rastreabilidade**, mas **não** devem ser confundidas com a escolha final da **Regressão Logística, C=0,1, com 30 avaliações por região**.

| Estudo histórico ou complementar | Onde consultar | Por que não compõe a tabela principal |
|---|---|---|
| Oito classificadores, cinco divisões de 250/500 m | [Validações aninhadas](experimentos/reexecutar_tabelas_aninhadas_v2.py) e [documentação anterior](README_versao_outubro.md) | Modelos e protocolos de avaliação distintos |
| Experimento B — seleção de parâmetros | [Pasta do experimento B](experimentos/validacao_externa_regioes/experimento_B/) | Não demonstrou melhoria consistente no modelo final |
| Experimento C — filtragem das amostras pelo CHMv2 | [Relatório C](experimentos/validacao_externa_regioes/chmv2_verificacao/EXPERIMENTO_C_FILTRAGEM_510_AREA1_RESULTADOS_2026-11-17.md) | Substitui a base original por uma filtrada; não foi adotado |
| Experimento D — limiares e robustez espectral | [Relatório D](experimentos/validacao_externa_regioes/chmv2_verificacao/EXPERIMENTO_D_REGRESSAO_ORIGINAL_LIMIAR_DRIFT_2026-11-17.md) | Ganhos não consistentes na transferência |
| Quickshift global + K-Means + Random Forest | [Notebook histórico](Segmentacao_area_completa.ipynb) | Outra abordagem; acurácia histórica 0,87 em 92 testes não é F1 espacial |
| Segmentação de 119 recortes, 512 e 256 pixels | [Notebook de experimentos](Segmentacao_area_completa_v2_experimentos.ipynb) e [comparação de recortes](docs/comparacao_controlada_segmentacao_512_vs_256.md) | Outra configuração de segmentação |
| Centro de Novo Hamburgo e mapas das cinco imagens | [Relatório das cinco áreas](experimentos/validacao_externa_regioes/RELATORIO_REGRESSAO_LOGISTICA_EXCLUSIVA_5_IMAGENS_2026-11-16.md) | Centro ficou fora do fechamento em quatro regiões |
| Índices C1–C6 e primeiras quinze árvores | [Arquivo das 257 árvores](docs/v3_alturas_publicas/v3_todos_modelos_meta_257_completo.csv) | Índices empíricos e análises detalhadas da Proposta 2 |

<details>
<summary><strong>Expandir a tabela histórica dos oito classificadores</strong></summary>

#### A.1. Comparação histórica dos oito classificadores

**Registro histórico — não é a tabela final:** os F1 abaixo provêm de outra bateria de avaliação, com configurações e ajuste de parâmetros próprios. **Não confundir a regressão logística dessa tabela (0,8666 em 500 m) com a Regressão Logística fixa C=0,1 nas 30 divisões (0,8421).**

A tabela apresenta **exclusivamente a bateria histórica documentada com segmentos derivados dos 812 quadrantes de até 256 × 256 pixels**. São **505 segmentos rotulados únicos**, os três atributos **NDVI + HSV + Canny** e cinco divisões espaciais por escala, com embargo de **25 m entre geometrias**. Os classificadores foram ordenados pela média de seus resultados nas duas escalas, apenas para facilitar a leitura.

| Classificador | F1-macro — blocos de 250 m | F1-macro — blocos de 500 m |
|---|---:|---:|
| Regressão logística | 0,8879 | **0,8666** |
| SVM RBF | 0,8908 | 0,8619 |
| KNN (25/35) | **0,8931** | 0,8481 |
| Extra Trees | 0,8266 | 0,8335 |
| HistGradientBoosting | 0,8325 | 0,8246 |
| Random Forest | 0,8220 | 0,8240 |
| Gaussian Naive Bayes | 0,7986 | 0,7400 |
| Dummy (referência simples) | 0,2980 | 0,2799 |

**Por que o F1-macro muda entre blocos de 250 e 500 m?** Porque o tamanho do bloco altera **quais exemplos ficam no treino e no teste** e, portanto, a dificuldade da avaliação. Esses blocos não alteram o tamanho dos quadrantes Quickshift.

**Como interpretar os resultados?** Valores maiores indicam melhor equilíbrio entre as classes árvore e gramínea nos testes. Cada coluna representa o **F1-macro médio de cinco divisões espaciais**, e não uma acurácia na imagem inteira nem uma estimativa de altura.

**O que descobrimos?** Com blocos de **250 m**, o maior resultado foi do **KNN (25/35): 0,8931**. Com blocos de **500 m**, liderou a **regressão logística: 0,8666**. **Nenhum algoritmo foi o melhor nas duas escalas.**

**Quais resultados podemos comparar diretamente?** Na configuração dos 812 quadrantes, os oito classificadores compartilham a mesma base rotulada, os atributos e as divisões externas **dentro de cada escala**. A comparação de HSV + Canny versus NDVI + HSV + Canny também utiliza esse protocolo supervisionado. Os resultados históricos do Quickshift global e das configurações com 119 recortes **não são comparações diretas**, pois diferem em segmentação, construção dos exemplos e/ou protocolos. [Consultar o histórico integral](README_versao_outubro.md).


</details>

<details>
<summary><strong>Expandir o registro histórico das estratégias de controle de sobreajuste</strong></summary>

#### A.2. Análise histórica de sobreajuste

**Overfitting** (sobreajuste) ocorre quando o modelo aprende particularidades dos dados de treinamento e pode apresentar desempenho inferior em exemplos reservados. Foram adotados os seguintes cuidados:

1. **Deduplicação:** uso de **505 segmentos rotulados únicos** e verificação de separação entre identificadores de treino e teste.
2. **Validação espacial:** blocos de **250 e 500 m**, cinco divisões por escala, com **exclusão geométrica de 25 m** entre exemplos próximos.
3. **Escolha interna dos parâmetros:** comparação de receitas de regularização **moderada e forte** por **três divisões internas dos dados de treinamento**, sem usar os testes externos para escolher parâmetros de cada rodada.
4. **Padronização sem vazamento:** quando necessária, a transformação é ajustada apenas nos exemplos de treinamento, dentro de um pipeline.
5. **Auditoria:** registro dos resultados tanto de treino quanto de teste para verificar a diferença entre eles.

**F1-macro médio de treino e teste de quatro modelos representativos nos 812 quadrantes** (média das dez divisões espaciais, reunindo cinco de 250 m e cinco de 500 m):

| Experimento | Classificador | F1 treino | F1 teste | Diferença |
|---|---|---:|---:|---:|
| **812 quadrantes de 256 px** | Regressão logística | 0,9011 | 0,8773 | +0,0239 |
| **812 quadrantes de 256 px** | SVM RBF | 0,9110 | 0,8764 | +0,0347 |
| **812 quadrantes de 256 px** | Random Forest | 0,8861 | 0,8230 | +0,0630 |
| **812 quadrantes de 256 px** | HistGradientBoosting | 0,8998 | 0,8286 | +0,0712 |

**O que o resultado mostra?** A diferença entre treino e teste ainda é maior em **Random Forest** e **HistGradientBoosting** do que em alguns outros modelos. As medidas de validação e regularização ajudam a **reduzir o risco**, mas **não comprovam ausência total de sobreajuste**.

**Limitação de generalização:** todos os exemplos pertencem à mesma **Area1**. A avaliação mede **generalização espacial interna**; não demonstra desempenho em outra cidade ou imagem independente. Além disso, os conjuntos externos já foram examinados em etapas anteriores da pesquisa, o que limita interpretações retrospectivas de seleção de modelos.




</details>

<details>
<summary><strong>Expandir a tabela histórica das primeiras quinze árvores (Proposta 2)</strong></summary>

#### A.3. Quinze árvores — tabela histórica detalhada

Esta tabela histórica também está apresentada **diretamente na seção 5.5.1 do README**, para consulta sem abrir o apêndice. A tabela apresenta as **15 primeiras árvores na ordem original**, sem selecionar exemplos pelos resultados. As **três primeiras colunas** são a contagem, a **Meta pixel** e a **Meta 5 m**; depois vêm as previsões da **logarítmica, inversa, curva-S e cúbica** em blocos de **250 m** e os índices históricos **C1 potencial e C3 potencial** (as versões `I = a × A^b` do notebook original). As previsões das quatro famílias são **OOF (teste espacial)**; C1 e C3 **não são alturas calibradas em metros** e não representam as variantes lineares.

| Árvore | **Meta pixel (m)** | **Meta 5 m (m)** | Log. pixel (m) | Log. 5 m (m) | Inversa pixel (m) | Inversa 5 m (m) | Curva-S pixel (m) | Curva-S 5 m (m) | Cúbica pixel (m) | Cúbica 5 m (m) | C1 potencial (índice) | C3 potencial (índice) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 16,00 | 17,00 | 3,02 | 5,97 | 2,98 | 5,97 | 2,98 | 5,97 | 3,21 | 5,97 | 23,95 | 22,81 |
| 2 | 0,00 | 6,00 | 3,02 | 5,97 | 2,98 | 5,97 | 2,98 | 5,97 | 3,24 | 5,97 | 24,62 | 23,17 |
| 3 | 10,00 | 13,00 | 3,40 | 6,50 | 3,56 | 6,58 | 3,46 | 6,57 | 3,25 | 6,39 | 9,66 | 13,58 |
| 4 | 19,00 | 20,00 | 3,04 | 5,97 | 2,98 | 5,97 | 2,98 | 5,97 | 3,51 | 5,97 | 31,34 | 26,60 |
| 5 | 0,00 | 2,00 | 3,86 | 6,87 | 3,87 | 6,89 | 3,87 | 6,89 | 3,66 | 6,72 | 15,13 | 17,55 |
| 6 | 0,00 | 2,00 | 2,93 | 6,11 | 3,11 | 6,13 | 2,94 | 6,13 | 3,08 | 6,26 | 6,02 | 10,36 |
| 7 | 0,00 | 0,00 | 3,98 | 6,98 | 3,93 | 6,96 | 3,97 | 6,96 | 3,87 | 6,89 | 17,15 | 18,84 |
| 8 | 0,00 | 0,00 | 3,98 | 6,97 | 3,93 | 6,96 | 3,97 | 6,96 | 3,86 | 6,88 | 17,09 | 18,81 |
| 9 | 3,00 | 6,00 | 4,17 | 7,13 | 4,03 | 7,05 | 4,11 | 7,06 | 4,30 | 7,23 | 20,65 | 20,96 |
| 10 | 6,00 | 9,00 | 3,73 | 6,77 | 3,79 | 6,82 | 3,77 | 6,81 | 3,51 | 6,60 | 13,38 | 16,36 |
| 11 | 0,00 | 3,00 | 4,14 | 7,11 | 4,01 | 7,04 | 4,09 | 7,05 | 4,21 | 7,16 | 19,99 | 20,57 |
| 12 | 5,00 | 6,00 | 3,35 | 6,45 | 3,52 | 6,54 | 3,41 | 6,53 | 3,22 | 6,37 | 9,14 | 13,15 |
| 13 | 10,00 | 10,00 | 2,15 | 5,14 | 2,24 | 5,13 | 2,17 | 5,13 | 2,22 | 5,33 | 5,72 | 10,06 |
| 14 | 1,00 | 8,00 | 2,39 | 5,40 | 2,50 | 5,47 | 2,44 | 5,46 | 2,29 | 5,39 | 8,13 | 12,31 |
| 15 | 6,00 | 9,00 | 2,77 | 5,83 | 2,79 | 5,86 | 2,79 | 5,85 | 2,60 | 5,67 | 14,23 | 16,94 |

**Resultados completos:** A tabela acima apresenta as 15 primeiras árvores. Para consultar os **257 pontos avaliados e os resultados de todos os modelos**, incluindo os testes com blocos espaciais de 250 m e 500 m, acesse a [**tabela completa — 257 pontos e 74 colunas**](docs/v3_alturas_publicas/v3_todos_modelos_meta_257_completo.csv).

Por exemplo, na **árvore 1**, a Meta indica **16 m no pixel e 17 m no raio de 5 m**, enquanto os modelos logarítmico, inverso, curva-S e cúbico retornam valores bastante inferiores nos testes espaciais. Isso mostra que, apesar de terem sido testadas diversas famílias, **os modelos ainda não recuperam de forma confiável a variação individual das alturas modeladas pela Meta**. Os índices **C1 potencial** e **C3 potencial** apresentam valores maiores, mas não equivalem automaticamente a metros de altura real; as variantes lineares existem no notebook original e não são as colunas desta tabela.


</details>

**Arquivos preservados:** os experimentos e códigos originais permanecem no repositório; as tabelas acima são documentação histórica. O gráfico de 30 avaliações e o fluxograma principal representam os **resultados e o escopo atualmente adotados**.

**Situação de publicação:** a versão consolidada está na branch **`main`**. O PR #6 foi mesclado, a branch de desenvolvimento foi encerrada e o **Atlas Urbano público** é publicado pelo GitHub Pages a partir da pasta `docs` da `main`. A Proposta 2 incorpora **dez árvores CAN e comparação HeightCzech/CHMv2/ETH 2020**, além de **quatro mapas de porte com RGB original e classificação lado a lado**. As estimativas históricas e os resultados da Proposta 1 permanecem preservados; a validação independente das três faixas de altura continua pendente.

