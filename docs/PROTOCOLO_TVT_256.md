# Protocolo definitivo — treinamento na Área 1, validação e teste externos

**Revisão de 15/12/2026. Estado: processamento, validação, teste e porte/rede das quatro regiões concluídos.** Esta revisão substitui a proposta de partição interna da Área 1. Os resultados dessa proposta não constituem os resultados definitivos.

## Unidade espacial

Recortes completos e aceitos de 256 × 256 pixels (resolução de 0,50 m, lado 128 m, área 1,6384 ha). A grade é comum em EPSG:31982 e reserva toda a Área 1 com proteção mínima de 25 m. Nenhuma origem pode repetir terreno aceito por outra.

## Resultados confirmados

A conferência integral dos TIFFs da Área 1, com SHA-256 idêntico ao inventário original, reproduziu 675 recortes aceitos (812 candidatos, 56 bordas, 80 fora da cobertura e 1 máscara inválida). Os 510 pontos originais produziram 500 segmentos únicos em 221 recortes: 257 árvores e 243 gramíneas. As 500 referências foram usadas no treinamento dos oito classificadores com e sem NDVI (16 ajustes). A regressão logística ajustada reproduziu os coeficientes do modelo histórico. Isso é um controle de reprodução, **não** uma avaliação do desempenho externo.

| Região | Recortes aceitos | Função |
|---|---:|---|
| Área 1 | 675 (reconfirmado) | Treinamento |
| Sagrada Família | 816 (reconfirmado) | Validação/teste |
| Lomba Grande | 2.686 (reconfirmado) | Validação/teste |
| Cristo Rei | 1.521 (reconfirmado) | Validação/teste |

Os recortes aceitos sem referências podem ser mapeados; não aumentam artificialmente os conjuntos supervisionados.

## Execução definitiva

A validação e o teste externos são separados por faixas fixadas segundo contagens de recortes com referência, sem métricas ou classes dos modelos. Uma faixa inteira separa os conjuntos (mínimo de 25 m, nominalmente 128 m na grade); o código também verifica distâncias entre regiões. Os modelos são ajustados uma vez na Área 1. Seleção pela média não ponderada do F1-macro de validação completa das três regiões, desempate por AUC e dispersão regional. O teste é avaliado apenas para o classificador escolhido e sua ablação predefinida sem NDVI. As 100 reamostragens por recorte permanecem internas a cada conjunto.

A avaliação externa utiliza pseudo-rótulos CHMv2; mede concordância automática, não acurácia contra verdade-terreno humana. Como as regiões já participaram de experimentos anteriores, a nova partição não constitui uma região inteiramente inédita: reportar essa limitação.

```bash
python experimentos/validacao_externa_regioes/recortar_256.py dados resultados_grade --processos 4
python experimentos/validacao_externa_regioes/medir_256.py dados resultados_grade bdgd --processos 4
python experimentos/validacao_externa_regioes/validar_testar_externas_256.py dados resultados_grade resultados_definitivos
```

Não executar a avaliação histórica antes de congelar a seleção. Os arquivos da nova pasta incluem partição, amostras, ranking, métricas, curvas ROC, previsões, ablação e porte/rede recalculado pelo modelo selecionado. A partição real foi conferida por geometria e a figura de 5.698 recortes conferida célula a célula. A validação contém 2.377 recortes e 5.235 segmentos; o teste, 2.361 recortes e 5.178 segmentos. A regressão logística venceu pela média regional de F1-macro 0,7939 na validação com NDVI. O teste completo obteve média de F1-macro 0,8076 e AUC 0,8706.

## Execução e auditoria

- [Processamento regional das três origens externas](https://github.com/BrenoBragaGalvao/mestrado-arvores-urbanas/actions/runs/49640422462), concluído.
- [Recuperação das fontes públicas de altura e BDGD da Área 1](https://github.com/BrenoBragaGalvao/mestrado-arvores-urbanas/actions/runs/49645004019), concluída. Os hashes das fontes e os recortes públicos foram conferidos localmente; as imagens privadas foram processadas sem divulgação.
- Área 1: 675 recortes, 123.603 segmentos, 51.906 árvores, 13.416 P3, 2.206 próximos, 6.972 postes distintos na cobertura aceita e 289,96 km de linhas. O retângulo original contém 7.722 postes; não confundir os dois domínios.
- Auditoria conjunta: 5.698 células, área da união 93.356.032 m², zero chaves repetidas e zero interseções de área positiva, separação mínima de 128 m entre validação e teste.
- As métricas do teste foram recalculadas independentemente a partir das previsões. A figura da grade reproduz todas as 5.698 células e os respectivos conjuntos.

[Resultados consolidados](tvt_256/resultados_consolidados.json) · [Porte e rede](tvt_256/porte_rede.csv) · [Pacote científico de reprodução (Drive)](https://drive.google.com/file/d/1gFsQ0If-KdiB2O_0F5rj5phPIJWqYo83/view).
