# Identificação de Árvores Urbanas e Análise Exploratória de Porte e Proximidade com a Rede Elétrica

**Breno Braga Galvão** · Programa de Pós-Graduação em Informática · Universidade de Brasília · 2026  
Orientação de Díbio Leandro Borges

[Site e mapas interativos](https://brenobragagalvao.github.io/mestrado-arvores-urbanas/) · [Defesa](docs/arquivos/defesa.pdf) · [Dissertação](docs/arquivos/dissertacao.pdf) · [Artigo IEEE](docs/arquivos/artigo.pdf) · [Atlas](docs/arquivos/atlas.pdf) · [Roteiro de 20 minutos](docs/arquivos/roteiro.pdf)

O **TGDM** (*Tree–Grass Discrimination Method*, Método de Diferenciação entre Árvores e Gramíneas) é o método de classificação proposto nesta pesquisa. No teste externo, acertou **412 de 443 segmentos (93,00%)**. A triagem para vistoria combina a classe atribuída pelo TGDM, a altura estimada e a distância à rede.

[TGDM na defesa · slides 39 a 44](docs/arquivos/defesa.pdf#page=45) · [Código e modelo](analise/tgdm/) · [Baixar TGDM.zip](docs/arquivos/TGDM.zip)

## Onde começar a vistoria?

Em quatro regiões do Rio Grande do Sul, a triagem apontou **10.885 segmentos para vistoria**. São segmentos classificados como árvore, com altura estimada acima de 6 m e distância horizontal de até 3 m da rede aérea. A projeção da linha toca ou cruza 6.886 segmentos. Se a busca considerasse apenas essas interseções, deixaria de fora os **3.999 segmentos da faixa lateral (36,7%)**.

Uma mesma copa pode ocupar vários segmentos. Em campo, a equipe precisa identificar as árvores e medir a distância entre galhos e cabos.

| Região | Município | Recortes | Acima de 6 m | Interseção | Faixa lateral | Prioritários | % dos altos |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Área 1 | Caxias do Sul | 675 | 12.737 | 1.194 | 582 | 1.776 | 13,94% |
| Sagrada Família | Caxias do Sul | 816 | 61.134 | 1.320 | 780 | 2.100 | 3,44% |
| Lomba Grande | Novo Hamburgo | 2.686 | 164.148 | 1.554 | 986 | 2.540 | 1,55% |
| Cristo Rei | São Leopoldo | 1.521 | 134.948 | 2.818 | 1.651 | 4.469 | 3,31% |
| **Total** | | **5.698** | **372.967** | **6.886** | **3.999** | **10.885** | **2,92%** |

Cristo Rei tem mais indicações (4.469). Na Área 1, a proporção é a maior das quatro regiões. A cada 100 segmentos com mais de 6 m, cerca de 14 ficam a até 3 m da rede. [Compare os mapas](https://brenobragagalvao.github.io/mestrado-arvores-urbanas/#mapas).

## Os quatro recortes da defesa

Os [slides 29 a 32 da defesa](docs/arquivos/defesa.pdf#page=34) mostram as **49 indicações automáticas** desses recortes, inclusive as que exigem conferência por possível confusão com vias, sombras ou bordas.

| Região | Recorte | Interseção | Faixa lateral | Total |
| --- | ---: | ---: | ---: | ---: |
| Área 1 | 99 | 12 | 2 | 14 |
| Sagrada Família | 871 | 10 | 5 | 15 |
| Lomba Grande | 2345 | 3 | 2 | 5 |
| Cristo Rei | 4252 | 10 | 5 | 15 |
| **Total** | | **35** | **14** | **49** |

O vermelho indica onde a projeção da linha toca ou cruza o segmento. O laranja marca os segmentos a até 3 m da linha, sem interseção. Os pontos azul-escuros representam os postes. Para os exemplos **A e B**, cada figura informa a altura estimada (H) e a distância horizontal até a linha (d).

Clique nas figuras para abrir os mapas em PDF ou consulte as tabelas com [todos os segmentos prioritários](dados/prioridades_integracao.csv) e os [oito destaques A e B](dados/exemplos_integracao.csv).

### Área 1, Caxias do Sul · Recorte 99

[![Área 1, Caxias do Sul · Recorte 99. 12 segmentos em interseção e 2 na faixa lateral.](docs/figuras/integracao-0.jpg)](defesa/fig/prioridades0.pdf)

**A** · H = 7 m e d = 0,00 m &nbsp; · &nbsp; **B** · H = 18 m e d = 2,22 m

À esquerda do polígono B, o segmento 94 cruza a linha e tem 14 m de altura estimada. Os contornos sobre a via exigem conferência em campo.

### Sagrada Família, Caxias do Sul · Recorte 871

[![Sagrada Família, Caxias do Sul · Recorte 871. 10 segmentos em interseção e 5 na faixa lateral.](docs/figuras/integracao-1.jpg)](defesa/fig/prioridades1.pdf)

**A** · H = 8 m e d = 0,00 m &nbsp; · &nbsp; **B** · H = 7 m e d = 1,71 m

Em 7 dos 15 segmentos, a imagem deixa dúvida sobre a presença de uma copa. Três ficam junto a vias e quatro em áreas de sombra.

### Lomba Grande, Novo Hamburgo · Recorte 2345

[![Lomba Grande, Novo Hamburgo · Recorte 2345. 3 segmentos em interseção e 2 na faixa lateral.](docs/figuras/integracao-2.jpg)](defesa/fig/prioridades2.pdf)

**A** · H = 10 m e d = 0,00 m &nbsp; · &nbsp; **B** · H = 11 m e d = 0,47 m

Em um dos cinco segmentos prioritários, a sombra dificulta identificar a copa.

### Cristo Rei, São Leopoldo · Recorte 4252

[![Cristo Rei, São Leopoldo · Recorte 4252. 10 segmentos em interseção e 5 na faixa lateral.](docs/figuras/integracao-3.jpg)](defesa/fig/prioridades3.pdf)

**A** · H = 12 m e d = 0,00 m &nbsp; · &nbsp; **B** · H = 10 m e d = 1,60 m

Dos 15 segmentos, 10 exigem atenção na vistoria. Seis ficam junto a vias, três em áreas de sombra e um em uma borda de difícil interpretação.

## Da imagem à classificação pelo TGDM

As quatro imagens Jilin-1 cobrem **93,36 km²**. A grade divide essa área em 5.698 recortes sem sobreposição. Cada recorte mede 256 × 256 pixels, ou 128 × 128 m, com resolução de 0,5 m por pixel. O Quickshift agrupou pixels semelhantes em 1.179.357 segmentos. A figura mostra o recorte 84 da Área 1.

| Imagem Jilin-1 | Candidatos | Classificação pelo TGDM |
| :---: | :---: | :---: |
| ![Recorte original da Área 1](docs/figuras/recorte84_rgb.png) | ![Segmentos que satisfazem os três critérios em verde](docs/figuras/recorte84_candidato.png) | ![Árvore em verde escuro e gramínea em verde claro](docs/figuras/recorte84_final.png) |
| 191 segmentos | 115 candidatos | 70 de árvore e 45 de gramínea |

O filtro de vegetação exige que cada segmento atenda aos três critérios abaixo.

- Índice de vegetação por diferença normalizada (NDVI) médio de pelo menos **0,2778**.
- Infravermelho próximo acima do verde em pelo menos 80% dos pixels.
- Excesso de verde positivo em pelo menos 50% dos pixels.

O [corte do NDVI](dados/percentis.csv) corresponde ao percentil de 1,5% calculado com 316 referências de treino. O filtro usa o valor sem arredondamento.

O TGDM reúne a segmentação Quickshift, o filtro de vegetação e o classificador Extra Trees. Para classificar os **866.513 candidatos**, o Extra Trees usou o brilho médio, a densidade de bordas no infravermelho próximo e o NDVI médio de cada segmento.

O escore é a média das estimativas da classe árvore nas 150 árvores de decisão do Extra Trees. Acima de 0,50, a classe é árvore. Até 0,50, inclusive, é gramínea. A regra reproduziu as 443 decisões originais do teste externo. Na área mapeada, o TGDM identificou 650.669 segmentos de árvore e 215.844 de gramínea.

## Transferência geográfica

A base reúne 1.082 segmentos rotulados em 412 recortes. Parte das referências, incluindo todas as do teste externo, veio da interpretação visual de imagens RGB com apoio de IA. O autor definiu os rótulos finais. As métricas medem a concordância com esses rótulos, que não passaram por verificação independente em campo. O [dicionário de dados](dados/README.md) descreve a origem das anotações.

Na Área 1, foram usados 442 recortes para treino, 78 para validação e 103 para teste interno. Outros 52 recortes formaram duas faixas de separação de 128 m para reduzir a influência de áreas vizinhas.

A comparação incluiu oito classificadores, cada um com e sem NDVI como atributo. A maior média de F1-macro na validação foi a do Extra Trees (0,8764). A versão com NDVI e 150 árvores de decisão foi aplicada às outras três regiões sem novo treino.

**TGDM com o modelo fixo da Área 1**

| Conjunto | Recortes com referência | Segmentos rotulados | F1-macro com NDVI |
| --- | ---: | ---: | ---: |
| Área 1 · treino | 167 | 365 | — |
| Área 1 · validação | 37 | 86 | 0,9055 |
| Área 1 · teste interno | 61 | 188 | 0,8309 |
| Sagrada Família | 50 | 142 | 0,8245 |
| Lomba Grande | 50 | 170 | 0,9523 |
| Cristo Rei | 47 | 131 | 0,7293 |
| **Teste externo conjunto** | **147** | **443** | **0,8896** |

Nas três regiões externas, a classificação pelo TGDM coincidiu com os rótulos de **412 dos 443 segmentos** (93,00%). Foram 340 acertos entre os 356 segmentos de árvore e 72 entre os 87 de gramínea. As métricas da tabela resultam da soma das três matrizes de confusão.

| Acurácia global | Precisão macro | Revocação macro | F1-macro |
| ---: | ---: | ---: | ---: |
| 0,9300 | 0,8880 | 0,8913 | 0,8896 |

Em Cristo Rei, quatro das nove gramíneas receberam a classificação de árvore. No conjunto externo, os 58 segmentos com escore acima de 0,40 e até 0,60 concentraram 18 dos 31 erros. Essa faixa ajuda a orientar a revisão visual. O escore não foi calibrado como probabilidade.

[Compare os oito classificadores no site](https://brenobragagalvao.github.io/mestrado-arvores-urbanas/#modelos) ou consulte os [resultados completos](dados/classificacao.csv).

### Como o TGDM se compara ao TGDI de Qian?

Em Pequim, [Qian et al. (2020)](https://doi.org/10.1016/j.ufug.2020.126661) relataram acurácia de 84,00% para a SVM sem o índice TGDI e de 88,00% com ele. No RS, calculei o TGDI com a banda pancromática do Jilin-1. Em 100 rodadas com uma implementação independente da segmentação multirresolução, a acurácia média da SVM na Área 1 passou de 83,13% para 83,41%. Nos polígonos externos, a concordância por classe majoritária em área caiu de 80,99% para 77,91%.

Para [comparar os métodos nos mesmos segmentos](docs/arquivos/defesa.pdf#page=43), mantive o Quickshift, os 365 segmentos de treino da Área 1 e os 443 de teste externo. Ajustei a normalização Min-Max e o limiar local do TGDI apenas no treino. No controle sem NDVI, retirei o índice dos atributos do Extra Trees e o mantive no filtro.

| Método | Acertos em 443 | Acurácia global | F1-macro |
| --- | ---: | ---: | ---: |
| SVM sem TGDI | 343 | 77,43% | 0,6598 |
| SVM com TGDI | 343 | 77,43% | 0,6570 |
| SVM sem TGDI, com Min-Max | 388 | 87,58% | 0,8289 |
| SVM com TGDI e Min-Max | 387 | 87,36% | 0,8275 |
| TGDI com o limiar de Pequim (380) | 192 | 43,34% | 0,4315 |
| TGDI com limiar local (486,29) | 345 | 77,88% | 0,6858 |
| Extra Trees sem NDVI como atributo | 395 | 89,16% | 0,8327 |
| **TGDM (Extra Trees com NDVI)** | **412** | **93,00%** | **0,8896** |

O TGDM acertou 87 segmentos que o TGDI local errou e errou 20 que o TGDI local acertou. O saldo foi de **67 acertos a mais**, ou 15,12 pontos percentuais de acurácia. Em 2.000 reamostragens pareadas dos recortes de treino e teste, com novo ajuste dos modelos e filtro fixo, os percentis 2,5 e 97,5 da diferença foram +1,14 e +17,70 pontos percentuais.

### O que muda ao reservar uma região ou um município?

Nos [ensaios espaciais](docs/arquivos/defesa.pdf#page=48), reservei um destino inteiro para teste e reajustei o filtro e os modelos nos demais locais. O F1-macro considera os segmentos que passaram pelo filtro. Cada destino tem o mesmo peso na média de seu grupo.

| Destino reservado | Segmentos avaliados | F1-macro do TGDI local | F1-macro do TGDM |
| --- | ---: | ---: | ---: |
| Área 1 | 627 | 0,7484 | 0,8029 |
| Sagrada Família | 141 | 0,6574 | 0,8532 |
| Lomba Grande | 170 | 0,6471 | 0,8758 |
| Cristo Rei | 130 | 0,6278 | 0,7009 |
| **Média das quatro regiões** | **1.068 de 1.091** | **0,6702** | **0,8082** |
| Caxias do Sul | 730 | 0,7563 | 0,7821 |
| Novo Hamburgo | 170 | 0,6471 | 0,8758 |
| São Leopoldo | 130 | 0,6278 | 0,7009 |
| **Média dos três municípios** | **1.030 de 1.091** | **0,6771** | **0,7863** |

Ao reservar Caxias do Sul, a Área 1 e Sagrada Família saíram juntas do treino. Os outros dois municípios têm uma região cada. Ao treinar em uma única região e testar em outra, o TGDM superou o TGDI local em **8 das 12 direções**. Com treino em Lomba Grande e teste na Área 1, o TGDI local obteve 0,7800 e o TGDM, 0,7040. Só 441 das 648 referências passaram pelo filtro nesse par.

Os ensaios compartilham referências e usam imagens de 10 de fevereiro de 2025. Para avaliar o desempenho em outra data, ainda é preciso testar o modelo fixo em uma nova aquisição com rótulos independentes.

## Altura e rede aérea

Para estimar a altura de cada segmento, a pesquisa adotou o maior valor do [CHMv2](https://registry.opendata.aws/dataforgood-fb-forestsv2/) num raio de 5 m em torno de um ponto interno. Dos 650.669 segmentos classificados como árvore, 372.967 ultrapassaram 6 m e 127.301 tiveram altura positiva de até 6 m. Nos outros 150.401, o valor no CHMv2 foi zero.

A distância horizontal é a menor distância entre o segmento e a linha aérea mais próxima. Quando há interseção, ela vale zero. O traçado vem da [BDGD da ANEEL](https://dadosabertos.aneel.gov.br/dataset/base-de-dados-geografica-da-distribuidora-bdgd), no cadastro da RGE de 31/12/2025.

**Por que considerar a faixa lateral?** No [recorte 2238 de Lomba Grande](docs/arquivos/atlas.pdf#page=8), a linha cruza A, mas sua altura estimada de 6 m não supera o limite. B tem altura estimada de 16 m e fica a 1,89 m da linha. Dos dois, só B entra na triagem. O [slide 49 da defesa](docs/arquivos/defesa.pdf#page=55) compara os dois critérios.

As [dez árvores medidas na Candangolândia (DF)](dados/campo.csv) ultrapassaram 6 m em campo. No mapa, nove passaram desse limite. O erro absoluto médio foi de 1,60 m, a raiz do erro quadrático médio foi de 1,99 m e o viés foi de +0,14 m. Essa amostra não permite estimar o erro nas quatro regiões gaúchas.

A [análise complementar](dados/alometria.csv) compara 11 famílias de equações alométricas.

## Como conferir os resultados

Para conferir os 443 escores e as decisões do TGDM sem repetir o treino, execute `python analise/tgdm/verificar.py` na raiz do repositório com Python 3.10 ou posterior. O [código e modelo](analise/tgdm/) usam atributos já extraídos por segmento. O [pacote TGDM.zip](docs/arquivos/TGDM.zip) também inclui os dados de entrada e os resultados do teste externo.

Para reproduzir o treino e executar as demais verificações, use um ambiente virtual com Python 3.12 na raiz do repositório.

```sh
python -m pip install -r analise/requirements.txt
python analise/tgdm/reproduzir.py --dados dados
python analise/verificar.py
python analise/incerteza.py
python analise/recortes_vistoria.py
python analise/figuras_artigo.py
```

O [programa de verificação](analise/verificar.py) recalcula os seis cortes de NDVI, ajusta 16 configurações e confere 96 avaliações, além das medições, matrizes e contagens por região. Para essas verificações, bastam os [arquivos CSV](dados/). Para reclassificar todos os segmentos, é preciso consultar a [matriz de atributos](dados/README.md#verificação) no acervo da pesquisa, onde também estão as imagens originais e os dados brutos.

A [análise de sensibilidade](analise/incerteza.py) usa 10.000 reamostragens pareadas por recorte. A [comparação espacial](analise/recortes_vistoria.py) mostra que a faixa lateral acrescenta 255 recortes aos 1.513 com interseção. O [último comando](analise/figuras_artigo.py) recria os mapas de amostragem e vistoria e os gráficos de desempenho e altura do artigo.

## Auditoria visual de cinco recortes

A [auditoria ilustrada](docs/arquivos/auditoria.pdf) comparou as imagens RGB com os contornos do Quickshift nos recortes 107, 871, 2345, 4252 e 4705. Na Área 1, a defesa mostra o recorte 99. Nos três recortes em comum, as letras A e B identificam outros pares de segmentos.

Os cinco recortes reúnem 953 segmentos. A auditoria examinou os 272 classificados como árvore e apontou 137 contornos incertos. Entre os 56 segmentos prioritários, 33 levantaram dúvidas por possível confusão com vias (17), sombras (13) ou bordas (3).

No recorte 107, os segmentos 68 e 59, sobre a rua, ficaram fora da seleção porque a altura estimada foi de apenas 1 m. O segmento 64 entrou na lista por cruzar a linha e ter altura estimada de 10 m. Como faltam rótulos independentes nesses recortes, os alertas não permitem confirmar erros. A triagem mantém as 10.885 indicações automáticas.

A [tabela por segmento](dados/auditoria_mapas.csv) registra os alertas. Execute `python analise/auditar_mapas.py` para conferir as previsões e os totais. O [programa](analise/auditar_mapas.py) também aceita a opção `--segmentos` para refazer a seleção com a matriz original.

## Arquivos editáveis

| Documento | Fonte | Compilação |
| --- | --- | --- |
| Defesa · 50 slides numerados, 7 retornos ao índice e declaração final de IA (58 páginas) | [defesa/main.tex](defesa/main.tex) | pdfLaTeX |
| Artigo no formato IEEE | [artigo/main.tex](artigo/main.tex) | pdfLaTeX |
| Dissertação | [dissertacao/main.tex](dissertacao/main.tex) | pdfLaTeX e BibTeX |

Os projetos compartilham as figuras da [defesa](defesa/). Para gerar o PDF, execute `latexmk -pdf main.tex` na pasta do documento. Para abrir o [site](docs/index.html) localmente, execute `python -m http.server 8000 --directory docs` na raiz do repositório e acesse `http://localhost:8000`.

## Declaração de uso de inteligência artificial

Consulte a [declaração no site](https://brenobragagalvao.github.io/mestrado-arvores-urbanas/#uso-de-ia) e as diretrizes de referência da [Portaria CNPq nº 2.664/2026](https://www.in.gov.br/web/dou/-/portaria-cnpq-n-2.664-de-6-de-marco-de-2026-691779232) e da [Portaria CNPq nº 3.004/2026](https://www.in.gov.br/web/dou/-/portaria-cnpq-n-3.004-de-16-de-novembro-de-2026-745254401).

O ChatGPT (OpenAI) auxiliou na elaboração e na revisão do código em Python. Também contei com seu apoio na pesquisa bibliográfica, na redação e na revisão dos textos, na análise visual e na preparação das figuras. O Codex (GPT-6) auxiliou na revisão deste material.

Nenhuma ferramenta de IA é autora ou coautora.<br>
A responsabilidade pela originalidade, precisão e integridade do trabalho é minha.
