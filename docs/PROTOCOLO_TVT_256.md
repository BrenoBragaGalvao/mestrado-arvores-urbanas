# Revisão metodológica — treino, validação e teste em recortes de 256 pixels

**Status: implementação em branch para execução e auditoria.** Os resultados científicos anteriores **não** foram recalculados automaticamente. Não substituir as tabelas finais antes de executar este protocolo com os GeoTIFFs e GeoPackages originais e conferir os resultados.

## 1. Recortes e critérios de aceitação

Os recortes têm **256 × 256 pixels**. A resolução nominal conferida pelo pipeline é **0,50 m/pixel**, resultando em **128 × 128 metros (1,6384 ha)**. O processamento original continua no script `recortar_256.py`: verifica resolução, CRS, bandas e cobertura; rejeita bordas incompletas, máscaras sem dados, duplicações e sobreposições. A Área 1 e Sagrada Família se sobrepõem na origem. O código protege a reserva da Área 1 e mantém um embargo geográfico de 25 m para recortes externos.

**Inventário histórico**, sujeito a nova conferência: Área 1, 812 candidatos/675 aceitos; Sagrada Família, 1.764/816; Lomba Grande, 4.485/2.686; Cristo Rei, 1.806/1.521. O total histórico é **5.698 aceitos**. Esses números contabilizam **recortes**, não segmentos rotulados.

## 2. Partição supervisionada

A nova função `dividir_tvt_256.py` utiliza **apenas referências presentes em recortes aceitos da Área 1**. Cada conjunto de segmentos de um mesmo recorte permanece junto. Grupos de 4 × 4 recortes são designados deterministicamente com semente fixa. As proporções **70% treinamento / 15% validação / 15% teste** são metas: recortes limítrofes de conjuntos distintos são excluídos por embargo de 25 m. Os percentuais efetivos podem diferir.

- **Treino:** ajusta normalização e classificador.
- **Validação:** escolhe o classificador pelo F1-macro.
- **Teste interno:** avalia o modelo escolhido, sem participação na escolha.
- **Comparação geográfica externa:** aplica o modelo fixo em Sagrada Família, Lomba Grande e Cristo Rei. O pipeline existente atribui pseudo-rótulos usando CHMv2. As métricas externas devem ser apresentadas como **concordância com pseudo-rótulos automáticos**, não como validação independente de campo.

Recortes válidos **sem rótulos** não são convertidos em treino, validação ou teste. Podem permanecer no fluxo de mapeamento operacional, mas não constituem um quarto conjunto de avaliação supervisionada. Recortes excluídos por embargo não são utilizados para medir desempenho.

## 3. Como executar com os dados originais

Após seguir as instruções de `experimentos/validacao_externa_regioes/README.md` para gerar `resultados/amostras.csv` e `resultados/inventario.csv`:

```bash
python experimentos/validacao_externa_regioes/dividir_tvt_256.py resultados
python experimentos/validacao_externa_regioes/avaliar_tvt_256.py resultados
```

A saída `resultados/tvt_256/` inclui `amostras_tvt.csv`, `resumo_tvt.csv`, `protocolo_tvt.json`, `metricas_tvt.csv`, `selecao.json` e `modelo_selecionado.joblib`.

**Atenção:** não recalcular inferências de altura e proximidade da rede com a versão antiga do modelo se a seleção do classificador tiver mudado. É necessário reexecutar o mapeamento de porte e rede elétrica com o modelo final, além de gerar novamente gráficos, ROC, tabelas e mapas.

## 4. Pendências para a conclusão científica

1. Executar os dois scripts com as amostras reais e verificar a quantidade por classe e a independência espacial.
2. Verificar a proveniência dos rótulos da Área 1 e documentar a natureza automática dos rótulos externos.
3. Conferir se a estratégia de grupos de 512 m e embargo de 25 m produz conjuntos suficientemente grandes e representativos. Ajustar somente usando treino/validação, sem consultar as métricas finais do teste.
4. Recalcular os resultados de classificação e, caso o modelo mude, porte e proximidade com a rede.
5. Atualizar **Artigo Científico — IEEE**, **Dissertação de Mestrado — Versão Final**, **Apresentação da Defesa de Mestrado**, **README** e **site**, incluindo figuras, tabelas e conclusões.
6. Auditar a correspondência dos cinco materiais com os arquivos efetivamente gerados; compilar os projetos Overleaf antes de afirmar que estão atualizados.

**Não usar os resultados históricos como se fossem resultados da nova partição.**

## Execução verificada na Área 1 (15/12/2026)

O processamento original reproduziu **500 segmentos distintos em 221 recortes**. A divisão espacial em faixas (linhas até 18 = treino; 20–23 = validação; 25 em diante = teste; 19 e 24 excluídas) produziu:

| Conjunto | Recortes | Segmentos |
|---|---:|---:|
| Treino | 138 | 316 |
| Validação | 32 | 70 |
| Teste | 33 | 72 |
| Excluídos por separação espacial | 18 | 42 |

O HistGradientBoosting foi selecionado pela validação (F1-macro 0,8879) e obteve F1-macro 0,8050 e AUC-ROC 0,9122 no teste interno. A transferência geográfica com esse modelo **não foi reexecutada**.

Reproduzir a divisão usada nessa avaliação:

```bash
python experimentos/validacao_externa_regioes/dividir_tvt_faixas_256.py resultados
python experimentos/validacao_externa_regioes/avaliar_tvt_256.py resultados
```

O arquivo dividir_tvt_256.py oferece outra estratégia, com grupos aleatórios. Não misturar os resultados das duas estratégias. Ver [resultados e proveniência](tvt_256/RESULTADOS_AREA1_2026-12-15.md).
