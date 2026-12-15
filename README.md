# Projeto de Mestrado — Identificação de Árvores Urbanas e Análise Exploratória de Porte e Proximidade com a Rede Elétrica

**Pesquisador:** Breno Braga Galvão  
**Área de treinamento:** Área 1 — Caxias do Sul (RS)  
**Repositório:** [mestrado-arvores-urbanas](https://github.com/BrenoBragaGalvao/mestrado-arvores-urbanas)  
**Apresentação:** [Apresentação de qualificação — main.tex](https://github.com/BrenoBragaGalvao/3---Apresenta-o---Qualifica-o-Final-Breno-/blob/main/main.tex)

[Como reproduzir a pesquisa](experimentos/validacao_externa_regioes/README.md) · [Inventário por região](docs/grade_256/cobertura.csv) · [Conferência espacial](docs/grade_256/verificacao.json) · [Atlas dos recortes e resultados](docs/grade_256/atlas_grade.pdf)

<a id="resumo"></a>
## Resumo executivo

> **Protocolo TVT — 15/12/2026.** A Área 1 é exclusivamente treinamento. As três regiões externas foram separadas em validação e teste, sem retreinamento. [Resultados consolidados](docs/tvt_256/resultados_consolidados.json) · [Execução regional](https://github.com/BrenoBragaGalvao/mestrado-arvores-urbanas/actions/runs/49640422462).


As quatro imagens Jilin-1 do Rio Grande do Sul deram origem a **5.698 recortes georreferenciados exclusivos** de **256 × 256 pixels**, equivalentes a **128 × 128 m**. O treino usou 500 segmentos rotulados em 221 recortes da Área 1. A validação reuniu 5.235 segmentos em 2.377 recortes e o teste, 5.178 em 2.361 recortes. A separação mínima entre validação e teste é 128 m.

A Área 1 e Sagrada Família compartilham parte do terreno. Reservamos a Área 1 inteira e excluímos de Sagrada Família 813 quadrados que cruzavam essa reserva e outros 27 que estavam a até 25 m. A auditoria encontrou **zero sobreposições entre os recortes aceitos**.

A regressão logística foi selecionada entre oito classificadores pela média regional de F1-macro de validação (0,7939), ajustada exclusivamente na Área 1. No teste completo, as médias regionais foram 0,8076 (F1-macro), 0,8706 (AUC) e 80,81% (acurácia). Os desvios-padrão provêm de 100 reamostragens por recorte. As métricas medem concordância com pseudo-rótulos CHMv2.

| Teste externo | Recortes | Segmentos | F1-macro | DP F1 | AUC-ROC | DP AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Sagrada Família | 399 | 1.726 | 0,8245 | 0,0097 | 0,8897 | 0,0075 |
| Lomba Grande | 1.231 | 1.746 | 0,8167 | 0,0090 | 0,8717 | 0,0082 |
| Cristo Rei | 731 | 1.706 | 0,7817 | 0,0117 | 0,8505 | 0,0107 |

Nas dez árvores medidas na Candangolândia, o CHMv2 máximo em 5 m teve erro absoluto médio de 1,60 m. A proporção dos segmentos de porte alto a até 3 m da rede variou de 1,65% a 16,44%. A triagem orienta a vistoria e precisa de confirmação em campo.

![Fluxograma adotado na apresentação — classificação, altura e rede elétrica](docs/tvt_256/fluxo.svg)

---

## Índice

- [Resumo executivo](#resumo)
- [1. Introdução — Onde a vegetação merece vistoria?](#sec-1)
  - [1.1. Contextualização e problema de pesquisa](#sec-1-1)
  - [1.2. Objetivo geral e objetivos específicos](#sec-1-2)
  - [1.3. As duas propostas e suas contribuições](#sec-1-3)
- [2. Revisão Bibliográfica — Fundamentação do Método](#sec-2)
  - [2.1. Identificação de árvores e gramíneas](#sec-2-1)
  - [2.2. Estimativa de altura e alometria](#sec-2-2)
  - [2.3. Vegetação próxima à rede elétrica](#sec-2-3)
- [3. Metodologia Geral — Pipeline da Pesquisa](#sec-3)
  - [3.1. Fluxograma completo da pesquisa](#sec-3-1)
  - [3.2. Áreas de estudo e imagens Jilin-1](#sec-3-2)
  - [3.3. Amostras e dados auxiliares](#sec-3-3)
- [4. Proposta 1 — Identificação da Vegetação](#sec-4)
  - [4.1. Objetivo da classificação](#sec-4-1)
  - [4.2. Segmentação Quickshift](#sec-4-2)
  - [4.3. Brilho HSV, Canny e NDVI](#sec-4-3)
  - [4.4. Modelo adotado](#sec-4-4)
  - [4.5. Transferência geográfica e reamostragem espacial](#sec-4-5)
  - [4.6. Resultados da transferência geográfica](#sec-4-6)
  - [4.7. F1-macro e AUC-ROC](#sec-4-7)
  - [4.8. Impacto do NDVI e comparação com Qian](#sec-4-8)
  - [4.9. Limitações da transferência](#sec-4-9)
- [5. Proposta 2 — Estimativa de Altura](#sec-5)
  - [5.1. CHMv2: fundamentação científica](#sec-5-1)
  - [5.2. Medições de campo — Candangolândia](#sec-5-2)
  - [5.3. CHMv2 original e máximo em 5 m](#sec-5-3)
  - [5.4. Equações alométricas](#sec-5-4)
  - [5.5. Resultados da avaliação alométrica](#sec-5-5)
- [6. Integração Final — Porte e Proximidade com a Rede Elétrica](#sec-6)
  - [6.1. Classes de porte P1, P2 e P3](#sec-6-1)
  - [6.2. Rede aérea e postes — ANEEL/RGE](#sec-6-2)
  - [6.3. Interseção e proximidade na Área 1](#sec-6-3)
  - [6.4. Resultado da triagem nas quatro regiões](#sec-6-4)
- [7. Conclusões](#sec-7)
- [8. Referências Bibliográficas](#sec-8)

---

<a id="sec-1"></a>
## 1. Introdução — Onde a vegetação merece vistoria?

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

**Proposta 1.** A segmentação Quickshift delimita os objetos da imagem. O treino ocorre na Área 1 e o teste avalia a transferência para três regiões externas.

**Proposta 2:** avaliação do CHMv2 em campo na Candangolândia e adoção do máximo em raio de 5 m para atribuição de porte.

**Integração final:** cruzamento dos segmentos P3 com a geometria da rede elétrica, separando interseção em planta de proximidade lateral.

<a id="sec-2"></a>
## 2. Revisão Bibliográfica — Fundamentação do Método

A revisão bibliográfica reúne as abordagens que fundamentam a distinção da vegetação, a estimativa de altura e a triagem próxima à rede elétrica.

<a id="sec-2-1"></a>
### 2.1. Identificação de árvores e gramíneas

Qian et al. (2020) utilizaram informações de **brilho e bordas** para diferenciar árvores e gramíneas. Nesta pesquisa, avaliamos se a inclusão do **NDVI** acrescenta informação ao brilho HSV e às bordas Canny. A partir dos acertos publicados no estudo, recalculamos o F1-macro de **0,8392 sem TGDI** e **0,8797 com TGDI**, em protocolo diferente do nosso.

<a id="sec-2-2"></a>
### 2.2. Estimativa de altura e alometria

O **CHMv2 da Meta/WRI (2026)** é um modelo de altura da vegetação desenvolvido com DINOv3 e dados LiDAR. Brandt et al. (2026) apresentam sua fundamentação e resultados de avaliação. Chatziathanasiou et al. (2024, correção em 2026) estudaram relações entre largura da copa e altura; aqui, investigamos se equações baseadas na geometria de segmentos conseguiriam reproduzir a altura modelada pelo CHMv2.

<a id="sec-2-3"></a>
### 2.3. Vegetação próxima à rede elétrica

Gazzea et al. (2022) estudaram o monitoramento da vegetação em corredores elétricos a partir de imagens de alta resolução. A integração deste trabalho utiliza segmentos de árvores, alturas CHMv2 e os traçados aéreos cadastrados da **BDGD/ANEEL/RGE**, distinguindo interseção em planta e proximidade lateral.

<a id="sec-3"></a>
## 3. Metodologia Geral — Pipeline da Pesquisa

A pesquisa combina a identificação de árvores e gramíneas com a estimativa de altura e a localização de segmentos altos próximos à rede aérea. A grade de 256 × 256 pixels é a mesma para segmentação, amostragem e reamostragem estatística.

<a id="sec-3-1"></a>
### 3.1. Fluxograma completo da pesquisa

![Metodologia da transferência geográfica e da triagem junto à rede](docs/tvt_256/fluxo.svg)

O modelo recebe os atributos dos segmentos da Área 1. Os testes em Sagrada Família, Lomba Grande e Cristo Rei usam os parâmetros já ajustados. O CHMv2 fornece os pseudo-rótulos externos e a altura para definir o porte. As duas funções exigem cuidado ao interpretar a concordância.

<a id="sec-3-2"></a>
### 3.2. Áreas de estudo e imagens Jilin-1

Área 1 e Sagrada Família ficam em Caxias do Sul. Lomba Grande pertence a Novo Hamburgo e Cristo Rei a São Leopoldo. Cada posição da grade corresponde a um recorte de **1,6384 ha**, em SIRGAS 2000 / UTM 22S. O RGB e o multiespectral alinhado contam uma vez.

| Origem | Linhas RGB | Colunas RGB | Área aceita (ha) |
| --- | ---: | ---: | ---: |
| Área 1 | 7.294 | 6.942 | 1105,92 |
| Sagrada Família | 10.456 | 10.422 | 1336,93 |
| Lomba Grande | 16.409 | 17.423 | 4400,74 |
| Cristo Rei | 10.530 | 10.410 | 2492,01 |

| Região | Recortes aceitos | Dimensão |
| --- | ---: | --- |
| Área 1 | 675 | 256 × 256 |
| Sagrada Família | 816 | 256 × 256 |
| Lomba Grande | 2.686 | 256 × 256 |
| Cristo Rei | 1.521 | 256 × 256 |
| **Total** | **5.698** | |

As contagens das quatro regiões foram reconfirmadas.

| Região | Treinamento | Validação | Teste |
| --- | ---: | ---: | ---: |
| Área 1 | 221 | — | — |
| Sagrada Família | — | 377 | 399 |
| Lomba Grande | — | 1.264 | 1.231 |
| Cristo Rei | — | 736 | 731 |
| Total | 221 | 2.377 | 2.361 |


![Distribuição espacial dos recortes aceitos](docs/tvt_256/grade_tvt.svg)

**Como evitamos contar o mesmo terreno duas vezes**

A origem comum é o canto superior esquerdo do RGB da Área 1. O passo é de 256 pixels nos dois eixos. A proteção inclui a união do retângulo original da Área 1 com o polígono do estudo, mesmo onde faltam rótulos. Um quadrado externo só é elegível se estiver inteiro a mais de 25 m dessa reserva. A regra excluiu de Sagrada Família 813 quadrados por sobreposição e outros 27 pela faixa de proteção. A menor distância observada foi de **112,64 m**.

Os 8.867 candidatos incluem bordas e áreas repetidas entre origens. Cada candidato excluído recebe um único motivo.

| Origem | Borda | Fora da cobertura | Máscara inválida | Sobreposição | Faixa de 25 m |
| --- | ---: | ---: | ---: | ---: | ---: |
| Área 1 | 56 | 80 | 1 | 0 | 0 |
| Sagrada Família | 107 | 0 | 1 | 813 | 27 |
| Lomba Grande | 264 | 63 | 1.472 | 0 | 0 |
| Cristo Rei | 166 | 0 | 119 | 0 | 0 |

As 5.698 células aceitas cobrem 93.356.032 m². A soma das áreas coincide com a união dos polígonos. A figura mostra apenas recortes aceitos; os recortes sem referência ou afastados para separação espacial aparecem em cinza.

[Conferir as dimensões e assinaturas](docs/grade_256/origens.json) · [Consultar as exclusões](docs/grade_256/cobertura.csv) · [Ver a auditoria dos 17.094 GeoTIFFs](docs/grade_256/verificacao.json)

<a id="sec-3-3"></a>
### 3.3. Amostras e dados auxiliares

Dos 510 pontos da Área 1, um ficou na borda incompleta e quatro fora da cobertura integral. Outros cinco repetiram segmentos da mesma classe. Restaram **500 segmentos distintos em 221 recortes**. Os 454 recortes aceitos da Área 1 sem rótulos podem orientar novas anotações.

Em cada região externa, sorteamos 4.000 candidatos sem reposição. Cada recorte contribuiu com um candidato antes da próxima passagem. O máximo do CHMv2 em raio de 5 m definiu os pseudo-rótulos. Altura zero indica gramínea e altura a partir de 5 m indica árvore. Excluímos 431 alturas intermediárias em Sagrada Família, 377 em Lomba Grande e 455 em Cristo Rei.

| Região/conjunto | Recortes | Árvore | Gramínea | Segmentos |
| --- | ---: | ---: | ---: | ---: |
| Área 1 — treino | 221 | 257 | 243 | 500 |
| SF — validação | 377 | 773 | 892 | 1.665 |
| LG — validação | 1.264 | 638 | 1.181 | 1.819 |
| CR — validação | 736 | 1.090 | 661 | 1.751 |
| SF — teste | 399 | 734 | 992 | 1.726 |
| LG — teste | 1.231 | 829 | 917 | 1.746 |
| CR — teste | 731 | 817 | 889 | 1.706 |

[Pontos de origem](docs/grade_256/retencao.csv) · [Seleção externa](docs/grade_256/selecao.csv)

<a id="sec-4"></a>
## 4. Proposta 1 — Identificação da Vegetação

A transferência geográfica é o experimento principal. O treino ocorre exclusivamente na Área 1. A avaliação compara as previsões fixas com referências automáticas das três regiões externas.

<a id="sec-4-1"></a>
### 4.1. Objetivo da classificação

A classificação distingue segmentos de árvore e de gramínea pelos atributos da imagem. A seleção para vistoria usa a altura e a distância à rede em etapas posteriores.

<a id="sec-4-2"></a>
### 4.2. Segmentação Quickshift

Aplicamos o Quickshift uma vez em cada RGB completo de 256 × 256 pixels. Usamos núcleo 3, distância máxima 5, razão 0,04 e semente 42. Os segmentos são polígonos irregulares. Cada um recebe o ID do recorte e um índice local.

![Área 1, linha 22 e coluna 5. RGB, contornos do Quickshift e classificação](docs/grade_256/exemplo.webp)

O exemplo contém 211 segmentos, dos quais 167 foram classificados como árvore. Uma copa pode ocupar vários segmentos. No conjunto das quatro regiões, o processamento gerou **1.179.357 segmentos**.

<a id="sec-4-3"></a>
### 4.3. Brilho HSV, Canny e NDVI

Cada segmento é descrito por **brilho médio (HSV, componente V)**, **bordas Canny calculadas no NIR** e **NDVI médio**. O NDVI é calculado por:

\[
\mathrm{NDVI}=\frac{\mathrm{NIR}-\mathrm{Vermelho}}{\mathrm{NIR}+\mathrm{Vermelho}}
\]

A inclusão de NDVI foi avaliada de forma comparativa, mantendo os mesmos testes espaciais para a configuração sem o índice e a configuração com o índice.

<a id="sec-4-4"></a>
### 4.4. Modelo adotado

Ajustamos o StandardScaler e a regressão logística L2 somente nos 500 segmentos da Área 1. O parâmetro C vale 0,1, o limite é de 3.000 iterações e a semente é 42. Mantivemos os parâmetros fixos nos três testes.

[Parâmetros e coeficientes](docs/grade_256/modelo.json)

<a id="sec-4-5"></a>
### 4.5. Transferência geográfica e reamostragem espacial

O identificador global combina projeção, origem, linha e coluna. Um quadrado tem a mesma chave em qualquer imagem. A prioridade na seleção segue a ordem Área 1, Sagrada Família, Lomba Grande e Cristo Rei. A conferência verifica as assinaturas das imagens e a geometria dos recortes aceitos antes do ajuste.

Em cada conjunto externo, realizamos 100 sorteios com reposição dos IDs de recorte. Todos os segmentos avaliados de cada recorte seguem juntos. O sorteio pode repetir o peso de uma observação e preserva a base original. Os oito classificadores são comparados na validação; no teste, avalia-se apenas o modelo selecionado e sua ablação sem NDVI. A separação foi definida por faixas antes da consulta às métricas.

[Como reproduzir os cálculos](experimentos/validacao_externa_regioes/README.md) · [Ambiente e sementes](docs/grade_256/ambiente.json)

<a id="sec-4-6"></a>
### 4.6. Resultados da transferência geográfica

A regressão logística com os três atributos apresentou o maior F1-macro médio regional na validação (0,7939). As métricas medem concordância com referências automáticas do CHMv2.

| Teste externo | Recortes | Segmentos | F1-macro | DP F1 | AUC-ROC | DP AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Sagrada Família | 399 | 1.726 | 0,8245 | 0,0097 | 0,8897 | 0,0075 |
| Lomba Grande | 1.231 | 1.746 | 0,8167 | 0,0090 | 0,8717 | 0,0082 |
| Cristo Rei | 731 | 1.706 | 0,7817 | 0,0117 | 0,8505 | 0,0107 |

#### Comparação dos oito classificadores

F1-macro dos conjuntos completos de validação, com NDVI.

| Classificador | Sagrada Família | Lomba Grande | Cristo Rei | Média |
| --- | ---: | ---: | ---: | ---: |
| Regressão logística | 0,7537 | 0,8099 | 0,8180 | 0,7939 |
| KNN (35) | 0,6493 | 0,7416 | 0,7039 | 0,6982 |
| Extra Trees | 0,5360 | 0,8103 | 0,6074 | 0,6512 |
| HistGradientBoosting | 0,6093 | 0,5844 | 0,6972 | 0,6303 |
| SVM RBF | 0,4625 | 0,6155 | 0,5030 | 0,5270 |
| Gaussian Naive Bayes | 0,3940 | 0,7812 | 0,3889 | 0,5214 |
| Random Forest | 0,4391 | 0,5258 | 0,4863 | 0,4837 |
| Dummy | 0,3171 | 0,2597 | 0,3837 | 0,3201 |

| Região | VP | FN | FP | VN |
| --- | ---: | ---: | ---: | ---: |
| Sagrada Família | 643 | 91 | 210 | 782 |
| Lomba Grande | 726 | 103 | 217 | 700 |
| Cristo Rei | 698 | 119 | 253 | 636 |

Cada segmento aparece uma vez nas matrizes do teste completo. A divergência mais frequente foi prever árvore quando a referência indicava gramínea.

[Consultar resultados consolidados](docs/tvt_256/resultados_consolidados.json)

<a id="sec-4-7"></a>
### 4.7. F1-macro e AUC-ROC

O F1-macro atribui o mesmo peso às classes árvore e gramínea. A AUC-ROC avalia a ordenação dos escores de árvore em diferentes limiares. As curvas são representadas por pontos amostrados das ROCs reais; as áreas são calculadas com todos os escores do teste.

![Curvas ROC do teste externo](docs/tvt_256/roc_teste.svg)

Indicadores do teste completo com árvore como classe positiva.

| Região | Acurácia | Sensibilidade | Especificidade | Precisão |
| --- | ---: | ---: | ---: | ---: |
| Sagrada Família | 0,8256 | 0,8760 | 0,7883 | 0,7538 |
| Lomba Grande | 0,8167 | 0,8758 | 0,7634 | 0,7699 |
| Cristo Rei | 0,7819 | 0,8543 | 0,7154 | 0,7340 |

<a id="sec-4-8"></a>
### 4.8. Impacto do NDVI e comparação com Qian

A regressão logística com brilho HSV e bordas Canny foi comparada com a configuração que acrescenta o NDVI nos mesmos recortes.

| Região | Sem NDVI | Com NDVI | Variação (p.p.) |
| --- | ---: | ---: | ---: |
| Sagrada Família | 0,8721 | 0,8245 | -4,76 |
| Lomba Grande | 0,8153 | 0,8167 | 0,14 |
| Cristo Rei | 0,8522 | 0,7817 | -7,05 |


A variação foi calculada antes do arredondamento. O ganho apareceu em Lomba Grande. Em Sagrada Família e Cristo Rei, o F1-macro caiu. Qian et al. avaliaram a adição de brilho e bordas a um conjunto que já incluía NDVI. As imagens e as referências também diferem entre os estudos.

<a id="sec-4-9"></a>
### 4.9. Limitações da transferência

Mesmo sem sobreposição, recortes vizinhos podem compartilhar sombras, espécies e condições de aquisição. Uma copa pode atravessar bordas. As quatro regiões de origem continuam sendo quatro contextos geográficos. Os testes externos medem concordância com os extremos de altura do CHMv2. A validação com rótulos humanos externos permanece necessária.

<a id="sec-5"></a>
## 5. Proposta 2 — Estimativa de Altura

Esta proposta avalia **as duas consultas CHMv2** presentes na apresentação nas dez árvores medidas em campo, escolhendo o estimador utilizado para classificar o porte. A análise espacial da rede aparece na **Integração Final**.

<a id="sec-5-1"></a>
### 5.1. CHMv2: fundamentação científica

O **CHMv2**, desenvolvido por **Meta/WRI**, estima a altura da vegetação acima do solo e utiliza DINOv3 e LiDAR no desenvolvimento do modelo. A literatura apresentada na qualificação inclui a comparação entre CHMv1 e CHMv2 e avaliações por referências aéreas e orbitais.

| Indicador publicado | CHMv1 | CHMv2 |
|---|---:|---:|
| MAE (m) | 4,30 | **3,00** |
| R² | 0,53 | **0,86** |
| Viés (m) | 2,60 | **0,00** |

Fonte: **Brandt et al. (2026)**, conforme apresentado nos slides. Esses números se referem à avaliação publicada do produto, não ao erro observado nas dez árvores da Candangolândia.

<a id="sec-5-2"></a>
### 5.2. Medições de campo — Candangolândia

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
### 5.3. CHMv2 original e máximo em 5 m

Consultamos a maior altura válida do CHMv2 em um raio de 5 m de um ponto interno a cada segmento de árvore. Na Área 1, 28.141 dos 51.906 segmentos de árvore receberam porte e 23.765 ficaram sem classe de porte.

![Porte estimado nas quatro regiões. O branco representa áreas excluídas.](docs/grade_256/porte.webp)

<a id="sec-5-4"></a>
### 5.4. Equações alométricas

Em uma análise exploratória anterior, comparamos onze famílias de equações alométricas em 257 pontos de árvore da Área 1. O objetivo era estimar a altura do CHMv2 a partir do diâmetro equivalente do segmento. Um segmento pode representar apenas parte da copa.

<a id="sec-5-5"></a>
### 5.5. Resultados da avaliação alométrica

As onze famílias não produziram ganho consistente sobre o controle constante. Por isso, o mapa de porte utiliza diretamente o máximo do CHMv2 em raio de 5 m. A comparação alométrica é um antecedente da escolha do estimador e fica fora das reamostragens da transferência.

<a id="sec-6"></a>
## 6. Integração Final — Porte e Proximidade com a Rede Elétrica

A máscara de árvores fornecida pela **Regressão Logística** recebe classes de porte por consulta ao **CHMv2 máximo em 5 m**. Somente os segmentos **P3 (H > 6 m)** são considerados na triagem da rede cadastrada. O raio de 5 m é utilizado na estimativa da altura, e não na distância até a rede.

<a id="sec-6-1"></a>
### 6.1. Classes de porte P1, P2 e P3

| Classe | Porte | Altura modelada | Cor no mapa |
|---|---|---|---|
| P1 | Baixo | 0 < H < 3 m | Amarelo |
| P2 | Intermediário | 3 ≤ H ≤ 6 m | Verde |
| P3 | Alto | H > 6 m | Vermelho |

| Região | Árvore | Sem porte | P1 | P2 | P3 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Área 1 | 51.906 | 23.765 | 5.901 | 8.824 | 13.416 |
| Sagrada Família | 96.740 | 21.935 | 4.658 | 10.130 | 60.017 |
| Lomba Grande | 306.652 | 72.467 | 14.743 | 57.993 | 161.449 |
| Cristo Rei | 187.192 | 28.561 | 7.536 | 17.240 | 133.855 |

Apenas alturas positivas recebem classe de porte. O máximo em 5 m pode captar uma copa vizinha. A altura é uma estimativa do produto de dossel.

<a id="sec-6-2"></a>
### 6.2. Rede aérea e postes — ANEEL/RGE

As linhas aéreas de baixa, média e alta tensão vêm da BDGD/ANEEL, distribuidora RGE 396, em 31/12/2025. No retângulo de origem da Área 1, o cadastro anterior contém 7.722 postes. Nas demais regiões, a base de postes é a camada PONNOT. A distância utiliza o traçado da linha.

![Critérios de interseção e proximidade lateral](docs/triagem_rede_eletrica_latex.png)

A triagem considera apenas P3. Uma interseção em planta tem distância zero. A segunda categoria vai de uma distância positiva até 3 m. A consulta de altura usa um raio de 5 m.

<a id="sec-6-3"></a>
### 6.3. Interseção e proximidade na Área 1

No recorte da linha 22 e coluna 5 da Área 1, a distância entre o polígono inteiro e o traçado identificou 32 segmentos P3 com interseção e sete com proximidade lateral.

![Mesma área em RGB e no mapa de proximidade junto à rede](docs/grade_256/rede.webp)

<a id="sec-6-4"></a>
### 6.4. Resultado da triagem nas quatro regiões

| Região | P3 | Interseção | Lateral | Próximos | % dos P3 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Área 1 | 13.416 | 1.501 | 705 | 2.206 | 16,44% |
| Sagrada Família | 60.017 | 1.322 | 779 | 2.101 | 3,50% |
| Lomba Grande | 161.449 | 1.631 | 1.027 | 2.658 | 1,65% |
| Cristo Rei | 133.855 | 3.196 | 1.794 | 4.990 | 3,73% |

![Localização dos segmentos altos selecionados sobre a área analisada](docs/grade_256/triagem.webp)

Cristo Rei concentrou o maior número de segmentos P3 próximos ao traçado. A Área 1 apresentou a maior proporção em relação aos próprios segmentos P3. A extensão dos recortes e a densidade da rede influenciam essas contagens.

Os totais de porte e rede foram recalculados nas quatro regiões, inclusive os 675 recortes e 123.603 segmentos da Área 1. Os valores coincidiram com os anteriores. Os postes são contados por coordenadas distintas dentro da cobertura aceita.

| Região | Postes (coordenadas distintas) | Extensão (km) |
| --- | ---: | ---: |
| Área 1 | 6.972 | 289,96 |
| Sagrada Família | 4.075 | 191,76 |
| Lomba Grande | 2.277 | 109,87 |
| Cristo Rei | 8.365 | 367,82 |

[Consultar os totais recalculados](docs/tvt_256/porte_rede.csv)

<a id="sec-7"></a>
## 7. Conclusões

A regressão logística treinada na Área 1 e selecionada pela validação obteve F1-macro no teste de **0,8245 em Sagrada Família**, **0,8167 em Lomba Grande** e **0,7817 em Cristo Rei**. Em 5.698 recortes exclusivos, a auditoria encontrou zero sobreposições. As métricas externas dependem dos pseudo-rótulos do CHMv2.

Na Candangolândia, o máximo em 5 m apresentou erro absoluto médio de 1,60 m nas dez árvores. A fração de segmentos P3 a até 3 m da rede variou de 1,65% a 16,44%. A vistoria deve verificar a distância vertical entre a copa e os condutores.

<a id="sec-8"></a>
## 8. Referências Bibliográficas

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

