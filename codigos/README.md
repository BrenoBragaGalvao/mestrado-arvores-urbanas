# Códigos da pesquisa

[Arquivos por etapa](#arquivos-por-etapa) · [Instalação](#começar-com-o-github) · [Códigos por slide](#códigos-por-slide) · [Dados públicos](../dados/README.md) · [18 arquivos e acesso](INSUMOS.md) · [Dados de origem](#dados-de-origem)

Para conferir os resultados com as tabelas públicas, execute [`conferir.py`](conferir.py). Para refazer o processamento das imagens e da rede elétrica, siga o [guia de execução desde as imagens](REPRODUCAO.md). As [médias das 100 execuções](medias/reproduzir.py) e os [escores do modelo fixo](tgdm/escores.py) têm programas próprios.

## Começar com o GitHub

Use Python 3.12. Em um terminal com Git, faça uma cópia da versão pública.

```sh
git clone --branch main --single-branch https://github.com/BrenoBragaGalvao/mestrado-arvores-urbanas.git
cd mestrado-arvores-urbanas
python -m venv .venv
```

Ative o ambiente com `source .venv/bin/activate` no Linux ou macOS, ou `.\.venv\Scripts\Activate.ps1` no PowerShell. Execute os comandos a partir da raiz do projeto.

```sh
python -m pip install -r codigos/requirements.txt
python codigos/conferir.py
```

O [programa principal](conferir.py) usa as [tabelas públicas](../dados/README.md). Depois da instalação, o cálculo funciona sem internet. Use `--processos 1` para reduzir a execução em paralelo. Mantenha as verificações do Python habilitadas, sem `-O`. Uma divergência interrompe o programa com código de erro.

**Para repetir o sorteio**, execute `python codigos/amostras/sorteio.py`. O programa usa as tabelas públicas e verifica a assinatura das 1.200 posições na ordem de leitura. Veja a [origem das sementes e o protocolo](amostras/README.md#como-reproduzir-o-sorteio).

**Para um teste rápido**, execute `python codigos/tgdm/verificar.py` e `python codigos/tgdm/escores.py`. Os dois testes usam o modelo fixo. Os 412 acertos em 443 exemplos correspondem a uma execução. Para reproduzir os **91,50% de acurácia média** da defesa, use o programa principal ou `python codigos/medias/reproduzir.py`.

**Para reproduzir a validação cruzada**, execute `python experimentos/validacao_cruzada.py --saida ../cv10` em uma pasta de saída nova. As tabelas públicas cobrem os 1.091 segmentos. O [guia das dez rodadas](validacao_cruzada/README.md) identifica as saídas dos slides 47 a 50.

## Códigos por slide

[Consultar a auditoria slide por slide](DEFESA.md) · [Executar desde as imagens](REPRODUCAO.md)

Os números seguem o rodapé da [Defesa de 59 slides](https://brenobragagalvao.github.io/mestrado-arvores-urbanas/arquivos/defesa.pdf). O ZIP do site inclui os códigos, o modelo e as tabelas. Para acessar também os documentos e as fontes das figuras, use o [repositório completo](https://github.com/BrenoBragaGalvao/mestrado-arvores-urbanas).

| Slides | Rotina | Com o repositório público | Com os dados de origem |
|---|---|---|---|
| 6–9, 14–19 e 25 | [Grade e recortes](recortes/README.md), [segmentação](segmentacao/README.md) e [filtro](tgdm/README.md) | Refaz o sorteio em 21 estratos, as divisões e as nove combinações do filtro. Soma os candidatos nos 78 recortes de validação. | Gera a grade a partir de oito ortoimagens. Refaz o Quickshift e os cinco atributos nos 5.698 recortes e compara os rótulos de 1.179.357 segmentos. |
| 20–24 e 38 | [Classificação](medias/README.md) | Treina os oito classificadores e verifica as médias e a assinatura das 536.300 previsões. | Compara cada previsão com o respectivo registro do experimento. |
| 26–31, 51 e 52 | [Altura, campo e alometria](altura/README.md) | Refaz as métricas das dez árvores do DF e os ajustes alométricos. Confere as classes de altura por recorte no RS. | Repete as consultas ao CHMv2, inclusive o máximo em 5 m, e a conferência do exemplo CAN-07. |
| 32–37, 53–55 e 58 | [Rede](rge/README.md), [triagem](recortes_vistoria.py) e [mapas](mapas/README.md) | Verifica as contagens com os controles de distância e os exemplos dos mapas. | Refaz a geometria da rede e as distâncias. Os geradores de figuras têm instruções próprias. |
| 39–42 e 46 | [TGDI e SVM](medias/README.md) | Avalia os 366 cortes de treino, seleciona 486,29 e compara os métodos do RS nas mesmas amostras. | Reextrai os atributos [PAN e MSS](medias/pan/README.md) das quatro cenas e verifica os 866.513 candidatos. |
| 43–45 | [Escores do TGDM](tgdm/escores.py) | Confere os 443 escores, a decisão do segmento 82 e a faixa com 18 dos 31 erros. | O modelo e os atributos desses exemplos já estão disponíveis no GitHub. |
| 47–50 | [Validação cruzada](validacao_cruzada/README.md) | Refaz as dez rodadas, incluindo os controles de Qian e a análise dos 443 segmentos. | Compara a extração original das bandas com as 1.091 referências. |

Os slides 38 a 54 correspondem a **Resultados e Discussão**. Nas **Conclusões**, o slide 55 aplica a regra de vistoria, o 56 sintetiza os resultados, o 57 discute as limitações e o 58 apresenta o mosaico e os próximos passos. O slide 59 reúne as fontes.

### Como conferir o resultado

No teste geográfico, a divisão é fixa. A Área 1 forneceu 365 referências de treino, 86 de validação e 188 de teste interno. Os 443 exemplos externos vieram de Sagrada Família, Lomba Grande e Cristo Rei. O autor [conferiu visualmente os 443 segmentos](amostras/README.md#conferência-visual-dos-443-segmentos-externos) nas imagens RGB e confirmou os rótulos sugeridos com auxílio de IA. As 100 execuções repetem o ajuste nas mesmas partições. A comparação dos slides 41 e 46 usa o treino, a validação e o teste externo.

| Teste externo | Acurácia | F1-macro |
|---|---:|---:|
| TGDI com corte de 380 | 43,34% | 0,4315 |
| TGDI com corte de 486,29 | 77,88% | 0,6858 |
| Extra Trees sem NDVI, média de 100 execuções | 89,33% | 0,8341 |
| TGDM com NDVI, média de 100 execuções | **91,50%** | **0,8610** |

Na **validação cruzada**, os mesmos 443 segmentos renderam 405 acertos (91,42%) quando o treino também incluiu outros recortes das mesmas regiões. Com os 1.091 segmentos das quatro regiões, o TGDM atingiu 85,91% de acurácia média nas dez rodadas, com F1-macro de 0,8447. O TGDI ajustado atingiu 76,13%, com F1-macro de 0,7359. A média dos limiares ajustados nos dez treinos foi de 490,48. Consulte os [arquivos de saída por slide](validacao_cruzada/README.md#conferir-os-resultados-da-defesa).

A triagem parte de 650.669 segmentos arbóreos. Dos 372.967 com altura estimada acima de 6 m, 7.374 tocam ou cruzam a rede e 4.290 estão na faixa lateral até 3 m. A soma é **11.664 segmentos prioritários**.

## Arquivos por etapa

Os links da primeira coluna abrem os guias de cada etapa. Os demais abrem o código-fonte. Para rodar os programas, siga os comandos do guia correspondente.

| Etapa | Programas principais | Cálculos auxiliares e testes |
|---|---|---|
| [Execução geral](#começar-com-o-github) | [Tabelas públicas](conferir.py) · [Acervo original](acervo.py) | [Filtro, classificação e totais por recorte](verificar.py) |
| [Das imagens à triagem](REPRODUCAO.md) | [Executar todas as etapas](desde_imagens.py) · [Gerar a rede](recortes/rede.py) · [Medir segmentos](recortes/medir.py) | [Classificar e priorizar](recortes/triagem.py) · [Comparar por segmento](recortes/comparar.py) |
| [Área 1](recortes/README.md#como-reconstruir-as-duas-imagens-da-área-1) | [Reconstruir os dois GeoTIFFs](recortes/area1.py) | [Testes dos recortes da Área 1](recortes/testes_area1.py) |
| [Sorteio da leitura RGB](amostras/README.md#como-reproduzir-o-sorteio) | [Sortear as 1.200 posições](amostras/sorteio.py) | [Testes do sorteio](amostras/testes_sorteio.py) |
| [Divisão e referências](amostras/README.md) | [Reconstruir a amostra](amostras/reconstruir.py) · [Gerar mapas](amostras/mapas.py) | [Estratos de leitura](amostras/estratos.py) · [Testes da divisão](amostras/testes.py) · [Exemplos da Área 1](exemplos.py) |
| [Figuras da Defesa](figuras/README.md) | [Gerar figuras](figuras/gerar.py) | [Introdução e recorte 285](figuras/introducao.py) · [Extrair imagens e contornos](figuras/recortes_defesa.py) |
| [Grade e recortes](recortes/README.md) | [Grade](recortes/grade_256.py) · [Extração dos recortes](recortes/recortar_256.py) | [Atributos](recortes/aplicar_regiao.py) · [Comparação com os lotes](recortes/conferir.py) · [Testes da grade](recortes/testes.py) |
| [Segmentação](segmentacao/README.md) | [Execução por lotes](segmentacao/executar.py) · [Quickshift](segmentacao/segmentacao.py) | [Polígonos, alturas e distâncias](segmentacao/medir_r256.py) |
| [TGDM](tgdm/README.md) | [Aplicação do modelo](tgdm/tgdm.py) · [Ajuste do modelo fixo](tgdm/reproduzir.py) | [Sensibilidade do filtro](tgdm/sensibilidade.py) · [Escores e erros](tgdm/escores.py) · [Teste das decisões](tgdm/verificar.py) |
| [Avaliação e TGDI](medias/README.md) | [100 execuções e comparação dos métodos](medias/reproduzir.py) · [Calibração do TGDI](medias/criterios_tgdi.py) | [Preparação dos atributos](medias/preparar_tgdi.py) · [Conferência das previsões](medias/comparar_controles.py) |
| [Bandas PAN e MSS](medias/pan/README.md) | [Extração das cenas Jilin-1](medias/pan/extrair.py) · [Alinhamento](medias/pan/registro.py) | [Controle das bandas](medias/pan/controle_bandas.py) · [Testes da extração](medias/pan/testes_pan.py) |
| [Altura](altura/README.md) | [CHMv2 no RS](altura/rs.py) · [Medições de campo](altura/campo.py) | [Alometria](altura/alometria.py) · [Figura da CAN-07](altura/figura47.py) |
| [Rede elétrica](rge/README.md) | [Base da RGE](rge/bdgd.py) · [Medição de distâncias](rge/recalcular.py) | [Leitura das camadas](rge/rede_rge.py) · [Geometria](rge/geometria.py) · [Rede arquivada](rge/arquivada.py) |
| [Triagem](rge/README.md) | [Prioridades por região](recortes_vistoria.py) | [Efeito da rede rural](rge/auditar.py) · [Conferência dos mapas](mapas/conferir.py) |
| [Mapas de vistoria](mapas/README.md) | [Mapas individuais](mapas/individuais.py) · [Mosaico](mapas/mosaico.py) · [Recorte 2238](mapas/triagem2238.py) | [Painéis](mapas/prioridades.py) · [Identificadores e contagens](mapas/prioridades.js) |
| [Preparação dos mapas](mapas/README.md) | [Recortes de exemplo](mapas/rastros.py) · [Vetores](mapas/vetores.py) | [Geometrias](mapas/geometrias.py) · [Cartografia](mapas/cartografia.py) |

## Dados de origem

**[Inventário dos 18 arquivos, com caminhos e condições de acesso](INSUMOS.md)** · [Lista em CSV e assinaturas SHA-256](insumos.csv)

A equipe recebeu **seis ortoimagens Jilin-1 já prontas**. Cada par reúne um TIFF RGB e um multiespectral. O [recorte da Área 1](recortes/README.md#como-reconstruir-as-duas-imagens-da-área-1) usa o par de Sagrada Família e os cinco arquivos do limite. As quatro cenas L1 permitem calcular o TGDI a partir das bandas originais.

Os cinco componentes do limite da Área 1 são privados. Solicite esse conjunto ao fornecedor e observe a licença das imagens comerciais.

A [execução do RS](REPRODUCAO.md) parte de 18 arquivos externos. Depois de gerar os dois TIFFs da Área 1, o programa verifica 20 arquivos. A auditoria histórica acrescenta 12 pacotes da pasta `lotes/`, totalizando 32. Organize as subpastas em `../acervo`, fora do repositório. Extraia os pacotes regionais, mas mantenha os ZIPs internos das cenas, da RGE e dos lotes fechados.

| Subpasta | Arquivos | Onde obter |
|---|---|---|
| `imagens` | Seis ortoimagens, cinco componentes do limite e dois TIFFs gerados | [Links do Drive e condições de acesso](INSUMOS.md). Veja o [inventário](recortes/ortos.sha256) e o [guia de recorte](recortes/README.md). Esta pasta é necessária para gerar a grade. |
| `nativos` | Quatro cenas Jilin-1 L1, com bandas PAN e MSS | [Pacotes das três regiões](INSUMOS.md). Produtos comerciais identificados em [fontes.sha256](fontes.sha256). Uma cena PMSR2, duas PMSR3 e uma PMSL3. |
| `nativos` | Dois GeoTIFFs CHMv2 do RS | Meta, [2103121330.tif](https://dataforgood-fb-data.s3.amazonaws.com/forests/v2/global/dinov3_global_chm_v2_ml3/chm/2103121330.tif) e [2103123110.tif](https://dataforgood-fb-data.s3.amazonaws.com/forests/v2/global/dinov3_global_chm_v2_ml3/chm/2103123110.tif). |
| `nativos` | Uma base RGE de 31/12/2025, V11 | [Catálogo da ANEEL](https://www.arcgis.com/home/item.html?id=19380ec7194a49409c429a149e2c50be) · [Baixar ZIP](https://www.arcgis.com/sharing/rest/content/items/19380ec7194a49409c429a149e2c50be/data). Confira o nome e a versão em [fontes.sha256](fontes.sha256). |
| `lotes` | Sete lotes de recortes e o pacote de dados espaciais | Acervo de pesquisa, conforme [LOTES.sha256](rge/LOTES.sha256). |
| `lotes` | Experimentos, campo, controles das 100 execuções e controles PAN | Quatro pacotes do acervo identificados pelo prefixo `lotes/` em [fontes.sha256](fontes.sha256). |

Para comparar com as etapas históricas separadamente, use [acervo.py](acervo.py). O primeiro comando abaixo verifica 32 arquivos e lista ausências ou divergências. Se a pasta `imagens/` estiver ausente, verifica 19 arquivos e avisa que o processamento começará pelos recortes arquivados. Os outros dois instalam as dependências adicionais e executam as etapas numéricas sobre os arquivos originais. A execução pode ser demorada. Reserve espaço livre na pasta temporária e mantenha o acervo fora do Git.

```sh
python codigos/acervo.py ../acervo
python -m pip install -r codigos/requirements-acervo.txt
python codigos/acervo.py ../acervo --etapa todas --processos 2
```

Com `imagens/`, a opção `todas` gera a grade e os recortes, executa o Quickshift e confere os produtos com os lotes. Sem essa pasta, refaz o Quickshift a partir dos lotes. As etapas seguintes são as mesmas. Para exigir a geração desde as ortoimagens, execute `python codigos/acervo.py ../acervo --etapa recortes`.

Para executar outra etapa isolada, substitua `todas` por `segmentacao`, `pan`, `controles`, `altura` ou `rede`. Cada etapa individual confere apenas os arquivos que utiliza. Os dados gerados para comparação ficam em uma pasta temporária. Para manter os resultados de extração ou gerar figuras, use os guias específicos da tabela por slide. A geração dos mapas e da [imagem CAN-07](altura/README.md) requer ferramentas gráficas adicionais e o repositório completo.

## Escopo da reprodução

- Os quatro produtos Jilin-1, os dois GeoTIFFs do RS e a base original da RGE conferiram com os hashes arquivados. No alinhamento, os mesmos 21 recortes de Lomba Grande apresentaram correlação multiespectral inferior a 0,60. Eles integram o mapa e nenhum contém referência de treino, validação ou teste.
- Os produtos recebidos incluíam as seis ortoimagens regionais, RGB e multiespectrais. O [recorte da Área 1](recortes/area1.py) gerou dois TIFFs idênticos aos preservados. As quatro cenas L1 alimentam a análise PAN e MSS do TGDI. A ortorretificação ocorreu antes da entrega. Os rótulos e as medições de campo são observações da pesquisa. Os resultados de Pequim vêm da literatura.
- Os guias identificam os programas históricos, as adaptações e os verificadores. A coincidência com os controles documenta a reprodução nas condições testadas. O acervo não registra qual arquivo de código gerou cada elemento gráfico histórico.

[recortes_vistoria.py](recortes_vistoria.py) preserva as somas e verificações da fonte de SHA-256 `bdf16f3f4e7ca9dff303c1e3137ab94031355abb6d41533379d35bf02e012787`. A saída se limita aos indicadores da defesa.
