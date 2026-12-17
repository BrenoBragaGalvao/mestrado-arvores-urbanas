# Reprodução da revisão de 258 pixels

Execute o caderno **Auditoria_258.ipynb** com Python 3.12. Na árvore do GitHub, ele lê as tabelas publicadas em docs/tvt_258. Na pasta do pacote definitivo, ele também confere a assinatura da partição, os rótulos, as predições, as métricas e os totais do arquivo de segmentos. A coluna *histórico* dos classificadores usa outro protocolo e serve apenas de contexto.

## Conferir os resultados salvos

Extraia o pacote completo. Na raiz com src, out e suporte, execute os comandos abaixo. É possível conferir as assinaturas com a biblioteca padrão. Os arquivos joblib devem ser carregados apenas de uma origem confiável.

    python src/executar.py conferir
    python -m pip install -r src/requirements.txt
    jupyter notebook src/Auditoria_258.ipynb

O último comando pressupõe uma interface Jupyter instalada. Outra opção é abrir o notebook no editor que já utiliza. A definição dos dois portes está em consolidar.py. Para o teste primário, filtre ndvi=0 nas previsões de teste. O modelo é congelado_0.joblib. A variante ajustada com NDVI e a variante com parâmetros fixos são análises de sensibilidade. O pacote contém os arquivos de entrada das tabelas e os resultados. Os rasters originais e os insumos históricos de acesso limitado permanecem separados.

## Reproduzir desde os insumos

Use uma pasta de trabalho nova para manter intactas as previsões de referência. Copie este diretório para src e o diretório suporte do pacote para a raiz. Use Python 3.12, libarchive, um ambiente virtual e as versões de requirements.txt. O módulo obter.py usa requisições HTTP parciais e precisa que a fonte permita a leitura.

1. Em real/area1, preserve AOI_RGB_NEW.tif, AOI_NEW_MULTI.tif, os componentes de AOI_new.shp, Arvores.gpkg, Grama.gpkg e postes.gpkg. As pastas de origem constam no inventário histórico fontes_drive.json. Os metadados e hashes efetivamente verificados estão em out/origens.json. O inventário inclui uma cena de Centro Novo Hamburgo que não faz parte da análise.
2. Crie real e real/chm. Use python src/obter.py com os argumentos 1, 2, 3 e rede em quatro execuções independentes. Alternativamente, extraia rgb.tif e multi.tif em cada pasta regional identificada no inventário e os componentes a00000035 a a00000038 da geodatabase RGE 396 de 31/12/2025 em real/rede. O código seleciona somente as linhas aéreas.
3. Obtenha 2103121330.tif, 2103123110.tif e 2101312313.tif de https://data.source.coop/tge-labs/meta-chm-v2/chm/ e guarde-os em real/chm. O primeiro e o segundo cobrem as regiões de estudo e o terceiro cobre o ensaio de campo.
4. Para reconstruir as comparações históricas, extraia os resultados de Mestrado_256_Auditoria_e_Codigo.zip em prev/antigo/resultados, MESTRADO_RESULTADOS_EXTERNOS_256.zip em prev/externos e MESTRADO_TREINAMENTO_PRESERVADO_256.zip em prev/treino. O valor ETH 2020 vem da tabela de campo preservada. As permissões dos insumos continuam sob responsabilidade dos seus titulares.
5. Execute os comandos abaixo na pasta nova. O primeiro mantém status_execucao.json com tempos e assinaturas. A retomada confere os produtos marcados como concluídos. Se houver uma interrupção no meio de uma etapa, examine a etapa registrada antes de continuar. Não reutilize uma pasta com outras fontes ou com alterações no protocolo.

    python src/executar.py processar
    python src/historico_alometria.py --csv suporte/alometria.csv --out out/alometria
    python src/figuras.py
    python src/placas_modelos.py

A sequência automatizada é recortar_258, medir_258, particionar, modelos ajustar, modelos teste, retro, consolidar, complementos e auditoria. Os arquivos da grade e do teste são protegidos contra substituição. A partição usa a semente 42 e separação mínima de 129 m. Cada célula aceita mede 129 m de lado. Os agrupamentos apenas organizam o particionamento e a reamostragem. Não há novo corte dentro da célula.

## Materiais

Os três projetos LaTeX incluídos no pacote são autônomos. Compile bare_jrnl.tex, projeto_final.tex e main.tex com pdfLaTeX, três passagens em cada diretório. Para regenerar os fontes a partir do consolidado, use as pastas papers/Artigo, papers/Dissertacao e papers/Apresentacao e execute documentos.py e defesa.py em src a partir da raiz. Use os PDFs auxiliares de out com os nomes dos projetos. Para o site, prepare publish/docs/tvt_258 e execute python src/site.py. O arquivo verificar_publicacao.py descreve o arranjo de PDFs, tabelas, gráficos e as verificações de publicação. O teste de interface usa Playwright e um executável Chromium informado em CHROMIUM.

## Leitura cartográfica

A chave de segmento é o par id_recorte e sid. As coordenadas x e y estão em SIRGAS 2000 / UTM 22S. Em segmentos.parquet, h0 é a medida pontual e h1 a h5 são máximos em raios de 1 a 5 m. O campo restrito limita o suporte ao segmento. A classe predita 1 significa candidato a árvore. Porte 0 fica fora dos indicadores, 1 inclui 2 e 6 m, e 2 indica altura superior a 6 m. Rede 1 significa interseção em planta, 2 representa distância lateral positiva de até 3 m e 0 fica fora desses casos. A distância é limitada ao raio de consulta. Os resultados agregam segmentos e não permitem contar indivíduos ou confirmar contato elétrico.
