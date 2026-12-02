# Projeto de Mestrado — Identificação de Árvores Urbanas e Análise Exploratória de Porte e Proximidade com a Rede Elétrica

**Pesquisador:** Breno Braga Galvão  
**Área de treinamento:** Área 1 — Caxias do Sul (RS)  
**Repositório:** [mestrado-arvores-urbanas](https://github.com/BrenoBragaGalvao/mestrado-arvores-urbanas)  
**Referência científica para os resultados apresentados:** [Apresentação de qualificação — main.tex](https://github.com/BrenoBragaGalvao/3---Apresenta-o---Qualifica-o-Final-Breno-/blob/main/main.tex)

> **Critério editorial:** este README apresenta somente resultados, métricas e exemplos quantitativos que constam na apresentação de qualificação revisada. Experimentos antigos e tabelas complementares permanecem rastreáveis pelo histórico Git, sem serem confundidos com os resultados da apresentação. O índice abaixo foi preservado.

<a id="resumo"></a>
## Resumo executivo

A pesquisa combina **Proposta 1 — Identificação da Vegetação**, **Proposta 2 — Estimativa de Altura** e **Integração Final — Porte e Proximidade com a Rede Elétrica**. A pergunta prática é: **onde a vegetação merece vistoria junto à rede aérea?** A projeção da copa na imagem não determina a folga real até o condutor.

Na Proposta 1, a classificação de árvores e gramíneas utiliza segmentos Quickshift e os atributos brilho HSV, bordas Canny e NDVI. Oito classificadores foram comparados. O **SVM RBF teve o maior F1-macro interno** da Área 1, mas a **Regressão Logística (C = 0,1)** obteve o melhor resultado nas três regiões externas e foi adotada para a transferência geográfica e os mapas. Na Área 1, com NDVI, seu **F1-macro foi 0,8503**, diante de **0,7811 sem NDVI**.

| Região | F1-macro da Regressão Logística | AUC-ROC | Avaliação |
|---|---:|---:|---|
| Área 1 — Caxias do Sul | **0,8503** | 0,9247 | Interna |
| Sagrada Família | 0,7392 | 0,7742 | Transferência |
| Lomba Grande | 0,8180 | 0,8692 | Transferência |
| Cristo Rei | 0,8012 | 0,8522 | Transferência |

Na Proposta 2, o **CHMv2 máximo em raio de 5 m** apresentou o menor erro na avaliação das **dez árvores** medidas com HeightCzech na Candangolândia: **MAE = 1,60 m**, **RMSE = 1,99 m** e **viés = +0,14 m**. Esse foi o estimador adotado para classificar o porte. O raio de **5 m é usado para estimar altura**, e não para medir a distância até a rede.

Na integração, somente segmentos de **porte alto (P3, H > 6 m)** são selecionados por **interseção em planta (d = 0 m)** ou por **proximidade lateral (0 < d ≤ 3 m)**. **Cristo Rei** apresentou o maior número absoluto de segmentos selecionados (**5.379**); a **Área 1**, a maior proporção de seus P3 (**16,14%**).

**Contribuição final:** a metodologia integrada permite **identificar áreas prioritárias para vistoria**. A triagem cartográfica não comprova contato físico com cabos nem risco elétrico.

![Fluxograma adotado na apresentação — classificação, altura e rede elétrica](docs/fluxograma_svm_505_100.jpg)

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

A imagem de satélite permite observar a vegetação ao longo de uma rede aérea, mas não informa diretamente a distância vertical entre copa e condutor. O estudo organiza a questão em identificação, altura e proximidade cartográfica.

<a id="sec-1-1"></a>
### 1.1. Contextualização e problema de pesquisa

O objetivo operacional é orientar quais trechos merecem uma vistoria. Uma copa pode projetar-se sobre a rede quando vista de cima e ainda estar distante dos cabos. A imagem permite identificar possíveis candidatos à inspeção, sem diagnosticar interferência elétrica.

<a id="sec-1-2"></a>
### 1.2. Objetivo geral e objetivos específicos

**Objetivo geral:** identificar segmentos de vegetação arbórea, estimar seu porte e analisar a proximidade horizontal de segmentos altos com o traçado aéreo cadastrado.

**Etapas:** (i) distinguir árvores de gramíneas; (ii) estimar a altura da vegetação identificada; (iii) localizar os segmentos de porte alto que intersectam ou ficam lateralmente próximos à rede.

<a id="sec-1-3"></a>
### 1.3. As duas propostas e suas contribuições

**Proposta 1:** segmentação Quickshift, descrição espectral e textural, comparação de classificadores e avaliação da transferência geográfica.

**Proposta 2:** avaliação do CHMv2 em campo na Candangolândia e adoção do máximo em raio de 5 m para atribuição de porte.

**Integração final:** cruzamento dos segmentos P3 com a geometria da rede elétrica, separando interseção em planta de proximidade lateral.

<a id="sec-2"></a>
## 2. Áreas de estudo e dados utilizados

O treinamento e as avaliações geográficas utilizam imagens de regiões do Rio Grande do Sul. A medição de alturas em campo foi realizada na Candangolândia (DF), para avaliar separadamente o estimador de altura.

<a id="sec-2-1"></a>
### 2.1. Localização e função das quatro regiões

| Região | Município | Papel | Segmentos de referência | Área (km²) |
|---|---|---|---:|---:|
| Área 1 | Caxias do Sul | Treino/teste | 505 | 12,66 |
| Sagrada Família | Caxias do Sul | Teste externo | 505 | 27,24 |
| Lomba Grande | Novo Hamburgo | Teste externo | 505 | 71,47 |
| Cristo Rei | São Leopoldo | Teste externo | 505 | 27,40 |

Na transferência geográfica, o modelo treinado na Área 1 é aplicado às outras regiões **sem retreinamento**. Área 1 e Sagrada Família possuem sobreposição espacial parcial, que deve ser considerada na interpretação de totais territoriais.

<a id="sec-2-2"></a>
### 2.2. Imagens multiespectrais de quatro bandas (RGB + NIR)

As imagens são do satélite **Jilin-1**, com resolução nominal de **0,50 m** e bandas **azul, verde, vermelho e infravermelho próximo (NIR)**. A segmentação Quickshift é realizada na composição RGB; o NIR também participa do cálculo do NDVI e das bordas.

#### Dimensões dos quatro rasters multiespectrais

A apresentação registra os quantitativos de pixels dos recortes utilizados:

| Região | Pixels (milhões) |
|---|---:|
| Área 1 | 50,63 |
| Sagrada Família | 108,97 |
| Lomba Grande | 285,89 |
| Cristo Rei | 109,62 |

<a id="sec-2-3"></a>
### 2.3. Amostras de árvores e gramíneas

A base supervisionada da Área 1 reúne **505 segmentos únicos**: **257 árvores** e **248 gramíneas**. As regiões externas também utilizam **505 referências por recorte**, na mesma proporção, mas com **pseudo-rótulos do CHMv2**, não validação humana independente.

As referências externas foram selecionadas considerando alturas **até 0,5 m** como gramíneas candidatas e **a partir de 5 m** como árvores candidatas. As alturas intermediárias não entram nessa avaliação de transferência. Não se deve tratar essa concordância com pseudo-rótulos como acurácia confirmada em campo.

<a id="sec-2-4"></a>
### 2.4. Dados auxiliares: CHMv2 e postes

**CHMv2 (Meta/WRI):** altura modelada da vegetação, com resolução espacial de aproximadamente **1 m**; utilizado para referências externas e para a estimativa do porte dos segmentos identificados.

**Rede aérea:** traçados de baixa, média e alta tensão da **Base de Dados Geográfica da Distribuidora (BDGD/ANEEL/RGE)**, ano-base **31/12/2025**. Na Área 1, foram preservados **7.722 postes** do cadastro anterior do projeto. Nos demais recortes, os postes provêm da camada **PONNOT** da BDGD.

[Portal oficial da BDGD — ANEEL](https://dadosabertos.aneel.gov.br/dataset/base-de-dados-geografica-da-distribuidora-bdgd).

<a id="sec-3"></a>
## 3. Visão geral da metodologia

A apresentação separa identificação espectral, consulta de altura e triagem espacial. O modelo de classificação não estima a altura; o CHMv2 não identifica por si só os segmentos previstos como árvore na Proposta 1.

<a id="sec-3-1"></a>
### 3.1. Fluxograma completo da pesquisa

![Pipeline das duas propostas e da integração, conforme a apresentação](docs/fluxograma_svm_505_100.jpg)

**Sequência aplicada:** imagem Jilin-1 → Quickshift → HSV + Canny + NDVI → Regressão Logística → segmentos previstos como árvore → consulta CHMv2 máximo em raio de **5 m** → classes de porte → distância horizontal do polígono P3 ao traçado elétrico.

Oito classificadores foram comparados; a escolha do modelo para os mapas considerou o desempenho na transferência geográfica, e não apenas a melhor avaliação interna da Área 1.

<a id="sec-4"></a>
## 4. Proposta 1 — Identificação de árvores e gramíneas

A Proposta 1 identifica vegetação arbórea em imagens multiespectrais e avalia a generalização do classificador para recortes não utilizados no treinamento.

<a id="sec-4-1"></a>
### 4.1. Objetivo e justificativa da metodologia

Distinguir árvores de gramíneas com atributos extraídos de segmentos Quickshift e verificar se a aplicação em novas regiões mantém concordância com as respectivas referências disponíveis.

<a id="sec-4-2"></a>
### 4.2. Segmentação Quickshift — por que 812 janelas?

O Quickshift organiza pixels de aparência semelhante em segmentos. Na Área 1, a segmentação foi executada em **812 janelas de até 256 × 256 pixels**, para processar a imagem extensa. A unidade utilizada pelo classificador é o **segmento**, e não cada pixel isolado.

<a id="sec-4-3"></a>
### 4.3. Atributos NDVI, brilho HSV e bordas Canny

Cada segmento é descrito por **brilho médio (HSV, componente V)**, **bordas Canny calculadas no NIR** e **NDVI médio**. O NDVI é calculado por:

\[
\mathrm{NDVI}=\frac{\mathrm{NIR}-\mathrm{Vermelho}}{\mathrm{NIR}+\mathrm{Vermelho}}
\]

A inclusão de NDVI foi avaliada de forma comparativa, mantendo os mesmos testes espaciais para a configuração sem o índice e a configuração com o índice.

<a id="sec-4-4"></a>
### 4.4. Regressão Logística e treinamento na Area1

O modelo adotado é **StandardScaler + Regressão Logística**, penalização **L2** e **C = 0,1**. Ele foi ajustado na Área 1 e aplicado aos recortes externos **sem retreinamento**. Embora o SVM RBF tenha liderado a avaliação interna, a Regressão Logística teve o maior F1-macro nas três regiões externas, justificando a escolha para a integração com o CHMv2.

<a id="sec-4-5"></a>
### 4.5. Validação espacial — 100 avaliações

A comparação interna dos classificadores considerou **100 avaliações** em cada escala espacial de **250 m e 500 m**, com e sem NDVI, excluindo segmentos de treino próximos ao teste por um embargo geométrico de **25 m**.

A transferência geográfica é o experimento principal: treino único na Área 1, modelo congelado e **100 reamostragens espaciais** em cada região externa, com blocos de **500 m**, sem retreinamento. O treinamento regional foi mantido como comparação de protocolo.

<a id="sec-4-6"></a>
### 4.6. Resultados nas quatro regiões — treino regional e transferência

A distinção entre **treinamento regional** e **transferência geográfica** é essencial: no primeiro, cada região possui treino/teste próprios; no segundo, o classificador é treinado na Área 1 e avaliado fora dela.

#### 4.6.1. Oito classificadores na Área 1

Valores de **F1-macro médio** apresentados na qualificação, com os mesmos protocolos de comparação:

| Classificador | 250 m — Base | 250 m — + NDVI | 500 m — Base | 500 m — + NDVI |
|---|---:|---:|---:|---:|
| Regressão Logística | 0,7739 | 0,8495 | 0,7811 | 0,8503 |
| SVM RBF | 0,7704 | **0,8563** | 0,7799 | **0,8578** |
| KNN (25/35) | 0,7702 | 0,8448 | 0,7787 | 0,8348 |
| Extra Trees | 0,7489 | 0,7722 | 0,7493 | 0,7743 |
| HistGradientBoosting | 0,7467 | 0,7538 | 0,7529 | 0,7577 |
| Random Forest | 0,7479 | 0,7769 | 0,7543 | 0,7791 |
| Gaussian Naive Bayes | 0,7000 | 0,7075 | 0,7031 | 0,7082 |
| Dummy (maioria) | 0,2984 | 0,2984 | 0,2971 | 0,2971 |

**Base = brilho HSV + Canny.** O SVM RBF liderou nos testes internos com NDVI. O modelo escolhido para os mapas foi a Regressão Logística por seu resultado superior na avaliação externa.

#### 4.6.2. Experimento 1 — treinamento regional

Cada recorte possui treinamento e teste próprios, com **100 avaliações espaciais** na região e **505 segmentos de referência**. Trata-se de um experimento **comparativo**, não da aplicação do modelo congelado em novas regiões. O README mantém a distinção metodológica, sem introduzir uma tabela adicional de resultados regionais que não consta da apresentação.

#### 4.6.3. Experimento 2 — transferência geográfica

**Resultados do modelo adotado: Regressão Logística com HSV + Canny + NDVI.**

| Região | Segmentos | F1-macro médio | DP F1 | AUC-ROC | DP AUC |
|---|---:|---:|---:|---:|---:|
| Área 1 | 505 | **0,8503** | 0,0441 | 0,9247 | 0,0353 |
| Sagrada Família | 505 | 0,7392 | 0,0193 | 0,7742 | 0,0178 |
| Lomba Grande | 505 | 0,8180 | 0,0187 | 0,8692 | 0,0190 |
| Cristo Rei | 505 | 0,8012 | 0,0162 | 0,8522 | 0,0156 |

A Área 1 corresponde à avaliação interna, com retreinamento. Nas demais regiões, os valores resumem reamostragens espaciais das previsões do **modelo congelado**, comparadas com **pseudo-rótulos CHMv2**. Esse protocolo não representa validação visual humana independente.

#### 4.6.4. Oito modelos nas regiões externas — média de 100 reamostragens

F1-macro médio de **100 reamostragens** por recorte externo, exatamente como exibido na apresentação:

| Classificador | Sagrada Família | Lomba Grande | Cristo Rei |
|---|---:|---:|---:|
| **Regressão Logística** | **0,7392** | **0,8180** | **0,8012** |
| Extra Trees | 0,5197 | 0,8081 | 0,5542 |
| HistGradientBoosting | 0,5934 | 0,6626 | 0,6299 |
| KNN (35) | 0,6258 | 0,7734 | 0,6558 |
| Gaussian Naive Bayes | 0,4202 | 0,7284 | 0,3916 |
| SVM RBF | 0,4701 | 0,6640 | 0,4476 |
| Random Forest | 0,4623 | 0,6092 | 0,4093 |
| Dummy (maioria) | 0,3370 | 0,3358 | 0,3369 |

O treinamento foi realizado **somente na Área 1**. Os resultados externos são comparações com referências automáticas CHMv2.

##### Brilho, bordas e NDVI na Área 1

A inclusão do NDVI elevou o F1-macro da Regressão Logística de **0,7811** para **0,8503** na Área 1, um ganho de **6,92 pontos percentuais**. Nas três regiões externas, o impacto foi variável.

<a id="sec-4-7"></a>
### 4.7. Matrizes de confusão e interpretação do F1-macro

O **F1-macro** representa a média do F1 das classes árvore e gramínea, levando em consideração precisão e sensibilidade de ambas. A **curva ROC** representa a relação entre taxa de verdadeiros positivos e taxa de falsos positivos em diferentes limiares. A **AUC-ROC** resume a capacidade de discriminação do classificador.

Matrizes de confusão refletem decisões em um limiar específico. Por isso, F1-macro e AUC-ROC são complementares, mas não equivalentes.

#### Curvas ROC e AUC-ROC — transferência geográfica

As curvas ROC da Regressão Logística foram calculadas nas avaliações apresentadas. A AUC média foi **0,9247** na Área 1, **0,7742** em Sagrada Família, **0,8692** em Lomba Grande e **0,8522** em Cristo Rei. O conjunto externo avalia concordância com pseudo-rótulos, e não acurácia verificada em campo.

<a id="sec-4-8"></a>
### 4.8. Discussão da transferência geográfica

O efeito do NDVI na Regressão Logística não foi uniforme:

| Região | Sem NDVI | Com NDVI |
|---|---:|---:|
| Área 1 | 0,7811 | **0,8503** |
| Sagrada Família | **0,7810** | 0,7392 |
| Lomba Grande | 0,7551 | **0,8180** |
| Cristo Rei | **0,8472** | 0,8012 |

A inclusão do índice melhorou o F1-macro na Área 1 e em Lomba Grande e diminuiu em Sagrada Família e Cristo Rei. Como referência bibliográfica, **Qian et al. (2020)** reportaram **0,8392 sem TGDI** e **0,8797 com TGDI** em seu experimento. Os protocolos são diferentes, e seus números não devem ser tratados como avaliação direta deste modelo.

<a id="sec-4-9"></a>
### 4.9. Reprodutibilidade, limitações e conclusão

O procedimento separa treino e teste espacialmente, congela o modelo antes da transferência e documenta a origem das referências externas. A ausência de validação humana independente nessas regiões permanece uma limitação importante.

**Síntese:** o NDVI melhorou o F1 interno na Área 1; a transferência externa mostrou desempenho variável; a Regressão Logística foi adotada por seu desempenho entre os classificadores testados nas regiões externas.

<a id="sec-5"></a>
## 5. Proposta 2 — Porte das árvores e proximidade com a rede elétrica

A Proposta 2 avalia as alturas estimadas pelo CHMv2 usando medições de campo e aplica a consulta escolhida para classificar o porte dos segmentos identificados na Proposta 1. A proximidade com a rede elétrica compõe a integração final.

<a id="sec-5-1"></a>
### 5.1. Objetivo e fundamentação

O **CHMv2**, desenvolvido por **Meta/WRI**, estima a altura da vegetação acima do solo e utiliza DINOv3 e LiDAR no desenvolvimento do modelo. A literatura apresentada na qualificação inclui a comparação entre CHMv1 e CHMv2 e avaliações por referências aéreas e orbitais.

| Indicador publicado | CHMv1 | CHMv2 |
|---|---:|---:|
| MAE (m) | 4,30 | **3,00** |
| R² | 0,53 | **0,86** |
| Viés (m) | 2,60 | **0,00** |

Fonte: **Brandt et al. (2026)**, conforme apresentado nos slides. Esses números se referem à avaliação publicada do produto, não ao erro observado nas dez árvores da Candangolândia.

<a id="sec-5-2"></a>
### 5.2. Candangolândia (DF) — 10 árvores, cálculos manuais e comparação exploratória

As **dez árvores** foram medidas na Candangolândia (DF) com o aplicativo **HeightCzech**. As alturas de campo variaram de **6,5 m a 22,6 m**. A amostra foi utilizada para comparar a consulta original ao CHMv2 e o máximo do CHMv2 em raio de 5 m.

#### 5.2.1. Tabela e mapa das dez árvores analisadas

| Árvore | Campo (m) | CHMv2 original (m) | CHMv2 máx. 5 m (m) |
|---|---:|---:|---:|
| CAN-01 | 13,0 | 12 | 12 |
| CAN-02 | 22,6 | 22 | 22 |
| CAN-03 | 15,5 | 15 | 15 |
| CAN-04 | 9,0 | 8 | 8 |
| CAN-05 | 14,3 | 15 | 15 |
| CAN-06 | 12,5 | 13 | 15 |
| CAN-07 | 9,5 | 6 | 10 |
| CAN-08 | 10,20 | 4 | 6 |
| CAN-09 | 7,5 | 5 | 10 |
| CAN-10 | 6,5 | 5 | 9 |

Somente **as duas consultas CHMv2** presentes na apresentação são comparadas nesta tabela.

#### 5.2.2. HeightCzech, exemplo da CAN-08 e limites do protocolo

A **CAN-08** teve altura de campo de **10,20 m**, altura CHMv2 original de **4 m** e máximo em raio de 5 m de **6 m**. O máximo local pode recuperar um valor maior ao redor da posição da árvore, mas pode também incorporar o ápice de uma copa vizinha. Todas as árvores dessa amostra tinham alturas de campo superiores a 6 m.

#### 5.2.3. Comparação descritiva com os cálculos manuais informados

| Consulta | MAE (m) | RMSE (m) | Viés (m) | R² |
|---|---:|---:|---:|---:|
| CHMv2 original | 1,80 | 2,50 | −1,56 | 0,6875 |
| **CHMv2 máximo em 5 m** | **1,60** | **1,99** | **+0,14** | **0,8014** |

O **CHMv2 máximo em 5 m** apresentou menor MAE e RMSE e viés mais próximo de zero, sendo adotado para os mapas. A escolha ocorreu com base nas mesmas dez árvores; trata-se de comparação exploratória, não de validação externa independente.

#### Fundamentação científica e avaliação da confiabilidade do CHMv2

O **MAE** é a média do erro absoluto; o **RMSE** dá maior peso aos erros grandes; o **viés** indica superestimação ou subestimação; o **R²** é utilizado como indicador exploratório da qualidade do ajuste. Métricas de altura não devem ser confundidas com F1-macro e AUC-ROC, empregados na classificação.

As avaliações publicadas pela Meta/WRI e as medições de campo no Distrito Federal possuem referências e escalas diferentes.

<a id="sec-5-3"></a>
### 5.3. Estimativas de altura pelo Meta/WRI CHMv2

A Regressão Logística identifica os segmentos previstos como árvore. Para cada um, é consultada a **maior altura CHMv2 em raio de 5 m** a partir de um ponto interno do polígono.

Na **Área 1**, dos **54.520 segmentos previstos como árvore**, **29.475** receberam altura positiva e **25.045** apresentaram máximo igual a zero. O máximo zero **não comprova ausência de árvore**: trata-se de discordância entre a máscara espectral e a camada de altura. Esses segmentos não recebem uma das três classes de porte.

![Área 1 — da classificação de árvores à altura modelada](docs/fluxograma_area1_corpo_para_slide.jpg)

<a id="sec-5-3-1"></a>
#### 5.3.1. Porte nas quatro regiões — integração com a Proposta 1

| Classe | Porte | Altura modelada | Cor no mapa |
|---|---|---|---|
| P1 | Baixo | 0 < H < 3 m | Amarelo |
| P2 | Intermediário | 3 ≤ H ≤ 6 m | Verde |
| P3 | Alto | H > 6 m | Vermelho |

Na Área 1, os segmentos com altura positiva dividiram-se em **6.196 P1**, **9.292 P2** e **13.987 P3**. Os limites das classes correspondem aos utilizados na apresentação. Os segmentos com altura zero são mantidos fora da classificação de porte.

<a id="sec-5-4"></a>
### 5.4. Equações alométricas e modelos avaliados

Foram avaliadas **onze famílias de equações alométricas** na Área 1, com a intenção de reproduzir a altura modelada pelo CHMv2 máximo em 5 m a partir da geometria dos segmentos. As equações não demonstraram desempenho superior ao controle constante no conjunto apresentado.

<a id="sec-5-5"></a>
### 5.5. Resultados e comparações — limitações da estimativa alométrica

O slide de alometria apresenta um exemplo individual: **ponto 0 da Área 1**, com **CHMv2 original = 16,00 m** e **CHMv2 máximo em 5 m = 17,00 m**. As equações testadas estimaram aproximadamente **6,4 m** nesse ponto, sem se aproximarem do máximo CHMv2. O **controle constante = 6,00 m**.

**Decisão do estudo:** não substituir o CHMv2 máximo em 5 m por uma equação alométrica; utilizar diretamente essa consulta de altura para classificar o porte.

#### 5.5.1. Tabela comparativa — primeiras 15 árvores da Area1

Os exemplos individuais históricos não são repetidos neste README, para não incluir resultados ausentes da apresentação. A evidência selecionada para a qualificação é o **ponto 0 da Área 1**, descrito acima. Os detalhes adicionais permanecem no histórico de arquivos do projeto.

#### 5.5.2. Evidências individuais das demais famílias — cinco primeiras árvores da Area1

A apresentação conclui que nenhuma das **onze famílias** superou o controle constante na avaliação considerada. Os detalhamentos de outras árvores e ajustes pertencem aos experimentos complementares, sem alterar o estimador adotado.

<a id="sec-5-6"></a>
### 5.6. Proximidade horizontal com postes e linhas aéreas

A proximidade é calculada entre a geometria do **polígono P3 (H > 6 m)** e o **traçado aéreo da rede elétrica**, em planta. Os segmentos são separados em **interseção (d = 0 m)** e **proximidade lateral (0 < d ≤ 3 m)**. Segmentos com **d > 3 m** ficam fora da seleção.

**O raio de 5 m pertence ao cálculo de altura CHMv2, não ao cálculo da distância à rede.**

![Diagrama de triagem usado na apresentação](docs/triagem_rede_eletrica_latex.png)

<a id="sec-5-6-1"></a>
#### 5.6.1. Area1 — postes e árvores com altura modelada acima de 6 m

Na Área 1 foram preservados **7.722 postes** de um cadastro anterior. O mapa de porte utiliza a máscara da Regressão Logística e a altura CHMv2 máximo em 5 m; a triagem elétrica considera somente segmentos da classe **P3**.

<a id="sec-5-6-2"></a>
#### 5.6.2. Area1 — rede aérea cadastral ANEEL/RGE, postes e árvores acima de 6 m

Os traçados elétricos provêm da **BDGD/ANEEL/RGE**, ano-base **31/12/2025**, abrangendo linhas aéreas de baixa, média e alta tensão. Nos demais recortes, a posição dos postes foi obtida da camada **PONNOT** dessa base.

O cadastro não fornece, nesta análise, a distância vertical real entre a copa e o condutor.

<a id="sec-5-6-3"></a>
#### 5.6.3. Area1 — árvores altas próximas à rede aérea

A apresentação ilustra **duas situações** em um recorte de **58 m × 58 m** da Área 1:

| Caso | Segmento | Altura estimada | Distância à rede | Categoria |
|---|---:|---:|---:|---|
| A | 28377221 | 13 m | 0 m | Interseção em planta |
| B | 28377235 | 11 m | 1,87 m | Proximidade lateral |

As distâncias referem-se à **projeção horizontal**, não à folga vertical.

<a id="sec-5-6-4"></a>
#### 5.6.4. Triagem de árvores altas próximas à rede aérea nas quatro regiões

| Região | Interseção | Proximidade lateral | Total | % dos P3 |
|---|---:|---:|---:|---:|
| Área 1 | 1.533 | 725 | **2.258** | **16,14%** |
| Sagrada Família | 3.063 | 1.595 | **4.658** | 5,86% |
| Lomba Grande | 1.678 | 1.002 | **2.680** | 1,59% |
| Cristo Rei | 3.425 | 1.954 | **5.379** | 3,71% |

**Resultado:** Cristo Rei apresentou o maior número de segmentos altos próximos à rede (**5.379**), enquanto a Área 1 teve a maior proporção (**16,14%**).

**Critério:** foram considerados segmentos com interseção (**d = 0 m**) ou proximidade lateral (**0 < d ≤ 3 m**). O percentual é calculado sobre o **total de segmentos P3 da própria região**. Os dois recortes de Caxias do Sul se sobrepõem parcialmente; seus resultados não devem ser somados diretamente como uma contagem territorial única.

<a id="sec-5-7"></a>
### 5.7. Limitações e situação atual da Proposta 2

O CHMv2 é uma **altura modelada**, sujeita a deslocamentos e discordâncias entre imagens; o máximo em 5 m também pode captar uma copa vizinha. A amostra de Candangolândia não contempla árvores baixas ou intermediárias medidas em campo, que exigem validação adicional. A seleção da rede é planimétrica e não representa medição de contato com condutores.

<a id="sec-6"></a>
## 6. Discussão geral e contribuições científicas

A contribuição integra classificações espectrais, estimativas de altura e dados espaciais da rede, mantendo distintas as evidências que respondem a cada pergunta. As referências de classificação externa, as alturas de campo e a geometria da BDGD não constituem uma única fonte de validação.

<a id="sec-6-1"></a>
### 6.1. Principais resultados

A inclusão do NDVI melhorou o F1-macro na Área 1, mas teve efeito variável na transferência. O **CHMv2 máximo em 5 m** apresentou o menor MAE na amostra de campo e foi adotado. A integração localizou segmentos altos com interseção em planta e proximidade lateral à rede cadastrada.

<a id="sec-6-2"></a>
### 6.2. Contribuições e limites

O produto final aponta **áreas prioritárias para vistoria**. As previsões externas de classificação ainda requerem rótulos humanos independentes, e a estimativa de altura requer amostras de árvores baixas e intermediárias. A triagem da rede não confirma risco elétrico nem a folga vertical.

<a id="sec-7"></a>
## 7. Conclusões e trabalhos futuros

**Proposta 1 — Identificação da vegetação.** A inclusão do NDVI melhorou o F1-macro na Área 1. Na transferência geográfica para três regiões, o desempenho variou, indicando a importância de validações adicionais.

**Proposta 2 — Estimativa de altura.** O CHMv2 máximo em raio de 5 m apresentou o menor erro médio (**MAE = 1,60 m**) na avaliação com dez árvores medidas em campo, sendo adotado para a classificação de porte.

**Integração — Proximidade com a rede elétrica.** A combinação da identificação das árvores, estimativa de porte e localização da rede permitiu identificar segmentos altos (**H > 6 m**) com interseção ou proximidade lateral de até **3 m**.

**Contribuição final:** a metodologia integrada permite identificar **áreas prioritárias para vistoria**.

<a id="sec-8"></a>
## 8. Reprodutibilidade e código-fonte

O repositório mantém os arquivos e as rotinas utilizadas na pesquisa. O README apresenta a síntese correspondente aos slides, enquanto resultados complementares e versões anteriores podem ser consultados diretamente no histórico Git.

<a id="sec-8-1"></a>
### 8.1. Organização do repositório

As pastas de código, dados e documentação estão preservadas no [repositório do mestrado](https://github.com/BrenoBragaGalvao/mestrado-arvores-urbanas). As imagens deste README são as figuras compatíveis com a apresentação revisada.

<a id="sec-8-2"></a>
### 8.2. Notebooks, scripts e execução

A reprodução deve manter separadas a avaliação espacial interna, o treinamento regional e a transferência geográfica sem retreinamento. Na integração, a máscara de árvores é obtida da Regressão Logística e as alturas são consultadas no CHMv2 máximo em raio de 5 m.

<a id="sec-8-3"></a>
### 8.3. Arquivos de resultados e documentação

Os dados e documentos de apoio permanecem versionados no GitHub. Para interpretar métricas, priorize as tabelas e as condições de avaliação reproduzidas neste README e nos slides de qualificação.

[Consultar a apresentação que define os resultados](https://github.com/BrenoBragaGalvao/3---Apresenta-o---Qualifica-o-Final-Breno-/blob/main/main.tex).

<a id="sec-9"></a>
## 9. Referências científicas e fontes dos dados

As referências abaixo acompanham as apresentadas na qualificação:

- **Qian et al. (2020).** *A new index to differentiate tree and grass based on high resolution image and object-based methods*. [DOI](https://doi.org/10.1016/j.ufug.2020.126661).
- **Gazzea et al. (2022).** *Automated Power Lines Vegetation Monitoring Using High-Resolution Satellite Imagery*. [DOI](https://doi.org/10.1109/TPWRD.2021.3059307).
- **Tolan et al. (2024).** *Very high resolution canopy height maps from RGB imagery using self-supervised vision transformer and convolutional decoder trained on aerial lidar*. [DOI](https://doi.org/10.1016/j.rse.2023.113888).
- **Brandt et al. (2026).** *CHMv2: Improvements in Global Canopy Height Mapping using DINOv3*. [DOI](https://doi.org/10.1038/s41597-026-07882-0).
- **Chatziathanasiou et al. (2024).** *Crown Width–Tree Height Models for Magnolia grandiflora, Prunus cerasifera, and Acer negundo Growing in Cities in Northeastern Greece*. [DOI](https://doi.org/10.3390/land13101579).
- **Chatziathanasiou et al. (2026).** Correção do artigo de 2024. [DOI](https://doi.org/10.3390/land15030473).
- **Meta / World Resources Institute.** *Version 2 High Resolution Canopy Height Maps (CHMv2)*. [Dados](https://registry.opendata.aws/dataforgood-fb-forestsv2/).
- **ANEEL / RGE.** *Base de Dados Geográfica da Distribuidora (BDGD)*. [Portal oficial](https://dadosabertos.aneel.gov.br/dataset/base-de-dados-geografica-da-distribuidora-bdgd).
- **HeightCzech.** Aplicativo de medição de altura. [Site oficial](https://iscanforest.fld.czu.cz/heightczech/).

<a id="apendice"></a>
## Apêndice — Experimentos anteriores e análises complementares

Este apêndice preserva a **rastreabilidade**, sem misturar resultados históricos com o conjunto de resultados quantitativos da apresentação revisada. Versões anteriores permanecem acessíveis pelo [histórico do README no GitHub](https://github.com/BrenoBragaGalvao/mestrado-arvores-urbanas/commits/main/README.md).

#### A.1. Comparação histórica dos oito classificadores

Os resultados numéricos usados na qualificação estão na seção de classificação acima. Versões históricas foram retiradas desta síntese para evitar a apresentação de métricas de protocolos diferentes.

#### A.2. Análise histórica de sobreajuste

Os critérios de validação espacial e a separação entre treino e teste estão resumidos na Proposta 1. Esta versão do README não inclui resultados adicionais de experimentos históricos.

#### A.3. Quinze árvores — tabela histórica detalhada

A evidência alométrica apresentada à banca está descrita na Proposta 2. Outras tabelas individuais não foram repetidas, pois não constam da apresentação.

