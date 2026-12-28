# Altura de copa e regressões alométricas

As rotinas reproduzem os cálculos dos slides 28 a 31, 51 e 52 da [defesa](https://brenobragagalvao.github.io/mestrado-arvores-urbanas/arquivos/defesa.pdf). Execute os comandos na raiz do repositório. O ambiente de referência usa Python 3.12.

## Conferência com os dados públicos

```bash
python -m pip install -r codigos/requirements.txt
python codigos/altura/campo.py
python codigos/altura/alometria.py
```

**Candangolândia (DF).** [campo.py](campo.py) lê as alturas de dez árvores em [campo.csv](../../dados/campo.csv). O erro é a estimativa do CHMv2 menos a altura medida em campo. O erro absoluto médio foi de 2,06 m na consulta pontual e 1,60 m com o máximo em 5 m. Com esse máximo, o RMSE foi de 1,99 m e o viés foi de +0,14 m. Essas medidas descrevem a amostra do DF. A referência de 3,0 m do slide 52 vem da literatura.

**Área 1.** [alometria.py](alometria.py) refaz os ajustes das onze famílias e do controle pela mediana nos 257 pontos de [alometria.csv](../../dados/alometria.csv). O preditor é a largura circular equivalente do segmento dividida por 10. O alvo é o máximo do CHMv2 em 5 m. As colunas de previsões servem apenas para a comparação após o ajuste. A tolerância absoluta é de 0,000001 m. O exemplo do ponto 37, no slide 30, usa a grade de 250 m.

[particoes.csv](particoes.csv) associa os identificadores públicos às cinco divisões de cada grade, de 250 e 500 m. Cada coluna registra treino (`T`), avaliação (`E`) ou exclusão do treino por distância inferior a 25 m de um ponto de avaliação (`X`). Cada ponto é avaliado uma vez por grade. O arquivo foi gerado ao reexecutar a divisão espacial original, sem armazenar as coordenadas.

## Rio Grande do Sul · Alturas do slide 31

O programa [rs.py](rs.py) refaz a consulta ao CHMv2 com os rótulos do Quickshift já calculados. Para refazer também a segmentação a partir dos recortes, use o [guia de segmentação](../segmentacao/README.md).

Coloque os oito ZIPs do [inventário](../rge/LOTES.sha256) diretamente na pasta `DADOS`, sem descompactar. Sete lotes contêm os rótulos em `rotulos_qs/`. O oitavo, `Dados_espaciais_R256.zip`, contém os controles `out/mapa.csv` e `out/segmentos.parquet`. Esses arquivos são restritos. Na pasta `NATIVOS`, guarde as duas grades originais do CHMv2.

| Regiões | Arquivo da fonte pública |
|---|---|
| Área 1 e Sagrada Família | [2103121330.tif](https://dataforgood-fb-data.s3.amazonaws.com/forests/v2/global/dinov3_global_chm_v2_ml3/chm/2103121330.tif) |
| Lomba Grande e Cristo Rei | [2103123110.tif](https://dataforgood-fb-data.s3.amazonaws.com/forests/v2/global/dinov3_global_chm_v2_ml3/chm/2103123110.tif) |

```sh
python -m pip install -r codigos/rge/requirements.txt
DADOS=/caminho/dos/lotes
NATIVOS=/caminho/das/grades
python codigos/altura/rs.py "$DADOS" --chm "$NATIVOS" --processos 2
```

Se os GeoTIFFs estiverem junto dos ZIPs, omita `--chm`. O padrão é um processo. O programa confere as dez assinaturas SHA-256 e usa [medir_r256.py](../segmentacao/medir_r256.py) para reconstruir cada polígono e seu ponto interno. A tolerância para as coordenadas é de 0,00001 m. As alturas e o indicador de posição do máximo exigem igualdade com o controle.

| Campo | Medida |
|---|---|
| `h0` | Altura no pixel que contém o ponto interno. |
| `h1` a `h5` | Maior altura válida entre os centros de pixels a até 1, 2, 3, 4 e 5 m do ponto, respectivamente. |
| `h6` | Maior altura entre os centros válidos dentro do segmento e do raio de 5 m. |
| `max_interno` | Indica se o centro selecionado para `h5` pertence ao segmento. |

Após verificar os **5.698 recortes e 1.179.357 segmentos**, o programa reaplica o [TGDM final](../rge/recalcular.py) aos atributos arquivados. A coluna histórica `classe` é anterior à revisão do modelo. Com as novas medições de `h5`, a conferência compara cada região e o total com [triagem.csv](../../dados/triagem.csv). Dos 650.669 segmentos arbóreos, 150.401 tiveram porte indeterminado (0 m), 127.301 ficaram acima de 0 até 6 m e 372.967 superaram 6 m.

## Campo e alometria com os arquivos privados

Com acesso aos dois arquivos originais, ajuste os caminhos abaixo. Os programas leem os arquivos necessários em memória e verificam seus hashes. As imagens e coordenadas permanecem fora do repositório.

```bash
python -m pip install -r codigos/altura/requirements.txt
python codigos/altura/campo.py --pacote /caminho/PACOTE_PROPOSTA2_RESULTADOS_MAX5M_20261128.zip
python codigos/altura/alometria.py --pacote /caminho/Experimentos_R256.zip
```

- **Campo.** A rotina lê a grade nativa do CHMv2 e refaz as consultas no ponto e em raios de 1 a 5 m. Usa os centros de pixels dentro do círculo em UTM. Em caso de empate, escolhe o mais próximo. Para as dez árvores, as 60 alturas conferiram com a tabela pública. O máximo em 5 m também conferiu com a tabela arquivada, inclusive a contagem de pixels válidos e a distância ao ponto. Na CAN-07, o máximo de 10 m ficou a 3,63 m do ponto.
- **Alometria.** A rotina recupera a largura a partir da área, refaz as partições com as coordenadas originais e confere as 28 colunas públicas com as do arquivo histórico. As duas grades totalizam 5.654 previsões das famílias e 514 do controle. Todas coincidiram na reexecução de referência.

## Origem e adaptações

Os caminhos e hashes SHA-256 dos scripts recuperados constam em [origens.sha256](origens.sha256). Os três primeiros arquivos pertencem ao pacote da Proposta 2. Os demais pertencem a `Experimentos_R256.zip`.

- `campo.py` reúne a leitura das medições e as métricas de `comum.py`, a reconsulta de `auditar_grades.py` e a busca de `extrair_maximo_raio5m.py`. A adaptação calcula as dez árvores em um lote, dispensa downloads e omite as coordenadas da saída. O teste comparou a adaptação com os trechos correspondentes dos originais.
- `alometria.py` preserva as equações, limites, ajuste, previsão e divisão espacial de `historico_alometria.py`. O mesmo código consta no espelho de segurança em `experimentos/tvt_258/historico_alometria.py`. A adaptação reaproveita as partições no modo público e restringe a execução ao alvo em 5 m, às famílias individuais e ao controle. A seleção aninhada do programa histórico gera outra coluna, independente das onze previsões.
- A execução completa de `prev/src/historico_alometria.py` com `--csv suporte/alometria.csv` e `--out` apontando para uma pasta de teste produziu um CSV de previsões idêntico byte a byte ao arquivado. Essa concordância vincula o código aos resultados disponíveis. Sem um registro da execução usada para montar o PDF, a comparação por si só não identifica o processo que gerou os slides.

## Figura da CAN-07 no slide 51

[figura47.py](figura47.py) restaura o recorte da imagem aérea e verifica o desenho já presente na defesa. Use um Python com as bibliotecas `osgeo` do GDAL 3.10.3 e o utilitário `pdfimages` do Poppler. No ambiente de teste, esses programas estavam disponíveis no sistema.

```bash
/usr/bin/python3 codigos/altura/figura47.py --pacote /caminho/PACOTE_PROPOSTA2_RESULTADOS_MAX5M_20261128.zip
```

A rotina de origem é `apoio/ed47foto/preparar.py`, com SHA-256 `ca7a8aae913105ff74daf7142fbecebb732e225aa9faa0d3669eb26a83037f0d`. O caminho antigo `ed47real/esri.tif` não estava no espelho. Usando `fontes/Candanga_RGB_Esri.tif` e `entregas/CANDANGA_VALIDACAO.gpkg` do pacote, o gerador original reproduziu os dois arquivos arquivados byte a byte.

| Arquivo de referência | SHA-256 |
|---|---|
| `ed47foto/can07.tif` | `34ce926eb0649ef061a6b0a9471f916d6e8a969c29671b4f5ab0a69942cffbbd` |
| `ed47foto/can07.png` | `ea59fbde89463ace22d59b6dda5df692ffd15c177d320d673a0bf02489c3c589` |

A adaptação usa a memória para os dados geográficos. Confere os valores de campo, as posições de A e B e o raio de 5 m no código da defesa. O PNG gerado tem os mesmos bytes de `defesa/can07.png` e os mesmos pixels RGB da imagem incorporada à página física 57 do PDF. O programa lê o TeX sem modificá-lo e dispensa a exportação do polígono que o desenho final não usa.
