# Transferência geográfica em recortes de 256 × 256 pixels

[Resultados e conferências](../../docs/grade_256) · [Configuração espacial](grade_256.py) · [Notebook](transferencia_256.ipynb)

Cada ID identifica o mesmo quadrado de 128 × 128 m em qualquer origem. As quatro regiões seguem a prioridade Área 1, Sagrada Família, Lomba Grande e Cristo Rei. O par RGB e multiespectral conta uma única vez.

### Entradas

Trabalhe na raiz do repositório. Consulte [as assinaturas verificadas](../../docs/grade_256/origens.json) e [os pacotes originais](fontes_drive.json). Descompacte os dados na seguinte estrutura.

* Em dados/area1/ coloque AOI_RGB_NEW.tif, AOI_NEW_MULTI.tif, AOI_new.shp com seus arquivos auxiliares, Arvores.gpkg, Grama.gpkg e postes.gpkg.
* Nas pastas dados/sagrada_familia_caxias/, dados/lomba_grande_novo_hamburgo/ e dados/cristo_rei_sao_leopoldo/, nomeie as imagens originais rgb.tif e multi.tif. A ordem das bandas está em [bandas_verificadas_jilin.json](bandas_verificadas_jilin.json).
* Em dados/chm/ salve os GeoTIFFs CHMv2 [2103121330](https://data.source.coop/tge-labs/meta-chm-v2/chm/2103121330.tif) e [2103123110](https://data.source.coop/tge-labs/meta-chm-v2/chm/2103123110.tif) com seus nomes originais.
* Em bdgd/ use a pasta interna da [geodatabase RGE 396 de 31/12/2025](https://www.arcgis.com/sharing/rest/content/items/19380ec7194a49409c429a149e2c50be/data). As tabelas a00000035 a a00000038 e seus índices correspondem aos traçados de AT, MT, BT e aos pontos da rede.

### Reprodução

Use uma pasta de saída nova. Uma execução grava cerca de 2,7 GiB de resultados. Consulte as [versões do ambiente](../../docs/grade_256/ambiente.json) e as [configurações dos modelos](../../docs/grade_256/modelo.json).

~~~bash
python -m pip install -r experimentos/validacao_externa_regioes/requirements.txt
python experimentos/validacao_externa_regioes/recortar_256.py dados resultados --processos 4
python experimentos/validacao_externa_regioes/medir_256.py dados resultados bdgd --processos 4
python experimentos/validacao_externa_regioes/calcular_transferencia.py dados resultados
python experimentos/validacao_externa_regioes/verificar_256.py resultados
python experimentos/validacao_externa_regioes/exportar_referencias_256.py resultados
python experimentos/validacao_externa_regioes/figuras_256.py resultados figuras
python -m pytest -q experimentos/validacao_externa_regioes/testes
~~~

### Regras de auditoria

1. A grade parte do canto superior esquerdo do RGB da Área 1 em SIRGAS 2000 / UTM 22S. As bandas contínuas usam interpolação bilinear e as máscaras usam vizinho mais próximo. O inventário registra todas as células que tocam o interior do retângulo RGB. Cada recorte exige um quadrado inteiro, cobertura pelas duas imagens e máscaras válidas. Na Área 1, exige também inclusão no polígono do estudo.
2. Reserva-se a união do retângulo RGB da Área 1 e do polígono do estudo, mesmo nos trechos sem rótulos. O código rejeita toda célula externa que cruza a reserva ou fica a até 25 m dela. Após essas exclusões, descarta repetições entre testes. A conferência compara cada geometria com a grade, usa um índice de interseções, compara assinaturas de conteúdo e exige que a soma das áreas coincida com a união em até 0,00001 m².
3. Pontos em divisas pertencem à célula à direita e abaixo. Pontos da mesma classe no mesmo segmento geram uma única referência. Conflitos entre classes saem da base. Os recortes da Área 1 sem anotação estão em sem_anotacao.csv. O Quickshift usa o RGB e os atributos derivam do multiespectral alinhado. A pasta rotulos_qs identifica polígonos por índice local. A pasta previsao guarda a classe de cada índice. O código 0 indica gramínea, 1 a 3 indicam árvores P1 a P3 e 4 indica árvore sem classe de porte.
4. Cada teste seleciona 4.000 candidatos em rodadas sem reposição, um por recorte disponível antes do próximo. Se a quantidade de recortes superar essa meta, a primeira rodada é completa. As sementes de seleção são 20261201, 20261202 e 20261203 na ordem das regiões externas. Os centros dos pixels CHMv2 no raio de 5 m do ponto interno fornecem o máximo. Altura zero indica gramínea e pelo menos 5 m indica árvore. O restante fica fora da avaliação.
5. O ajuste ocorre uma vez na Área 1 por configuração. KNN usa 35 vizinhos e os demais seguem a regularização moderada do estudo. Cada uma das 100 reamostragens sorteia IDs de recorte com reposição e inclui os segmentos de cada ID. As sementes correspondem às de seleção acrescidas de 100. O mesmo sorteio vale para os oito modelos com e sem NDVI. Uma rodada sem as duas classes fica registrada como inválida, sem substituição. Em rodadas.csv, a rodada zero representa o teste completo. Reportam-se média e desvio-padrão amostral das rodadas válidas. Matrizes e curvas ROC usam o teste completo.
6. As distâncias à rede são planas. A pasta medidas armazena infinito quando nenhum traçado está a até 3 m. A classe 1 de triagem indica interseção e 2 indica distância positiva de até 3 m para P3. O código vale zero fora da seleção. Nos mapas gerais, a cor de porte representa o pixel central da unidade de exibição e a triagem prioriza interseções ao reduzir a imagem. Os cálculos usam todas as geometrias na resolução original.

### Consulta no QGIS

O arquivo segmentos_avaliados.gpkg reúne os polígonos dos 500 segmentos de treino e dos 10.737 segmentos com pseudo-rótulos externos em quatro camadas. O campo funcao separa treino de teste. Os escores só aparecem nas regiões externas. A exportação confere a área de cada segmento em relação à contagem de pixels, sua inclusão no recorte de origem e a ausência de sobreposição entre as referências. Para visualizar as exclusões por motivo, abra inventario.gpkg e zona_treino.gpkg na mesma projeção.

### Histórico

Os módulos anteriores de segmentação regional, extração parcial e validação interna, os notebooks Colab antigos e [o cálculo por blocos de 500 m](historico_transferencia_500m.py) continuam disponíveis para reproduzir o histórico. O fluxo atual reutiliza as funções de atributos de aplicar_regiao.py e os construtores de classificadores de v2_auditoria_regularizacao.py. Os GeoPackages antigos com 505 segmentos são insuficientes para reconstruir a grade.
