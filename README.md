# Identificação de Árvores Urbanas e Análise Exploratória de Porte e Proximidade com a Rede Elétrica

**Breno Braga Galvão** · Programa de Pós-Graduação em Informática · Universidade de Brasília · 2026  
Orientador Prof. Dr. Díbio Leandro Borges

[Site e mapas interativos](https://brenobragagalvao.github.io/mestrado-arvores-urbanas/) · [Defesa](docs/arquivos/defesa.pdf) · [Dissertação](docs/arquivos/dissertacao.pdf) · [Artigo IEEE](docs/arquivos/artigo.pdf) · [Atlas](docs/arquivos/atlas.pdf) · [Roteiro de 20 minutos](docs/arquivos/roteiro.pdf)

## Onde começar a vistoria?

Em quatro regiões do Rio Grande do Sul, **10.885 segmentos classificados como árvore** têm altura estimada acima de 6 m e ficam a até 3 m da rede aérea. A projeção da linha toca ou cruza 6.886 desses segmentos. Os outros 3.999 ficam na faixa lateral. Uma busca restrita às interseções deixaria de fora **36,7%** das indicações.

A distância é horizontal. Uma copa pode originar vários segmentos. A equipe de campo precisa identificar cada árvore e verificar a distância real entre os galhos e os cabos.

| Região | Município | Recortes | Acima de 6 m | Interseção | Faixa lateral | Prioritários | % dos altos |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Área 1 | Caxias do Sul | 675 | 12.737 | 1.194 | 582 | 1.776 | 13,94% |
| Sagrada Família | Caxias do Sul | 816 | 61.134 | 1.320 | 780 | 2.100 | 3,44% |
| Lomba Grande | Novo Hamburgo | 2.686 | 164.148 | 1.554 | 986 | 2.540 | 1,55% |
| Cristo Rei | São Leopoldo | 1.521 | 134.948 | 2.818 | 1.651 | 4.469 | 3,31% |
| **Total** | | **5.698** | **372.967** | **6.886** | **3.999** | **10.885** | **2,92%** |

Cristo Rei concentra o maior número de indicações. A Área 1 tem a maior proporção entre os segmentos altos. [Compare os mapas das quatro regiões](https://brenobragagalvao.github.io/mestrado-arvores-urbanas/#mapas).

## Exemplos para vistoria nas quatro regiões

Os mapas dos [slides 29 a 32 da defesa](docs/arquivos/defesa.pdf#page=34) mostram uma seleção de segmentos com **altura estimada acima de 6 m**. Em vermelho, a linha aérea toca ou cruza o segmento em planta. Em laranja, a linha passa a até 3 m do segmento, sem tocá-lo. Os pontos azul-escuros indicam os postes.

**H** é a altura estimada. **d** é a menor distância horizontal até a linha. Consulte os [dados dos exemplos](dados/exemplos_integracao.csv) ou clique em cada figura para abrir o mapa em PDF.

### Área 1, Caxias do Sul · Recorte 99

[![Área 1, Caxias do Sul · Recorte 99. No recorte 99, a linha cruza a copa de A e passa a 2,22 m da copa de B.](docs/figuras/integracao-0.jpg)](defesa/fig/prioridades0.pdf)

**A** · H = 7 m e d = 0,00 m &nbsp; · &nbsp; **B** · H = 18 m e d = 2,22 m

No recorte 99, a linha cruza a copa de A e passa a 2,22 m da copa de B.

### Sagrada Família, Caxias do Sul · Recorte 871

[![Sagrada Família, Caxias do Sul · Recorte 871. No mapa, a linha cruza a copa da árvore A e passa a 1,71 m da copa da árvore B.](docs/figuras/integracao-1.jpg)](defesa/fig/prioridades1.pdf)

**A** · H = 8 m e d = 0,00 m &nbsp; · &nbsp; **B** · H = 7 m e d = 1,71 m

No mapa, a linha cruza a copa da árvore A e passa a 1,71 m da copa da árvore B.

### Lomba Grande, Novo Hamburgo · Recorte 2345

[![Lomba Grande, Novo Hamburgo · Recorte 2345. A árvore B é 1 m mais alta que a árvore A. Só a copa de A cruza a linha no mapa.](docs/figuras/integracao-2.jpg)](defesa/fig/prioridades2.pdf)

**A** · H = 10 m e d = 0,00 m &nbsp; · &nbsp; **B** · H = 11 m e d = 0,47 m

A árvore B é 1 m mais alta que a árvore A. Só a copa de A cruza a linha no mapa.

### Cristo Rei, São Leopoldo · Recorte 4252

[![Cristo Rei, São Leopoldo · Recorte 4252. A árvore B fica a 1,60 m da linha e entra na triagem pelo critério de proximidade lateral.](docs/figuras/integracao-3.jpg)](defesa/fig/prioridades3.pdf)

**A** · H = 12 m e d = 0,00 m &nbsp; · &nbsp; **B** · H = 10 m e d = 1,60 m

A árvore B fica a 1,60 m da linha e entra na triagem pelo critério de proximidade lateral.

## Da imagem à classificação

As quatro imagens Jilin-1 cobrem **93,36 km²** em recortes sem sobreposição de 256 × 256 pixels. A 0,5 m por pixel, cada recorte mede 128 × 128 m. O Quickshift delimitou 1.179.357 segmentos.

| Imagem Jilin-1 | Candidatos | Extra Trees |
| :---: | :---: | :---: |
| ![Recorte original da Área 1](docs/figuras/recorte84_rgb.png) | ![Segmentos que satisfazem os três critérios em verde](docs/figuras/recorte84_candidato.png) | ![Árvore em verde escuro e gramínea em verde claro](docs/figuras/recorte84_final.png) |
| 191 segmentos | 115 candidatos | 70 de árvore e 45 de gramínea |

No recorte 84 da Área 1 e em toda a grade, o filtro exigiu simultaneamente NDVI médio de pelo menos **0,2778**, infravermelho próximo acima do verde em pelo menos 80% dos pixels e excesso de verde positivo em pelo menos 50%. O corte do NDVI corresponde ao percentil 1,5 de 316 referências de treino. O [cálculo](dados/percentis.csv) usa o valor sem arredondamento.

Nas quatro regiões, o filtro selecionou **866.513 candidatos**. O Extra Trees com NDVI, brilho e densidade de bordas no infravermelho próximo classificou 650.669 como árvore e 215.844 como gramínea.

## Transferência geográfica

Na Área 1, os conjuntos de treino, validação e teste interno ocupam 442, 78 e 103 recortes. Outros 52 formam duas faixas de separação de 128 m. Os oito classificadores foram comparados com e sem NDVI como atributo. O Extra Trees obteve a maior média de F1-macro na validação, 0,8764. A variante com NDVI e 150 árvores de decisão foi aplicada às demais regiões sem novo ajuste.

**Extra Trees com NDVI**

| Conjunto | Recortes com referência | Segmentos rotulados | F1-macro com NDVI |
| --- | ---: | ---: | ---: |
| Área 1 · treino | 167 | 365 | — |
| Área 1 · validação | 37 | 86 | 0,9055 |
| Área 1 · teste interno | 61 | 188 | 0,8309 |
| Sagrada Família | 50 | 142 | 0,8245 |
| Lomba Grande | 50 | 170 | 0,9523 |
| Cristo Rei | 47 | 131 | 0,7293 |
| **Teste externo conjunto** | **147** | **443** | **0,8896** |

No teste externo, o Extra Trees com NDVI acertou **412 dos 443 segmentos** (93,00%), sendo 340 dos 356 de árvore e 72 dos 87 de gramínea. Somamos as matrizes de confusão das três regiões antes de calcular os resultados conjuntos.

| Acurácia global | Precisão macro | Revocação macro | F1-macro |
| ---: | ---: | ---: | ---: |
| 0,9300 | 0,8880 | 0,8913 | 0,8896 |

Em Cristo Rei, o modelo classificou quatro das nove gramíneas como árvore.

[Compare os oito classificadores no site](https://brenobragagalvao.github.io/mestrado-arvores-urbanas/#modelos) ou consulte os [resultados completos](dados/classificacao.csv).

A base final reúne 1.082 rótulos definidos pelo autor em 412 recortes. O [dicionário de dados](dados/README.md) distingue 471 anotações iniciais do pesquisador e 611 leituras de imagens RGB com auxílio de IA, entre elas as 443 externas. As métricas medem concordância com referências de imagem.

## Altura e rede aérea

O porte usa o máximo do [CHMv2](https://registry.opendata.aws/dataforgood-fb-forestsv2/) em um raio de 5 m a partir de um ponto interno do segmento. Dos 650.669 segmentos arbóreos, 150.401 tiveram altura nula, 127.301 tiveram altura positiva de até 6 m e 372.967 ultrapassaram 6 m. A distância vai do polígono à linha aérea mais próxima no cadastro da [BDGD da ANEEL](https://dadosabertos.aneel.gov.br/dataset/base-de-dados-geografica-da-distribuidora-bdgd), RGE, em 31/12/2025.

Nas [dez árvores medidas na Candangolândia, DF](dados/campo.csv), o erro absoluto médio foi de 1,60 m, a raiz do erro quadrático médio de 1,99 m e o viés de +0,14 m. A árvore CAN-08 mediu 10,20 m em campo e atingiu 6 m no mapa, exatamente o limite que a excluiria da triagem. A precisão da altura no Rio Grande do Sul ainda exige verificação em campo. A [comparação das onze famílias alométricas](dados/alometria.csv) é complementar.

## Como conferir os resultados

Em um ambiente virtual com Python 3.12, execute na raiz do repositório

```sh
python -m pip install -r analise/requirements.txt
python analise/verificar.py
python analise/incerteza.py
python analise/recortes_vistoria.py
python analise/figuras_artigo.py
```

O [programa](analise/verificar.py) recalcula os seis cortes de NDVI, ajusta as 16 configurações, verifica 96 avaliações e confere medições, matrizes e totais por região. Os [arquivos CSV](dados/) permitem essa verificação sem baixar imagens de satélite. A reclassificação integral requer a matriz de atributos do acervo, descrita no [dicionário](dados/README.md#verificação). As imagens integrais e os dados brutos permanecem no acervo da pesquisa.

O artigo inclui uma [análise de sensibilidade por recorte](analise/incerteza.py) com 10.000 reamostragens pareadas e uma [comparação espacial](analise/recortes_vistoria.py) entre a interseção e a faixa lateral. A faixa acrescenta 255 recortes aos 1.513 com interseção. O [último comando](analise/figuras_artigo.py) recria os mapas de amostragem e vistoria e os gráficos de desempenho e altura.

## Auditoria visual de cinco recortes

A [auditoria ilustrada](docs/arquivos/auditoria.pdf) compara a imagem RGB aos contornos do Quickshift. A auditoria examina os recortes 107, 871, 2345, 4252 e 4705. Essa seleção é distinta dos exemplos A e B dos slides 29 a 32, mesmo quando o recorte é o mesmo. Os cinco recortes auditados reúnem 953 segmentos, dos quais 272 foram classificados como árvore. A inspeção visual sinalizou 137 contornos incertos. Entre os 56 casos que a regra de altura e distância selecionou, 33 exigem revisão por possível confusão com via (17), sombra (13) ou borda (3).

No recorte 107, os segmentos 68 e 59 sobre a rua receberam 1 m de altura e ficaram fora da seleção. O segmento 64 recebeu 10 m e entrou por interseção. A sinalização de dúvidas na auditoria preserva as 10.885 indicações automáticas. Não há rótulos independentes nos cinco recortes que permitam transformar os alertas em erros confirmados.

A [tabela por segmento](dados/auditoria_mapas.csv) registra essas observações separadamente. Para conferir as previsões e os totais, execute `python analise/auditar_mapas.py`. O [programa](analise/auditar_mapas.py) também aceita `--segmentos` para refazer a seleção a partir da matriz original.

## Arquivos editáveis

| Documento | Fonte | Compilação |
| --- | --- | --- |
| Defesa · 41 slides numerados, 7 retornos ao índice e declaração final de IA | [defesa/main.tex](defesa/main.tex) | pdfLaTeX |
| Artigo no formato IEEE | [artigo/main.tex](artigo/main.tex) | pdfLaTeX |
| Dissertação | [dissertacao/main.tex](dissertacao/main.tex) | pdfLaTeX e BibTeX |

Para gerar cada PDF, execute `latexmk -pdf main.tex` na pasta do documento. Os projetos compartilham as figuras da [defesa](defesa/). O [site](docs/index.html) funciona de forma estática. Para abri-lo localmente, execute `python -m http.server 8000 --directory docs` e acesse `http://localhost:8000`.

## Declaração de uso de inteligência artificial

Breno Braga Galvão utilizou o ChatGPT (OpenAI) na pesquisa bibliográfica, na organização dos argumentos, na redação e revisão dos materiais e na tradução do resumo. A ferramenta também gerou e revisou código para o tratamento dos dados, a comparação dos classificadores, as análises de sensibilidade, a preparação de mapas, gráficos e tabelas e o desenvolvimento do site. O ChatGPT também auxiliou a conferir os contornos sobre as imagens RGB. Nesta revisão foi usado o recurso Codex (GPT-6). O acervo não identifica a versão de cada uso anterior.

O ChatGPT auxiliou a leitura preliminar de imagens RGB em 611 das 1.082 referências, sendo 168 na Área 1 e 443 nas regiões externas. O autor definiu os rótulos finais. A ilustração da CAN-03 na defesa foi gerada pelo ChatGPT a partir do registro da CAN-08 e do valor medido para a CAN-03.

A IA preditiva compreende a comparação de oito classificadores, com reprodução em scikit-learn 1.8.0, o mapeamento pelo Extra Trees com NDVI e a consulta ao produto de altura CHMv2. A autoria e a validação dos dados, das fontes, do código e das conclusões cabem aos pesquisadores. Nenhuma ferramenta de IA é autora ou coautora.

Consulte a [declaração no site](https://brenobragagalvao.github.io/mestrado-arvores-urbanas/#uso-de-ia) e as diretrizes de referência da [Portaria CNPq nº 2.664/2026](https://www.in.gov.br/web/dou/-/portaria-cnpq-n-2.664-de-6-de-marco-de-2026-691779232) e da [Portaria CNPq nº 3.004/2026](https://www.in.gov.br/web/dou/-/portaria-cnpq-n-3.004-de-16-de-novembro-de-2026-745254401).
