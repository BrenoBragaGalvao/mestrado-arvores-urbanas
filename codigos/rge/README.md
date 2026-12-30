# Rede aérea e triagem de campo

Nos slides 32 a 37, 53 a 55, 58 e 59, a triagem exige altura estimada **acima de 6 m** e distância horizontal **de até 3 m** da linha aérea. Um toque ou cruzamento no mapa é uma interseção. Uma distância positiva de até 3 m define a faixa lateral. O resultado é de **11.664 segmentos prioritários**, dos quais 7.374 estão em interseção e 4.290 na faixa lateral.

Execute os comandos na raiz do projeto, em um ambiente virtual com Python 3.12.

## 1. Conferir as contagens com o repositório público

```sh
python -m pip install -r codigos/requirements.txt
python codigos/rge/auditar.py
python codigos/recortes_vistoria.py
```

O primeiro programa confronta [recortes.csv](../../dados/recortes.csv) e [triagem.csv](../../dados/triagem.csv) com os [controles de rede](../../dados/rge). Recalcula o efeito das linhas aéreas rurais a partir das distâncias armazenadas. A marca `inf` identifica distâncias fora do alcance de busca.

O segundo programa soma as contagens regionais e confere separadamente os [três mosaicos dos slides 58 e 59](../README.md#mosaicos-dos-slides-58-e-59).

## 2. Conferir a base pública da RGE

Para as etapas geoespaciais, instale as dependências adicionais e obtenha o [ZIP original da ANEEL/RGE](https://www.arcgis.com/sharing/rest/content/items/19380ec7194a49409c429a149e2c50be/data) de 31/12/2025, versão 11. Nos exemplos, substitua `/dados` pela pasta onde está o ZIP.

```sh
python -m pip install -r codigos/rge/requirements.txt
python codigos/rge/bdgd.py /dados/RGE_396_2025-12-31_V11_20260821-0032.gdb.zip
```

[bdgd.py](bdgd.py) valida o SHA-256 do ZIP antes de extrair o catálogo e as quatro camadas necessárias. Reserve cerca de 1,2 GB na pasta temporária do sistema. A rotina verifica o tipo de geometria e o sistema de coordenadas SIRGAS 2000 (EPSG:4674). Exibe o número de feições de cada camada na base integral, antes do recorte e do filtro de postes.

| Camada | Conteúdo | Feições |
|---|---|---:|
| SSDAT | Alta tensão | 19.233 |
| SSDBT | Baixa tensão | 1.245.627 |
| SSDMT | Média tensão | 1.600.034 |
| PONNOT | Pontos notáveis | 2.289.890 |

## 3. Refazer as distâncias com os dados da pesquisa

A medição por segmento requer as geometrias da vegetação, os atributos e as alturas da pesquisa. Esses dados são externos ao repositório. Coloque em `/dados/lotes` os oito ZIPs do [inventário](LOTES.sha256) e `Experimentos_R256.zip`, que contém as camadas históricas e as medições de controle. Mantenha os arquivos compactados.

```sh
python codigos/rge/bdgd.py /dados/RGE_396_2025-12-31_V11_20260821-0032.gdb.zip --lotes /dados/lotes --processos 4
```

A rotina confere a integridade dos lotes, lê a rede diretamente da BDGD e projeta os dados em SIRGAS 2000 / UTM 22S (EPSG:31982). [recalcular.py](recalcular.py) reconstrói os polígonos dos rótulos do Quickshift, aplica o TGDM e mede as distâncias em três cenários. O controle compara as contagens de cada um dos 5.698 recortes, as tabelas públicas de rede e todas as colunas de medição dos 1.179.357 segmentos com os registros do experimento. Os arquivos intermediários são temporários. Se necessário, reduza para `--processos 1` para usar menos memória.

### Outras entradas disponíveis

- **Camadas já extraídas.** Para repetir as medições com as camadas históricas e finais de `Experimentos_R256.zip`, usando a mesma pasta de nove lotes, execute `python codigos/rge/arquivada.py /dados/lotes --processos 2`. Essa opção dispensa o ZIP da RGE.
- **Geodatabase descompactada.** Para conservar os GeoPackages, CSVs e o Parquet gerados, use `python codigos/rge/geometria.py /dados/lotes /dados/RGE.gdb /dados/prev/out/rede /dados/saida --processos 4`. Informe a pasta real da geodatabase, as quatro camadas originais extraídas de `prev/out/rede/` em `Experimentos_R256.zip` e uma pasta de saída nova.
- **Matriz de atributos.** Para conferir os indicadores a partir de `out/segmentos.parquet` de `Dados_espaciais_R256.zip`, use `python codigos/verificar.py --segmentos /dados/out/segmentos.parquet`. Essa opção reaproveita as distâncias registradas.
