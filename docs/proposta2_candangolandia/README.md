# Proposta 2 — dez árvores da Candangolândia

Atualização documental em **28/11/2026**. Amostra dirigida pelo pesquisador, renumerada de **CAN-01 a CAN-10**. As coordenadas, previsões e cálculos manuais informados foram preservados na renumeração.

| Arquivo | Conteúdo |
|---|---|
| [alturas_10_can_chmv2_eth_manual.csv](alturas_10_can_chmv2_eth_manual.csv) | Dez registros com coordenadas WGS84, CHMv2, ETH 2020, manual informado e Google Maps |
| [mapa_10_can.webp](mapa_10_can.webp) | As mesmas dez posições, com numeração atual |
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

As alturas manuais foram fornecidas em fotografia de uma folha de anotação. Método, instrumento, data efetiva do levantamento, repetições e incerteza não foram informados. Os números não foram convertidos automaticamente em leituras HeightCzech ou medianas de três observações. A foto original é preservada fora do repositório; sua impressão digital está no registro de procedência.

As métricas quantificam **concordância descritiva com os cálculos fornecidos**, sem estabelecer exatidão contra altura real conhecida, representatividade da cidade ou superioridade estatística. A seleção é dirigida; a folha apresenta previsões ao lado dos valores manuais e não comprova cegamento. CAN-06 a CAN-10 têm coordenadas aproximadas derivadas de marcações em imagens.

O planejamento inicial e seu validador de **12 candidatos CAND** permanecem em [experimentos/proposta2_candangolandia](../../experimentos/proposta2_candangolandia/README.md), com sua ficha original. A amostra atual possui IDs, composição e metadados próprios. Os resultados históricos de alometria da Area1 não foram alterados.

Mapa: Esri World Imagery; Esri, Vantor, Earthstar Geographics e comunidade GIS. Fundo consultado em 28/11/2026; aquisição não verificada. O zero na coordenada vertical do KML apenas posiciona o marcador no terreno.

Consulte a [seção 5.2 do README principal](../../README.md#sec-5-2) para a tabela e a discussão.
