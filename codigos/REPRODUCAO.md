# Da imagem à prioridade de vistoria

[Auditoria da Defesa](DEFESA.md) · [18 arquivos e condições de acesso](INSUMOS.md) · [CSV com SHA-256](insumos.csv) · [Código de execução](desde_imagens.py)

A pesquisa recebeu seis ortoimagens Jilin-1 prontas. Sagrada Família, Lomba Grande e Cristo Rei têm, cada uma, uma imagem RGB e outra multiespectral. A Área 1 é um recorte do par de Sagrada Família. As bandas das quatro cenas L1 entram separadamente na comparação com o TGDI.

As métricas de classificação e validação cruzada podem ser recalculadas sem acesso ao Drive. Para processar os pixels, use os links das imagens Jilin-1 conforme a licença e solicite à empresa acesso ao limite privado da Área 1. O [inventário](INSUMOS.md) identifica os 18 arquivos.

## Escolha o ponto de partida

| Material disponível | Comando na raiz do projeto | O que se obtém |
|---|---|---|
| Clone público ou ZIP de códigos | `python codigos/conferir.py` | Sorteio de 1.200 posições, divisão espacial, filtro, ajuste dos modelos, comparação com o TGDI e métricas de campo. As contagens de altura e de proximidade são conferidas nas tabelas. |
| Clone público ou ZIP de códigos | `python experimentos/validacao_cruzada.py --saida ../cv10` | [Validação cruzada](validacao_cruzada/README.md) por recorte nas quatro regiões, incluindo a comparação com o TGDI. |
| [18 arquivos externos](INSUMOS.md) e dois TIFFs gerados na preparação | `python codigos/desde_imagens.py ../acervo ../saidas` | Recortes, segmentação, alturas, distâncias, novo treino, decisões e triagem. Usa os identificadores e rótulos publicados. |
| Clone e 32 arquivos, incluindo os 12 ZIPs históricos | `python codigos/desde_imagens.py ../acervo ../auditoria --auditar` | O mesmo processamento, com reconstrução das referências a partir dos registros e comparação com os produtos originais. |

Use uma pasta nova para cada execução. Os dois últimos comandos são alternativas. O processamento com 18 arquivos externos dispensa os recortes, a matriz de segmentos, as previsões e a rede processada dos lotes antigos. A coluna de classe para o treino é uma anotação da pesquisa. No teste externo, o autor [conferiu visualmente os 443 segmentos](amostras/README.md#conferência-visual-dos-443-segmentos-externos) nas imagens RGB e confirmou os rótulos sugeridos com auxílio de IA. A reprodução compara as previsões a essas mesmas classes de referência. Os atributos usados para ajustar os modelos vêm dos pixels processados na execução.

## Preparar o ambiente

Use Python 3.12 em ambiente virtual. Instale [requirements.txt](requirements.txt) para o modo público ou [requirements-acervo.txt](requirements-acervo.txt) para os dados de origem.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r codigos/requirements-acervo.txt
python codigos/recortes/testes.py -v
python codigos/recortes/testes_area1.py -v
python codigos/amostras/testes.py -v
python codigos/amostras/testes_sorteio.py -v
```

No Windows, ative o ambiente com `.venv\Scripts\Activate.ps1`. Reserve espaço para os insumos, os recortes e a extração temporária da base da RGE. As saídas contêm coordenadas, imagens e geometrias. Mantenha-as fora do repositório. Não use a opção de otimização `-O`.

1. Obtenha os [18 arquivos](INSUMOS.md). Em `../acervo/imagens`, coloque os seis TIFFs regionais e os cinco componentes do limite da Área 1. Confira [nomes e assinaturas](recortes/ortos.sha256).
2. Em `../acervo/nativos`, coloque os quatro produtos Jilin-1 L1 com PAN e MSS, os dois rasters do CHMv2 do RS e o ZIP da BDGD da RGE. A [lista de origem](README.md#dados-de-origem) contém as versões e os links públicos.
3. Se os dois TIFFs da Área 1 estiverem ausentes, execute `python codigos/recortes/area1.py ../acervo/imagens --completar`. Se já tiver o par, pule a geração. Consulte o [guia de recorte](recortes/README.md#como-reconstruir-as-duas-imagens-da-área-1) se faltar apenas um deles. Os 20 arquivos estão então prontos para a execução do RS.
4. Para `--auditar`, inclua também `../acervo/lotes` com os ZIPs de [recortes e geometria](rge/LOTES.sha256) e os quatro pacotes de [experimentos e controles](fontes.sha256). O programa verifica os arquivos por SHA-256 antes de iniciar.

## O que cada etapa produz

O roteiro passa os arquivos de uma etapa à seguinte. A opção `--processos` aceita de 1 a 4. Para executar uma etapa isolada depois das anteriores, acrescente, por exemplo, `--etapa medias`. Se uma etapa de geração foi interrompida, preserve a pasta incompleta em outro local antes de repetir essa etapa.

| Etapa | Entrada e operação | Saída na pasta indicada |
|---|---|---|
| [recortes](recortes/recortar_256.py) | Ortoimagens, limite da Área 1 e grade de 128 m. Aplica Quickshift às imagens RGB e calcula atributos multiespectrais. | `recortes/grade.csv`, imagens, rótulos, atributos e metadados |
| [rede](recortes/rede.py) | Lê as camadas da BDGD original e inclui a rede aérea rural. | `redes/`, com quatro GeoPackages |
| [medidas](recortes/medir.py) | Vetoriza os rótulos novos. Consulta o CHMv2 no ponto interno e na vizinhança. Mede a distância de cada polígono à linha aérea. | `out/mapa.csv` e `out/segmentos.parquet` |
| [amostras](amostras/reconstruir.py) | Recalcula a elegibilidade, [sorteia as posições](amostras/sorteio.py), confere a assinatura de `amostras/amostra_previa.csv` e combina os rótulos com os cinco atributos recalculados. | `amostras/` e [mapas](amostras/mapas.py) em `mapas_amostras/` |
| [triagem](recortes/triagem.py) | Refaz a escolha do percentil, treina o Extra Trees com a semente 42 e classifica cada candidato. Compara as contagens em cada recorte. | `triagem/decisoes.parquet`, `triagem/recortes.csv` e `triagem/triagem.csv` |
| [pan](medias/pan/extrair.py) | Alinha as quatro cenas às imagens regeneradas e calcula os atributos do TGDI nos rótulos novos. | `pan/atributos.csv`, `pan/todos.parquet`, diagnóstico de registro e `bandas.csv` |
| [medias](medias/reproduzir.py) | Refaz as 100 execuções nas divisões fixas com os atributos novos e testa a assinatura de cada conjunto de previsões. | Métricas e conferência no terminal |
| [controles](recortes/comparar.py) | Somente com `--auditar`. Confere rótulos, atributos, geometria, alturas, distâncias, decisões, previsões, campo e alometria. | Comparações no terminal |

O identificador de cada segmento é `10000 × tile + sid`. Em `decisoes.parquet`, a classe 0 indica exclusão no filtro, 1 indica gramínea e 2 indica árvore. O escore fica ausente para os excluídos. A prioridade 1 exige árvore acima de 6 m com interseção. A prioridade 2 exige árvore acima de 6 m a uma distância positiva de até 3 m. As demais recebem 0. A distância infinita indica que nenhuma linha está dentro do limite de busca. Altura zero corresponde a porte indeterminado.

## Figuras e mapas

Os comandos a seguir usam o clone completo e a saída do processamento. Substitua `../saidas` pela pasta escolhida. Os mapas finais usam recursos adicionais de GDAL, Python e Node.js e fontes específicas. Veja o [ambiente dos mapas](mapas/README.md#geração-de-figuras), o [guia das figuras](figuras/README.md) e a [figura da CAN-07](altura/README.md). Informe os caminhos dessas dependências nas variáveis de ambiente antes de executar os comandos.

```sh
python codigos/figuras/gerar.py --acervo ../acervo --grade ../saidas/recortes/grade.csv --redes ../saidas/redes --sem-mapa-df --saida ../figuras
python codigos/mapas/individuais.py ../saidas --novos --lato "$LATO" --python-gdal "$PYTHON_GDAL" --saida ../paineis
python codigos/mapas/mosaico.py ../saidas ../mosaico.pdf --novos --fonte "$FONTE" --python-gdal "$PYTHON_GDAL"
```

Para conferir os três mosaicos dos slides 58 e 59 sem imagens, execute `python codigos/recortes_vistoria.py`. A [tabela por trecho](README.md#mosaicos-dos-slides-58-e-59) identifica os recortes. Para gerar os dois [mosaicos do slide 59](mapas/mosaicos59.py) com as imagens e a rede, siga o [guia de mapas](mapas/README.md).

Para incluir a localização da CAN-03, remova `--sem-mapa-df` e disponibilize o pacote de campo. Os mapas refeitos são gravados separadamente. A apresentação original permanece intacta.

## Limites de reprodução

- O estudo recebeu [seis ortoimagens regionais prontas](recortes/README.md#de-onde-vieram-as-ortoimagens). As quatro cenas L1 permitem extrair PAN e MSS para o TGDI. A ortorretificação foi anterior à entrega dos produtos. Os programas iniciam a segmentação com as imagens fornecidas.
- A divisão espacial é fixa. As 100 execuções variam a semente dos estimadores que aceitam esse parâmetro. Os parâmetros registrados e as decisões de rotulagem pertencem ao experimento original.
- As [referências](amostras/README.md) e as [medições de campo](altura/README.md) têm procedência própria. A repetição dos cálculos não substitui uma nova anotação ou vistoria independente.
- Os números de Pequim vêm de Qian et al. As fotografias, as ilustrações e a bibliografia estão identificadas na [auditoria por slide](DEFESA.md). Recompilar o LaTeX pode alterar metadados e a disposição do texto conforme a versão instalada.
