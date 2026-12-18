# Identificação de Árvores Urbanas e Análise Exploratória de Porte e Proximidade com a Rede Elétrica

Breno Braga Galvão · Universidade de Brasília · Orientação de Díbio Leandro Borges

**Versão de trabalho R256 · Revisão científica em andamento.** Os testes externos têm leituras provisórias de IA. A validação humana externa permanece pendente.

## Índice geral

- [01 Introdução — Onde a vegetação merece vistoria?](#s1)
- [02 Revisão Bibliográfica — Fundamentação do Método](#s2)
- [03 Metodologia Geral — Pipeline da Pesquisa](#s3)
- [04 Proposta 1 — Identificação da Vegetação](#s4)
- [05 Proposta 2 — Estimativa de Altura](#s5)
- [06 Integração Final — Porte e Proximidade com a Rede Elétrica](#s6)
- [07 Conclusões](#s7)
- [08 Referências Bibliográficas](#s8)

<a id="s1"></a>

## 01 Introdução — Onde a vegetação merece vistoria?

Uma copa vista de cima pode cruzar a projeção de um cabo e ainda estar vários metros abaixo dele. A pesquisa identifica onde vale a pena conferir a vegetação em campo. O objetivo é distinguir árvores de gramíneas e combinar a altura do dossel com a distância horizontal à rede aérea.

Nas quatro regiões, 19.116 segmentos atendem aos critérios de triagem. Um segmento é uma parte da imagem. Uma só árvore pode gerar vários segmentos.

<a id="s2"></a>

## 02 Revisão Bibliográfica — Fundamentação do Método

A análise por objetos combina informação espectral e estrutura espacial. A literatura sobre validação espacial mostra por que o teste deve separar terrenos vizinhos. A literatura sobre redes elétricas distingue uma localização para conferência de uma previsão de falha. As fontes usadas nesta revisão estão na seção 08.

<a id="s3"></a>

## 03 Metodologia Geral — Pipeline da Pesquisa

![Da imagem à triagem para vistoria. As duas propostas convergem na análise de porte e distância.](docs/r256/fluxo7.png)

Quatro imagens Jilin-1 cobrem a Área 1 e Sagrada Família, em Caxias do Sul, Lomba Grande, em Novo Hamburgo, e Cristo Rei, em São Leopoldo. A grade comum utiliza apenas recortes completos de 256 × 256 pixels, equivalentes a 128 × 128 m. A Área 1 teve prioridade na interseção com Sagrada Família. Foram removidos 813 recortes por sobreposição e 27 pela faixa de 25 m.

| Região | Grade | Excluídos | Válidos | Segmentos | Candidatos |
| --- | --- | --- | --- | --- | --- |
| Área 1 | 812 | 137 | 675 | 123.603 | 39.369 |
| Sagrada Família | 1.764 | 948 | 816 | 166.315 | 105.593 |
| Lomba Grande | 4.485 | 1.799 | 2.686 | 580.982 | 521.329 |
| Cristo Rei | 1.806 | 285 | 1.521 | 308.457 | 195.144 |
| Total | 8.867 | 3.169 | 5.698 | 1.179.357 | 861.435 |

A união dos 5.698 recortes cobre 93,36 km², sem duplicações. A segmentação Quickshift em RGB produziu 1.179.357 objetos. A máscara espectral selecionou 861.435. Cada segmento herda a partição do seu recorte.

![Experimento 1 multirregional e Experimento 2 de transferência geográfica. O teste comum fica fora do desenvolvimento dos dois modelos.](docs/r256/fluxo14.png)

<a id="s4"></a>

## 04 Proposta 1 — Identificação da Vegetação

### Rotulagem e separação espacial

Dos 510 pontos do pesquisador, 500 representam segmentos únicos válidos. A separação espacial reteve 20 e a máscara excluiu 12. Restaram 468 originais. A IA examinou 1.200 objetos em RGB sem consultar previsões. Sugeriu 713 árvores e 182 gramíneas, indicou 286 dúvidas e rejeitou 19 casos. Novos rótulos humanos confirmados nesta rodada — zero.

| Exp. | Conjunto | Rec. rotulados | Originais | IA | Uso | Pseudo* |
| --- | --- | --- | --- | --- | --- | --- |
| E1 | Treino | 273 | 308 | 235 | 543 | 270 |
| E1 | Validação | 96 | 57 | 132 | 189 | 0 |
| E1 | Teste comum | 148 | 103 | 345 | 448 | 0 |
| E2 | Treino | 166 | 308 | 54 | 362 | 180 |
| E2 | Validação | 37 | 57 | 29 | 86 | 0 |
| E2 | Teste comum | 61 | 103 | 85 | 188 | 0 |
| E2 | Externo | 147 | 0 | 443 | 443 | 0 |

Os pseudorrótulos entram apenas no ensaio auxiliar de treino. A fila de aprendizado ativo para revisão humana inclui outros 119 casos. Os objetos sem referência só contribuem para a inferência.

### Seleção por F1-macro na validação

Comparamos a média de brilho no canal V e a fração de bordas de Canny no infravermelho, com e sem o NDVI como terceiro atributo. A máscara comum usa NDVI médio a partir de 0,2904, NIR acima do verde em 80% dos pixels e excesso de verde positivo em 50%. A comparação mede a contribuição extra do índice para o classificador.

| Classificador | E1 sem | E1 com | E2 sem | E2 com |
| --- | --- | --- | --- | --- |
| Regressão logística | 0,8488 | 0,7738 | 0,8219 | 0,7417 |
| KNN | 0,8493 | 0,8386 | 0,8097 | 0,8219 |
| Extra Trees | 0,8924 | 0,8821 | 0,8473 | 0,8879 |
| HistGradientBoosting | 0,8627 | 0,8458 | 0,8473 | 0,8425 |
| SVM RBF | 0,8493 | 0,8217 | 0,8473 | 0,8311 |
| Gaussian Naive Bayes | 0,8353 | 0,8048 | 0,8516 | 0,8516 |
| Random Forest | 0,8493 | 0,8235 | 0,8345 | 0,8646 |
| Dummy | 0,4538 | 0,4538 | 0,4379 | 0,4379 |

Extra Trees teve a maior média das duas variantes na validação de cada experimento. AUC-ROC e acurácia nas tabelas de teste correspondem à variante com NDVI. Os intervalos usam 1.000 reamostragens de blocos de 2 × 2 recortes.

### Experimento 1 — Treinamento multirregional

| Região | Treino | Validação | Teste | Faixa | Total |
| --- | --- | --- | --- | --- | --- |
| Área 1 | 442 | 78 | 103 | 52 | 675 |
| Sagrada Família | 552 | 121 | 121 | 22 | 816 |
| Lomba Grande | 1.805 | 386 | 395 | 100 | 2.686 |
| Cristo Rei | 1.014 | 195 | 234 | 78 | 1.521 |
| Total | 3.813 | 780 | 853 | 252 | 5.698 |

![Faixas de treino, validação, teste e separação. O afastamento mínimo entre partições de desenvolvimento e teste foi de 128 m.](docs/r256/div.png)

| Região | n | F1 sem | F1 com | Δ pp | AUC-ROC | Acurácia |
| --- | --- | --- | --- | --- | --- | --- |
| Área 1 | 188 | 0,7660 | 0,7922 | 2,62 | 0,8942 | 0,8298 |
| Sagrada Família | 84 | 0,8586 | 0,8232 | -3,54 | 0,9594 | 0,8810 |
| Lomba Grande | 105 | 0,9533 | 0,9542 | 0,09 | 0,9979 | 0,9619 |
| Cristo Rei | 71 | 0,6658 | 0,6183 | -4,75 | 0,8594 | 0,8310 |
| Total | 448 | 0,8242 | 0,8274 | 0,32 | 0,9404 | 0,8705 |

| Região | Teste | Com leitura | Duas classes | A / G | IC 95% do F1 |
| --- | --- | --- | --- | --- | --- |
| Área 1 | 103 | 61 | 16 | 131 / 57 | 0,726 a 0,848 |
| Sagrada Família | 121 | 30 | 5 | 69 / 15 | 0,702 a 0,914 |
| Lomba Grande | 395 | 30 | 12 | 73 / 32 | 0,881 a 1,000 |
| Cristo Rei | 234 | 27 | 2 | 64 / 7 | 0,467 a 0,710 |
| Total | 853 | 148 | 35 | 337 / 111 | 0,784 a 0,865 |

No teste de 448 objetos, o F1-macro passou de 0,8242 para 0,8274. O contraste de 0,32 ponto percentual tem intervalo de −2,04 a 2,45. A queda em Cristo Rei merece investigação, pois há apenas sete gramíneas no teste.

![Matrizes de confusão por região no E1 com NDVI.](docs/r256/matE11.png)

### Experimento 2 — Transferência geográfica

O desenvolvimento ficou restrito à Área 1. Dos 675 recortes válidos, 442 foram para treino, 78 para validação, 103 para teste e 52 para separação. Entre os 623 alocados, 264 têm referência utilizada. A base da Área 1 reúne 468 referências originais e 168 leituras provisórias. O teste interno de referência usa apenas os 103 segmentos do pesquisador, em 45 recortes.

| Treino do E2 | n treino | Sem NDVI | Com NDVI | Variação (pp) |
| --- | --- | --- | --- | --- |
| Originais | 308 | 0,8121 | 0,8215 | 0,94 |
| Originais e IA | 362 | 0,7818 | 0,8403 | 5,85 |
| Com pseudo | 542 | 0,8121 | 0,8392 | 2,71 |

No teste do pesquisador, o F1-macro do modelo ampliado passou de 0,7818 para 0,8403, com AUC-ROC de 0,9462. A variação com NDVI foi de 5,85 pontos percentuais, com intervalo de 1,03 a 11,41. O ganho de 1,89 ponto pela ampliação do treino tem intervalo de −2,88 a 6,90. O efeito da ampliação continua incerto.

### Cobertura externa e impacto do NDVI

O modelo congelado foi aplicado aos 5.023 recortes das demais regiões. Na próxima tabela, a Área 1 agrega originais e IA. As três regiões externas têm somente leituras de IA. Os valores externos medem concordância provisória. O desempenho frente a referências humanas externas é não estimável.

| Região | n | F1 sem | F1 com | Δ pp | AUC-ROC | Acurácia |
| --- | --- | --- | --- | --- | --- | --- |
| Área 1 | 188 | 0,7989 | 0,8255 | 2,65 | 0,9354 | 0,8511 |
| Sagrada Família | 142 | 0,8134 | 0,8588 | 4,53 | 0,9735 | 0,9155 |
| Lomba Grande | 170 | 0,8758 | 0,9452 | 6,93 | 0,9906 | 0,9529 |
| Cristo Rei | 131 | 0,7011 | 0,7519 | 5,08 | 0,9098 | 0,9237 |
| Externas | 443 | 0,8313 | 0,8954 | 6,41 | 0,9726 | 0,9323 |

| Região | Teste | Com leitura | Duas classes | A / G | IC 95% do F1 |
| --- | --- | --- | --- | --- | --- |
| Área 1 | 103 | 61 | 16 | 131 / 57 | 0,754 a 0,883 |
| Sagrada Família | 816 | 50 | 9 | 120 / 22 | 0,770 a 0,918 |
| Lomba Grande | 2.686 | 50 | 22 | 114 / 56 | 0,895 a 0,985 |
| Cristo Rei | 1.521 | 47 | 3 | 122 / 9 | 0,611 a 0,858 |
| Externas | 5.023 | 147 | 34 | 356 / 87 | 0,855 a 0,929 |

| Região | F1 sem | F1 com | Δ pp | IC 95% de Δ | Δ vs. Área 1 |
| --- | --- | --- | --- | --- | --- |
| Área 1 | 0,7989 | 0,8255 | 2,65 | -1,97 a 8,26 | 0,00 |
| Sagrada Família | 0,8134 | 0,8588 | 4,53 | -0,92 a 11,07 | 3,33 |
| Lomba Grande | 0,8758 | 0,9452 | 6,93 | 1,00 a 14,92 | 11,97 |
| Cristo Rei | 0,7011 | 0,7519 | 5,08 | 1,03 a 10,86 | -7,36 |
| Externas | 0,8313 | 0,8954 | 6,41 | 2,63 a 11,59 | 7,00 |

Os 443 objetos externos incluem 356 árvores e 87 gramíneas. A concordância agregada passou de 0,8313 para 0,8954. Entre os 147 recortes com leitura binária, 34 têm as duas classes e 113 têm uma só. Os outros 4.876 estão sem leitura binária. O F1-macro local e a AUC exigem duas classes.

![Recortes com e sem leitura disponível no E2.](docs/r256/coberturaE2.png)

![F1-macro local onde as duas classes estão presentes.](docs/r256/localE2.png)

![Matrizes do E2 com NDVI. As regiões externas contam com leituras provisórias.](docs/r256/matE21.png)

### Comparação pareada no teste comum

| Teste compartilhado | n | E1 | E2 | Δ pp | IC 95% de Δ |
| --- | --- | --- | --- | --- | --- |
| Área 1 | 188 | 0,7922 | 0,8255 | -3,33 | -6,92 a 1,22 |
| Sagrada Família | 84 | 0,8232 | 0,8440 | -2,08 | -7,54 a 3,33 |
| Lomba Grande | 105 | 0,9542 | 0,9660 | -1,18 | -4,60 a 0,00 |
| Cristo Rei | 71 | 0,6183 | 0,7661 | -14,78 | -28,20 a -2,48 |
| Externas | 260 | 0,8558 | 0,8952 | -3,95 | -7,01 a -1,06 |
| Total | 448 | 0,8274 | 0,8637 | -3,63 | -5,93 a -1,17 |

Nos 260 segmentos externos compartilhados, o E1 teve 0,8558 e o E2 teve 0,8952 com NDVI. A diferença foi de −3,95 pontos percentuais. O resultado depende da fonte de leitura e da configuração escolhida em cada validação.

| Região | Árvores | Gramíneas | Fora | Incertos | Árvores (ha) |
| --- | --- | --- | --- | --- | --- |
| Área 1 | 31.599 | 7.770 | 84.234 | 6.761 | 260,15 |
| Sagrada Família | 87.508 | 18.085 | 60.722 | 12.779 | 630,45 |
| Lomba Grande | 352.672 | 168.657 | 59.653 | 123.008 | 2604,29 |
| Cristo Rei | 171.623 | 23.521 | 113.313 | 22.055 | 1256,92 |
| Total | 643.402 | 218.033 | 317.922 | 164.603 | 4751,80 |

![Proporção de área classificada como árvore pelo E2 com NDVI.](docs/r256/arvores.png)

![Os 164.603 objetos com escore de 0,40 a 0,60 estão incluídos nas classes previstas.](docs/r256/incertos.png)

<a id="s5"></a>

## 05 Proposta 2 — Estimativa de Altura

Comparamos dez árvores medidas com HeightCzech na Candangolândia, DF. O máximo do CHMv2 a 5 m teve MAE de 1,60 m, RMSE de 1,99 m e viés de +0,14 m. O menor MAE nessa amostra foi 1,30 m a 2 m. Mantivemos o raio de 5 m definido no protocolo.

| Estimativa | MAE (m) | RMSE (m) | Viés (m) |
| --- | --- | --- | --- |
| CHMv2 original | 1,80 | 2,50 | -1,56 |
| ETH 2020 | 2,76 | 3,32 | -1,26 |
| Centro | 2,06 | 2,69 | -1,96 |
| Raio de 1 m | 1,56 | 2,37 | -1,46 |
| Raio de 2 m | 1,30 | 1,87 | -0,66 |
| Raio de 3 m | 1,40 | 1,78 | -0,16 |
| Raio de 4 m | 1,50 | 1,89 | 0,04 |
| Raio de 5 m | 1,60 | 1,99 | 0,14 |

![Erros em relação às medições no Distrito Federal.](docs/r256/campo.png)

A análise alométrica histórica avaliou 11 famílias de equações em 257 pontos. O alvo era o próprio CHMv2 a 5 m. Os resultados não justificaram substituir esse produto. A amostra de campo do DF limita a extrapolação ao Rio Grande do Sul.

<a id="s6"></a>

## 06 Integração Final — Porte e Proximidade com a Rede Elétrica

| Região | Zero | Abaixo de 2 m | 2 a 6 m | Acima de 6 m |
| --- | --- | --- | --- | --- |
| Área 1 | 8.298 | 1.930 | 8.825 | 12.546 |
| Sagrada Família | 12.188 | 2.171 | 12.238 | 60.911 |
| Lomba Grande | 111.352 | 7.997 | 69.211 | 164.112 |
| Cristo Rei | 14.411 | 3.167 | 19.499 | 134.546 |
| Total | 146.249 | 15.265 | 109.773 | 372.115 |

Dos 643.402 segmentos previstos como árvore, 481.888 atingiram pelo menos 2 m. Calculamos a distância mínima em planta entre o polígono e a linha aérea da BDGD ANEEL/RGE de 31/12/2025. A interseção tem distância zero. A faixa lateral vai de mais de zero até 3 m.

| Região | 2 a 6 m | Acima de 6 m | Interseção | Lateral | Total |
| --- | --- | --- | --- | --- | --- |
| Área 1 | 1.848 | 1.707 | 2.393 | 1.162 | 3.555 |
| Sagrada Família | 1.730 | 2.036 | 2.440 | 1.326 | 3.766 |
| Lomba Grande | 1.859 | 2.539 | 2.778 | 1.620 | 4.398 |
| Cristo Rei | 3.066 | 4.331 | 4.654 | 2.743 | 7.397 |
| Total | 8.503 | 10.613 | 12.265 | 6.851 | 19.116 |

![Segmentos a até 3 m da projeção da rede por recorte.](docs/r256/rede.png)

São 12.265 interseções em planta e 6.851 indicações laterais. Do total, 8.503 têm de 2 a 6 m e 10.613 ultrapassam 6 m. Essa triagem exige vistoria para verificar a posição dos condutores e a vegetação.

<a id="s7"></a>

## 07 Conclusões

### Originalidade e contribuições da pesquisa

A pesquisa adaptou a grade e a vinculação das referências para comparar dois desenhos no mesmo teste. A evidência empírica reúne o efeito pareado do NDVI e o resultado incerto da ampliação do treino. A aplicação liga cada indicação de vistoria ao segmento de origem. As técnicas usadas são conhecidas. A revisão dirigida não estabelece pioneirismo.

### Limitações e próximos passos

A dependência espacial residual, as omissões da máscara, a escassez de gramíneas e a ausência de revisão humana externa limitam a transferência. O máximo de altura pode vir de uma copa vizinha. É preciso revisar as classes às cegas e conferir a geometria no campo. A análise não determina risco, contato ou necessidade de poda.

### Documentos e reprodutibilidade

O artigo IEEE, a dissertação da UnB e a defesa com oito seções estão em revisão. As imagens originais e coordenadas ficam no acervo de pesquisa. A IA auxiliou na programação, leitura visual provisória, redação e conferência. A revisão científica e as autorizações de distribuição cabem aos autores.

[Repositório da pesquisa](https://github.com/BrenoBragaGalvao/mestrado-arvores-urbanas)

[Código, protocolo e tabelas da revisão R256](https://github.com/BrenoBragaGalvao/mestrado-arvores-urbanas/tree/estudo/experimentos-256-revisao/r256)

[regional.csv](docs/r256/regional.csv)

[contrastes.csv](docs/r256/contrastes.csv)

[validacao.csv](docs/r256/validacao.csv)

[conjuntos.csv](docs/r256/conjuntos.csv)

<a id="s8"></a>

## 08 Referências Bibliográficas

Revisão dirigida sobre classificação de vegetação, validação espacial, aprendizado ativo, altura e distribuição elétrica. Os links DOI remetem às publicações.

[David R. Roberts et al. (2017). Cross‐validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure](https://doi.org/10.1111/ecog.02881)

[Andrea Vedaldi et al. (2008). Quick Shift and Kernel Methods for Mode Seeking](https://doi.org/10.1007/978-3-540-88693-8_52)

[Compton J. Tucker (1979). Red and photographic infrared linear combinations for monitoring vegetation](https://doi.org/10.1016/0034-4257(79)90013-0)

[Pierre Sicard et al. (2023). Object-based classification of urban plant species from very high-resolution satellite imagery](https://doi.org/10.1016/j.ufug.2023.127866)

[Jason Parent et al. (2026). Modeling tree-related risk to infrastructure using LiDAR: a case study for an electric distribution system](https://doi.org/10.1016/j.rsase.2026.101928)

[Nico Lang et al. (2023). A high-resolution canopy height model of the Earth](https://doi.org/10.1038/s41559-023-02206-6)

[Aaron E. Maxwell et al. (2018). Implementation of machine-learning classification in remote sensing: an applied review](https://doi.org/10.1080/01431161.2018.1433343)

[Styliani Chatziathanasiou et al. (2024). Crown Width–Tree Height Models for Magnolia grandiflora, Prunus cerasifera, and Acer negundo Growing in Cities in Northeastern Greece](https://doi.org/10.3390/land13101579)

[Styliani Chatziathanasiou et al. (2026). Correction: Chatziathanasiou et al. Crown Width–Tree Height Models for Magnolia grandiflora, Prunus cerasifera, and Acer negundo Growing in Cities in Northeastern Greece. Land 2024, 13, 1579](https://doi.org/10.3390/land15030473)

[N. Rodrigues et al. (2026). GIS-driven computer vision to improve power distribution monitoring using satellite images](https://doi.org/10.1016/j.epsr.2026.112931)

[Pierre Geurts et al. (2006). Extremely randomized trees](https://doi.org/10.1007/s10994-006-6226-1)

[John Canny (1986). A Computational Approach to Edge Detection](https://doi.org/10.1109/tpami.1986.4767851)

[T. Blaschke (2010). Object based image analysis for remote sensing](https://doi.org/10.1016/j.isprsjprs.2009.06.004)

[Leo Breiman (2001). Random Forests](https://doi.org/10.1023/a:1010933404324)

[Corinna Cortes et al. (1995). Support-vector networks](https://doi.org/10.1007/bf00994018)

[Yuguo Qian et al. (2020). A new index to differentiate tree and grass based on high resolution image and object-based methods](https://doi.org/10.1016/j.ufug.2020.126661)

[Devis Tuia et al. (2011). A Survey of Active Learning Algorithms for Supervised Remote Sensing Image Classification](https://doi.org/10.1109/JSTSP.2011.2139193)

[Pierre Ploton et al. (2020). Spatial validation reveals poor predictive performance of large-scale ecological mapping models](https://doi.org/10.1038/s41467-020-18321-y)

[Meta e WRI — CHMv2, Source Cooperative](https://source.coop/tge-labs/meta-chm-v2)

[ANEEL — BDGD, RGE, 31/12/2025](https://www.arcgis.com/home/item.html?id=19380ec7194a49409c429a149e2c50be)
