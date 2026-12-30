# Como conferir cada slide da Defesa

A primeira coluna segue o rodapé da [Defesa](../docs/arquivos/defesa.pdf). A segunda indica a página física do PDF. A defesa tem 60 slides numerados em 69 páginas. As páginas 10, 13, 16, 29, 36, 43, 61 e 67 repetem o índice. A página 69 contém a declaração de uso de inteligência artificial. Esses nove quadros não recebem número de slide no [arquivo LaTeX](../defesa/main.tex).

[18 arquivos e respectivas fontes](INSUMOS.md) · [Executar desde as imagens](REPRODUCAO.md) · [Reproduzir as tabelas](README.md#começar-com-o-github) · [Conferir a divisão espacial](amostras/README.md)

No clone completo, execute `python apoio/auditar_defesa.py` com o utilitário `pdftotext` do Poppler. O [verificador](../apoio/auditar_defesa.py) confere a versão do PDF, os rodapés, os destinos da matriz, o atlas, a auditoria de vistoria, a sequência das falas do roteiro e a igualdade entre o ZIP do site e a árvore de arquivos. Acrescente `--compilado defesa/main.pdf` para comparar também os números de cada página recompilada.

## Resultados da conferência

| Verificação | Resultado |
|---|---|
| [Grade e segmentação](recortes/README.md) | A [Área 1](recortes/area1.py) foi reconstruída com dois TIFFs idênticos aos preservados. As oito ortoimagens geraram 5.698 recortes. As assinaturas dos pixels, os rótulos Quickshift e os cinco atributos dos 1.179.357 segmentos coincidiram com os controles. |
| [Amostragem](amostras/README.md) | Foram conferidos os 505 vínculos ponto–segmento. O [sorteio reconstruído](amostras/sorteio.py) reproduziu o CSV prévio, com as 1.200 posições de 21 estratos, na ordem original. A tabela de 1.091 referências antes do filtro foi reproduzida byte a byte. |
| [Comparação dos métodos](medias/README.md) | As 536.300 previsões das 100 execuções passaram na conferência de integridade. Nos 443 segmentos externos, o TGDM chegou a 91,50% de acurácia média e 0,8610 de F1-macro. |
| [Altura e rede](recortes/comparar.py) | A conferência por segmento incluiu os valores de altura, a distância à rede aérea completa e a classe de prioridade. Os totais coincidiram nos 5.698 recortes. |
| [Mapas de vistoria](mapas/README.md) | Quatro painéis coincidiram byte a byte. No quinto, a ordem de desenho mudou, com igualdade de traços e pixels. O mosaico de Lomba Grande reproduziu os comandos da página e os 524.288 pixels do teste. A soma por recorte confirmou as 37 prioridades desse trecho, as 81 do trecho de Cristo Rei e as 34 do trecho de Sagrada Família. |

As novas rotinas de reprodução reconstroem operações e comparam resultados com o acervo. Essa equivalência não comprova a autoria de cada programa histórico. A [origem das imagens](REPRODUCAO.md#limites-de-reprodução), a [seleção da amostra](amostras/README.md) e as [diferenças entre figuras](figuras/README.md) delimitam o que foi possível confirmar.

## Como ler a conferência

- **Cálculo** indica que a rotina refaz o cálculo com as entradas públicas, como atributos por segmento ou medições de campo.
- **Tabela** indica uma conferência de totais, contagens ou valores já registrados. Para voltar aos pixels ou às geometrias, consulte os [dados de origem](README.md#dados-de-origem).
- **Acervo** identifica uma etapa que depende de dados externos, como ortoimagens, rótulos do Quickshift, rasters de altura ou a rede elétrica.
- **Fonte** identifica uma referência, figura, interpretação ou decisão da pesquisa. A compilação incorpora as imagens disponíveis na [pasta da Defesa](../defesa/).

Para executar os cálculos e as conferências públicas, siga as [instruções de instalação](README.md#começar-com-o-github) e execute `python codigos/conferir.py` na raiz do projeto. Para os slides 47 a 50, execute também `python experimentos/validacao_cruzada.py --saida ../cv10`. Os testes usam a precisão registrada antes de comparar os arredondamentos da apresentação. O [processamento desde as ortoimagens](desde_imagens.py) gera uma nova matriz para a triagem com os dados de origem. Use o clone completo para os [geradores de figuras](figuras/gerar.py) e [mapas](mapas/README.md).

## Introdução, revisão e método

| Slide | Página | Evidência | O que conferir |
|---:|---:|---|---|
| 1 | 1 | [Fonte](../defesa/main.tex) | Capa, autoria, orientação, banca e instituição. |
| 2 | 2 | [Fonte](../defesa/main.tex) | O índice organiza as nove seções. A seção 07 reúne Resultados e Discussão, a 08 traz as Conclusões e a 09 lista as Referências Bibliográficas. |
| 3 | 3 | [Fonte](../defesa/img/arvore_linha_transmisao_real.jpg) | A fotografia ilustra o problema. A sobreposição em planta não confirma contato físico. |
| 4 | 4 | [Fonte](../defesa/r256/areas.pdf) · [Acervo](recortes/recortar_256.py) · [Figura](figuras/introducao.py) | Seis ortoimagens recebidas prontas cobrem três regiões. O recorte da Área 1 em Sagrada Família completa as quatro áreas de estudo. Cada lado tem 256 pixels de 0,5 m, equivalentes a 128 m. |
| 5 | 5 | [Tabela](verificar.py) · [Acervo](recortes/grade_256.py) · [Figura](figuras/introducao.py) | 5.698 posições distintas, com 16.384 m² cada, somam 93,356032 km². |
| 6 | 6 | [Tabela](../dados/recortes.csv) · [Cálculo](verificar.py) · [Figura](figuras/introducao.py) | 623 recortes da Área 1 entram na divisão. Dos 5.023 externos, 147 têm as 443 referências de teste. |
| 7 | 7 | [Cálculo](amostras/reconstruir.py) · [Mapa](amostras/mapas.py) · [Fonte](../defesa/r256/part.pdf) | A [divisão fixa](amostras/mapas.py) da Área 1 inclui 442 recortes de treino, 78 de validação, 103 de teste e 52 de separação. |
| 8 | 8 | [Cálculo](amostras/reconstruir.py) · [Fonte](../dissertacao/bibliografia_dissertacao.bib) | A distância mínima entre bordas é de 128 m do treino à validação e da validação ao teste. Do treino ao teste interno são 640 m. |
| 9 | 9 | [Sorteio](amostras/sorteio.py) · [Tabela](../dados/referencias.csv) · [Cálculo](amostras/reconstruir.py) | Dos 1.091 registros, 1.082 passam pelo filtro. Os [mapas](amostras/mapas.py) reúnem 741 de árvore e 341 de gramínea em 412 recortes. Ver a nota sobre os rótulos abaixo. |
| 10 | 11 | [Fonte](../defesa/recorte611.png) · [Acervo](exemplos.py) | Recorte 611. Os segmentos 125 e 126 têm 12 m de altura estimada. As distâncias são 0 e 1,94 m. |
| 11 | 12 | [Fonte](../dissertacao/bibliografia_dissertacao.bib) | A síntese de Qian, Roberts, Brandt e Rodrigues contextualiza as escolhas da pesquisa. |
| 12 | 14 | [Fonte](../defesa/fig/pipeline.pdf) · [Acervo](exemplos.py) · [Figura](figuras/introducao.py) | Recorte 285. O TGDM distingue 44 segmentos de árvore e 45 de gramínea. A triagem inclui uma interseção e um caso lateral. |
| 13 | 15 | [Tabela](../dados/triagem.csv) · [Cálculo](verificar.py) | O [diagrama](../defesa/fig/pipeline_propostas.tex) reúne 866.513 candidatos, 650.669 segmentos arbóreos, 372.967 acima de 6 m e 11.664 prioridades. |

**Origem dos rótulos dos slides 9 e 44.** Entre os 1.082 registros selecionados, a coluna `origem` indica 471 como `pesquisador` e 611 como `IA_RGB`. O segundo grupo inclui os 443 segmentos do teste externo. O autor conferiu visualmente cada um deles nas imagens RGB do Jilin-1 e confirmou as 356 classificações de árvore e as 87 de gramínea sugeridas com auxílio de IA. A coluna `origem` preserva a procedência inicial. A coluna `y` contém as classes usadas para avaliar as previsões nas 100 execuções. Veja a [conferência por região](amostras/README.md#conferência-visual-dos-443-segmentos-externos).

## Proposta 1 · Identificação da vegetação

| Slide | Página | Evidência | O que conferir |
|---:|---:|---|---|
| 14 | 17 | [Tabela](verificar.py) · [Acervo](segmentacao/segmentacao.py) | Recorte 84. Dos 191 segmentos, 115 atendem ao filtro. O TGDM identifica 70 de árvore e 45 de gramínea. |
| 15 | 18 | [Fonte](../defesa/tgdm84.pdf) · [Acervo](exemplos.py) | No recorte 84, A (117) passa com NDVI de 0,6016. B (32) fica abaixo do corte com 0,0033, apesar dos 738 de 904 pixels com NIR maior que verde. |
| 16 | 19 | [Acervo](exemplos.py) · [Cálculo](tgdm/tgdm.py) | No mesmo recorte, os segmentos 32 e 40 ilustram o NIR (81,6% e 70,6%). Os segmentos 27 e 57 ilustram o ExG (57,9% e 43,8%). |
| 17 | 20 | [Cálculo](verificar.py) · [Tabela](../dados/percentis.csv) | Seis percentis sobre 316 referências de treino. O de 1,5% dá NDVI mínimo de 0,2778 e 80 acertos em 86, com a semente 42. |
| 18 | 21 | [Cálculo](tgdm/sensibilidade.py) · [Acervo](exemplos.py) | Nove combinações de NIR e ExG. Os exemplos têm 417 de 512 pixels no recorte 529 e 64 de 125 no 506. Só o segundo é uma referência de validação. |
| 19 | 22 | [Tabela](verificar.py) · [Acervo](figuras/gerar.py) | Recorte 3379. De 203 segmentos, 170 passam pelo filtro, com 55 de árvore e 115 de gramínea. |
| 20 | 23 | [Cálculo](medias/reproduzir.py) · [Tabela](../dados/parametros.csv) | Oito classificadores, com e sem NDVI, em 100 execuções por configuração. O maior F1-macro de validação é 0,8883. |
| 21 | 24 | [Cálculo](medias/reproduzir.py) | Acurácia, precisão, revocação e F1-macro dos oito classificadores com NDVI nos 443 segmentos externos. A SVM RBF obteve F1-macro de 0,8877. |
| 22 | 25 | [Cálculo](medias/reproduzir.py) · [Fonte](medias/README.md) | A escolha do Extra Trees usa a validação da Área 1. Os resultados externos preservam a comparação com a SVM. |
| 23 | 26 | [Cálculo](medias/reproduzir.py) | F1-macro de 0,8281 em Sagrada Família, 0,9002 em Lomba Grande e 0,7369 em Cristo Rei. O valor de 0,8610 usa os 443 segmentos reunidos. |
| 24 | 27 | [Cálculo](medias/reproduzir.py) | As quatro matrizes trazem médias de contagens. O programa calcula o F1-macro em cada execução antes de tirar a média. |
| 25 | 28 | [Tabela](../dados/triagem.csv) · [Acervo](recortes/triagem.py) | Dos 1.179.357 segmentos, 866.513 passam pelo filtro. O [modelo fixo](tgdm/tgdm.py) separa 650.669 de árvore e 215.844 de gramínea. |

## Proposta 2 e integração com a rede

| Slide | Página | Evidência | O que conferir |
|---:|---:|---|---|
| 26 | 30 | [Acervo](figuras/gerar.py) · [Tabela](../dados/triagem.csv) | O recorte 84 ilustra a seleção da classe árvore. As contagens de porte consideram os 650.669 segmentos dessa classe. |
| 27 | 31 | [Acervo](segmentacao/medir_r256.py) · [Fonte](../defesa/main.tex) | O esquema mostra o raio. A rotina consulta o CHMv2 num ponto interno e busca o máximo entre centros de pixels a até 5 m. |
| 28 | 32 | [Tabela](../dados/campo.csv) · [Acervo](figuras/gerar.py) | A CAN-03 teve 15,50 m em campo e 15,00 m no mapa. O mapa pode ser refeito com outro enquadramento. A [ilustração](../defesa/can03_ilustracao.png) é editorial. |
| 29 | 33 | [Cálculo](altura/campo.py) | Nas dez árvores do DF, o erro absoluto médio foi 1,60 m, a raiz do erro quadrático médio foi 1,99 m e o viés foi +0,14 m. O [gráfico](figuras/gerar.py) usa essas dez medições. |
| 30 | 34 | [Cálculo](altura/alometria.py) · [Tabela](../dados/alometria.csv) | Onze famílias ajustadas com 257 pontos. O exemplo do ponto 37 usa blocos de 250 m. O CHMv2 indica 22 m no ponto e 28 m no raio. |
| 31 | 35 | [Tabela](../dados/triagem.csv) · [Acervo](recortes/medir.py) | Porte indeterminado em 150.401 casos, 127.301 com altura positiva até 6 m e 372.967 acima de 6 m. O valor zero não permite identificar sua causa individual. |
| 32 | 37 | [Fonte](../defesa/fig/mapa0.pdf) · [Acervo](exemplos.py) | Recorte 107. A (75) tem 7 m e distância zero. B (145) tem 8 m e distância de 1,49 m. A distância é horizontal. |
| 33 | 38 | [Tabela](mapas/conferir.py) · [Acervo](mapas/individuais.py) | Área 1, recorte 99. Doze interseções e dois casos laterais. A tem 7 m e B tem 18 m. |
| 34 | 39 | [Tabela](mapas/conferir.py) · [Acervo](mapas/individuais.py) | Sagrada Família, recorte 871. Dez interseções e cinco casos laterais. A observação sobre sombras em sete casos é visual. |
| 35 | 40 | [Tabela](mapas/conferir.py) · [Acervo](mapas/individuais.py) | Lomba Grande, recorte 2345. Três interseções e dois casos laterais. B fica a 0,47 m da linha. |
| 36 | 41 | [Tabela](mapas/conferir.py) · [Acervo](mapas/individuais.py) | Cristo Rei, recorte 4252. Dez interseções e cinco casos laterais. B fica a 1,60 m da linha. |
| 37 | 42 | [Tabela](recortes_vistoria.py) · [Acervo](recortes/triagem.py) | 7.374 interseções e 4.290 casos laterais somam 11.664 prioridades, ou 3,13% dos segmentos acima de 6 m. |

## Resultados e Discussão

| Slide | Página | Evidência | O que conferir |
|---:|---:|---|---|
| 38 | 44 | [Cálculo](medias/reproduzir.py) | O TGDM tem F1-macro médio de 0,8883 na validação e 0,8610 no teste externo, sem retreinar nas regiões externas. |
| 39 | 45 | [Cálculo](medias/reproduzir.py) · [Acervo](medias/pan/extrair.py) | No Extra Trees, incluir NDVI eleva a acurácia média externa de 89,33% para 91,50%. O TGDI adaptado ao RS usa as bandas PAN e MSS. |
| 40 | 46 | [Fonte](../dissertacao/bibliografia_dissertacao.bib) · [Cálculo](medias/reproduzir.py) | Os resultados de Pequim vêm de Qian et al. O código recalcula os resultados do RS. |
| 41 | 47 | [Cálculo](medias/reproduzir.py) · [Tabela](../dados/tgdi.csv) | A comparação usa 365 segmentos de treino, 86 de validação e 443 externos. As duas SVM dessa adaptação acertam 343 casos externos cada. |
| 42 | 48 | [Cálculo do TGDI](medias/criterios_tgdi.py) · [Regra do TGDM](tgdm/tgdm.py) | O corte 380 vem da literatura. Entre 366 cortes testados no treino do RS, o melhor é exibido como 486,29. O TGDM indica árvore se o escore superar 0,50. |
| 43 | 49 | [Cálculo](tgdm/escores.py) | Recorte 3924, segmento 82. As 150 estimativas somam aproximadamente 106,9473, com escore de 0,713. |
| 44 | 50 | [Cálculo](tgdm/escores.py) · [Tabela](../dados/referencias.csv) | Os segmentos 48 e 82 do recorte 3924 têm escores de 0,148 e 0,713. As duas previsões coincidem com as classes conferidas pelo autor. Ver a nota do slide 9. |
| 45 | 51 | [Cálculo](tgdm/escores.py) | Na execução com semente 42, a faixa de escore acima de 0,40 até 0,60 contém 58 dos 443 segmentos e 18 dos 31 erros (58,1%). |
| 46 | 52 | [Cálculo](medias/reproduzir.py) | TGDI recalibrado, Extra Trees sem NDVI e TGDM atingem 77,88%, 89,33% e 91,50%. O ganho total é de 13,62 pontos percentuais. |
| 47 | 53 | [Divisão em grupos](../experimentos/validacao_cruzada.py) | Sorteio estratificado por região e presença de rótulos, com semente 42. Cada rodada usa oito grupos de treino, um de validação e um de teste. Os 413 recortes rotulados contêm 1.091 segmentos antes do filtro. |
| 48 | 54 | [Rodadas](validacao_cruzada/README.md) | O TGDM superou o TGDI ajustado nas dez rodadas. Acurácias médias de 85,91% e 76,13%. A vantagem média foi de 9,78 pontos percentuais, com desvio padrão de 2,58 pontos percentuais para a acurácia do TGDM. As 11 rejeições contam como erros. |
| 49 | 55 | [Comparação](validacao_cruzada/README.md) · [Complemento](../dados/tgdi_complemento.csv) | Na validação cruzada, a SVM com NDVI alcançou 87,03% e F1-macro de 0,8446. O TGDM obteve F1-macro de 0,8447. Os dez limiares do TGDI tiveram média de 490,48. O teste externo original usou 486,29. |
| 50 | 56 | [Previsões reunidas](validacao_cruzada/README.md) | Reunir as previsões de teste por região. Nos mesmos 443 segmentos externos, o TGDM acertou 405 (91,42%, F1-macro de 0,8717). No teste geográfico, a acurácia média foi de 91,50%, com treino apenas na Área 1. |
| 51 | 57 | [Cálculo](altura/campo.py) · [Acervo](altura/figura47.py) | A CAN-07 mede 9,50 m. O mapa indica 6 m no ponto e 10 m a 3,63 m dele. O mesmo raio de busca de 5 m foi usado no RS. |
| 52 | 58 | [Cálculo](altura/campo.py) · [Fonte](../dissertacao/bibliografia_dissertacao.bib) | O erro absoluto médio no DF cai de 2,06 m para 1,60 m. Os 3,0 m de Brandt et al. usam outra amostra e outra referência. |
| 53 | 59 | [Tabela](recortes_vistoria.py) · [Acervo](rge/recalcular.py) | Os 4.290 casos laterais correspondem a 36,8% das 11.664 prioridades. |
| 54 | 60 | [Tabela](recortes_vistoria.py) | Cristo Rei tem o maior total, 4.469. A Área 1 tem a maior proporção, 13,94% dos segmentos acima de 6 m. |

## Conclusões e referências

| Slide | Página | Evidência | O que conferir |
|---:|---:|---|---|
| 55 | 62 | [Fonte](../defesa/triagem2238.pdf) · [Acervo](mapas/triagem2238.py) | Recorte 2238. A tem 6 m e cruza a rede. B tem 16 m e fica a 1,89 m. Só B passa pelos dois critérios. |
| 56 | 63 | [Teste externo](medias/README.md) · [Validação cruzada](validacao_cruzada/README.md) · [Campo](altura/campo.py) · [Triagem](recortes_vistoria.py) | O TGDM obteve 91,50% no teste externo e 85,91% na validação cruzada. A SVM com NDVI liderou em acurácia nos dois testes. O erro absoluto médio caiu de 2,06 m para 1,60 m. A faixa lateral acrescentou 4.290 indicações. |
| 57 | 64 | [Referências](../dados/referencias.csv) · [Campo](../dados/campo.csv) · [Rede](rge/README.md) | Em Cristo Rei, 9 dos 131 segmentos eram gramíneas. As dez árvores medidas ficam no DF. Ainda falta medir a altura e a distância real aos cabos no RS. |
| 58 | 65 | [Tabela](recortes_vistoria.py) · [Acervo](mapas/mosaico.py) | Nos recortes 2236–2239 e 2289–2292 de Lomba Grande, há 24 interseções e 13 casos laterais acima de 6 m. O mapa também destaca 31 casos de 1 a 6 m fora da triagem. Treinar em três regiões e testar na quarta é uma proposta de trabalho futuro. |
| 59 | 66 | [Tabela](recortes_vistoria.py) · [Acervo](mapas/mosaicos59.py) · [Cristo Rei](../defesa/Cristo_Rei_5214.pdf) · [Sagrada Família](../defesa/Sagrada_Familia_855.pdf) | Cada mosaico reúne 12 recortes. Em Cristo Rei, 51 interseções e 30 casos laterais somam 81 prioridades. Em Sagrada Família, 22 e 12 somam 34. Os totais se referem aos trechos ilustrados. |
| 60 | 68 | [Fonte](../dissertacao/bibliografia_dissertacao.bib) · [Tabela](../dados/README.md) | A bibliografia reúne os trabalhos citados. O [inventário dos 18 arquivos](INSUMOS.md) lista os insumos do RS, os caminhos e as condições de acesso. |

## Conferência dos exemplos da Área 1

Com as [dependências geoespaciais](requirements-acervo.txt), indique a matriz de segmentos para refazer os exemplos numéricos dos slides 10, 12, 15, 16, 18 e 32. O caminho abaixo corresponde ao arquivo dentro de `Dados_espaciais_R256.zip` após a extração em uma pasta externa.

```sh
python codigos/exemplos.py --segmentos ../acervo/out/segmentos.parquet
```

A rotina reaplica o filtro e o modelo fixo aos atributos da matriz. Para os casos de vistoria, usa as colunas de altura e distância. Para repetir a conferência a partir dos arquivos recém-gerados, indique a [matriz recalculada](recortes/medir.py) em `--segmentos` e passe a pasta produzida por [recortar_256.py](recortes/recortar_256.py) em `--recortes`. Essa opção adicional confere os pixels de sete segmentos do filtro e os identificadores das quatro marcas A e B nas imagens rotuladas.
