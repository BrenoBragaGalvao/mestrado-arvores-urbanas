"""Geração dos projetos acadêmicos usando o consolidado."""
from pathlib import Path
import pandas as pd,json,re,shutil
P=Path('out')
J=json.load(open(P/'resultados_consolidados.json'))
refs=json.load(open('suporte/bibliografia.json'))
def num(n,k=4):return f'{n:.{k}f}'.replace('.',',')
def fmt(n):return f'{int(n):,}'.replace(',','.')
def tex(s):
    return str(s).replace('&',r'\&').replace('_',r'\_').replace('%',r'\%').replace('‐','-').replace('–','--').replace('—','---')
def t(key):return pd.DataFrame(J[key])
title='Identificação de Árvores Urbanas e Análise Exploratória de Porte e Proximidade com a Rede Elétrica'
repo='https://github.com/BrenoBragaGalvao/mestrado-arvores-urbanas'
names={'area1_caxias':'Área 1','sagrada_familia_caxias':'Sagrada Família','lomba_grande_novo_hamburgo':'Lomba Grande','cristo_rei_sao_leopoldo':'Cristo Rei'}
def rows(seq,sep=' & '):return '\n'.join(sep.join(map(str,r))+r' \\' for r in seq)
def tbl(head,seq,cap=None,th=False):
    b='l'+'r'*(len(head)-1)
    tab=r'\begin{tabular}{@{}'+b+r'@{}}\toprule '+rows([head])+r'\midrule'+'\n'+rows(seq)+r'\bottomrule\end{tabular}'
    if cap is None:return tab
    return '\n'+(r'\begin{table}[H]' if th else r'\begin{table}[!htbp]')+r'\centering\caption{'+cap+r'}\small\setlength{\tabcolsep}{3.2pt}\begin{adjustbox}{max width=\linewidth}'+tab+r'\end{adjustbox}\end{table}'+'\n'
distr=[[['Treino','Validação','Teste','Total'][i],fmt(r.sub_regioes),num(r.percentual,2),fmt(r.segmentos),fmt(r.referencias),fmt(r.arvores),fmt(r.gramineas)] for i,r in enumerate(t('distribuicao_experimental').itertuples())]
rgs=[[names[r.regiao],fmt(r.aceitos),fmt(r.segmentos),fmt(r.candidatos),fmt(r.zero)] for r in t('regioes').itertuples()]
comp=[[r.nome,num(r.historico),num(r.base),num(r.ajustado),num(r.ganho),num(r.sem_ndvi)] for r in t('comparacao_classificadores').itertuples()]
chm=[[['Ponto','1 m','2 m','3 m','4 m','5 m','Interno'][i],fmt(r.positivos),fmt(r.sem_altura),fmt(r.abaixo),fmt(r.porte1),fmt(r.porte2)] for i,r in enumerate(t('auditoria_chmv2').iloc[:7].itertuples())]
network=[[['2 a 6 m','Acima de 6 m'][i],fmt(r.total),fmt(r.intersecao),fmt(r.lateral),fmt(r.proximos),num(r.percentual,2)] for i,r in enumerate(t('proximidade_rede').iloc[:2].itertuples())]
test=t('metricas_teste').iloc[0]; delta=t('impacto_ndvi')
abstract=r"""A partir de quatro imagens Jilin-1 do Rio Grande do Sul, investigamos como a classificação de vegetação e a estimativa de altura podem orientar vistorias junto à rede elétrica. Construímos 5.645 recortes sem sobreposição. Cada recorte contém $258\times258$ pixels e cobre $129\times129$ m. Dos 206 recortes experimentais, 146 foram usados para treinamento, 31 para validação e 29 para teste. O Extra Trees sem NDVI, escolhido na validação, obteve F1-macro de 0,7578 no teste. Dos 734.547 segmentos candidatos, 495.525 apresentaram altura estimada de pelo menos 2 m. Entre os 379.972 acima de 6 m, 10.798 ficaram a até 3 m da projeção horizontal da rede aérea. A análise revela como a escolha do raio altera a atribuição de altura e delimita o uso dos resultados na seleção de locais para vistoria."""
english=r"""We assessed how canopy height and planimetric proximity can support inspection screening when independent labels cover only part of a mapped area. Four Jilin-1 scenes in southern Brazil yielded 5,645 non-overlapping tiles of $258\times258$ pixels. Each tile spans $129\times129$ m. We allocated 146 labeled tiles to training, 31 to validation and 29 to testing. Extra Trees without NDVI ranked first on validation and reached a test macro-F1 of 0.7578. Of 734,547 candidate segments, 495,525 had a five-metre canopy height maximum of at least 2 m. Of the 379,972 segments above 6 m, 10,798 were within 3 m of an overhead line in plan view. These counts describe segments. They do not establish physical contact or electrical risk."""
def bib():
    out=[r'\begin{thebibliography}{99}']
    for i,b in enumerate(refs):
        a=b['autores'];by=', '.join(a[:2]) if len(a)<=2 else a[0]+' et al.'
        out.append(r'\bibitem{r'+str(i)+'} '+tex(by)+', '+tex(b['titulo'])+r'. \emph{'+tex(b['periodico'])+'}, '+str(b['ano'])+r'. \href{https://doi.org/'+b['doi']+r'}{doi: '+tex(b['doi'])+'}.')
    out+=[r'\bibitem{meta} Meta e World Resources Institute. \emph{Mapping the World’s Forests with Greater Precision: Introducing Canopy Height Maps v2}, 2026. \href{https://ai.meta.com/blog/world-resources-institute-dino-canopy-height-maps-v2/}{Apresentação técnica}.',
          r'\bibitem{tge} Taylor Geospatial. \emph{Meta CHM v2}. Source Cooperative, 2026. \url{https://source.coop/tge-labs/meta-chm-v2}.',
          r'\bibitem{bdgd} ANEEL. \emph{Base de Dados Geográfica da Distribuidora}. RGE, código 396, referência de 31 de dezembro de 2025. \href{https://www.arcgis.com/home/item.html?id=19380ec7194a49409c429a149e2c50be}{Arquivo geográfico}.',r'\end{thebibliography}']
    return '\n'.join(out)
def paper(th):
    b=[]
    def w(s):b.append(s.strip()+'\n')
    def fig(i,cap,wide=False,arq='atlas_258'):
        env='figure*' if wide and not th else 'figure'
        w(r'\begin{'+env+'}'+('[H]' if th else ('[!t]' if wide else '[!htbp]'))+r'\centering\includegraphics[width='+('.875' if wide and not th else '')+r'\linewidth,page='+str(i)+']{'+arq+r'.pdf}\caption{'+cap+r'}\end{'+env+'}')
    def table(header,data,cap):w(tbl(header,data,cap,th))
    def sec(s):w((r'\clearpage' if th and s not in ['Dados e metodologia','Resultados da classificação'] else '')+r'\section{'+s+'}')
    def sub(s):w(r'\subsection{'+s+'}')
    common=r"""\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage[provide=*,english,brazilian]{babel}
\usepackage{graphicx,amsmath,amssymb,booktabs,adjustbox,float,placeins,url}
\usepackage[hidelinks,unicode]{hyperref}
\urlstyle{same}
\setlength{\emergencystretch}{2em}
\renewcommand{\refname}{Referências}
"""
    if th:
        w(r'\documentclass{quali}'+'\n'+common+r"""
\usepackage{setspace,indentfirst}
\usepackage[font=small,labelfont=bf]{caption}
\setlength{\parindent}{1.25cm}
\setlength{\parskip}{0pt}
\onehalfspacing
\title{"""+title+r"""}
\author{Breno Braga Galvão}
\orientador{\prof \dr Díbio Leandro Borges}{CIC/UnB}
\diamesano{16}{Dezembro}{2026}
\hypersetup{pdftitle={"""+title+r"""},pdfauthor={Breno Braga Galvão}}
\begin{document}
\begin{paginatitulo}\begin{center}
\logo\par\vspace{0.6cm}
{\large Universidade de Brasília\\ Instituto de Ciências Exatas\\ Departamento de Ciência da Computação}\par\vfill
{\Large\bfseries """+title+r"""\par}\vspace{1.2cm}
{\large Breno Braga Galvão\par}\vfill
Dissertação de Mestrado em Informática\\Versão Final\par\vspace{0.9cm}
Orientador Prof. Dr. Díbio Leandro Borges\\CIC/UnB\par\vfill
Brasília, 2026
\end{center}\end{paginatitulo}
\begin{paginatitulo}\section*{Resumo}"""+abstract+r"""
\par\medskip\noindent\textbf{Palavras-chave} — árvores urbanas, sensoriamento remoto, segmentação, validação espacial, rede elétrica.
\end{paginatitulo}
\begin{paginatitulo}\begin{otherlanguage}{english}\section*{Abstract}"""+english+r"""
\par\medskip\noindent\textbf{Keywords} — urban trees, remote sensing, image segmentation, spatial validation, overhead lines.
\end{otherlanguage}\end{paginatitulo}
{\singlespacing\sumario}""")
    else:
        w(r'\documentclass[conference]{IEEEtran}'+'\n'+common+r"""
\renewcommand{\IEEEkeywordsname}{Palavras-chave}
\hypersetup{pdftitle={"""+title+r"""},pdfauthor={Breno Braga Galvão e Díbio Leandro Borges}}
\begin{document}
\raggedbottom
\title{Identificação de Árvores Urbanas\\e Análise Exploratória de Porte\\e Proximidade com a Rede Elétrica}
\author{\IEEEauthorblockN{Breno Braga Galvão e Díbio Leandro Borges}
\IEEEauthorblockA{Departamento de Ciência da Computação, Universidade de Brasília\\Brasília, DF, Brasil}}
\maketitle
\begin{abstract}"""+abstract+r"""\end{abstract}
\begin{IEEEkeywords}Árvores urbanas, segmentação, validação espacial, altura do dossel, distribuição de energia.\end{IEEEkeywords}""")
    sec('Introdução')
    w(r"""Uma copa pode cobrir o traçado de um condutor na imagem e continuar vários metros abaixo dele. Também pode haver uma árvore alta ao lado de uma linha sem que as duas projeções se cruzem. Distinguir essas situações exige separar três perguntas. Que partes da imagem se parecem com vegetação arbórea? Qual é a altura indicada pelo produto de dossel nas imediações? A que distância horizontal fica a linha aérea mais próxima?

A primeira pergunta admite uma avaliação supervisionada com os rótulos disponíveis. A segunda depende da escala e da cobertura do raster de altura. A terceira é uma operação entre geometrias. A incerteza se propaga entre as etapas. Por exemplo, o máximo de altura de uma copa vizinha pode ser atribuído a um trecho de gramínea classificado incorretamente como árvore.

O objetivo geral é avaliar, em sub-regiões espacialmente separadas, a distinção entre segmentos de árvores e gramíneas e investigar o uso combinado de altura e distância horizontal para orientar inspeções. A primeira proposta compara classificadores. A segunda associa altura aos candidatos e estima a frequência de proximidade com a rede por classe de porte.""")
    if th:
        sub('Problema de pesquisa e objetivos específicos')
        w(r"""A questão central é quanto da evidência produzida pela classificação pode sustentar uma indicação espacial de vistoria. A resposta depende de conservar a identidade de cada recorte e de cada segmento até o cálculo final. Medir o desempenho apenas depois de remover os objetos sem altura confundiria o mérito do classificador com o da filtragem.

Os objetivos específicos são os seguintes.
\begin{enumerate}
\item Construir uma grade métrica comum às quatro imagens, controlar a duplicação de terreno e auditar os rótulos que permanecem elegíveis.
\item Comparar oito classificadores em partições idênticas e medir a variação associada ao NDVI e à otimização.
\item Investigar os zeros do CHMv2 e a sensibilidade da altura ao raio e ao limite do segmento.
\item Quantificar, em cada porte elegível, os casos de interseção em planta e de proximidade lateral com linhas aéreas.
\item Tornar a contagem reprodutível a partir dos identificadores dos objetos, das previsões arquivadas e da procedência dos dados.
\end{enumerate}""")
        sub('Escopo observacional')
        w(r"""As áreas da imagem incluem coberturas sem representação explícita na base de treinamento, como telhados, vias, solo exposto e sombras. A aplicação da decisão binária a todos os segmentos é uma extrapolação. No restante do texto, a expressão \emph{candidato} designa uma decisão do modelo. Uma árvore individual pode originar vários candidatos, e um único candidato pode incluir partes de mais de uma copa. O estudo não estima a população de árvores das cidades.""")
    sec('Revisão bibliográfica e fundamentos')
    sub('Da imagem ao objeto')
    w(r"""A análise orientada a objetos reúne pixels vizinhos para representar unidades com propriedades espectrais e espaciais compartilhadas \cite{r12}. A classificação de plantas urbanas em imagens de alta resolução ilustra a utilidade dessa abordagem em superfícies heterogêneas \cite{r3}. Aqui, as unidades resultam de uma segmentação sem rótulos de instância. A separação visual entre uma árvore e o gramado ao redor pode mudar com iluminação, escala e sombreamento.

Quickshift liga observações a vizinhos de maior densidade, respeitando um limite de distância \cite{r1}. O agrupamento utiliza informação espacial e de aparência. Bordas Canny descrevem mudanças locais de intensidade \cite{r11}. Uma copa com claros e sombras pode produzir maior densidade de bordas do que um gramado uniforme. Essa diferença perde especificidade diante de estruturas de telhados ou limites entre pavimento e sombra.

A combinação do vermelho com o infravermelho próximo realça contrastes associados à vegetação \cite{r2}. Como ambas as classes de interesse podem ser vegetadas, a capacidade de separar alvos fotossinteticamente ativos de outras superfícies não garante separação entre as duas classes estudadas.""")
    sub('Classificação supervisionada e dependência espacial')
    w(r"""Modelos lineares, métodos de vizinhança, classificadores de margem e conjuntos de árvores impõem diferentes formas de regularização \cite{r6,r14,r13,r10}. Uma fronteira flexível pode representar interações úteis e também se ajustar a peculiaridades de uma cena. O desempenho deve ser comparado com a mesma tarefa, o mesmo suporte de referência e a mesma separação espacial.

Quando observações próximas compartilham a mesma estrutura, uma divisão aleatória pode repartir sinais de uma copa entre treinamento e teste. Roberts et al. discutem a escolha de divisões de acordo com a estrutura de dependência e com o objetivo de inferência \cite{r0}. Neste estudo, a separação espacial é definida antes de ajustar os modelos. O erro estimado refere-se às posições reservadas dentro da área com rótulos.""")
    if th:
        sub('Hipóteses sobre a capacidade dos modelos')
        w(r"""A regressão logística estima uma probabilidade por uma função sigmoide de uma combinação linear. Ao limitar a magnitude dos coeficientes, a regularização reduz a influência de variações locais. O KNN usa vizinhanças no espaço de atributos. Sua interpretação depende da escala de cada variável e da escolha de distância. A SVM com núcleo radial depende tanto da penalidade quanto da extensão da vizinhança em torno dos vetores de suporte.

O Random Forest combina árvores com aleatoriedade nos exemplos e nas variáveis consideradas. O Extra Trees amplia a aleatoriedade dos limiares candidatos. O HistGradientBoosting ajusta modelos em sequência sobre representações discretizadas dos atributos. O Gaussian Naive Bayes trabalha com distribuições condicionais gaussianas e independência condicional. A suavização das variâncias pode alterar muito sua decisão quando os atributos têm ordens de grandeza distintas. O controle majoritário permite avaliar o que se obtém sem qualquer informação espectral.

Esses mecanismos motivam hipóteses verificáveis. Se a escala for decisiva para a SVM ou o KNN, versões com normalização interna deverão competir melhor nas dobras. Se a complexidade for excessiva, o desempenho no ajuste pode ficar muito acima do desempenho em blocos separados. O teste reservado não participa dessa investigação exploratória de parâmetros.""")
    sub('Altura e infraestrutura')
    w(r"""O produto ETH 2020 apresenta estimativas de altura do dossel em uma grade de 10 m \cite{r5}. O CHMv2 oferece uma representação mais detalhada \cite{meta,tge}. Um valor de dossel representa uma superfície estimada. O endereço espacial da maior altura em uma vizinhança importa tanto quanto o valor em metros.

Estudos de monitoramento combinam imagens, redes geográficas e observações tridimensionais \cite{r4,r9}. O presente recorte utiliza traçados bidimensionais da distribuição. Não há geometria da flecha dos cabos, levantamento das copas em três dimensões ou histórico de falhas com o qual validar uma probabilidade de ocorrência.""")
    sec('Dados e metodologia')
    fig(1,'Fluxo das duas propostas. As contagens de treino, validação e teste se referem a recortes com rótulos independentes do CHMv2.',True)
    sub('Uma grade e quatro fontes de imagem')
    w(r"""As quatro cenas Jilin-1 cobrem a Área 1 e Sagrada Família, em Caxias do Sul, Lomba Grande, em Novo Hamburgo, e Cristo Rei, em São Leopoldo. As imagens RGB têm três bandas de 8 bits. Os produtos multiespectrais contêm quatro bandas de 16 bits. Conferiram-se os oito arquivos pelo resumo SHA-256, sistema de coordenadas, dimensões, transformação afim e tamanho do pixel. O sistema comum é SIRGAS 2000 / UTM zona 22S, EPSG 31982.

A grade parte do canto superior esquerdo da imagem RGB da Área 1. Cada quadrado reúne $258^2=66.564$ pixels de 0,50 m e ocupa $129^2=16.641$ m$^2$, ou 1,6641 ha. As janelas foram lidas das imagens originais. Para conciliar deslocamentos entre as origens dos rasters, aplicou-se interpolação bilinear aos canais contínuos e vizinho mais próximo às máscaras. A aceitação exigiu cobertura total, máscaras válidas em todas as bandas e respeito ao polígono de estudo da Área 1.

A Área 1 teve precedência na interseção com Sagrada Família. A verificação combinou chaves de grade, assinaturas de pixels, interseção geométrica e comparação entre a área somada e a área da união. Uma borda comum tem área nula e não representa sobreposição de terreno.""")
    fig(20,'Cobertura aceita no Rio Grande do Sul. À esquerda, as duas imagens de Caxias do Sul. À direita, São Leopoldo e Novo Hamburgo.')
    if th:
        table(['Origem','Linhas','Colunas','Bandas RGB/MS','Resolução'],[[names[n],fmt(v['rgb']['linhas']),fmt(v['rgb']['colunas']),'3 / 4','0,50 m'] for n,v in json.load(open(P/'origens.json'))['imagens'].items()],'Metadados dos rasters RGB de origem e composição dos dois produtos.')
        w(r"""Os retângulos originais da Área 1 e de Sagrada Família compartilham 12,21 km$^2$. Ao reservar a extensão da primeira cena, também se deixam de usar células externas que a interceptariam apenas em parte. Essa decisão conservadora preserva a identidade espacial de cada local. A assinatura dos pixels complementa a geometria, pois imagens reamostradas do mesmo terreno podem produzir sequências numéricas diferentes.

Para cada célula, o manifesto registra linha, coluna, limites projetados, coordenadas geográficas do centro, número de pixels válidos, arquivos de origem e atributos de participação experimental. O identificador do segmento concatena a chave espacial e o rótulo local do Quickshift. A verificação de unicidade usa o par completo.""")
    sub('Segmentação e atributos')
    w(r"""Cada recorte RGB passou pelo Quickshift, com conversão para Lab, largura de núcleo 3, distância máxima 5, razão de cor 0,04 e semente 42. O algoritmo trabalha separadamente em cada janela. A identidade dos objetos não atravessa a borda. O tamanho dos segmentos varia livremente.

A sequência física de bandas multiespectrais foi conferida contra a documentação e as assinaturas do inventário Jilin-1. A leitura nas posições 3, 2, 1 e 4 restitui vermelho, verde, azul e infravermelho próximo. Para cada segmento, calcularam-se a média do brilho $V$ em HSV, a proporção de bordas Canny no NIR dividido por 10.000, com $\sigma=1$, e a média do índice calculado por pixel,
\begin{equation}
\mathrm{NDVI}=\frac{\mathrm{NIR}-R}{\mathrm{NIR}+R}.
\end{equation}
O processamento verifica o denominador antes da divisão e interrompe a extração se houver um atributo não finito. As coordenadas, a altura e os identificadores permanecem fora das variáveis preditoras.""")
    fig(4,'Recorte SR\\_067321, Área 1. A máscara verde indica as decisões positivas. A borda de uma via ou edificação pode produzir textura semelhante à da vegetação.',True)
    sub('Referências e separação entre conjuntos')
    w(r"""Os arquivos de pontos contêm 257 rótulos de árvore e 253 de gramínea. A origem é a anotação fornecida no projeto. Os arquivos não individualizam observador, protocolo ou data de campo. A vinculação espacial resultou em 483 segmentos distintos com rótulo. Onze recortes rotulados, com 20 referências, formaram faixas de separação. Os demais 206 recortes compõem a avaliação.

As três outras cenas dispõem de referências automáticas na avaliação anterior. A regra antiga atribuía gramínea ao máximo zero e árvore às alturas a partir de 5 m. A documentação do raster admite tanto zero real como ausência de informação no mesmo código \cite{tge}. Usar esses alvos para validar a classificação e em seguida caracterizar o porte pelo mesmo produto introduziria circularidade. Por essa razão, as decisões supervisionadas usam apenas os pontos originais. Todas as imagens participam do mapeamento.""")
    table(['Conjunto','Rec.','\\%','Seg.','Rót.','Árv.','Gram.'],distr,'Distribuição por recortes. A coluna de segmentos inclui todos os objetos nas células. As duas últimas colunas somam os rótulos.')
    w(r"""A escolha das faixas considerou todas as combinações de duas linhas ou colunas de guarda e as permutações dos três papéis. O custo soma os desvios absolutos da meta de 70/15/15 por recorte, os desvios por classe com peso 0,25 e a fração de recortes rotulados retirada com peso 0,55. Exigiram-se pelo menos dez referências de cada classe em cada conjunto. O desempate usa semente 42. Nenhum atributo espectral ou resultado de modelo entrou nesse cálculo.

As colunas 5 e 10 separaram os blocos. As distâncias mínimas entre polígonos de treino e validação, treino e teste e validação e teste foram, respectivamente, 774, 129 e 129 m. Uma célula inteira supera o diâmetro de 10 m da consulta de altura e impede que os conjuntos compartilhem bordas. Ainda pode haver semelhança espacial de paisagem em distâncias maiores.""")
    fig(3,'Localização dos recortes experimentais. Os espaços em branco não fazem parte dos três conjuntos.')
    if th:
        w(r"""As sub-regiões com rótulo representam uma parte pequena do domínio. Das 5.645 células aceitas, 217 têm pelo menos uma referência original distinta. As 5.428 sem referência servem exclusivamente ao mapeamento. As 11 células de guarda mantêm a informação cartográfica e não entram na avaliação. Assim, o denominador usado para a meta de alocação é 206.

A verificação de coincidência considera identificador da referência, posição, chave do segmento e bloco espacial. A ausência de sobreposição é demonstrável geometricamente. Não há identificadores botânicos de indivíduos que permitam provar a identidade de cada árvore de forma independente. A distância de guarda reduz a possibilidade de que a mesma copa apareça em conjuntos distintos. Não autoriza concluir independência estatística de toda a vegetação.

As decisões anteriores sobre atributos e método já haviam utilizado pontos dessa área. O termo reservado se aplica à divisão atual. A qualidade de generalização para outra cidade exigiria um novo conjunto de anotações independentes nessa cidade.""")
    sub('Ajuste e seleção')
    w(r"""Reservaram-se 313 segmentos rotulados para treinamento. Cada família preditiva foi avaliada com a configuração de referência e 32 combinações amostradas com semente 42, com e sem NDVI. O controle Dummy manteve a classe majoritária. Com as duas representações, foram avaliadas 464 configurações em quatro dobras internas, totalizando 1.856 ajustes de validação cruzada.

No treino, os recortes foram agrupados em blocos de duas linhas por duas colunas. Quatro faixas contíguas de blocos formaram as dobras. O ajuste de cada dobra excluiu os vizinhos imediatos, inclusive os diagonais, das células avaliadas. Os parâmetros da padronização foram estimados exclusivamente nas observações de ajuste. Não houve imputação. O maior F1-macro médio determinou a configuração de cada família e representação. Em caso de empate, preferiu-se o menor desvio entre dobras e, depois, a primeira combinação.

A seleção na validação externa às dobras considerou F1-macro, AUC e menor dispersão entre blocos, nessa ordem, com enumeração fixa para resolver equivalências. A SVM utilizou a margem assinada para a curva ROC. Para os demais modelos, utilizou-se a coluna de probabilidade de árvore, codificada como 1. O modelo selecionado permaneceu ajustado apenas ao treino. A avaliação final incluiu os contrastes de NDVI especificados antes do teste.""")
    if th:
        table(['Modelo','Busca interna'],[
          ['Logística','Penalidade, C, solucionador, pesos e iterações'],
          ['KNN','3 a 65 vizinhos, distâncias L1 e L2, pesos e escala'],
          ['Extra Trees','80 a 250 árvores, profundidade, folha, divisão, atributos e pesos'],
          ['HistGradientBoosting','Taxa, iterações, profundidade, folhas e regularização L2'],
          ['SVM RBF','C, escala do núcleo, pesos e normalização'],
          ['Gaussian NB','Suavização de variância, escala e probabilidades a priori'],
          ['Random Forest','Parâmetros de árvores e reamostragem com reposição'],
          ['Dummy','Classe mais frequente, sem busca']],'Dimensões de busca. Cada combinação e seus resultados constam do registro de otimização.')
        w(r"""Na linha de base, a logística utilizou penalidade L2 e $C=0{,}1$, o KNN usou 35 vizinhos e a SVM radial adotou $C=0{,}2$. Os dois conjuntos de árvores usaram 100 estimadores, profundidade 4, mínimo de 15 amostras por folha e todas as variáveis disponíveis para divisão. A configuração de referência de boosting utilizou 60 etapas, taxa de 0,05, três folhas, mínimo de 30 exemplos por folha e penalização L2 de 5. O Gaussian NB partiu de suavização $10^{-3}$. As ordens de amostras foram mantidas entre atributos e alvos, e a busca não registrou alertas de convergência.

O custo computacional também difere. A regressão logística envolve um produto escalar por objeto, enquanto o ensemble selecionado requer a consulta de 150 árvores. Para evitar que o custo determine oportunisticamente o vencedor, a comparação foi feita com a regra de seleção fixada no manifesto. O custo ajuda a interpretar a viabilidade do mapeamento, sem alterar o critério estatístico.""")
    sub('Métricas e incerteza')
    w(r"""Definimos $F1_c=2VP_c/(2VP_c+FP_c+FN_c)$ para cada classe $c$. O F1-macro é a média aritmética dos dois valores. Se uma classe não aparece no bloco nem nas previsões, seu F1 é definido como zero para o resumo local. Por isso, o desvio entre blocos descreve heterogeneidade e não equivale ao erro padrão da pontuação global.

O intervalo percentil de 95\% foi calculado por 4.000 reamostragens de blocos de duas por duas células com reposição, somando as matrizes de confusão antes de calcular o F1-macro. As diferenças entre versões de NDVI usaram os mesmos blocos sorteados. Os 16 blocos no teste, com dois a dez rótulos cada, limitam a precisão do intervalo.""")
    sub('Altura em disco métrico')
    w(r"""O polígono de cada segmento foi reconstruído pela união dos pixels do rótulo. Para evitar centroides fora de formas côncavas, utilizamos um ponto de superfície e verificamos sua inclusão. O CHMv2 foi consultado no raster contínuo, inclusive além das bordas dos recortes RGB. Os centros dos pixels no sistema Web Mercator foram transformados para UTM. Para o segmento $s$ com ponto $p_s$, a estimativa foi
\begin{equation}
H_r(s)=\max_{i\in V:\,\|q_i-p_s\|_2\leq r} h_i,
\end{equation}
em que $q_i$ é o centro do pixel e $V$ representa o suporte numérico válido. O pixel que contém o ponto foi verificado separadamente e pertence ao disco de 5 m. Entre máximos iguais, conservou-se o pixel mais próximo.

A análise principal usa $r=5$ m por definição do protocolo. Repetiu-se a consulta de 1 a 4 m e restringiu-se o disco de 5 m ao próprio polígono para investigar contribuições externas. Excluíram-se valores mascarados, negativos, não finitos e o código 255. Um máximo zero permaneceu identificado separadamente como ausência de sinal positivo. Alturas positivas abaixo de 2 m ficam fora da tabela principal. O primeiro porte abrange $2\le H\le6$ m e o segundo, $H>6$ m. Esses limites operacionais não constituem norma de segurança.""")
    sub('Distância à rede aérea')
    w(r"""A base de distribuição da RGE, código 396, tem referência em 31/12/2025 \cite{bdgd}. Mantiveram-se os traçados com os tipos de instalação aéreos previstos no projeto. A distância é o menor afastamento em planta entre o polígono do segmento e as linhas consultadas em UTM. A busca espacial até 3 m determina três situações mutuamente exclusivas. Distância zero indica interseção, $0<d\le3$ m indica proximidade lateral, e os demais casos ficam fora da faixa. Cada segmento contribui uma vez, ainda que intercepte várias linhas. A posição dos postes é usada para conferir cobertura.""")
    sec('Resultados da classificação')
    sub('Cobertura e qualidade da segmentação')
    w(r"""A auditoria encontrou 5.645 recortes completos, 375.753.780 pixels e 1.188.020 segmentos. A área da união correspondeu à soma das células, 93.938.445 m$^2$. Nenhum par aceito apresentou interseção de área positiva ou identidade de conteúdo. A contagem inclui 5.428 recortes sem referência, 11 na separação e 206 experimentais. Apenas os 463 segmentos rotulados nesses últimos sustentam a comparação de modelos.

O tamanho mediano foi de 258 pixels por segmento. Encontramos 263 segmentos com até quatro pixels e o maior continha 3.460. A mudança da grade alterou a área em pixels de 257 dos 481 pontos comparáveis com a versão anterior. O resultado evidencia sensibilidade à posição das bordas. Sem polígonos individuais de copa, não é possível estimar diretamente a taxa de fragmentação ou de fusão de indivíduos.""")
    table(['Fonte','Recortes','Segmentos','Candidatos','Máx. zero'],rgs,'Cobertura e decisões de mapeamento. O máximo refere-se ao CHMv2 em 5 m.')
    if th:
        fig(2,'Distribuição dos recortes aceitos por origem. Cada painel usa sua própria extensão.')
        w(r"""Os pontos originais geraram 256 segmentos distintos de árvore e 227 de gramínea. O agrupamento de anotações coincidentes preserva a contribuição unitária do objeto. As faixas de guarda deixaram 241 árvores e 222 gramíneas no experimento. A amostra do teste tem 50 árvores entre 76 rótulos, proporção superior às 149 entre 313 observações de treinamento. A composição local das classes, portanto, também varia entre as partições.

No treinamento, a correlação de Pearson do NDVI com o brilho foi de aproximadamente $-0{,}421$ e com as bordas, $0{,}104$. Brilho e bordas apresentaram correlação de $-0{,}099$. Esses coeficientes indicam que os atributos capturam aspectos diferentes da imagem. A decisão sobre o índice depende, contudo, de seu desempenho em locais separados.""")
    sub('Comparação controlada e escolha do classificador')
    table(['Classificador','Hist.','Base','Ajuste','Ganho','Sem'],comp,'F1-macro. Hist. é a média regional antiga com pseudo-rótulos. Base e ajuste usam NDVI na nova validação. Ganho é ajuste menos base. Sem é a versão ajustada sem NDVI.')
    w(r"""A comparação com NDVI mostra o maior ganho para o Gaussian Naive Bayes, de 0,7251 para 0,8866. O ajuste selecionou padronização, probabilidades iguais a priori e suavização de $10^{-8}$. A melhora é compatível com a sensibilidade do modelo à escala das variâncias. Como os três parâmetros mudaram conjuntamente, não se pode atribuir o ganho a um único componente.

O Extra Trees e o HistGradientBoosting melhoraram 0,0510 e 0,0485, respectivamente. KNN e Random Forest conservaram o F1 de validação com NDVI. A logística e a SVM perderam 0,0130 e 0,0112. A otimização escolhe combinações em outras posições da grade e pode reduzir o desempenho em uma validação específica.""")
    fig(5,'F1-macro dos oito classificadores na mesma validação. O controle majoritário não recebeu otimização.',True)
    w(r"""O Extra Trees sem NDVI atingiu o maior F1-macro de validação, 0,9040. A configuração congelada tem 150 árvores, profundidade máxima 8, fração de atributos 0,67, mínimo de 24 exemplos por folha, cinco por divisão e pesos equilibrados. O modelo usa brilho e densidade de bordas no NIR, sem padronização, com decisão positiva acima de 0,5. A pontuação média interna de 0,7553 já indicava que o valor de validação poderia ser otimista.""")
    if th:
        q=pd.read_csv(P/'hiperparametros_otimizados.csv').query("ndvi==1")
        table(['Modelo','Ajuste interno','Fora da dobra','DP','AUC média'],[[v.modelo,num(v.f1_ajuste),num(v.media),num(v.dp),num(v.auc)] for v in q.itertuples()],'Desempenho interno das configurações selecionadas com NDVI. O primeiro par de medidas é F1-macro.')
        w(r"""Há uma diferença relevante entre desempenho de ajuste e desempenho em áreas mantidas fora da dobra. O KNN por distância atingiu 1,000 no próprio ajuste e 0,809 nas dobras. Uma amostra é vizinha de si mesma durante a reaplicação no treino. Para o Random Forest, as respectivas médias foram 0,936 e 0,773. O contraste é compatível com aprendizagem de variações locais, sem estabelecer sozinho uma causa para a perda.

A logística com NDVI atingiu a maior média de F1 nas dobras internas entre as configurações finais com NDVI, aproximadamente 0,830. Esse resultado e o menor desvio do Extra Trees sem NDVI, aproximadamente 0,011 entre as quatro dobras, ajudam a separar flexibilidade e estabilidade. A pequena amostra de validação não permite declarar superioridade universal da família selecionada.""")
    sub('Por que a regressão logística liderava antes?')
    w(r"""A recontagem histórica reproduziu a média 0,7939 da logística nas três regiões avaliadas com referências automáticas. Em Sagrada Família, o Random Forest e a SVM classificaram como árvore 778 e 751 dos 892 objetos que a regra de altura chamava de gramínea. A logística fez isso em 323. A SVM ainda ordenava os exemplos com AUC próxima de 0,819. Boa ordenação e uma decisão binária desfavorável são compatíveis quando muda a distribuição dos atributos.

Em Lomba Grande, o Extra Trees reduziu de 287 para 261 os positivos discordantes em relação à logística, mas elevou de 49 para 71 os negativos discordantes. O saldo foi uma diferença de apenas 0,0004 de F1-macro a favor do Extra Trees. Em Cristo Rei houve 425 positivos discordantes no Extra Trees e 167 na logística. A vantagem média da logística é explicável em parte por esse padrão de erros. A alteração simultânea da distribuição, dos rótulos e do domínio impede identificar uma causa isolada.""")
    if th:
        h=pd.read_csv(P/'historico_atributos.csv')
        table(['Origem','Rótulo antigo','N','Brilho','Bordas','NDVI'],[[names.get(r.regiao,'Área 1'),{'arvore':'Árvore','graminea':'Gramínea'}[r.classe],r.n,num(r.mean_intensity),num(r.mean_edges),num(r.mean_ndvi)] for r in h.itertuples()],'Médias históricas dos atributos. Fora da Área 1, os rótulos são derivados de altura.')
        w(r"""Nas referências antigas da Área 1, o NDVI médio era próximo entre árvores e gramíneas. Em Cristo Rei, a separação entre os grupos de altura foi maior. A densidade de bordas dos objetos de altura zero também mudou de região para região. Ao receber distribuições distintas das que determinaram os limiares das árvores, o conjunto pode encaminhar observações de referência zero para folhas de classe positiva. Isso constitui uma hipótese consistente com as médias, que exigiria rótulos externos independentes para ser verificada. A auditoria de classe positiva, ordem das linhas, cálculo da margem e contagem dos erros não revelou uma inversão global que explicasse a ordenação anterior.""")
    sub('Teste reservado e efeito do NDVI')
    w(r"""Dos 76 segmentos reservados, o modelo selecionado identificou corretamente 40 árvores e 19 gramíneas. Houve sete falsos positivos e dez falsos negativos. O F1-macro foi 0,7578, com intervalo por blocos de 0,4927 a 0,8952 e desvio entre blocos de 0,1093. O F1 de árvore foi 0,8247 e o de gramínea, 0,6909. A precisão para árvore foi 0,8511, a sensibilidade 0,8000, a especificidade 0,7308 e a acurácia balanceada 0,7654.""")
    table(['Versão','F1-macro','Acurácia','AUC'],[[['Sem NDVI','Com NDVI','Diferença'][i],num(r.f1),num(r.acuracia),num(r.auc)] for i,r in enumerate(delta.itertuples())],'Extra Trees no teste. A diferença é calculada antes do arredondamento.')
    fig(6,'Matriz do modelo congelado e curvas ROC das duas versões no teste.',True)
    w(r"""O contraste com NDVI apresentou F1-macro de 0,8327, ganho de 0,0749 no teste, apesar de ter obtido resultado inferior na validação. Os hiperparâmetros foram ajustados em separado para as duas versões. Um contraste adicional, conservando os parâmetros do vencedor e apenas acrescentando o NDVI, atingiu 0,8407 no teste. Ambos foram fixados antes da leitura dos resultados finais.

Dos 16 blocos, quatro melhoraram, onze empataram e um piorou na comparação com buscas separadas. O intervalo pareado da diferença foi de $-0{,}0084$ a $0{,}2109$. O ganho agregado merece investigação, mas não é uniforme. Manteve-se a escolha feita na validação para toda a inferência.""")
    if th:fig(7,'Diferença pareada de F1-macro por bloco. A convenção de duas classes é mantida mesmo nos blocos com apenas uma classe observada.')
    sec('Altura, porte e proximidade com a rede')
    sub('O que significa um máximo igual a zero?')
    w(r"""A versão anterior registrava 146.728 casos sem porte em 642.490 candidatos. A releitura dos valores arquivados mostrou que todos tinham máximo igual a zero. Em cada um dos 5.698 recortes antigos, conferiu-se ainda uma coordenada de segmento contra o raster contínuo, sem divergências no raio de 5 m. A amostra afasta a hipótese de omissão generalizada do raio. Não identifica a causa de cada zero.

Na grade atual, 734.547 segmentos foram classificados como candidatos. No ponto central, 302.455 registraram zero. Ao buscar o máximo até 5 m, 81.124 adquiriram sinal positivo e 221.331 permaneceram com zero, 30,13\% dos candidatos. Não se observaram lacunas de cobertura nem códigos inválidos nos discos completos. Permanecem indistinguíveis o zero real e a ausência codificada como zero \cite{tge}. Comparar diretamente os totais de duas versões confundiria mudanças na grade e no classificador.""")
    table(['Método','Positivos','Sem sinal','$<2$ m','2 a 6 m','$>6$ m'],chm,'Sensibilidade da altura. Positivos inclui alturas maiores que zero. A coluna abaixo de 2 m contém somente valores positivos. Interno restringe o disco de 5 m ao segmento.')
    w(r"""Na consulta restrita ao segmento, 150 objetos não continham um centro de pixel válido do raster no disco. Em 194.923 candidatos com máximo positivo, o centro do pixel escolhido ficou fora da geometria. Em 159.791 casos, o máximo completo superou o máximo interno disponível. Outros 11.061 registros positivos, potencialmente sobrepostos a esse grupo, compartilharam a posição do máximo com outro segmento. Máximos repetidos sugerem dependência entre segmentos e não permitem contar copas individuais.""")
    fig(17,'Exemplo de Sagrada Família. O ponto indica 0 m e a busca encontra 5 m a 4,67 m, fora do segmento. O máximo interno continua igual a zero.',True)
    if th:
        fig(8,'Contagem de segmentos por regra de extração. A coluna sem sinal positivo abrange os centros ausentes no cálculo restrito.')
        w(r"""Uma verificação adicional cruza os candidatos com os rótulos reservados. Dos sete falsos positivos do teste, seis tinham máximo zero e um tinha máximo superior a 6 m. Dos 40 verdadeiros positivos, seis também tinham máximo zero. Descartar esses objetos antes de calcular as métricas esconderia tanto erros quanto acertos do classificador.

O código zero pode estar associado a coberturas baixas, falhas do produto ou diferenças de posicionamento e de data. A presença de telhados e ruas também exige cautela na interpretação dos polígonos. A aplicação binária não contém uma classe que absorva essas superfícies. Não há evidência suficiente para decompor o total de zeros entre as possíveis causas.

As figuras do apêndice incluem objetos de todas as cenas, um falso positivo confirmado por rótulo e exemplos de máximos compartilhados. A amostra foi definida por tipo de ocorrência. Ela permite verificar o mecanismo geométrico sem estimar sua prevalência por interpretação visual.""")
    sub('Verificação de campo e alometria')
    w(r"""A amostra de dez árvores da Candangolândia, DF, foi confrontada com as estimativas manuais informadas pelo pesquisador com o aplicativo HeightCzech. A releitura do CHMv2 em 5 m resultou em erro absoluto médio de 1,60 m, raiz do erro quadrático médio de 1,99 m e viés de $+0{,}14$ m, calculado como estimativa menos valor manual. Os valores ETH 2020 arquivados deram erro absoluto médio de 2,76 m. O raio de 2 m resultou em 1,30 m de erro absoluto médio nessa amostra. Os 5 m são o critério operacional predefinido e não o ótimo demonstrado por esses dez casos.

Em uma análise anterior distinta, onze famílias de equações foram adaptadas para aproximar a altura do CHMv2 a partir do diâmetro circular equivalente de segmentos associados a 257 pontos de árvore em Caxias do Sul \cite{r7,r8}. A direção do ajuste foi modificada em relação ao estudo de largura de copa. As famílias não superaram o controle constante nas estimativas históricas fora das dobras. Preservou-se, portanto, a leitura direta do produto. A comparação com uma superfície modelada é uma avaliação de aproximação, sem validação independente da altura local.""")
    if th:
        fig(12,'Comparação exploratória na Candangolândia. Os dez valores ETH provêm da tabela histórica pareada. O CHMv2 foi relido nas coordenadas arquivadas.')
        campo=pd.read_csv(P/'campo.csv')
        table(['Árvore','Manual','ETH 2020','Pixel','Raio 2 m','Raio 5 m'],[[r.arvore,num(r.manual_informado_m,1),r.ETH2020_m,r.r0,r.r2,r.r5] for r in campo.itertuples()],'Alturas em metros na amostra do DF. Cada linha é uma árvore medida.')
        w(r"""O pareamento usa as coordenadas e a transcrição preservada da folha de campo. A amostra é dirigida e a incerteza da medição manual não está quantificada. As diferenças entre o período de aquisição dos produtos, a data das observações e a localização do topo da copa podem contribuir para o erro. A extrapolação direta do erro médio do DF ao Rio Grande do Sul não é sustentada pelo desenho amostral.

A avaliação alométrica usa $D_{eq}=2\sqrt{A/\pi}$ para transformar a área $A$ do segmento em um diâmetro equivalente. A proxy pode representar apenas uma parte da copa. A família de funções foi adaptada com parâmetros recalibrados. Recalcularam-se os erros das previsões históricas por ponto e repetiram-se os ajustes com divisão espacial, registrando-se separadamente as duas execuções.""")
        al=pd.read_csv(P/'alometria_recalculada.csv').query("alvo=='raio5'").pivot(index='familia',columns='bloco',values='mae')
        an=pd.read_csv(P/'alometria/v3_11_familias_meta_resumo.csv').query("alvo=='altura_meta_max_5m_m'").pivot(index='modelo',columns='bloco_m',values='mae_vs_meta_m')
        trad={'Controle_constante':'Controle constante','Selecao_aninhada':'Seleção interna','Logaritmico':'Logarítmica','Logistico':'Logística','Curva_S':'Curva S','Quadratico':'Quadrática','Cubico':'Cúbica','Inverso':'Inversa'}
        table(['Família','Ant. 250','Ant. 500','Rep. 250','Rep. 500'],[[trad.get(n,n),num(r['250m'],3),num(r['500m'],3),num(an.loc[n,250],3),num(an.loc[n,500],3)] for n,r in al.iterrows()],'Erro absoluto médio em metros frente ao CHMv2 de 5 m. Ant. preserva as previsões arquivadas e Rep. repete o ajuste. As escalas de 250 e 500 m pertencem exclusivamente à análise histórica de alometria.')
        w(r"""Os valores por família diferiram entre o processamento histórico e a repetição. A mudança de ambiente e a forma de distribuir grupos empatados entre dobras são hipóteses, sem atribuição causal confirmada. Na série antiga, os menores erros entre as famílias foram 4,802 e 4,731 m, contra 4,778 e 4,665 m do controle. A repetição manteve a vantagem do controle. A conclusão é limitada a estas entradas e funções. Ela não descarta a utilidade de alometria com medições reais de copa, espécie e condições de sítio.""")
        fig(21,'Comparação das previsões arquivadas do ensaio alométrico. A posição horizontal representa o erro, de modo que valores menores são preferíveis.')
    sub('Dois portes e uma distância em planta')
    w(r"""Dos 734.547 candidatos, 17.691 tiveram altura positiva inferior a 2 m e 221.331 permaneceram sem sinal positivo. Os 495.525 elegíveis dividem-se entre 115.553 de 2 a 6 m (23,32\%) e 379.972 acima de 6 m (76,68\%). As quatro parcelas reconciliam o total de candidatos sem remover qualquer caso da avaliação de classificação.""")
    table(['Porte','Total','$d=0$','Lateral','Próximos','\\%'],network,'Proximidade por porte. Lateral corresponde a distância positiva até 3 m. O denominador é o total da linha.')
    w(r"""Entre os candidatos acima de 6 m, 6.687 interceptaram a rede em planta e 4.111 ficaram na faixa lateral, totalizando 10.798 (2,84\%). Entre 2 e 6 m foram 8.354 (7,23\%). Assim, o maior número absoluto no porte alto convive com uma proporção menor. A quantidade mapeada em cada origem e a extensão de linhas no território condicionam esse contraste.""")
    fig(10,'Exemplo na Área 1. As interseções foram calculadas com os polígonos completos dos segmentos e a rede aérea em planta.',True)
    if th:
        fig(11,'Proximidade horizontal por origem e porte. O percentual local tem denominador próprio.')
        net=t('proximidade_rede')
        table(['Origem','Porte','Total','Interseção','Lateral','Próximos','\\%'],[[names[r.regiao],r.porte,fmt(r.total),fmt(r.intersecao),fmt(r.lateral),fmt(r.proximos),num(r.percentual,2)] for r in net.iloc[2:].itertuples()],'Triagem por origem. O porte 1 inclui os dois limites de 2 e 6 m. O porte 2 começa acima de 6 m.')
        cov=pd.read_csv(P/'cobertura_rede.csv')
        table(['Origem','Linhas na união (km)','Postes na união'],[[names[r.regiao],num(r.linhas_km,2),fmt(r.postes)] for r in cov.itertuples()],'Cobertura da rede nos polígonos aceitos. O recorte espacial dos postes segue a mesma união de células.')
        w(r"""Na Área 1, os 7.722 postes do retângulo da imagem original passam a 6.660 no conjunto de recortes aceitos. A diferença decorre da mudança de domínio. Contar postes no retângulo e comparar esse número ao de candidatos restritos à grade introduziria denominadores espaciais incompatíveis. Os postes não substituiram os traçados na medição de proximidade.

A proporção próxima da rede para o porte mais alto variou de 1,57\% em Lomba Grande a 13,33\% na Área 1. A diferença não permite concluir que um município apresenta risco maior. A composição de coberturas, a densidade da rede e o desempenho desconhecido da classificação fora da região rotulada podem produzir parte do contraste.""")
    sec('Discussão e limitações')
    w(r"""A principal contribuição aplicada é conservar a ligação entre a célula que suporta o experimento, a geometria que recebe a classificação, o pixel de altura escolhido e a linha que determina a triagem. A consulta restrita permite distinguir a recuperação de sinal da simples incorporação de altura externa. O ponto de origem do máximo pode ser verificado antes de encaminhar uma indicação à inspeção.

O procedimento integra técnicas já descritas para objetos urbanos, aprendizado de máquina e monitoramento da vegetação \cite{r3,r6,r4,r9}. A contribuição própria está no desenho, na execução e na auditoria conjunta nessas cenas. O estudo não estabelece prioridade mundial do método.

A precisão medida nos pontos de árvore e gramínea pode diferir da precisão ao aplicar a regra sobre telhados, vias ou solo. As referências externas disponíveis não permitem calcular a precisão independente para as outras cidades. Além disso, a imagem e o produto de altura não têm simultaneidade assegurada. A data de referência da rede é posterior à aquisição nominal das cenas externas de fevereiro de 2025. Uma árvore removida ou uma nova linha podem produzir divergências legítimas.

A altura próxima à posição do segmento é um indicador de contexto. A distância horizontal não contém a componente vertical necessária para inferir contato. Nem a taxa de proximidade nem o F1 do classificador podem ser convertidos em probabilidade de acidente.""")
    if th:
        sub('Ameaças à validade e desenho de uma verificação futura')
        w(r"""A validade interna depende da rastreabilidade dos pontos. Conferir coordenadas e remover repetições permite assegurar que cada objeto participa uma única vez. A própria consulta às frequências de classe para estratificar a divisão faz parte do desenho e deve ser distinguida do uso de previsões para escolher uma partição. A divisão foi fixada antes dos ajustes.

A validade de construto é afetada pela definição de árvore. Uma copa não coincide necessariamente com um superpixel. Em particular, a repetição de um pixel máximo em várias geometrias pode inflar contagens sem alterar a cobertura vegetal. Uma análise posterior deveria delimitar copas de referência e distinguir fragmentação, fusão e omissão por indivíduo.

A validade externa requer pontos adquiridos sem consultar o mapa usado como preditor auxiliar de altura. Uma ampliação útil incluiria amostragem estratificada por cena, cobertura urbana, distância e porte, com seleção também de negativos. Inspecionar somente os mais altos e próximos impediria estimar a taxa de omissões. O desenho deve prever nova área de teste que não tenha participado das decisões históricas.

Para investigar a incerteza da triagem, recomenda-se medir a posição dos condutores, a projeção de copa e a altura individual no mesmo período. A comparação de resultados ao variar a distância de guarda e ao bloquear áreas maiores permitiria avaliar a dependência espacial residual. Essas etapas permanecem como trabalho futuro.""")
    sec('Conclusões')
    w(r"""O teste por blocos da área rotulada resultou em F1-macro de 0,7578 para o Extra Trees sem NDVI. O ganho observado com NDVI no teste, em sentido oposto ao da validação, justifica nova avaliação independente antes de alterar o modelo. No mapeamento completo, 10.798 segmentos com altura estimada acima de 6 m atenderam ao critério horizontal de até 3 m.

O raio de 5 m atribuiu sinal positivo a 81.124 candidatos que tinham zero no ponto central. Parte desse sinal veio de fora do segmento. A recomendação é examinar a geometria e a origem da altura nos locais selecionados e preservar a distinção entre um candidato cartográfico e uma árvore verificada em campo.""")
    sub('Disponibilidade e reprodutibilidade')
    w(r"""O \href{"""+repo+r"""}{repositório do projeto} registra código, tabelas consolidadas, versões e critérios da revisão de 258 pixels. Os dados brutos permanecem nas fontes de origem, sujeitos às respectivas permissões. O arquivo de partições permite repetir os cálculos sem redefinir os conjuntos.""")
    if th:
        w(r'\clearpage\singlespacing')
    else:w(r'\relax')
    w(bib())
    if th:
        w(r'\appendix\onehalfspacing')
        sec('Auditoria dos classificadores')
        for i,cap in enumerate(['Validação sem NDVI. Linhas indicam o rótulo original e colunas indicam a previsão.','Validação com NDVI nas mesmas 74 observações.','Curvas ROC na validação por versão de atributos. A SVM utiliza a margem de decisão.']):
            fig(i+1,cap,False,'modelos_258')
        w(r"""LR identifica a regressão logística, ET o Extra Trees, HGB o HistGradientBoosting, NB o Gaussian Naive Bayes e RF o Random Forest. KNN indica os vizinhos mais próximos. A SVM utiliza núcleo radial. O Dummy reproduz a classe predominante. Os resultados de teste estão restritos à família escolhida e aos contrastes previamente fixados.""")
        sec('Auditoria visual dos candidatos')
        w(r"""As janelas de detalhe mostram 30 m de lado para permitir a leitura do disco. Trata-se de uma ampliação gráfica de objetos dos recortes aceitos. Todos os algoritmos de imagem utilizaram recortes completos de 258 pixels. Os exemplos foram selecionados por situação de interesse, com semente 42, a partir dos resultados já consolidados.""")
        for j,c in [(13,'No limite superior de 6 m, o segmento permanece no primeiro porte.'),(14,'Uma altura de 7 m pertence ao segundo porte.'),(15,'O máximo zero não fornece porte utilizável.'),(16,'Uma estimativa de 1 m tem sinal positivo e fica abaixo do limite operacional.'),(18,'A referência de gramínea contradiz a previsão de árvore. Esse caso integrou a matriz de confusão.'),(19,'Um centro de pixel de máximo compartilhado por mais de um segmento exige cautela ao interpretar a quantidade de copas.')]:fig(j,c)
    w(r'\end{document}')
    path='Dissertacao/projeto_final.tex' if th else 'Artigo/bare_jrnl.tex'
    (Path('papers')/path).write_text('\n'.join(b))
if __name__=='__main__':paper(False);paper(True)
