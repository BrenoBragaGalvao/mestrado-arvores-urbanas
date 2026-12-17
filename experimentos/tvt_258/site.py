from documentos import *
from markdown_it import MarkdownIt
from html import escape
dest=Path("publish")
def table(header,items):
    return '\n'.join('| '+' | '.join(map(str,line))+' |' for line in [header,['---']+['---:']*(len(header)-1)]+list(items))
def part(name,h,body):
    return (name,h,body.strip())
url='https://brenobragagalvao.github.io/mestrado-arvores-urbanas/'
chapters=[
part('inicio','O que o estudo encontrou',"""**10.798 segmentos com altura estimada acima de 6 m ficaram a até 3 m da rede aérea.** A distância é horizontal. Cada polígono representa um candidato à vistoria. Uma mesma copa pode produzir vários polígonos.

A pesquisa em Informática da Universidade de Brasília combina quatro imagens Jilin-1 no Rio Grande do Sul, classificação supervisionada, o modelo de altura CHMv2 e linhas aéreas da RGE. A primeira proposta distingue segmentos de árvore e gramínea. A segunda investiga porte e proximidade.

![Exemplo da Área 1, com imagem, classificação de porte e rede aérea](docs/tvt_258/10.png)

[Artigo IEEE](docs/tvt_258/Artigo_IEEE_258.pdf) · [Dissertação](docs/tvt_258/Dissertacao_Mestrado_258.pdf) · [Apresentação](docs/tvt_258/Apresentacao_Defesa_Mestrado_258.pdf) · [Atlas com 21 figuras](docs/tvt_258/Atlas_Mestrado_258.pdf)"""),
part('grade','Uma grade para quatro imagens',"""Cada recorte aceito contém **258 × 258 pixels** de 0,50 m, cobre **129 × 129 m** e ocupa 1,6641 ha. Os oito rasters originais RGB e multiespectrais foram conferidos por assinatura, bandas, resolução e sistema de coordenadas. A grade comum usa SIRGAS 2000 / UTM 22S. A leitura preserva a resolução, com interpolação bilinear para alinhamento e vizinho mais próximo para máscaras.

A Área 1 e Sagrada Família têm 12,21 km² de interseção entre os retângulos originais. A primeira teve prioridade. O total de **5.645 recortes** cobre 93,938445 km². A área da união coincide com a soma das áreas. Nenhuma célula aceita repete terreno ou conteúdo de imagem.

![Células aceitas em Caxias do Sul, São Leopoldo e Novo Hamburgo](docs/tvt_258/20.png)

"""+table(['Origem','Recortes','Segmentos','Candidatos','Máximo zero'],rgs)+"""

O mapeamento cobre 1.188.020 segmentos. O número de candidatos resulta da classificação binária. As superfícies urbanas sem representação entre os rótulos podem produzir falsos positivos."""),
part('particoes','Treino, validação e teste',"""A divisão usa os **206 recortes experimentais**. As proporções correspondem à quantidade de recortes. Só os segmentos com rótulo participam das métricas.

"""+table(['Conjunto','Recortes','%','Segmentos','Rótulos','Árvores','Gramíneas'],distr)+"""

![Posições e quantidades dos três conjuntos experimentais](docs/tvt_258/03.png)

Os 510 pontos originais correspondem a 483 segmentos distintos em 217 recortes aceitos. Onze recortes com 20 referências formaram as faixas de separação. Outros 5.428 não têm rótulo e servem exclusivamente para mapeamento.

A busca geométrica considerou a proximidade à meta de 70%, 15% e 15%, o equilíbrio de classes e o aproveitamento de rótulos. A semente foi 42. A menor distância entre os conjuntos foi de 129 m. A ausência de terreno repetido é verificável. A paisagem pode continuar correlacionada a distâncias maiores.

Os pontos independentes do CHMv2 estão na Área 1. A avaliação mede generalização espacial nessa área. A classificação nas outras origens requer validação independente futura. O histórico já havia explorado parte dos pontos desta nova divisão."""),
part('metodo','Segmentação e atributos',"""![Fluxo das duas propostas, das imagens à triagem de vistoria](docs/tvt_258/01.png)

Quickshift trabalhou no RGB convertido para Lab, com núcleo 3, distância máxima 5, razão 0,04 e semente 42. A ordem multiespectral verificada é 3, 2, 1 e 4 para vermelho, verde, azul e NIR. Cada segmento recebe brilho HSV médio, densidade de bordas Canny no NIR e, no contraste com NDVI, a média de (NIR − vermelho) / (NIR + vermelho). As coordenadas e o CHMv2 ficaram fora do classificador.

O treino utilizou quatro dobras espaciais com exclusão de vizinhos imediatos. Avaliaram-se 464 configurações, incluindo as referências de base e o controle, em 1.856 ajustes internos. A escolha operou sobre o F1-macro de validação após otimização em treino."""),
part('modelos','Desempenho dos classificadores',"""O **Extra Trees sem NDVI** venceu na validação com F1-macro de **0,9040**. A configuração tem 150 árvores, profundidade máxima 8, fração de atributos 0,67, mínimo de 24 exemplos por folha, cinco por divisão, pesos equilibrados e limiar de 0,5.

"""+table(['Classificador','Histórico','Base','Ajustado','Ganho','Sem NDVI'],comp)+"""

Base e ajustado usam NDVI na mesma validação. Ganho é a diferença entre as duas colunas. A última coluna mostra o ajuste sem NDVI. O histórico resume outras regiões com pseudo-rótulos de altura e serve somente para contextualização.

Em Sagrada Família, a regra anterior tratou 892 objetos de altura zero como gramínea. A logística classificou 323 deles como árvore. A SVM marcou 751 e o Random Forest, 778. Essas discordâncias afetaram fortemente a classificação anterior. Em Lomba Grande, o Extra Trees superou a logística por apenas 0,0004. O efeito da distribuição de atributos e da origem dos rótulos impede atribuir a diferença apenas ao algoritmo.

O maior ganho da busca com NDVI foi do Gaussian Naive Bayes. Extra Trees e HistGradientBoosting também melhoraram. KNN e Random Forest mantiveram o F1. SVM e logística perderam desempenho na validação."""),
part('teste','Teste reservado e efeito do NDVI',"""![Matriz de confusão e curvas ROC de teste](docs/tvt_258/06.png)

**F1-macro de 0,7578** em 76 segmentos de 29 recortes. Foram 40 acertos de árvore, 19 de gramínea, 7 falsos positivos e 10 falsos negativos. O F1 de árvore foi 0,8247 e o de gramínea, 0,6909. A precisão foi 0,8511, a sensibilidade 0,8000, a especificidade 0,7308 e a acurácia balanceada 0,7654.

"""+table(['Extra Trees','F1-macro','Acurácia','AUC-ROC'],[[['Sem NDVI','Com NDVI','Diferença'][i],num(r.f1),num(r.acuracia),num(r.auc)] for i,r in enumerate(delta.itertuples())])+"""

O intervalo de 95% por 4.000 reamostragens de blocos foi de 0,4927 a 0,8952 para o modelo principal, com desvio entre blocos de 0,1093. O NDVI melhorou quatro blocos, empatou onze e piorou um. A diferença pareada teve intervalo de −0,0084 a 0,2109. Um contraste adicional com os mesmos hiperparâmetros do vencedor e NDVI produziu 0,8407. Manteve-se a escolha anterior ao teste."""),
part('altura','Como o raio altera a altura',"""O máximo do CHMv2 é calculado no disco de 5 m em torno de um ponto interno do polígono. Os centros dos pixels do raster contínuo são transformados para UTM. Mantemos a posição e a distância do máximo. O código zero pode representar ausência de dados ou altura zero.

Na versão anterior, os 146.728 casos sem porte em 642.490 candidatos tinham máximo zero. Uma conferência em 5.698 pontos, um por recorte antigo, reproduziu o cálculo anterior de 5 m.

"""+table(['Método','Com sinal','Sem sinal','0 < H < 2 m','2 a 6 m','Acima de 6 m'],chm)+"""

Dos **734.547 candidatos**, 302.455 tinham zero no ponto central. A busca de 5 m atribuiu sinal positivo a **81.124** deles e manteve 221.331 com zero. Não houve falhas de cobertura detectadas nos discos completos. O cálculo restrito ao polígono inclui 150 casos sem centro de pixel válido.

![Exemplo de máxima de 5 m fora do polígono](docs/tvt_258/17.png)

Em 194.923 candidatos o máximo positivo escolhido ficou fora do segmento. Outros 11.061 registros, que podem pertencer também ao grupo anterior, compartilharam um pixel de máximo positivo. O teste contém seis acertos de árvore e seis falsos positivos com altura zero. Filtrar por altura antes da avaliação distorceria a leitura da classificação.

**Candangolândia.** Nas dez árvores do DF, o máximo em 5 m apresentou erro absoluto médio de 1,60 m, RMSE de 1,99 m e viés de +0,14 m. O erro absoluto médio foi 2,76 m para os valores ETH 2020 arquivados e 1,30 m em 2 m de raio no CHMv2. Os 5 m são o critério predefinido. O resultado do DF não valida a precisão no RS.

**Alometria.** Onze famílias de equações foram adaptadas para aproximar o CHMv2 em 257 pontos de árvore da Área 1. As previsões históricas e a repetição dos ajustes divergiram nos valores por família. O controle constante manteve erro menor nos dois cálculos. A estimativa final utiliza diretamente o produto de dossel."""),
part('rede','Porte e proximidade da rede',"""Ficaram fora da análise de porte 17.691 candidatos com sinal inferior a 2 m e 221.331 com máximo zero. Entre os **495.525 elegíveis**, 115.553 têm de 2 a 6 m (23,32%) e 379.972 têm mais de 6 m (76,68%). A primeira categoria inclui os dois limites.

"""+table(['Porte','Total','Interseção','Lateral','Próximos','%'],network)+"""

A base BDGD da RGE, com referência em 31/12/2025, fornece as linhas aéreas. A interseção corresponde à distância zero. A faixa lateral inclui distâncias positivas de até 3 m. Cada segmento entra apenas uma vez. O retângulo original da Área 1 contém 7.722 postes, dos quais 6.660 estão nos recortes aceitos.

O mapeamento permite localizar segmentos para vistoria e investigar a origem do máximo de altura. A quantidade de segmentos não estima indivíduos. A proximidade em planta não comprova contato físico ou risco elétrico. A próxima avaliação deve incluir referências externas, negativos e medições de campo contemporâneas às imagens."""),
part('fontes','Dados, código e referências',"""[Código e reprodução]("""+repo+"""/tree/main/experimentos/tvt_258) · [Resultados consolidados](docs/tvt_258/resultados_consolidados.json) · [Partições](docs/tvt_258/distribuicao_experimental.csv) · [Modelos](docs/tvt_258/comparacao_classificadores.csv) · [Altura](docs/tvt_258/auditoria_chmv2.csv) · [Rede](docs/tvt_258/proximidade_rede.csv)

A contribuição aplicada reúne a grade única, a ligação entre rótulos e segmentos, a auditoria da origem dos máximos e a triagem por distância. Os métodos têm antecedentes na literatura. As imagens de origem continuam sujeitas às respectivas permissões.

"""+'\n'.join('- '+b['autores'][0]+(' et al.' if len(b['autores'])>1 else '')+' ('+str(b['ano'])+'). ['+b['titulo']+']('+b['link']+'). '+b['periodico']+'.' for b in refs)+"""
- [Meta e WRI, Canopy Height Maps v2](https://ai.meta.com/blog/world-resources-institute-dino-canopy-height-maps-v2/).
- [Taylor Geospatial, distribuição e codificação de zeros](https://source.coop/tge-labs/meta-chm-v2).
- [ANEEL, BDGD RGE 396](https://www.arcgis.com/home/item.html?id=19380ec7194a49409c429a149e2c50be).""")]
readme='# '+title+'\n\n**Breno Braga Galvão** · Universidade de Brasília · Orientação de Díbio Leandro Borges  \n[Site da pesquisa]('+url+'#inicio) · Revisão de 16 de dezembro de 2026\n\n'+'\n\n'.join('## '+h+'\n\n'+s for _,h,s in chapters)+'\n'
(dest/'README.md').write_text(readme)
md=MarkdownIt('commonmark',{'html':False}).enable('table')
content=''
for k,h,s in chapters:
    content+='<section id="'+k+'"><h2>'+h+'</h2>'+md.render(s.replace('docs/tvt_258/','tvt_258/')).replace('<table>','<div class="scroll" tabindex="0"><table>').replace('</table>','</table></div>')+('<div id="consulta"></div>' if k=='rede' else '')+'</section>\n'
html=(Path(__file__).parent/'site.html').read_text().replace('@@TITLE@@',title).replace('@@CONTENT@@',content).replace('@@DATA@@',json.dumps([dict(r,regiao=names.get(r['regiao'],'Todas as áreas')) for r in J['proximidade_rede']],ensure_ascii=False))
(dest/'docs/index.html').write_text(html)

