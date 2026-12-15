# Protocolo definitivo — treinamento na Área 1, validação e teste externos

**Revisão de 15/12/2026. Estado: treinamento confirmado; avaliação externa pendente.** Esta revisão substitui a proposta de partição interna da Área 1. Os resultados dessa proposta não constituem os resultados definitivos.

## Unidade espacial

Recortes completos e aceitos de 256 × 256 pixels (resolução de 0,50 m, lado 128 m, área 1,6384 ha). A grade é comum em EPSG:31982 e reserva toda a Área 1 com proteção mínima de 25 m. Nenhuma origem pode repetir terreno aceito por outra.

## Resultados confirmados

A conferência integral dos TIFFs da Área 1, com SHA-256 idêntico ao inventário original, reproduziu 675 recortes aceitos (812 candidatos, 56 bordas, 80 fora da cobertura e 1 máscara inválida). Os 510 pontos originais produziram 500 segmentos únicos em 221 recortes: 257 árvores e 243 gramíneas. As 500 referências foram usadas no treinamento dos oito classificadores com e sem NDVI (16 ajustes). A regressão logística ajustada reproduziu os coeficientes do modelo histórico. Isso é um controle de reprodução, **não** uma avaliação do desempenho externo.

| Região | Recortes aceitos | Função |
|---|---:|---|
| Área 1 | 675 (reconfirmado) | Treinamento |
| Sagrada Família | 816 (inventário anterior) | Validação/teste |
| Lomba Grande | 2.686 (inventário anterior) | Validação/teste |
| Cristo Rei | 1.521 (inventário anterior) | Validação/teste |

Os recortes aceitos sem referências podem ser mapeados; não aumentam artificialmente os conjuntos supervisionados.

## Execução definitiva

A validação e o teste externos são separados por faixas fixadas segundo contagens de recortes com referência, sem métricas ou classes dos modelos. Uma faixa inteira separa os conjuntos (mínimo de 25 m, nominalmente 128 m na grade); o código também verifica distâncias entre regiões. Os modelos são ajustados uma vez na Área 1. Seleção pela média não ponderada do F1-macro de validação completa das três regiões, desempate por AUC e dispersão regional. O teste é avaliado apenas para o classificador escolhido e sua ablação predefinida sem NDVI. As 100 reamostragens por recorte permanecem internas a cada conjunto.

A avaliação externa utiliza pseudo-rótulos CHMv2; mede concordância automática, não acurácia contra verdade-terreno humana. Como as regiões já participaram de experimentos anteriores, a nova partição não constitui uma região inteiramente inédita: reportar essa limitação.

```bash
python experimentos/validacao_externa_regioes/recortar_256.py dados resultados_grade --processos 4
python experimentos/validacao_externa_regioes/medir_256.py dados resultados_grade bdgd --processos 4
python experimentos/validacao_externa_regioes/validar_testar_externas_256.py dados resultados_grade resultados_definitivos
```

Não executar a avaliação histórica antes de congelar a seleção. Os arquivos da nova pasta incluem partição, amostras, ranking, métricas, curvas ROC, previsões, ablação e porte/rede recalculado pelo modelo selecionado. Ainda é necessário adaptar/exportar as figuras definitivas e verificar todos os resultados.

## Bloqueio observado

Os arquivos originais externos estão localizados no Drive, mas os pacotes ZIP/RAR têm entre 1,56 GB e 3,12 GB. O conector recusou a transferência de Cristo Rei com HTTP 413 (limite 268.435.456 bytes). Não foram localizados os produtos intermediários completos `amostras.csv`, `grade.gpkg`, `atributos/` e `medidas/` da execução anterior. Assim, não foi possível produzir novas métricas externas nesta sessão.

Não publicar métricas históricas como resultados da nova divisão. Não fazer merge antes da execução real, atualização das figuras/documentos e homologação.