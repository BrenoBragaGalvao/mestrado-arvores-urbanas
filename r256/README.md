# Experimentos de vegetação R256

Versão de trabalho para revisão. As comparações externas descrevem concordância com leituras de IA ainda sem verificação humana. O ensaio não comprova transferência ou risco elétrico.

## Escopo do registro

O diretório out contém o protocolo e os resultados agregados. A planilha de conjuntos distingue recortes totais, recortes com referência, segmentos, origem dos rótulos, pseudorrótulos auxiliares e blocos com suporte. Use o campo grupo em regional.csv para separar o teste do pesquisador (humanas) da amostra mista e dos testes externos. A primeira linha da tabela regional não representa o teste exclusivamente humano. Na tabela de contrastes, NDVI corresponde à diferença com menos sem o atributo, e comum a E1 menos E2, em pontos percentuais.

A unidade espacial é sempre de 256 por 256 pixels a 0,5 m. A faixa B separa T, V e E. E1 inclui as quatro regiões. No E2, X abrange as três regiões externas. O código de conferência contém as fronteiras efetivas e reproduz as partições registradas. O nome base.py no protocolo designa o processo inicial de preparação. A definição operacional preservada está em src/conferir.py e no inventário geográfico. A etapa de modelagem começa nos segmentos medidos.

## Reexecução pelo grupo de pesquisa

As imagens Jilin-1, coordenadas, rótulos individuais e evidências visuais ficam no acervo restrito. Não foram enviados ao repositório. Para repetir os cálculos com os dados originais, use uma cópia local isolada dos pacotes Experimentos_R256.zip e Dados_espaciais_R256.zip. Descompacte ambos junto a este README e mantenha os diretórios out, prev, suporte, src e templates. A instalação requer Python e os pacotes indicados em requirements.txt.

1. Gere out/particoes.csv com a leitura de out/particoes.gpkg pelo GeoPandas, removendo a coluna geometry e gravando CSV sem índice. Verifique as assinaturas em out/registro_previo.sha256.
2. Execute python src/conferir.py para auditar geometrias, separação, unicidade, partições, uso de rótulos, métricas, classes, porte e proximidade. A opção --lotes usa também os sete arquivos de imagens em lotes/MESTRADO.
3. Em uma cópia de trabalho, limite OPENBLAS_NUM_THREADS, MKL_NUM_THREADS e OMP_NUM_THREADS a 1. Execute python src/modelar.py e depois python src/fonte.py. O ajuste reproduz as previsões arquivadas. Uma nova campanha com rótulos alterados requer nova versão e avaliação em teste protegido.
4. Rode python src/figuras.py. As duas figuras de fluxo usadas no site vêm das páginas 7 e 14 da defesa. Os projetos editoriais e seus geradores acompanham a entrega interna.

O arquivo de resultados de referência é out/fonte.json no pacote interno. A reprodução do sensoriamento original exige acesso ao acervo, aos rasters de altura e à versão da rede informada no estudo. Os scripts e dados históricos de outras pastas registram etapas anteriores e não substituem a execução desta revisão.

## Conferência automatizada e anexos

A execução de referência usou Python 3.12. As tabelas em auditoria reúnem o comparativo antes e depois, a cobertura e as métricas por classe, a análise dos raios e as matrizes de rastreabilidade científica. Células relativas vazias indicam denominador histórico nulo. O código e as tabelas públicas não incluem imagens, polígonos identificados ou coordenadas individuais do acervo restrito.

Na raiz dos dois pacotes de pesquisa extraídos, execute python src/executar.py para conferir as assinaturas, a transformação espacial dos pontos e os resultados. A opção --ajustar usa uma cópia isolada em cache, treina os modelos, reconstrói as tabelas e verifica os resultados quantitativos. A opção --mapas reavalia as 861.435 previsões de cada variante selecionada e reconstitui as camadas usando a banda de segmentos do GeoTIFF como entrada. A opção --lotes relê as imagens dos sete arquivos do acervo. Para a inspeção editorial, src/auditar.py também requer os três PDFs em saida e as cópias do site em release e site_local fornecidas na entrega privada.
