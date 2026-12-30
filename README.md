# Identificação de Árvores Urbanas e Análise Exploratória de Porte e Proximidade com a Rede Elétrica

**Breno Braga Galvão** · Mestrado em Informática · Universidade de Brasília · 2026  
Orientação de Díbio Leandro Borges

[Defesa · 60 slides](docs/arquivos/defesa.pdf) · [Dissertação](docs/arquivos/dissertacao.pdf) · [Artigo IEEE](docs/arquivos/artigo.pdf) · [Site e mapas](https://brenobragagalvao.github.io/mestrado-arvores-urbanas/) · [Atlas](docs/arquivos/atlas.pdf) · [Roteiro](docs/arquivos/roteiro.pdf) · [18 arquivos de origem](codigos/INSUMOS.md) · [Códigos](#códigos-da-pesquisa)

## Onde priorizar a vistoria?

A triagem identificou **11.664 segmentos prioritários** em quatro regiões do Rio Grande do Sul. O método seleciona segmentos classificados como árvore, com altura estimada acima de 6 m e distância horizontal de até 3 m da rede aérea. A linha toca ou cruza 7.374 segmentos no mapa. Os outros 4.290 estão na faixa lateral e representam **36,8%** dos prioritários.

Uma copa pode ocupar vários segmentos. Antes de intervir, a equipe deve conferir seus limites, identificar os segmentos de cada árvore e medir em campo a distância real entre a copa e os cabos.

| Região | Recortes | Acima de 6 m | Interseção | Faixa lateral | Prioritários | % entre os acima de 6 m |
|---|---:|---:|---:|---:|---:|---:|
| Área 1 | 675 | 12.737 | 1.194 | 582 | 1.776 | 13,94% |
| Sagrada Família | 816 | 61.134 | 1.320 | 780 | 2.100 | 3,44% |
| Lomba Grande | 2.686 | 164.148 | 2.042 | 1.277 | 3.319 | 2,02% |
| Cristo Rei | 1.521 | 134.948 | 2.818 | 1.651 | 4.469 | 3,31% |
| **Total** | **5.698** | **372.967** | **7.374** | **4.290** | **11.664** | **3,13%** |

Cristo Rei concentra mais indicações. A Área 1 apresenta a maior proporção. [Mapas e contagens por região](docs/arquivos/defesa.pdf#page=38) · [Critérios e exemplos](docs/arquivos/auditoria.pdf)

### Como ler os mosaicos de vistoria?

Em vermelho, a linha toca ou cruza o segmento no mapa. Em laranja, o segmento fica ao lado da linha, a até 3 m. As duas cores indicam altura estimada acima de 6 m. Os contornos em azul-claro mostram segmentos de 1 a 6 m, fora da triagem. Os pontos e as linhas representam os postes e a rede aérea.

![Oito recortes de Lomba Grande com a rede aérea, segmentos em interseção e na faixa lateral](docs/figuras/mosaico.png)

**[Lomba Grande, slide 58](docs/arquivos/defesa.pdf#page=65).** Nos oito recortes de Novo Hamburgo (512 m × 256 m), a triagem indicou **37 segmentos prioritários**. São 24 por interseção e 13 por proximidade lateral (35,1%). Outros 31 ficaram fora da triagem por terem altura de 1 a 6 m.

**[Cristo Rei e Sagrada Família, slide 59](docs/arquivos/defesa.pdf#page=66).** Cada mapa reúne 12 recortes vizinhos em quatro colunas e três linhas (512 m × 384 m). As contagens de cada trecho já fazem parte dos totais regionais.

| Cristo Rei, São Leopoldo | Sagrada Família, Caxias do Sul |
|---|---|
| [![A rede acompanha a curva junto à mata em Cristo Rei](docs/figuras/cristo-rei-5214.jpg)](defesa/Cristo_Rei_5214.pdf) | [![A rede passa junto à mata ao sul do lago em Sagrada Família](docs/figuras/sagrada-familia-855.jpg)](defesa/Sagrada_Familia_855.pdf) |
| **81 segmentos prioritários** | **34 segmentos prioritários** |
| 51 por interseção e 30 por proximidade | 22 por interseção e 12 por proximidade |
| [Mapa de Cristo Rei em PDF](defesa/Cristo_Rei_5214.pdf) | [Mapa de Sagrada Família em PDF](defesa/Sagrada_Familia_855.pdf) |

Os mosaicos combinam imagens Jilin-1, alturas do CHMv2 e a rede aérea da BDGD (ANEEL/RGE, 2025).

[Comparar e ampliar os mapas no site](https://brenobragagalvao.github.io/mestrado-arvores-urbanas/#mosaicos) · [Consultar as contagens por recorte](dados/recortes.csv)

## Como o TGDM identifica árvores e gramíneas?

Os 5.698 recortes Jilin-1 de 256 × 256 pixels cobrem 93,36 km². O Quickshift agrupou os pixels em 1.179.357 segmentos. O **TGDM** (*Tree–Grass Discrimination Method*) opera em duas etapas.

1. **Seleção de vegetação.** O filtro exige NDVI médio de pelo menos 0,2778, NIR acima do verde em pelo menos 80% dos pixels e ExG positivo em pelo menos 50%. Passaram 866.513 segmentos.
2. **Classificação.** O Extra Trees combina brilho médio, densidade de bordas no NIR e NDVI médio. A média das estimativas de 150 árvores de decisão define o escore. Acima de 0,50, a classe é árvore. Até 0,50, é gramínea. O modelo classificou 650.669 segmentos como árvore e 215.844 como gramínea.

Na validação com 86 segmentos da Área 1 e semente 42, o percentil de 1,5% do NDVI obteve o maior F1-macro entre os seis percentis testados. Para o NIR, os cortes de 70%, 80% e 90% empataram com 80 acertos. Mantivemos o valor intermediário. Para o ExG, 40% e 50% deram 80 acertos, enquanto 60% reduziu o total para 79.

[Etapas do método](docs/arquivos/defesa.pdf#page=17) · [Teste do NDVI](docs/arquivos/defesa.pdf#page=20) · [Testes do NIR e do ExG](docs/arquivos/defesa.pdf#page=21) · [Escore e exemplos](docs/arquivos/defesa.pdf#page=49) · [Tabelas e campos](dados/README.md)

## Como avaliamos a transferência geográfica?

A pesquisa usou 1.082 [referências com origem registrada](codigos/amostras/README.md) em 412 recortes. A Área 1, em Caxias do Sul, forneceu 365 segmentos de treino, 86 de validação e 188 de teste interno. O teste externo avaliou o modelo em Sagrada Família, Lomba Grande e Cristo Rei sem novo ajuste.

**O autor conferiu visualmente os 443 segmentos do teste externo** nas imagens RGB do Jilin-1 e confirmou os rótulos sugeridos com auxílio de IA. Foram 356 segmentos de árvore e 87 de gramínea. Na [tabela de referências](dados/referencias.csv), `IA_RGB` indica a origem da sugestão inicial. A coluna `y` contém a classe confirmada pelo autor e usada nas 100 execuções.

**O TGDM alcançou 91,50% de acurácia média e 0,8610 de F1-macro em 100 execuções externas.** O Extra Trees com NDVI liderou a validação, com F1-macro de 0,8883. A SVM RBF liderou o teste externo com 0,8877. A escolha feita na validação foi mantida para preservar a independência do teste. O F1-macro dá o mesmo peso às duas classes. Calculamos cada métrica por execução antes da média.

| Método nos mesmos 443 segmentos | Acurácia | F1-macro |
|---|---:|---:|
| TGDI com limiar de 380 | 43,34% | 0,4315 |
| TGDI com limiar de 486,29 | 77,88% | 0,6858 |
| SVM sem TGDI | 77,43% | 0,6598 |
| SVM com TGDI | 77,43% | 0,6570 |
| SVM com NDVI | 93,00% | 0,8877 |
| Extra Trees sem NDVI | 89,33% | 0,8341 |
| TGDM (Extra Trees com NDVI) | 91,50% | 0,8610 |

Os resultados do Extra Trees e da SVM com NDVI são médias de 100 execuções. O limiar do TGDI passou de 380 em Pequim a 486,29 no ajuste com o treino do RS. Frente a esse segundo limiar, a vantagem média do TGDM foi de **13,62 pontos percentuais** de acurácia. A inclusão do NDVI no Extra Trees acrescentou 2,17 pontos percentuais.

Lomba Grande teve o maior F1-macro médio do TGDM no teste externo (0,9002), seguida de Sagrada Família (0,8281) e Cristo Rei (0,7369). Em Cristo Rei, apenas 9 dos 131 segmentos eram de gramínea, o que limita a avaliação dessa classe.

[Oito classificadores](docs/arquivos/defesa.pdf#page=23) · [Matrizes de confusão](docs/arquivos/defesa.pdf#page=27) · [Comparação com o TGDI](docs/arquivos/defesa.pdf#page=47)

## O que mudou na validação cruzada?

Para avaliar novos recortes das mesmas regiões, sorteamos os 5.698 recortes em dez grupos, considerando a região e a presença de rótulos. Mantivemos juntos os segmentos de cada recorte. Em cada rodada, usamos oito grupos para treino, um para validação e um para teste. Cada grupo serviu de teste uma vez.

Partimos de **1.091 segmentos em 413 recortes rotulados**, antes do filtro que havia selecionado 1.082 segmentos para a análise original. Ajustamos os limiares de NDVI e TGDI apenas no treino de cada rodada. Os dez limiares do TGDI tiveram média de **490,48**. Contamos as 11 rejeições do filtro nos testes como erros.

| Método | Acurácia média | F1-macro médio |
|---|---:|---:|
| TGDI com limiar de 380 | 45,32% | 0,4385 |
| TGDI com limiar ajustado no treino | 76,13% | 0,7359 |
| SVM sem TGDI | 80,87% | 0,7811 |
| SVM com TGDI | 81,55% | 0,7864 |
| SVM com NDVI | 87,03% | 0,8446 |
| Extra Trees sem NDVI | 81,88% | 0,8025 |
| TGDM (Extra Trees com NDVI) | 85,91% | 0,8447 |

O TGDM superou o TGDI ajustado nas dez rodadas. A vantagem média foi de **9,78 pontos percentuais** (85,91% contra 76,13%). O desvio padrão amostral da acurácia do TGDM foi de 2,58 pontos percentuais. A inclusão do NDVI no Extra Trees elevou a acurácia média em 4,03 pontos percentuais. A SVM com NDVI alcançou a maior acurácia média (87,03%) e teve F1-macro próximo ao do TGDM (0,8446 e 0,8447, respectivamente).

Ao reunir as previsões de teste das três regiões externas, o TGDM acertou **405 de 443** na validação cruzada (91,42%, F1-macro de 0,8717). O treino incluiu outros recortes dessas três regiões. No teste geográfico original, treinamos apenas na Área 1 e obtivemos 91,50% em média nas 100 execuções.

<details>
<summary>Resultados do TGDM por região na validação cruzada</summary>

A média de **85,91%** inclui os 648 segmentos da Área 1 e dá o mesmo peso a cada rodada. Para calcular os resultados por região, reunimos as previsões de teste das dez rodadas.

| Região | Recortes | Acertos | Acurácia | F1-macro |
|---|---:|---:|---:|---:|
| Sagrada Família | 50 | 128 de 142 | 90,14% | 0,8399 |
| Lomba Grande | 50 | 159 de 170 | 93,53% | 0,9257 |
| Cristo Rei | 47 | 118 de 131 | 90,08% | 0,7126 |
| Área 1 | 266 | 533 de 648 | 82,25% | 0,8271 |

</details>

[Divisão dos recortes](docs/arquivos/defesa.pdf#page=53) · [Gráfico das dez rodadas](docs/arquivos/defesa.pdf#page=54) · [Comparação dos métodos](docs/arquivos/defesa.pdf#page=55) · [Resultados por região](docs/arquivos/defesa.pdf#page=56) · [Como reproduzir](codigos/validacao_cruzada/README.md)

## De onde vem a altura?

O topo da copa pode estar deslocado em relação ao ponto interno do segmento. Por isso, usamos o maior valor do CHMv2 em um raio de 5 m. Dos 650.669 segmentos arbóreos, 150.401 tiveram valor zero, 127.301 tiveram altura positiva de até 6 m e 372.967 ficaram acima de 6 m. Uma copa pode ter passado despercebida ou o dado pode estar ausente. O porte dos segmentos com valor zero ficou indeterminado.

Nas dez árvores da Candangolândia (DF), o erro absoluto médio caiu de 2,06 m no ponto para 1,60 m com a busca em 5 m. Nesse raio, a raiz do erro quadrático médio foi de 1,99 m e o viés foi de +0,14 m. A precisão no RS ainda requer verificação em campo. A comparação de 11 famílias de equações alométricas foi complementar.

[Altura nas quatro regiões](docs/arquivos/defesa.pdf#page=35) · [Exemplo CAN-07](docs/arquivos/defesa.pdf#page=57)

## Documentos editáveis

[Resultados e Discussão · slides 38 a 54](docs/arquivos/defesa.pdf#page=44) · [Conclusões · slides 55 a 59](docs/arquivos/defesa.pdf#page=62)

| Fonte | Como gerar |
|---|---|
| [Artigo](artigo/main.tex) | pdfLaTeX na pasta artigo |
| [Dissertação](dissertacao/main.tex) | pdfLaTeX, BibTeX e duas novas passagens de pdfLaTeX na pasta dissertacao |
| [Defesa](defesa/main.tex) | pdfLaTeX na pasta defesa, repetindo até estabilizar os índices |
| [Roteiro](apoio/roteiro/gerar.py) | Python e ReportLab |
| [Atlas e critérios de vistoria](apoio/extratos.py) | Python, PyMuPDF e Poppler sobre o PDF da defesa |
| [Pacote de códigos e tabelas](apoio/pacote.py) | Executar `python apoio/pacote.py` na raiz do repositório Git |
| [Site](docs/index.html) e [mapas interativos](docs/mapas.js) | Servir o diretório docs por HTTP |

As fontes científicas e os créditos constam no [slide 60](docs/arquivos/defesa.pdf#page=68).

## Declaração de uso de inteligência artificial

O ChatGPT (OpenAI) auxiliou na elaboração e na revisão do código em Python, na pesquisa bibliográfica, na redação e na revisão dos textos, na análise visual e na preparação das figuras. No teste externo, conferi visualmente os 443 segmentos e confirmei os rótulos de referência. O Codex (GPT-6) auxiliou na revisão deste material. Nenhuma ferramenta de IA é autora ou coautora. A responsabilidade pela originalidade, precisão e integridade do trabalho é minha. [Declaração da defesa](docs/arquivos/defesa.pdf#page=69)

## Códigos da pesquisa

**[Abrir a pasta `codigos/`](codigos/)** · [Como executar](#como-reproduzir-os-resultados) · [Dados da pesquisa](dados/) · [Baixar códigos, modelo e tabelas (ZIP)](https://brenobragagalvao.github.io/mestrado-arvores-urbanas/arquivos/TGDM.zip)

[Conferir cada slide da Defesa](codigos/DEFESA.md) · [Reprocessar as imagens e a rede](codigos/REPRODUCAO.md) · [Reconstruir as amostras](codigos/amostras/README.md)

Para refazer as médias com as tabelas públicas, execute [conferir.py](codigos/conferir.py). Para partir das ortoimagens, use [desde_imagens.py](codigos/desde_imagens.py). Os dois caminhos preservam a divisão espacial da pesquisa.

| Etapa da pesquisa | Código-fonte |
|---|---|
| [Imagens da Área 1](codigos/recortes/README.md#como-reconstruir-as-duas-imagens-da-área-1) | [Recortar as duas ortoimagens de Sagrada Família](codigos/recortes/area1.py) |
| [Grade e recortes Jilin-1](codigos/recortes/) | [Definir a grade](codigos/recortes/grade_256.py) · [Gerar recortes de 256 × 256 pixels](codigos/recortes/recortar_256.py) |
| [Segmentação](codigos/segmentacao/) | [Aplicar o Quickshift e calcular os atributos](codigos/segmentacao/segmentacao.py) |
| [Amostragem](codigos/amostras/) | [Sortear as 1.200 posições](codigos/amostras/sorteio.py) · [Reconstruir as referências](codigos/amostras/reconstruir.py) |
| [Classificação com o TGDM](codigos/tgdm/) | [Filtrar a vegetação e classificar os segmentos](codigos/tgdm/tgdm.py) · [Conferir os escores](codigos/tgdm/escores.py) |
| [Avaliação dos métodos](codigos/medias/) | [Reproduzir as 100 execuções](codigos/medias/reproduzir.py) · [Calibrar o limiar do TGDI](codigos/medias/criterios_tgdi.py) |
| [Validação cruzada](codigos/validacao_cruzada/) | [Reproduzir as dez rodadas](experimentos/validacao_cruzada.py) · [Testar a divisão e as métricas](experimentos/testes_validacao_cruzada.py) |
| [Altura das árvores](codigos/altura/) | [Consultar o CHMv2 no RS](codigos/altura/rs.py) · [Comparar com as medições de campo](codigos/altura/campo.py) |
| [Proximidade da rede elétrica](codigos/rge/) | [Calcular distâncias](codigos/rge/recalcular.py) · [Conferir a triagem por região](codigos/recortes_vistoria.py) |
| [Mapas de vistoria](codigos/mapas/) | [Gerar mapas individuais](codigos/mapas/individuais.py) · [Montar o mosaico de Lomba Grande](codigos/mapas/mosaico.py) · [Montar os mosaicos de Cristo Rei e Sagrada Família](codigos/mapas/mosaicos59.py) |

[Índice completo dos códigos de análise](codigos/README.md#arquivos-por-etapa) · [Códigos por slide da defesa](codigos/README.md#códigos-por-slide) · [Dicionário de dados](dados/README.md)

### Quais arquivos são necessários para processar as imagens do RS?

A pesquisa **recebeu seis ortoimagens Jilin-1 já ortorretificadas**. Para cada uma das regiões de Sagrada Família, Lomba Grande e Cristo Rei, há uma imagem RGB e uma multiespectral. A Área 1 foi recortada das imagens de Sagrada Família. As quatro cenas de nível L1 serviram ao cálculo do TGDI.

**[Consultar os 18 arquivos com nomes, caminhos e condições de acesso](codigos/INSUMOS.md)** · [Baixar a lista em CSV com SHA-256](codigos/insumos.csv)

**O limite da Área 1 é privado.** Solicite à empresa o acesso aos cinco componentes (itens 7 a 11). Os três pacotes do Jilin-1 reúnem seis ortoimagens e quatro cenas L1. Os links de download não substituem a autorização de uso. Os dois arquivos do CHMv2 e a base da RGE são públicos. Para recalcular as métricas de classificação e validação cruzada, bastam os códigos e as tabelas do repositório.

<details>
<summary>Ver os 18 arquivos e abrir as fontes de cada um</summary>

| Nº | Arquivo | Uso | Acesso |
|---:|---|---|---|
| 1 | `sagrada_familia_caxias/rgb.tif` | Sagrada Família · RGB | [Drive · Sagrada Família](https://drive.google.com/file/d/1S5gKEFuGyKZtvq4Q33xcCkndwLIrUg91/view?usp=drivesdk) |
| 2 | `sagrada_familia_caxias/multi.tif` | Sagrada Família · quatro bandas | [Drive · Sagrada Família](https://drive.google.com/file/d/1S5gKEFuGyKZtvq4Q33xcCkndwLIrUg91/view?usp=drivesdk) |
| 3 | `lomba_grande_novo_hamburgo/rgb.tif` | Lomba Grande · RGB | [Drive · Lomba Grande](https://drive.google.com/file/d/1N5peFz-NauAYeNgBcauFyX9reJpnROQ6/view?usp=drivesdk) |
| 4 | `lomba_grande_novo_hamburgo/multi.tif` | Lomba Grande · quatro bandas | [Drive · Lomba Grande](https://drive.google.com/file/d/1N5peFz-NauAYeNgBcauFyX9reJpnROQ6/view?usp=drivesdk) |
| 5 | `cristo_rei_sao_leopoldo/rgb.tif` | Cristo Rei · RGB | [Drive · Cristo Rei](https://drive.google.com/file/d/1HR1PYH8T38SviYIgcOKb5y0QAag9QdKU/view?usp=drivesdk) |
| 6 | `cristo_rei_sao_leopoldo/multi.tif` | Cristo Rei · quatro bandas | [Drive · Cristo Rei](https://drive.google.com/file/d/1HR1PYH8T38SviYIgcOKb5y0QAag9QdKU/view?usp=drivesdk) |
| 7 | `area1/AOI_new.cpg` | Codificação do texto | [Drive · acesso restrito](https://drive.google.com/file/d/17L4sQOLTNUDsaj_7Ybydg_7-Va9nLfP9/view?usp=drivesdk) |
| 8 | `area1/AOI_new.dbf` | Tabela de atributos | [Drive · acesso restrito](https://drive.google.com/file/d/1rzDeQSPCKxfpqITvO1etCe1HFF6ZIHKT/view?usp=drivesdk) |
| 9 | `area1/AOI_new.prj` | Sistema de coordenadas | [Drive · acesso restrito](https://drive.google.com/file/d/1Zbr1j12sittrMlNqUwhxtOKds-qE4rz7/view?usp=drivesdk) |
| 10 | `area1/AOI_new.shp` | Geometria do limite | [Drive · acesso restrito](https://drive.google.com/file/d/1Jk7D74QKW3cBlfbgZXMofa8d-7mocZU8/view?usp=drivesdk) |
| 11 | `area1/AOI_new.shx` | Índice das geometrias | [Drive · acesso restrito](https://drive.google.com/file/d/1Djwz8IIAjLLdBn-_amr-Aq9sM7d0qfix/view?usp=drivesdk) |
| 12 | `JL1KF01B_PMSR2_20250210214240_200348766_102_0015_001_L1_1405639.zip` | PMSR2 · 0015 · Área 1 e Sagrada Família | [Drive · Sagrada Família](https://drive.google.com/file/d/1S5gKEFuGyKZtvq4Q33xcCkndwLIrUg91/view?usp=drivesdk) |
| 13 | `JL1KF01B_PMSR3_20250210214240_200348766_102_0020_001_L1_1403957.zip` | PMSR3 · 0020 · Lomba Grande | [Drive · Lomba Grande](https://drive.google.com/file/d/1N5peFz-NauAYeNgBcauFyX9reJpnROQ6/view?usp=drivesdk) |
| 14 | `JL1KF01B_PMSR3_20250210214240_200348766_102_0021_001_L1_1403957.zip` | PMSR3 · 0021 · Lomba Grande | [Drive · Lomba Grande](https://drive.google.com/file/d/1N5peFz-NauAYeNgBcauFyX9reJpnROQ6/view?usp=drivesdk) |
| 15 | `JL1KF01B_PMSL3_20250210214240_200348766_102_0021_001_L1_1403955.zip` | PMSL3 · 0021 · Cristo Rei | [Drive · Cristo Rei](https://drive.google.com/file/d/1HR1PYH8T38SviYIgcOKb5y0QAag9QdKU/view?usp=drivesdk) |
| 16 | `2103121330.tif` | CHMv2 · Área 1 e Sagrada Família | [Meta · TIFF](https://dataforgood-fb-data.s3.amazonaws.com/forests/v2/global/dinov3_global_chm_v2_ml3/chm/2103121330.tif) |
| 17 | `2103123110.tif` | CHMv2 · Lomba Grande e Cristo Rei | [Meta · TIFF](https://dataforgood-fb-data.s3.amazonaws.com/forests/v2/global/dinov3_global_chm_v2_ml3/chm/2103123110.tif) |
| 18 | `RGE_396_2025-12-31_V11_20260821-0032.gdb.zip` | Rede elétrica · BDGD da RGE | [ANEEL · ZIP](https://www.arcgis.com/sharing/rest/content/items/19380ec7194a49409c429a149e2c50be/data) |

</details>

A [rotina da Área 1](codigos/recortes/README.md#como-reconstruir-as-duas-imagens-da-área-1) gera dois TIFFs a partir desses insumos. Assim, a execução usa **20 arquivos**. A opção de auditoria histórica acrescenta outros 12 pacotes.

### Como reproduzir os resultados

Para recalcular a classificação **sem baixar as imagens**, siga o [guia de instalação](codigos/README.md#começar-com-o-github) ou extraia o [pacote de código e dados](https://brenobragagalvao.github.io/mestrado-arvores-urbanas/arquivos/TGDM.zip). Com Python 3.12 em um ambiente virtual, execute os comandos na raiz do repositório ou na pasta `TGDM` do ZIP.

```sh
python -m pip install -r codigos/requirements.txt
python codigos/conferir.py
python experimentos/validacao_cruzada.py --saida ../cv10
```

- **Com o repositório público**, o programa refaz o sorteio das 1.200 posições em 420 recortes, testa o filtro, recalibra o TGDI, treina os classificadores e confere as 536.300 previsões das 100 execuções por SHA-256. Também refaz as métricas de campo e os ajustes alométricos e verifica a triagem com tabelas e distâncias arquivadas.
- **Com os dados de origem**, [desde_imagens.py](codigos/desde_imagens.py) gera os 5.698 recortes, aplica o Quickshift, recalcula os atributos, consulta o CHMv2 e mede as distâncias à rede da RGE. A triagem e a comparação com o TGDI usam os novos resultados.
- **Com os registros históricos**, a opção `--auditar` também refaz os vínculos das amostras e compara os resultados por segmento. Consulte as [instruções e os limites de reprodução](codigos/REPRODUCAO.md).
