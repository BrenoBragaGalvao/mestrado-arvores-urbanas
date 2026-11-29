# Proposta 2 — dez árvores da Candangolândia

Atualização documental em **28/11/2026**. Amostra dirigida pelo pesquisador, renumerada de **CAN-01 a CAN-10**. As coordenadas, previsões e cálculos manuais informados foram preservados na renumeração.

| Arquivo | Conteúdo |
|---|---|
| [alturas_10_can_chmv2_eth_manual.csv](alturas_10_can_chmv2_eth_manual.csv) | Dez registros com coordenadas WGS84, CHMv2, ETH 2020, manual informado e Google Maps |
| [mapa_10_can.webp](mapa_10_can.webp) | As mesmas dez posições, com numeração atual |
| [heightczech_can08_ilustracao.webp](heightczech_can08_ilustracao.webp) | Ilustração editada do procedimento na atual CAN-08; não é captura bruta de aquisição |
| [heightczech_icone.jpg](heightczech_icone.jpg) | Identificação do aplicativo em imagem fornecida pelo pesquisador |
| [correspondencia_ids_folha_10_can.csv](correspondencia_ids_folha_10_can.csv) | Correspondência entre CAN atual e os códigos da folha original |
| [proveniencia_10_can.json](proveniencia_10_can.json) | IDs de origem, hash da foto, ressalvas de transcrição e fonte do mapa |
| [localizacoes_10_can.kml](localizacoes_10_can.kml) e [GeoJSON](localizacoes_10_can.geojson) | Pontos para visualizadores e SIG, com as alturas separadas |
| [comparacao_pareada_10_can_manual.csv](comparacao_pareada_10_can_manual.csv) | Diferenças assinadas e absolutas dos dois modelos nos mesmos dez pontos |
| [resumo_comparacao_manual_10_can.json](resumo_comparacao_manual_10_can.json) | MAE, RMSE, viés e contagem de maior proximidade ao cálculo manual |
| [comparar_alturas_manuais.py](comparar_alturas_manuais.py) | Reprodução dos cálculos, usando somente a biblioteca padrão Python |

## Reprodução

Na raiz do repositório:

```bash
python3 docs/proposta2_candangolandia/comparar_alturas_manuais.py
```

O programa conserva os dez pares, não treina modelos e não ajusta suas previsões. A diferença é **modelo − manual informado**, em metros. MAE é a média do valor absoluto dessa diferença; RMSE é a raiz da média do quadrado; viés é a média da diferença assinada.

O CSV de entrada usa ponto e vírgula, UTF-8 com BOM e decimal brasileiro na coluna manual; o script interpreta essa notação explicitamente. Os arquivos de comparação usam valores numéricos com ponto decimal. `10,20` equivale numericamente a `10.2` m; o texto original permanece na entrada.

## Interpretação

As alturas manuais foram fornecidas em fotografia de uma folha de anotação. Em **28/11/2026**, o pesquisador informou o uso do **HeightCzech**, com entrada da distância à árvore e apontamento pela mira. A [documentação oficial](https://iscanforest.fld.czu.cz/heightczech/) descreve o uso de câmera, sensores de movimento e distância conhecida. A data efetiva do levantamento, o aparelho e a versão, as distâncias medidas por indivíduo, as repetições e a incerteza ainda precisam ser documentados. O relato não foi convertido em medianas de três observações. A foto original da folha é preservada fora do repositório; sua impressão digital está no registro de procedência.

O pesquisador identificou o exemplo fornecido como **atual CAN-08**, antiga CAN-10 da folha, ponto VERM-05. O valor manual de **10,20 m** continua proveniente da folha. A [imagem do procedimento](heightczech_can08_ilustracao.webp) é uma **ilustração editada**, com ajuste da mira e do valor exibido; não é captura bruta nem evidência independente da altura. Os **20 m** são a distância exibida no exemplo, sem documentação do método de obtenção ou das distâncias das demais árvores. `AVG 3s` não comprova três leituras independentes. Os hashes das imagens recebidas e publicadas e a declaração de procedência estão em [proveniencia_10_can.json](proveniencia_10_can.json).

As métricas quantificam **concordância descritiva com os cálculos fornecidos**, sem estabelecer exatidão contra altura real conhecida, representatividade da cidade ou superioridade estatística. A seleção é dirigida; a folha apresenta previsões ao lado dos valores manuais e não comprova cegamento. CAN-06 a CAN-10 têm coordenadas aproximadas derivadas de marcações em imagens.

O planejamento inicial e seu validador de **12 candidatos CAND** permanecem em [experimentos/proposta2_candangolandia](../../experimentos/proposta2_candangolandia/README.md), com sua ficha original. A amostra atual possui IDs, composição e metadados próprios. Os resultados históricos de alometria da Area1 não foram alterados.

Mapa: Esri World Imagery; Esri, Vantor, Earthstar Geographics e comunidade GIS. Fundo consultado em 28/11/2026; aquisição não verificada. O zero na coordenada vertical do KML apenas posiciona o marcador no terreno.

Consulte a [seção 5.2 do README principal](../../README.md#sec-5-2) para a tabela e a discussão.
