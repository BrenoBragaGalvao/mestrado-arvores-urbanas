# Quickshift, atributos e consulta ao CHMv2

Os dois módulos recuperados de `r256/src` no histórico do projeto são idênticos às cópias em `Experimentos_R256.zip`. Para identificar as versões, confira o SHA-256 a partir desta pasta com `sha256sum -c origens.sha256`. O programa [executar.py](executar.py) foi escrito para preparar os lotes e chamar esses módulos em uma pasta temporária. Ele conserva os identificadores de recortes e de segmentos.

| Arquivo | Função |
|---|---|
| [segmentacao.py](segmentacao.py) | Confere o conteúdo dos recortes, refaz o Quickshift e compara rótulos, contagens e cinco atributos aos dados arquivados. |
| [medir_r256.py](medir_r256.py) | Reconstrói os polígonos, calcula distâncias e consulta os pixels do CHMv2 no ponto e na vizinhança. |

Para começar pelas oito ortoimagens e gerar os próprios recortes, siga o [guia da grade de 256 pixels](../recortes/README.md).

O teste do Quickshift desta pasta parte dos recortes RGB e multiespectrais de 256 × 256 pixels já preparados. A comparação usa igualdade de rótulos em cada pixel. Para as médias de brilho, bordas, NDVI e as frações de NIR acima do verde e ExG positivo, as tolerâncias absoluta e relativa são de 10⁻⁷.

## Execução com o acervo restrito

A partir da raiz, use Python 3.12 com as verificações habilitadas. Coloque os oito ZIPs do [inventário](../rge/LOTES.sha256) em uma pasta externa. Nos comandos, `DADOS` aponta para essa pasta.

```sh
python -m pip install -r codigos/segmentacao/requirements.txt
python codigos/segmentacao/executar.py "$DADOS"
python codigos/segmentacao/executar.py "$DADOS" --todos --processos 2
```

A primeira execução confere os 229 recortes da amostra arquivada. A segunda distribui a grade completa em partes disjuntas. Com pouca memória, use um processo.

A opção `--rede` requer também `Experimentos_R256.zip`. Ela compara a camada anterior à revisão da rede com a coluna histórica de distâncias. **Para a triagem da defesa use [a conferência da rede final](../rge/README.md)**, que inclui a rede aérea rural.

A opção `--chm /caminho/dossel` exige os arquivos originais `2103121330.tif` e `2103123110.tif`. Os identificadores SHA-256 ficam em `medir_r256.py`. Na ausência dessas grades, a execução informa que não recalculou o CHMv2. É possível conferir a aplicação do corte de altura à coluna arquivada com `python codigos/verificar.py --segmentos /caminho/out/segmentos.parquet`.
