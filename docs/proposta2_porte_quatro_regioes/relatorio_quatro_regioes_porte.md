> Registro da execução computacional de 28/11/2026, anterior à atualização documental deste README. Esta publicação acrescenta figuras e documentação à branch feature, preservando os dados e resultados da execução.

# Quatro regiões — árvores previstas e porte CHMv2 máximo em 5 m

Execução: 28/11/2026. A Area1 anterior foi reaproveitada, e Sagrada Família, Lomba Grande e Cristo Rei foram efetivamente processadas com o mesmo método.

| Região | P1: <3 m positiva | P2: 3–6 m | P3: >6 m | Zero modelado | Sem dado |
|---|---:|---:|---:|---:|---:|
| Area1 — Caxias do Sul | 6196 | 9292 | 13987 | 25045 | 0 |
| Sagrada Família — Caxias do Sul | 11328 | 20728 | 79444 | 49557 | 0 |
| Lomba Grande — Novo Hamburgo | 15008 | 60065 | 168665 | 73917 | 0 |
| Cristo Rei — São Leopoldo | 8074 | 19065 | 145019 | 30807 | 0 |

## Método e rastreabilidade

As máscaras são as predições completas da Regressão Logística congelada da Proposta 1, pacotes de 16/11/2026. Os quatro manifestos têm o mesmo hash do modelo. Não houve treinamento novo, inclusão de rótulos externos ou substituição das classes pela altura. Classe 1 original é árvore e classe 2 é gramínea. Somente os segmentos previstos como árvore foram usados. O Dummy e os outros sete algoritmos não são o método principal destes quatro mapas.

As geometrias foram poligonizadas por ID em janelas de 256 pixels e dissolvidas por ID; o centro da busca é `geometry.representative_point()`, conforme Area1. Os pontos internos foram conferidos nos rasters de ID e classe árvore; áreas e contagens foram reconciliadas com os manifestos. Um ponto interno não é uma posição de tronco levantada em campo.

O Meta/WRI CHMv2 foi consultado nos tiles 2103121330 e 2103123110, coleção forests/v2/global/dinov3_global_chm_v2_ml3/chm da distribuição pública dataforgood-fb-data.s3.amazonaws.com. Foram baixados recortes reais nativos, incluindo máscara de validade, sem reamostrar a altura. A função de máximo foi reaproveitada integralmente da execução auditada da Area1. Centros de pixels nativos foram transformados para EPSG:31982 e aceitos somente a até 5 m do ponto interno; empates usam o pixel mais próximo. Cinco unidades Web Mercator não foram usadas como cinco metros de terreno.

P1: 0<H<3 m, amarelo; P2: 3≤H≤6 m, verde; P3: H>6 m, vermelho. Zero e ausência de dado são categorias separadas nos CSVs/GPKGs e ficam transparentes no mapa. O GeoTIFF tem 0 fora das três classes exibidas, 1=P1, 2=P2, 3=P3. Os fundos RGB do projeto foram convertidos somente para visualização em tons de cinza; data de aquisição não confirmada nesta etapa.

## Verificações e interpretação

As três novas regiões receberam verificação independente por círculos métricos e máscaras nativas; não houve divergência nos casos auditados. Atribuições de classe respeitam a máscara árvore pixel a pixel. Áreas das classes no raster foram reconciliadas com as geometrias. A sobreposição nativa entre a nova consulta de Sagrada e a Area1 anterior também foi comparada. Logs e JSONs distinguem esses testes de processamento da validação de alturas reais.

A checagem de borda de Cristo Rei detectou um limite da aproximação poligonal inicial do círculo: o teste com 256 partes por quadrante excluía um centro a 4,999986935 m. A máscara de verificação foi refinada para 4.096 partes por quadrante e as 69 consultas das três novas regiões foram novamente conferidas, sem divergências. A extração por distância euclidiana e a altura de 19 m desse caso não foram alteradas; o diagnóstico está no JSON de Cristo Rei.

As contagens são segmentos previstos, não árvores individuais confirmadas. Um segmento pode representar parte de uma copa ou conter outras coberturas. O classificador é binário e pode classificar construções, vias ou outras coberturas como árvore ou gramínea; o máximo do raio também pode vir de outra copa. Essas limitações não foram removidas por ajuste visual. A comparação com dez estimativas HeightCzech na Candangolândia não valida automaticamente estas regiões e não contém exemplos de campo nas duas faixas inferiores.

Sagrada Família e Area1 se sobrepõem. Nesta etapa os mapas completos são aplicações descritivas; não foi calculada validação externa nem foram somadas árvores como indivíduos independentes. O protocolo anterior de exclusão da Area1 e buffer de 25 m continua aplicável a avaliações externas, não foi substituído por estes mapas.

Os pontos de postes foram utilizados na análise anterior da Area1. Esta aplicação às quatro imagens calcula porte; não apresenta cadastro de postes confirmado nas outras regiões, geometria de condutores ou risco elétrico efetivo.

## Arquivos e reprodução

Cada região tem mapa PNG, GeoTIFF, CSV de todos os segmentos previstos como árvore, resumo por classe, GeoPackage de pontos internos e verificações. Fontes CHMv2/RGB e manifestos são preservados nas pastas de fonte correspondentes. Os polígonos usados para construir os pontos são checkpoints, reconstruíveis a partir dos IDs originais. Os dados originais, resultados históricos, README, GitHub e main não foram alterados.

Os programas incluídos permitem repetir preparação de geometrias, consulta pública do CHMv2, classificação e mapas. Requerem numpy, pandas, geopandas, rasterio, pyproj, shapely, matplotlib e pillow. Para a preparação inicial, disponibilizar as pastas dos mapas originais e RGB sob `fontes/REGIAO`. Os arquivos originais estão no Drive; URLs e hashes dos pacotes foram registrados. A consolidação da Area1 reaproveita a execução completa anterior, sem recalibrá-la.

Fontes dos mapas originais (acesso depende das permissões do proprietário):
- Area1: https://drive.google.com/file/d/1vUhUxx8HXDuR1KRQtuth91o5Dyo5b7ad/view
- Sagrada Família: https://drive.google.com/file/d/1vzIENc8l7xemGQ3Oox91ZeYM8vRDjGGx/view
- Lomba Grande: https://drive.google.com/file/d/1hQ6hoVTaZJzYt5ItmFL6sojVRXuk5hBN/view
- Cristo Rei: https://drive.google.com/file/d/1aQS0FzpsQeQAA0-5PwVJKZ79d9_mHkKQ/view

Destino de resultados: https://drive.google.com/drive/folders/1Z23854rx-uI-wdZIizn41syPlCSJxdC4
