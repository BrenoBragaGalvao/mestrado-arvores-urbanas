# Extração dos atributos do TGDI no Rio Grande do Sul

Para recalcular as comparações da defesa usando as estatísticas por segmento publicadas, siga o [guia das médias](../README.md). Esta etapa anterior usa os pixels originais e requer acesso ao acervo de pesquisa.

## Testar os cálculos sem as cenas

Na raiz do repositório, use um ambiente virtual com Python 3.12. As [dependências](requirements.txt) usam PyArrow 25.0.1, versão testada com as demais rotinas espaciais. O pacote de origem indicava 27.0.0.

```sh
python -m pip install -r codigos/medias/pan/requirements.txt
python codigos/medias/pan/testes_pan.py
```

Os dois testes públicos verificam o detector de Canny, a média das cinco bandas e o logaritmo. A classe de testes do acervo fica marcada como ignorada até que se informe `--pan` com o ZIP de controle.

## Reextrair das quatro cenas do Jilin-1

Consulte os itens 12 a 15 do [inventário de arquivos do RS](../../INSUMOS.md) para localizar os ZIPs internos no Drive. Essas cenas fornecem as bandas para o TGDI. A segmentação usa as seis ortoimagens recebidas prontas e os dois recortes da Área 1.

Organize o acervo fora do repositório. Os exemplos usam caminhos a partir da raiz do projeto. Mantenha os ZIPs fechados, com os nomes de origem.

| Pasta | Arquivos |
|---|---|
| `../acervo/lotes` | Os oito ZIPs do [inventário de recortes](../../rge/LOTES.sha256), incluindo `Dados_espaciais_R256.zip`, e o controle `TGDI_RS_PAN_codigo_e_resultados.zip` |
| `../acervo/nativos` | Quatro ZIPs de nível L1. Um PMSR2 para Área 1 e Sagrada Família, dois PMSR3 para Lomba Grande e um PMSL3 para Cristo Rei |
| `../acervo/resultados/pan` | Destino das saídas. Escolha um caminho novo a cada execução para preservar os resultados anteriores |

Os quatro ZIPs nativos contêm, cada um, a imagem pancromática (PAN) e a imagem multiespectral (MSS). O programa verifica os [hashes dos produtos](extrair.py) antes de processá-los. Execute sem a opção `-O` do Python.

```sh
DADOS=../acervo/lotes
NATIVOS=../acervo/nativos
SAIDA=../acervo/resultados/pan
python codigos/medias/pan/extrair.py "$DADOS" "$NATIVOS" \
  --saida "$SAIDA/extracao" --todos
python codigos/medias/pan/controle_bandas.py "$DADOS" "$NATIVOS" \
  --saida "$SAIDA/bandas.csv"
python codigos/medias/pan/testes_pan.py \
  --pan "$DADOS/TGDI_RS_PAN_codigo_e_resultados.zip" \
  --extracao "$SAIDA/extracao" --bandas "$SAIDA/bandas.csv"
```

Com `--todos`, a extração gera `cenas.csv`, `registro.csv`, `atributos.csv` e `todos.parquet`. O teste compara os identificadores, o TGDI e a fração de bordas após o filtro de vegetação. Para processar apenas os 413 recortes com referências, retire `--todos`. Essa execução produz os mesmos atributos das 1.091 referências, sem o Parquet do censo.

Para conferir um subconjunto, use a mesma opção `--sensores` nos três comandos, por exemplo `--sensores PMSR3`. A comparação com a [tabela pública](../../../dados/tgdi.csv) exige as quatro áreas. Use `extracao/atributos.csv` no [procedimento de conferência da tabela](../README.md#de-onde-v%C3%AAm-os-atributos-do-tgdi).

## Resultados conferidos

As quatro cenas originais estão no acervo privado. A reextração reproduziu os 5.698 registros de alinhamento, os 413 controles de bandas e os atributos de 1.091 referências. O CSV integral coincidiu byte a byte com o dos experimentos. Para os 866.513 segmentos que passaram pelo filtro, o TGDI e a fração de bordas na PAN coincidiram com os controles.

**Avisos de alinhamento.** A rotina sinaliza recortes com correlação inferior a 0,80 na PAN ou 0,60 na MSS. Os mesmos 21 recortes de Lomba Grande tiveram correlação inferior a 0,60 na MSS. Eles integram o mapeamento e nenhum deles contém referências de classificação. A correlação indica a coerência do alinhamento entre imagens.

## Como o código funciona

O pacote de origem é `TGDI_RS_PAN_codigo_e_resultados.zip`, de Breno Braga Galvão. A adaptação de [Qian et al. (2020)](https://doi.org/10.1016/j.ufug.2020.126661) usa a banda PAN e as quatro bandas MSS do Jilin-1.

- [registro.py](registro.py) alinha as cinco bandas à grade de cada recorte.
- [extrair.py](extrair.py) usa os rótulos Quickshift para calcular o brilho médio das cinco bandas e a fração de bordas na PAN. O TGDI multiplica o brilho por `−log10(fração de bordas)`. Com fração zero, o índice fica indefinido.
- [controle_bandas.py](controle_bandas.py) verifica a ordem das bandas e o alinhamento.
- [testes_pan.py](testes_pan.py) confronta a extração com o acervo e verifica os avisos.

A adaptação preserva os cálculos. As mudanças envolvem caminhos, verificação de integridade, leitura em blocos, seleção de sensores e proteção dos arquivos de saída. A conferência do censo usa somente `tile`, `reg` e `seg` da tabela de recortes do pacote PAN. As colunas `inter` e `lat` desse pacote antecedem a revisão da rede. Para a triagem final, consulte [recortes.csv](../../../dados/recortes.csv).
