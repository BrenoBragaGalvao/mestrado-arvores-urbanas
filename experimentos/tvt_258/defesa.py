from documentos import *
slides=[r"""\documentclass[11pt,usepdftitle=false,aspectratio=169]{beamer}
\mode<presentation>{\usetheme{Madrid}}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage[provide=*,brazilian]{babel}
\usepackage{graphicx,booktabs,array,amsmath,adjustbox}
\setbeamertemplate{navigation symbols}{}
\setbeamertemplate{headline}{}
\setbeamertemplate{footline}{\leavevmode\hbox{\begin{beamercolorbox}[wd=.26\paperwidth,ht=2.8ex,dp=1.15ex,center]{author in head/foot}Breno Braga Galvão \enspace | \enspace UnB\end{beamercolorbox}\begin{beamercolorbox}[wd=.57\paperwidth,ht=2.8ex,dp=1.15ex,center]{title in head/foot}Árvores urbanas e rede elétrica\end{beamercolorbox}\begin{beamercolorbox}[wd=.17\paperwidth,ht=2.8ex,dp=1.15ex,center]{date in head/foot}\insertframenumber{} / \inserttotalframenumber\end{beamercolorbox}}}
\definecolor{floresta}{HTML}{087553}
\definecolor{ocre}{HTML}{AE490F}
\setbeamercolor{block title}{fg=white,bg=floresta}
\setbeamercolor{block body}{bg=floresta!6,fg=black}
\setbeamercolor{alerted text}{fg=ocre}
\title[Árvores urbanas e rede elétrica]{"""+title+r"""}
\subtitle{Defesa de mestrado em Informática}
\author[Breno Galvão]{Breno Braga Galvão\\[4pt]\small Orientador Prof. Dr. Díbio Leandro Borges}
\institute[UnB]{Programa de Pós-Graduação em Informática\\Departamento de Ciência da Computação\\Universidade de Brasília}
\date{2026}
\hypersetup{pdfauthor={Breno Braga Galvão},pdftitle={"""+title+r"""}}
\begin{document}
\begin{frame}\titlepage\end{frame}"""]
def frame(t,s):
    slides.append(r'\begin{frame}{'+t+'}\n'+r'\relax '+s+r'\end{frame}')
def fig(i,t,note=''):
    frame(t,r'\centering\includegraphics[page='+str(i)+r',width=\linewidth,height='+('.704' if note else '.788')+r'\textheight,keepaspectratio]{atlas_258.pdf}'+(r'\par\smallskip{\small '+note+'}' if note else ''))
def note(t,q,items,final):
    frame(t,r'{\large\bfseries\color{floresta} '+q+r'}\par\medskip\begin{itemize}\setlength{\itemsep}{5pt}'+'\n'.join([r'\item '+v for v in items])+r'\end{itemize}\medskip\begin{block}{Leitura do resultado}'+final+r'\end{block}')
def tab(t,h,r,foot):
    frame(t,r'\centering\renewcommand{\arraystretch}{1.19}\setlength{\tabcolsep}{5.5pt}\begin{adjustbox}{max width=\linewidth}'+tbl(h,r)+r'\end{adjustbox}\par\bigskip{\small '+foot+r'}')
note('Pergunta de pesquisa','Onde a vegetação merece uma vistoria mais detalhada?',[
'Uma imagem permite observar a projeção horizontal de uma copa.',
'A altura do dossel acrescenta informação sobre o porte.',
'O traçado da rede permite medir a distância em planta.'],'A indicação de vistoria depende de três fontes, cada uma com incerteza própria.')
fig(10,'Do recorte à indicação de vistoria','As cores representam segmentos e sua relação com a rede aérea.')
note('Objetivos e literatura','Duas propostas ligadas pela geometria do segmento',[
'Identificar segmentos de árvores e gramíneas com atributos de imagem.',
'Comparar os modelos em blocos com separação espacial.',
'Estimar altura e investigar a proximidade dos candidatos com linhas aéreas.'],'A unidade cartográfica é o segmento. Uma copa pode gerar vários segmentos.')
fig(1,'Metodologia geral da pesquisa')
fig(20,'Quatro cenas de origem e uma grade comum','Área 1 e Sagrada Família compartilham terreno na imagem original.')
fig(2,'5.645 recortes aceitos e nenhuma área repetida',r'Cada recorte tem $258\times258$ pixels de 0,50 m e cobre $129\times129$ m.')
fig(4,'Proposta 1  |  Da imagem aos atributos','Quickshift no RGB. Brilho, bordas e NDVI calculados na imagem multiespectral.')
note('Qual é a referência de classificação?','Os 510 pontos originais estão na Área 1.',[
'As anotações correspondem a 483 segmentos distintos, em 217 recortes aceitos.',
'Onze recortes com 20 referências formam faixas de separação.',
'Outros 5.428 recortes têm uso exclusivo no mapeamento.'],'Os pseudo-rótulos de altura ficaram fora do treino, da validação e do teste.')
fig(3,'Treino, validação e teste por posição geográfica')
tab('Como ler a divisão experimental',['Conjunto','Recortes','\\%','Segmentos','Rótulos','Árvores','Gramíneas'],distr,'O total de rótulos corresponde aos objetos usados na avaliação supervisionada. A meta de alocação foi aplicada aos recortes.')
note('Ajuste e seleção','A escolha do modelo termina antes do teste.',[
'Quatro dobras internas no treino, com exclusão de vizinhos imediatos.',
'Sete classificadores preditivos e um controle majoritário.',
'Uma configuração de referência e 32 alternativas por família preditiva, com e sem NDVI.'],'O maior F1-macro de validação define a escolha entre as versões ajustadas.')
fig(5,'Resultados dos oito classificadores na validação')
tab('Efeito da otimização no F1-macro',['Classificador','Histórico','Base','Ajuste','Ganho','Sem NDVI'],comp,'Base e ajuste usam NDVI nas mesmas amostras. O histórico usa pseudo-rótulos e outro desenho. A última coluna apresenta os modelos ajustados sem NDVI.')
note('Por que a logística liderava antes?','A comparação anterior dependia das referências de altura.',[
'Em Sagrada Família, 892 pseudo-rótulos de gramínea tinham altura zero.',
'A logística marcou 323 como árvore. A SVM marcou 751 e o Random Forest, 778.',
'Em Lomba Grande, a vantagem do Extra Trees sobre a logística foi de apenas 0,0004.'],'As discordâncias explicam a ordenação anterior. A causa de cada erro depende de verificação independente.')
note('Modelo escolhido na validação','Extra Trees sem NDVI  ·  F1-macro de 0,9040',[
'Brilho HSV e densidade de bordas no infravermelho próximo.',
'150 árvores, profundidade máxima 8 e ao menos 24 exemplos por folha.',
'Pesos equilibrados, semente 42 e limiar de 0,5.'],'O modelo foi congelado com os 313 rótulos de treino. A validação permaneceu separada.')
fig(6,'Teste reservado  |  76 segmentos em 29 recortes','F1-macro de 0,7578. Intervalo de 95\\% por blocos de 0,4927 a 0,8952.')
tab('O que o classificador acertou no teste?',['Medida','Valor','Medida','Valor'],[['F1 de árvore','0,8247','F1 de gramínea','0,6909'],['Precisão','0,8511','Sensibilidade','0,8000'],['Especificidade','0,7308','Acurácia','0,7763'],['Acurácia balanceada','0,7654','AUC-ROC','0,8631']],'Quarenta árvores e 19 gramíneas foram identificadas corretamente. Houve 7 falsos positivos e 10 falsos negativos.')
tab('O NDVI ajuda em todos os locais?',['Extra Trees no teste','F1-macro','Acurácia','AUC-ROC'],[[['Sem NDVI','Com NDVI','Diferença'][i],num(r.f1),num(r.acuracia),num(r.auc)] for i,r in enumerate(delta.itertuples())],'A ordem se inverteu no teste. Preservamos o modelo escolhido na validação.')
fig(7,'O efeito do NDVI varia entre os blocos',r'Intervalo de 95\% para a diferença pareada de F1-macro de $-0,0084$ a $0,2109$.')
tab('Mapeamento das quatro imagens',['Origem','Recortes','Segmentos','Candidatos','Máximo zero'],rgs,'Os 1.188.020 segmentos produziram 734.547 candidatos. A qualidade da classificação fora da Área 1 continua em aberto.')
note('Proposta 2  |  O que significa altura zero?','O CHMv2 usa o mesmo código para zero e ausência de dado.',[
'Na versão anterior, os 146.728 casos sem porte tinham máximo igual a zero.',
'Na grade atual, 302.455 candidatos tinham zero no ponto central.',
'A busca circular de 5 m encontrou sinal positivo em 81.124 desses casos.'],'Os 221.331 zeros restantes ficam identificados separadamente e sem classe de porte.')
fig(13,'Como o raio de 5 m é aplicado','O centro do pixel escolhido está dentro do disco de 5 m. A altura de 6 m pertence ao primeiro porte.')
fig(17,'O máximo pode vir de outro objeto','A altura encontrada fora do polígono não identifica a árvore à qual ela pertence.')
fig(19,'Um mesmo máximo pode ser compartilhado','11.061 candidatos com altura positiva compartilham a posição do máximo com outro segmento.')
fig(18,'Uma previsão positiva pode divergir do rótulo','No teste, seis dos sete falsos positivos tinham máximo zero. Seis acertos de árvore também.')
fig(8,'Sensibilidade da estimativa de altura','Na busca restrita ao polígono, 150 candidatos ficaram sem centro de pixel válido.')
fig(12,'Verificação exploratória com dez árvores no DF','CHMv2 em 5 m com MAE de 1,60 m, RMSE de 1,99 m e viés de +0,14 m. ETH 2020 com MAE de 2,76 m.')
note('O que a verificação de campo permite concluir?','A escolha de 5 m foi definida antes da análise.',[
'O erro absoluto médio foi de 1,30 m em 2 m de raio na amostra do DF.',
'Os dez registros não validam a altura nas quatro cenas gaúchas.',
'Em Caxias do Sul, a alometria buscou aproximar o CHMv2 em 257 pontos.'],'Nenhuma das onze famílias alométricas superou o controle constante. Adotamos a leitura do produto de dossel.')
fig(9,'Duas categorias de porte','Ficam fora da análise de porte 17.691 candidatos abaixo de 2 m e 221.331 com máximo zero.')
tab('Rede aérea da RGE  |  BDGD de 31/12/2025',['Porte','Total','Interseção','Lateral','Próximos','\\%'],network,r'A lateral inclui $0<d\leq3$ m. Cada polígono é contado uma vez, mesmo se cruzar mais de uma linha.')
fig(11,'Proporção próxima à rede por origem e porte','Diferenças de cobertura e densidade da rede influenciam as taxas locais.')
note('Contribuição e limites','A posição do máximo de altura é parte da evidência.',[
'Cada candidato pode ser rastreado até a imagem, o segmento e a posição de altura.',
'O contraste entre o disco completo e o polígono permite investigar copas vizinhas.',
'Faltam referências externas independentes e medições simultâneas de copa e condutor.'],'A distância horizontal orienta uma inspeção. O contato físico exige verificação específica.')
note('Conclusão','10.798 candidatos acima de 6 m ficaram a até 3 m da rede.',[
'6.687 apresentaram interseção em planta e 4.111, proximidade lateral.',
'A proporção é de 2,84\\% entre os 379.972 segmentos acima de 6 m.',
'O próximo estudo deve observar também previsões negativas e áreas de outras cidades.'],'O resultado é uma lista espacial para triagem. O número de árvores individuais permanece desconhecido.')
frame('Referências e acesso aos resultados',r"""\small
\begin{itemize}\setlength{\itemsep}{4pt}
\item Vedaldi e Soatto (2008). Quick Shift and Kernel Methods for Mode Seeking.
\item Roberts et al. (2017). Cross-validation strategies for structured data. Ecography.
\item Geurts, Ernst e Wehenkel (2006). Extremely randomized trees.
\item Lang et al. (2023). A high-resolution canopy height model of the Earth.
\item Meta e WRI (2026). Canopy Height Maps v2. Distribuição Taylor Geospatial.
\item ANEEL. Base de Dados Geográfica da Distribuidora RGE, 31/12/2025.
\end{itemize}
\bigskip\centering\href{"""+repo+r"""}{\beamergotobutton{Código, tabelas, métodos e referências completas}}""")
slides.append(r'\end{document}')
Path('papers/Apresentacao/main.tex').write_text('\n'.join(slides))

