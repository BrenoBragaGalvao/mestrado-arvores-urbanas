# Area1 — rede aérea cadastral, postes e árvores com CHMv2 máximo em 5 m >6 m

## Resultado efetivamente executado

Foi obtido o arquivo público oficial **RGE_396_2025-12-31_V11_20260821-0032.gdb.zip**, publicado pela conta `aneel_aneel`, item ArcGIS `19380ec7194a49409c429a149e2c50be`. A tabela interna `BASE` informa DIST=396, período de 01/01/2025 a 31/12/2025 e DAT_EXT=01/01/2026. A data-base não é data de aquisição do RGB ou do CHMv2 e não deve ser confundida com a publicação/exportação do arquivo.

O ZIP de 920.692.886 bytes foi conferido por SHA-256: `48b86175c59683f5639dd013e1708a2ef64648ede7771bf91302d7d40f000c68`. Foram extraídos seletivamente os arquivos de sistema e as tabelas **SSDBT, SSDMT, SSDAT, PONNOT e BASE**; não se utilizaram tabelas de consumidores.

As geometrias da rede vieram do cadastro da distribuidora. **Não foram criadas ligações por proximidade entre postes, triangulação ou árvore geradora.** Os campos originais de conexão `PN_CON_1` e `PN_CON_2` foram preservados. Nem toda extremidade cadastral representa um poste do arquivo anterior: a rede inclui outros nós e o cadastro possui referência temporal própria.

## Camadas recuperadas no enquadramento da imagem

| Camada BDGD | Trechos totais | Aéreos explicitados em TIP_INST | Subterrâneos |
|---|---:|---:|---:|
| SSDBT — baixa tensão | 7.833 | 7.766 | 67 |
| SSDMT — média tensão | 5.533 | 5.051 | 482 |
| SSDAT — alta tensão da distribuição | 76 | 76 | 0 |
| **Total** | **13.442** | **12.893** | **549** |

A figura destaca os **12.893 trechos aéreos**, identificados pelos valores `RD_AER_URB` e `LD_AER_AT` do campo `TIP_INST`. Os **549 trechos subterrâneos**, com `RD_SUBT_URB`, permanecem nos arquivos geográficos e CSVs; não são desenhados como cabos aéreos. Não houve casos de tipo de instalação não identificado neste recorte.

As quantidades são de registros cadastrais recortados, e não de circuitos ou ligações únicas entre pares de postes. A soma de comprimentos das geometrias não desconta sobreposições entre níveis de tensão/circuitos e não representa extensão única de corredores.

## Integração com os resultados anteriores

Foram mantidos os **13.987 segmentos previstos como árvores com altura estritamente >6 m** pela Regressão Logística congelada da Proposta 1, utilizando o **CHMv2 máximo em círculo métrico de raio 5 m** já calculado anteriormente. As alturas não foram substituídas por uma equação alométrica. Não houve retreinamento, nova rotulação ou filtro de árvores por distância à rede.

Também foram mantidos os **7.722 pontos de postes** da figura anterior, nas mesmas coordenadas. Os dados foram transformados para o mesmo CRS de análise, **SIRGAS 2000 / UTM 22S, EPSG:31982**, e a rede foi recortada no enquadramento original. As linhas completas no contexto de 100 m foram preservadas separadamente para auditar conexões de borda.

## Correspondência dos postes

- **7.427** dos 7.722 postes possuem o mesmo `COD_ID` no PONNOT da BDGD 2025.
- **295** não possuem correspondência por esse identificador. Isso não comprova desaparecimento físico nem ausência de rede; não se criaram ligações para preencher essas lacunas.
- Entre os IDs correspondentes, **7.317** têm diferença de posição de até 0,01 m; **109** apresentam diferença >1 m e **88**, >5 m. A mediana é 0 m e o máximo, aproximadamente **33,39 m**.
- As posições originais foram preservadas, inclusive nos casos divergentes. A correspondência cadastral não é avaliação de precisão GNSS em campo.

Os CSVs de compatibilidade e de conexões mantêm as divergências. Os campos de distância ao traçado são descrições planimétricas: o cálculo de vizinho mais próximo nessas tabelas **não cria uma ligação elétrica**.

Na camada aérea, o código `SITCONT` é `AT1` em 12.708 registros e `0` em 185. Os códigos foram preservados; não se atribuiu estado de energização a partir deles.

## Interpretação da figura

- **Amarelo:** traçado aéreo cadastral da rede ANEEL/RGE, base 31/12/2025.
- **Azul-ciano:** pontos do cadastro original de postes do projeto.
- **Vermelho:** segmentos previstos como árvore com altura CHMv2 máximo em 5 m >6 m.

O detalhe central cobre **1 km × 1 km**, definido pelo centro do enquadramento original para facilitar a visualização das ligações. Não foi escolhido por apresentar maior concordância com o CHMv2 ou menor divergência cadastral. Nele aparecem 681 postes, 1.543 segmentos de árvores e 1.055 trechos aéreos que intersectam a janela. O fundo é o mesmo RGB de contexto anterior, aproximadamente 1,824 m/pixel, sem nova aquisição ou aumento real de resolução.

## Limitações para a dissertação

O desenho é uma **representação cadastral horizontal**, não uma inspeção atual dos cabos. Não se estimaram altura ou flecha dos condutores, tensão nominal a partir das cores, distância tridimensional de segurança, contato com copas ou risco elétrico validado. A posição do poste, o traçado da rede e a altura modelada da vegetação não fornecem essas evidências isoladamente.

Datas e resoluções do RGB, CHMv2, cadastro original de postes e BDGD são distintas. As divergências entre cadastros permanecem identificadas. Não se deve presumir alinhamento exato de todos os postes ou completude atual da rede. Os segmentos de árvores não equivalem necessariamente a copas individuais, e o máximo CHMv2 em 5 m pode captar uma árvore vizinha. A validação de dez árvores na Candangolândia não valida automaticamente a altura real na Area1.

## Arquivos e reprodução

O pacote contém os mapas geral e de detalhe, um PDF de duas páginas, os GeoPackages, o RGB de contexto, tabelas de trechos/conexões/compatibilidade, verificações, metadados de origem e código. As geometrias originais e os resultados anteriores não foram modificados.

Para refazer as figuras com os dados incluídos, execute `python codigo/gerar_mapa_rede.py` e `python codigo/gerar_mapa_rede.py --detalhe` numa cópia do pacote. Para reextrair os dados do cadastro completo, o programa `baixar_bdgd_rge.py` verifica a versão do ZIP por SHA-256; depois `extrair_rede_area1.py` lê apenas as tabelas necessárias. Requer dependências GIS com o driver OpenFileGDB; as versões utilizadas estão registradas em `VERSOES.json`. O ZIP completo oficial, próximo de 921 MB, não é duplicado na entrega derivada, mas o recorte e sua referência imutável estão preservados.

**Fonte e atribuição da rede:** ANEEL / RGE, Base de Dados Geográfica da Distribuidora (BDGD), item `19380ec7194a49409c429a149e2c50be`, data-base 31/12/2025. Catálogo oficial: https://dadosabertos.aneel.gov.br/dataset/base-de-dados-geografica-da-distribuidora-bdgd . O catálogo declara licença Open Data Commons Open Database License (ODbL); essa atribuição acompanha as geometrias de rede derivadas.

Metadados oficiais do arquivo: https://www.arcgis.com/sharing/rest/content/items/19380ec7194a49409c429a149e2c50be?f=pjson . Dados originais: https://www.arcgis.com/sharing/rest/content/items/19380ec7194a49409c429a149e2c50be/data . Não foram usados o serviço AME_2023, sem cobertura na Area1, ou o serviço de terceiros PONNOT_RS, que exigia autenticação.
