"""Roteiro para ensaio. Os tempos são sugeridos e não fazem parte da pesquisa.

Python 3.10+ e ReportLab 4.4.10. O script usa as fontes Vera da biblioteca.
Execute python3 gerar.py. O PDF é gravado em docs/arquivos/roteiro.pdf.
Use python3 gerar.py /caminho/ensaio.pdf para escolher outro destino.
"""
from pathlib import Path
import sys

import reportlab
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

# Ordem do PDF de 57 slides. Cada retorno ao índice ocupa 2 segundos.
# Cada tupla contém o número, os segundos de ensaio, o assunto e a fala.
blocos = [
("Onde começar a vistoria?", "Ao apresentar os mapas, diferencie recorte, segmento e árvore. A unidade classificada é o segmento.", [
(1,20,"Abertura",
"Cumprimento meu orientador, professor Díbio, os professores Fabrízzio e Flávio e todos os presentes. Sou Breno Braga Galvão. Estudei como usar imagens de satélite para indicar onde a vegetação próxima à rede elétrica merece vistoria."),
(2,12,"Percurso da pesquisa",
"Vou mostrar como distingui árvores de gramíneas, estimei a altura e medi a distância até a rede. No fim, reúno essas informações num mapa."),
(3,20,"O que a imagem permite ver?",
"Uma copa pode parecer sobreposta aos cabos quando olhamos de cima. Só a vistoria confirma se existe contato. Como percorrer cada rua exige tempo, a pergunta é por onde vale a pena começar."),
(4,18,"Quatro regiões em três municípios",
"Recebemos seis ortoimagens prontas, uma RGB e uma multiespectral de Sagrada Família, de Lomba Grande e de Cristo Rei. Das imagens de Sagrada Família, recortamos a Área 1 para o treino."),
(5,14,"Os 5.698 recortes",
"Cada recorte Jilin-1 tem 256 pixels de lado e cobre 128 por 128 metros. Somados, os recortes sem sobreposição cobrem 93,36 quilômetros quadrados."),
(6,20,"Aplicação e avaliação do modelo",
"Apliquei o modelo sem novo treino aos 5.023 recortes das outras três regiões. Para medir o desempenho, usei os recortes que tinham referências. Foram 147 recortes com 443 segmentos rotulados."),
(7,20,"Separação espacial na Área 1",
"Em verde estão os 442 recortes de treino. Em azul, os 78 de validação. Em laranja, os 103 de teste interno. Os 52 recortes em cinza formam duas faixas de separação."),
]),
("Das referências ao método", "Os 1.082 rótulos permitem avaliar a classificação. As dez medições no DF servem para conferir a altura.", [
(8,16,"Por que separar os conjuntos?",
"Uma mesma copa pode aparecer nos dois lados da borda de um recorte. As faixas cinza mantêm pelo menos 128 metros entre treino, validação e teste interno."),
(9,24,"Base de classificação",
"Na divisão fixa, o filtro selecionou 1.082 segmentos. Na Área 1, usei 365 no treino, 86 na validação e 188 no teste interno. Conferi visualmente os 443 segmentos externos nas imagens RGB e confirmei os rótulos de árvore ou gramínea sugeridos pela IA."),
(0,2,"Índice geral · 02 Revisão bibliográfica",""),
(10,17,"Duas copas de mesmo porte",
"Neste exemplo, os dois segmentos têm altura estimada de 12 metros. A linha cruza A e passa a 1,94 metro de B. A diferença entre eles está na posição em relação à rede."),
(11,21,"Trabalhos relacionados",
"Qian e colegas propuseram um índice para separar árvores de gramíneas. Roberts e colegas orientam a validação espacial. Usei o CHMv2 apresentado por Brandt e ampliei a busca por interseções de Rodrigues para incluir a faixa lateral."),
(0,2,"Índice geral · 03 Metodologia geral",""),
(12,21,"Do recorte à decisão",
"Vejam a sequência no recorte 285 da Área 1. Começo com a imagem, classifico a vegetação, consulto a altura e acrescento o traçado da rede. Restam dois segmentos prioritários, um por interseção e outro por proximidade."),
(13,24,"Como as duas propostas se encontram",
"A primeira proposta é o TGDM, que separa árvores de gramíneas. A segunda estima o porte dos segmentos arbóreos. Por fim, procuro os que superam seis metros de altura e ficam a até três metros da rede aérea."),
]),
("Como selecionar a vegetação", "O filtro decide quem segue para a classificação. O Extra Trees decide entre árvore e gramínea.", [
(0,2,"Índice geral · 04 Identificação da vegetação",""),
(14,22,"Seleção e classificação",
"No recorte 84, o Quickshift delimitou 191 segmentos. Destes, 115 passaram pelo filtro. O Extra Trees classificou 70 como árvore e 45 como gramínea. O NDVI ajuda a selecionar candidatos e também entra na classificação."),
(15,17,"Por que o telhado ficou de fora?",
"O telhado B atende a dois critérios. Mas seu NDVI médio é de apenas 0,0033. O segmento de vegetação A atinge 0,6016 e passa pelas três condições."),
(16,24,"Três condições simultâneas",
"Exijo NDVI médio de pelo menos 0,2778. O infravermelho próximo precisa superar o verde em pelo menos 80% dos pixels. E pelo menos metade deles deve ter excesso de verde, ou seja, verde acima da média do vermelho e do azul."),
(17,23,"Escolha do limite de NDVI",
"Ordenei os valores de 316 segmentos de vegetação do treino. Entre os seis percentis testados, o de 1,5% teve o melhor F1-macro na validação. Ele corresponde ao limite de 0,2778. Mantive o mesmo valor nas quatro regiões."),
(18,22,"Escolha dos percentuais de pixels",
"Para o infravermelho, os três limites testados deram 80 acertos em 86 casos. Mantive 80%. Para o excesso de verde, reduzir o limite a 40% não melhorou o F1-macro. Subir para 60% reduziu os acertos para 79."),
(19,18,"Exemplo em Lomba Grande",
"Aqui vemos as etapas no recorte 3379. Dos 203 segmentos, 170 passaram pelo filtro. À direita aparecem 55 segmentos de árvore em azul e 115 de gramínea em verde-claro."),
]),
("Escolha e teste do classificador", "Na validação, o melhor F1-macro médio foi do Extra Trees com NDVI. No teste externo, a SVM RBF liderou.", [
(20,26,"Oito classificadores na validação",
"Comparei oito classificadores, com e sem o NDVI como atributo. O filtro foi o mesmo. Calculei a média de 100 execuções por configuração. O Extra Trees com NDVI obteve o maior F1-macro na validação, 0,8883. Essa métrica dá o mesmo peso às duas classes."),
(21,21,"Teste externo com NDVI",
"Nos 443 segmentos externos, a SVM RBF obteve o maior F1-macro médio, 0,8877. A regressão logística teve a maior revocação macro. O TGDM atingiu 91,50% de acurácia média e F1-macro de 0,8610."),
(22,20,"Por que mantive o Extra Trees?",
"A escolha ocorreu na validação da Área 1. Trocar de classificador depois de ver o desempenho externo faria o teste influenciar a escolha. Por isso, mantive o Extra Trees no TGDM."),
(23,18,"Diferenças entre regiões",
"Entre as três regiões externas, Lomba Grande teve o maior F1-macro médio, 0,9002, e Cristo Rei o menor, 0,7369. A última barra apresenta o resultado dos 443 segmentos reunidos."),
(24,24,"Como ler as matrizes de confusão",
"As linhas indicam a classificação de referência e as colunas, a previsão. Cada célula mostra uma média de 100 execuções. Em Lomba Grande, o modelo acertou em média 113,81 dos 114 segmentos de árvore. Calculei o F1-macro antes de tirar a média."),
(25,21,"Resultado do mapeamento",
"O Quickshift delimitou 1.179.357 segmentos. O filtro selecionou 866.513 candidatos. Entre eles, o TGDM classificou 650.669 como árvore e 215.844 como gramínea. Essas quantidades contam segmentos da imagem."),
]),
("O que a altura acrescenta", "Quando o CHMv2 indica zero, o porte fica indeterminado. O grupo acima de 6 m segue para a análise de proximidade.", [
(0,2,"Índice geral · 05 Estimativa de altura",""),
(26,13,"Quem recebe uma estimativa de altura?",
"Na imagem da direita, restam apenas os segmentos classificados como árvore. É para esse grupo que consulto o mapa de altura do CHMv2."),
(27,23,"Máximo em um raio de cinco metros",
"Parto de um ponto interno do segmento e busco a maior altura em um raio de cinco metros. O topo da copa pode estar deslocado em relação ao ponto. A busca na vizinhança procura compensar esse deslocamento."),
(28,19,"Medições na Candangolândia",
"Para conferir a estimativa, medi dez árvores na Candangolândia, no Distrito Federal, com o aplicativo HeightCzech. A CAN-03 mediu 15,50 metros. O mapa indicou 15 metros no raio de cinco metros."),
(29,28,"Como ler os erros de altura",
"O círculo indica a medição de campo e o quadrado, a estimativa do mapa. O erro absoluto médio foi de 1,60 metro. A raiz do erro quadrático médio foi de 1,99 metro. O viés foi positivo em 14 centímetros. Esses resultados descrevem as dez árvores do DF."),
(30,22,"Alometria como análise complementar",
"No ponto 37 da Área 1, as 11 famílias de equações estimaram alturas próximas de seis metros. O CHMv2 indicou 22 metros no ponto e 28 no raio de cinco metros. Esse é um caso extremo da comparação."),
(31,26,"Porte indeterminado e seleção por altura",
"O CHMv2 indicou zero em 150.401 segmentos. Isso pode ocorrer quando a copa não é detectada ou faltam dados. Mantive o porte desses casos indeterminado. Os 372.967 segmentos com altura estimada acima de seis metros seguiram para a análise de proximidade."),
]),
("Onde a rede passa", "Em planta, distância zero significa que a linha toca ou cruza o segmento. Só a vistoria confirma o contato físico.", [
(0,2,"Índice geral · 06 Integração final",""),
(32,24,"Distância entre o polígono e a linha",
"Meço a menor distância horizontal entre o segmento arbóreo e a rede. Em A, a linha toca ou cruza o segmento. Em B, passa a 1,49 metro dele. Os dois atendem aos limites exploratórios de altura e distância."),
(33,17,"Área 1, recorte 99",
"Dos 14 segmentos prioritários, 12 cruzam ou tocam a linha e dois ficam na faixa lateral. Vejam B, com altura estimada de 18 metros e a 2,22 metros da rede."),
(34,15,"Sagrada Família, recorte 871",
"Neste recorte, há dez interseções e cinco casos laterais. Em sete dos 15 segmentos, sombras ou trechos de rua dificultam reconhecer os limites da copa."),
(35,16,"Lomba Grande, recorte 2345",
"Observem B, a 47 centímetros da linha no mapa. Sua altura estimada é de 11 metros, um metro a mais que a de A, que cruza a rede."),
(36,16,"Cristo Rei, recorte 4252",
"Neste recorte, dez segmentos entram por interseção e cinco por proximidade. A linha cruza A e passa a 1,60 metro de B. Ambos superam seis metros de altura."),
(37,22,"Resultado das quatro regiões",
"Identifiquei 7.374 interseções e 4.290 segmentos na faixa lateral. Os dois grupos somam 11.664 segmentos prioritários para vistoria. Isso representa 3,13% dos segmentos com altura estimada acima de seis metros."),
]),
("TGDM e TGDI em comparação", "O limiar 486,29 foi ajustado no treino da Área 1 para o TGDI. O corte 0,50 se aplica ao escore do TGDM.", [
(0,2,"Índice geral · 07 Conclusões",""),
(38,19,"Transferência geográfica",
"Em cada execução, treinei o modelo na Área 1 e apliquei sem novo ajuste nas demais regiões. O F1-macro médio do TGDM foi de 0,8883 na validação e 0,8610 no teste externo."),
(39,21,"Índice e método",
"O TGDI de Qian combina brilho e textura numa fórmula fixa. No TGDM, o Extra Trees aprende a combinar o brilho médio, a densidade de bordas no infravermelho e o NDVI médio de cada candidato."),
(40,17,"O resultado de Pequim",
"Em Pequim, incluir o TGDI elevou a acurácia da SVM de 84% para 88%. Para comparar os métodos aqui, precisei testá-los nas mesmas imagens do Rio Grande do Sul."),
(41,25,"A comparação no RS",
"Na validação da Área 1, a SVM passou de 66 para 58 acertos ao incluir o TGDI. No teste externo, as duas versões acertaram 343 dos 443 segmentos. Observem agora as duas linhas que aplicam um limiar diretamente ao índice."),
(42,26,"Por que há dois limiares do TGDI?",
"O brilho tem escalas diferentes nos sensores GeoEye-1 e Jilin-1. Além do valor de 380 usado em Pequim, testei um corte ajustado nos 365 segmentos de treino da Área 1. O melhor F1-macro ocorreu em 486,29. Valores abaixo desse limite indicam árvore."),
(43,26,"O escore do segmento 82",
"Cada árvore de decisão dá uma estimativa entre zero e um para a classe árvore. Aqui aparecem as três primeiras. Para o segmento 82, dividi a soma das 150 estimativas por 150. A média foi de aproximadamente 0,713."),
(44,21,"Do escore à classe",
"No recorte 3924, o TGDM acertou as duas classes que conferi nas imagens. O segmento 48 recebeu 0,148 e ficou como gramínea. O 82 recebeu 0,713 e ficou como árvore. Até 0,50, a classe é gramínea."),
(45,18,"Por onde começar a revisão visual?",
"A faixa destacada reúne 58 dos 443 segmentos. Nela ocorreram 18 dos 31 erros deste gráfico, ou 58,1%. Isso sugere conferir primeiro os casos próximos do limiar de decisão."),
]),
("Validação cruzada por recorte", "Cada recorte entrou no teste uma única vez, com todos os seus segmentos juntos. A média de 85,91% dá o mesmo peso a cada rodada.", [
(46,27,"Quanto o TGDM superou o TGDI?",
"Nos mesmos 443 segmentos, o TGDI ajustado no RS atingiu 77,88% de acurácia. O Extra Trees sem NDVI chegou a 89,33% e, com NDVI, a 91,50%. O ganho total foi de 13,62 pontos percentuais. Desses, 2,17 vieram da inclusão do NDVI."),
(47,24,"Como formamos os dez grupos?",
"Sorteamos os 5.698 recortes em dez grupos. Reservando um para validação e outro para teste, sobram oito para treino, cerca de 80% dos recortes. Com cinco grupos, sobrariam 60%. Avaliamos 1.091 segmentos em 413 recortes rotulados."),
(48,20,"O TGDM manteve a vantagem?",
"Em cada rodada, ajustei os limiares de NDVI e TGDI só no treino. O TGDM superou o TGDI nas dez rodadas. A acurácia média foi de 85,91% contra 76,13%, contando as 11 rejeições do filtro como erros."),
(49,23,"Que diferença fez o NDVI?",
"Na validação cruzada, incluir o NDVI elevou a acurácia do Extra Trees em 4,03 pontos percentuais. A SVM com NDVI liderou em acurácia, com 87,03%. O F1-macro ficou quase igual ao do TGDM."),
(50,25,"Por que as médias são diferentes?",
"No teste externo, treinei só na Área 1 e obtive 91,50%. Na validação cruzada, incluí outros recortes das mesmas regiões no treino. O TGDM acertou 405 dos 443, ou 91,42%. A média de 85,91% inclui os 648 segmentos da Área 1."),
]),
("O que muda na vistoria", "Dos 11.664 segmentos prioritários, 36,8% estão na faixa lateral. No mosaico de oito recortes, essa parcela é de 35,1%.", [
(51,26,"Por que usar o raio de cinco metros?",
"Na CAN-07, medi 9,50 metros em campo. O mapa indicou seis metros em A e dez em B, a 3,63 metros de A. A busca no raio de cinco metros aproximou a estimativa da medição. Apliquei essa busca aos segmentos arbóreos no RS."),
(52,22,"O que posso concluir sobre o erro?",
"Nas mesmas dez árvores do DF, o erro absoluto médio caiu de 2,06 metros no ponto para 1,60 metro no raio. Brandt e colegas usaram outra amostra e levantamento a laser. Ainda é preciso conferir a precisão no RS."),
(53,18,"Contribuição da faixa lateral",
"Se a busca ficasse restrita às interseções, deixaria de fora 4.290 dos 11.664 segmentos prioritários. Isso corresponde a 36,8% do total das quatro regiões."),
(54,18,"Número de indicações e proporção regional",
"Cristo Rei teve mais indicações, 4.469. Já na Área 1, a proporção entre os segmentos acima de seis metros foi a maior, 13,94%. São duas formas de orientar a vistoria."),
(55,25,"Por que só B entra na triagem?",
"A linha cruza A, mas sua altura estimada é igual ou inferior a seis metros. B tem 16 metros e fica a 1,89 metro da linha. Combinar a classificação, a altura e a distância muda qual dos dois eu seleciono."),
(56,28,"Oito recortes de Lomba Grande",
"Em vermelho estão 24 interseções. Em laranja, 13 casos laterais. Juntos, são 37 segmentos prioritários neste trecho. Os 31 em azul-claro ficam fora pelo porte. Em campo, a equipe precisa agrupar os segmentos de cada árvore e verificar a distância real aos cabos."),
(0,2,"Índice geral · 08 Referências bibliográficas",""),
(57,13,"Referências e encerramento",
"O inventário indica onde obter os 18 arquivos do RS e quais exigem autorização. Agradeço à banca e fico à disposição para perguntas."),
]),
]

# A página 65 contém esta declaração, sem número de slide.
declaracao = [
    ("Apoio à programação", "O ChatGPT (OpenAI) auxiliou na elaboração e na revisão do código em Python."),
    ("Apoio à pesquisa e à redação", "Também contei com seu apoio na pesquisa bibliográfica, na redação e na revisão dos textos, na análise visual e na preparação das figuras."),
    ("", "O Codex (GPT-6) auxiliou na revisão deste material."),
    ("", "Nenhuma ferramenta de IA é autora ou coautora."),
    ("", "A responsabilidade pela originalidade, precisão e integridade do trabalho é minha."),
]

VERDE = "#086C53"
AZUL = "#2E358F"
ESCURO = "#17283C"
CINZA = "#42596D"
LINHA = "#D8E2E8"
LARGURA, ALTURA = A4
MARGEM = 39
TX = MARGEM + 78
DIR = LARGURA - MARGEM
LIVRE = DIR - MARGEM

def horario(segundos):
    return f"{segundos // 60:02d}:{segundos % 60:02d}"

def criar(destino):
    rows = [row for _, _, lista in blocos for row in lista]
    if [row[0] for row in rows if row[0]] != list(range(1, 58)):
        raise ValueError("A numeração dos slides não corresponde à defesa.")
    if sum(row[1] for row in rows) != 1200 or sum(row[0] == 0 for row in rows) != 7:
        raise ValueError("Verifique o total de 20 minutos e os sete retornos ao índice.")
    pasta_fontes = Path(reportlab.__file__).resolve().parent / "fonts"
    for chave, fonte in [("Texto", "Vera.ttf"), ("Titulo", "VeraBd.ttf")]:
        pdfmetrics.registerFont(TTFont(chave, str(pasta_fontes / fonte)))
    paginas = len(blocos) + 1
    destino = Path(destino)
    arquivo = Canvas(str(destino), pagesize=A4, pageCompression=1, invariant=1)
    arquivo.setTitle("Árvores urbanas e rede elétrica | Roteiro de defesa em 20 minutos")
    arquivo.setAuthor("Breno Braga Galvão")
    arquivo.setSubject("57 slides, sete retornos ao índice e declaração de uso de IA")
    arquivo.setCreator("Roteiro para ensaio da defesa de mestrado em Informática")

    def texto(x, y, frase, tam=10, cor=ESCURO, negrito=False, direita=False):
        fonte = "Titulo" if negrito else "Texto"
        largura = pdfmetrics.stringWidth(frase, fonte, tam)
        x0 = x - largura if direita else x
        if x0 < MARGEM - 0.5 or x0 + largura > DIR + 0.5 or not 15 < y < ALTURA - 10:
            raise ValueError(f"Texto fora da margem em {x0:.1f}, {y:.1f}: {frase}")
        arquivo.setFillColor(HexColor(cor))
        arquivo.setFont(fonte, tam)
        arquivo.drawString(x0, ALTURA - y, frase)

    def barra(x, y, w, h, cor):
        arquivo.setFillColor(HexColor(cor))
        arquivo.rect(x, ALTURA-y-h, w, h, fill=1, stroke=0)

    def paragrafo(x, y, frase, tam=11, entrelinha=16, largura=None, cor=ESCURO, negrito=False):
        linhas = simpleSplit(frase, "Titulo" if negrito else "Texto", tam, largura or DIR-x)
        for linha in linhas:
            texto(x, y, linha, tam, cor, negrito)
            y += entrelinha
        return y

    def pagina(ordem, titulo, descricao, tempo):
        arquivo.bookmarkPage(str(ordem))
        arquivo.addOutlineEntry(titulo, str(ordem))
        texto(MARGEM, 37, "UnB    /    MESTRADO EM INFORMÁTICA", 9.4, VERDE, True)
        texto(DIR, 37, tempo, 10, AZUL, True, True)
        barra(MARGEM, 49, LIVRE, 0.8, LINHA)
        texto(MARGEM, 80, titulo, 20.5, ESCURO, True)
        texto(MARGEM, 101, descricao, 9.4, CINZA)
        barra(MARGEM, 791, LIVRE, 0.8, LINHA)
        texto(MARGEM, 811, "Breno Braga Galvão    /    Árvores urbanas e rede elétrica", 9, CINZA)
        texto(DIR, 811, f"{ordem} / {paginas}", 9.5, VERDE, True, True)

    inicio = 0
    for ordem, (titulo, dica, lista) in enumerate(blocos, 1):
        fim = inicio + sum(tempo for _, tempo, _, _ in lista)
        pagina(ordem, titulo, "Ensaio de 20 minutos   /   57 slides   /   O horário indica o início de cada fala.",
               horario(inicio)+"  –  "+horario(fim))
        barra(MARGEM, 114, LIVRE, 3, LINHA)
        barra(MARGEM + LIVRE*inicio/1200, 114, LIVRE*(fim-inicio)/1200, 3, VERDE)
        for fonte in (10.7, 10.5, 10.3, 10.1, 9.9, 9.7, 9.5):
            entrelinha = fonte * 1.29
            alturas = [max(43, 18 + entrelinha * len(simpleSplit(fala, "Texto", fonte, DIR-TX))) if n else 21
                       for n, tempo, assunto, fala in lista]
            intervalo = (710 - 134 - sum(alturas)) / (len(lista)-1)
            if intervalo >= 8:
                break
        if intervalo < 8:
            raise ValueError(f"Revise o texto da página {ordem}.")
        y = 134
        for i, (n, tempo, assunto, fala) in enumerate(lista):
            if n:
                texto(MARGEM, y+9, f"SLIDE {n:02d}", 9.2, VERDE, True)
                texto(MARGEM, y+26, horario(inicio), 11.8, AZUL, True)
                texto(MARGEM, y+39, f"{tempo} s", 8.6, CINZA)
                texto(TX, y+10, assunto, 11.1, ESCURO, True)
                paragrafo(TX, y+27, fala, fonte, entrelinha)
                if i+1 < len(lista) and lista[i+1][0]:
                    barra(MARGEM, y+alturas[i]+intervalo*0.44, LIVRE, 0.55, LINHA)
            else:
                barra(MARGEM, y-1, LIVRE, 22, "#F0F2FA")
                texto(MARGEM+6, y+13, f"{horario(inicio)} · 2 s", 9.2, AZUL, True)
                texto(TX, y+13, assunto, 9.3, AZUL, True)
            y += alturas[i]+intervalo
            inicio += tempo
        barra(MARGEM, 725, LIVRE, 53, "#EEF7F4")
        barra(MARGEM, 725, 3.3, 53, VERDE)
        texto(MARGEM+11, 740, "PARA LEMBRAR", 8.2, VERDE, True)
        final = paragrafo(MARGEM+11, 755, dica, 9.8, 13.2, LIVRE-22)
        if final > 785:
            raise ValueError("Encurte o lembrete da página.")
        arquivo.showPage()
    pagina(paginas, "Declaração de uso de inteligência artificial",
           "Apoio à defesa   /   Página sem numeração de slide   /   Fora dos 20 minutos de ensaio", "DECLARAÇÃO")
    barra(MARGEM, 114, LIVRE, 3, VERDE)
    texto(MARGEM, 165, "Portarias CNPq nº 2.664/2026 e nº 3.004/2026", 13.2, AZUL, True)
    y = 220
    for i, (assunto, fala) in enumerate(declaracao):
        if assunto:
            texto(MARGEM, y, assunto, 13.1, VERDE, True)
            y += 25
        if i == 3:
            y += 17
            barra(MARGEM, y-23, LIVRE, 116, "#EEF7F4")
            barra(MARGEM, y-23, 3.3, 116, VERDE)
        ajuste = 12 if i >= 3 else 0
        y = paragrafo(MARGEM+ajuste, y, fala, 12.5, 20, LIVRE-2*ajuste, ESCURO, i == 3) + 20
    arquivo.showPage()
    arquivo.save()
    print(f"{destino.name} | {paginas} páginas | {len(rows)-7} slides | {horario(inicio)}")

if __name__ == "__main__":
    if len(sys.argv)>2:
        raise SystemExit("Uso: python3 gerar.py [destino.pdf]")
    raiz = Path(__file__).resolve().parents[2]
    criar(sys.argv[1] if len(sys.argv)==2 else raiz / "docs" / "arquivos" / "roteiro.pdf")
