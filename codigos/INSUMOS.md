# Os 18 arquivos de origem do Rio Grande do Sul

[Planilha CSV com nomes, links e SHA-256](insumos.csv) · [Como executar](REPRODUCAO.md) · [Conferir a Defesa](DEFESA.md)

A pesquisa **recebeu seis ortoimagens Jilin-1 já ortorretificadas**. Cada uma das três regiões de origem veio com uma imagem RGB e uma multiespectral de quatro bandas. O recorte das duas imagens de Sagrada Família pelo limite da Área 1 fornece o par usado no treino. Assim, os três pares recebidos permitem trabalhar com quatro áreas de estudo.

O TGDM usa as ortoimagens. Para comparar os métodos, a pesquisa também usou as bandas pancromática (PAN) e multiespectrais (MSS) de quatro cenas de nível L1 no cálculo do TGDI. Repetir o estudo a partir das imagens fornecidas dispensa a ortorretificação feita antes da entrega.

## Como obter os dados

**Os links não dão acesso automático aos 18 arquivos.** Em 28 de dezembro de 2026, os três pacotes regionais permitiram download sem login. Os cinco componentes do limite da Área 1 permaneceram privados. A disponibilidade de um link não concede licença para usar ou redistribuir as imagens comerciais.

| Itens | Material | Como obter |
|---|---|---|
| 1–6 e 12–15 | Seis ortoimagens e quatro cenas L1 | Use os três pacotes do Drive abaixo, conforme a autorização da empresa fornecedora. |
| 7–11 | Cinco componentes do limite da Área 1 | Solicite à empresa o conjunto privado `AOI_new` completo. Os links desses cinco itens exigem permissão. |
| 16–18 | Dois TIFFs e um ZIP | Use os links públicos da Meta e da ANEEL. |

**Sem acesso ao limite**, é possível recalcular as [métricas do teste externo](README.md#começar-com-o-github) e a [validação cruzada](validacao_cruzada/README.md) a partir dos atributos publicados. Para gerar os recortes da Área 1 e repetir o processamento do RS desde as imagens, são necessários os cinco componentes.

Para os itens **1 a 6 e 12 a 15**, consulte estes três pacotes regionais. Baixe cada pacote uma única vez e extraia os arquivos indicados nas tabelas. Os pacotes que agrupam os dados ficam fora da contagem de 18.

- [SAGRADA_FAMÍLIA_CAXIAS DO SUL.zip](https://drive.google.com/file/d/1S5gKEFuGyKZtvq4Q33xcCkndwLIrUg91/view?usp=drivesdk)
- [LOMBA_GRANDE_NOVO_HAMBURGO.zip](https://drive.google.com/file/d/1N5peFz-NauAYeNgBcauFyX9reJpnROQ6/view?usp=drivesdk)
- [CRISTO_REI_SÃO_LEOPOLDO.rar](https://drive.google.com/file/d/1HR1PYH8T38SviYIgcOKb5y0QAag9QdKU/view?usp=drivesdk)

Os caminhos abaixo são relativos à pasta `../acervo/`, fora do repositório. A coluna `sha256_do_arquivo` do CSV identifica o conteúdo de cada arquivo no destino, inclusive o ZIP interno de cada cena L1.

## 1 a 6 · Ortoimagens fornecidas

Procure o arquivo terminado em `_ORTHO_RGB.tif` em `IMG_ORTHO_CORES-NATURAIS/GEOTIFF` e o terminado em `_ORTHO_4BANDAS.tif` em `IMG_ORTHO`. Copie os TIFFs para as pastas correspondentes, renomeando as cópias para `rgb.tif` e `multi.tif`. Preserve os pixels e os metadados, sem reexportar os arquivos.

| Nº | Conteúdo | Caminho no acervo | Onde obter |
|---:|---|---|---|
| 1 | Sagrada Família · RGB | `imagens/sagrada_familia_caxias/rgb.tif` | [Drive · Sagrada Família](https://drive.google.com/file/d/1S5gKEFuGyKZtvq4Q33xcCkndwLIrUg91/view?usp=drivesdk) |
| 2 | Sagrada Família · quatro bandas | `imagens/sagrada_familia_caxias/multi.tif` | [Drive · Sagrada Família](https://drive.google.com/file/d/1S5gKEFuGyKZtvq4Q33xcCkndwLIrUg91/view?usp=drivesdk) |
| 3 | Lomba Grande · RGB | `imagens/lomba_grande_novo_hamburgo/rgb.tif` | [Drive · Lomba Grande](https://drive.google.com/file/d/1N5peFz-NauAYeNgBcauFyX9reJpnROQ6/view?usp=drivesdk) |
| 4 | Lomba Grande · quatro bandas | `imagens/lomba_grande_novo_hamburgo/multi.tif` | [Drive · Lomba Grande](https://drive.google.com/file/d/1N5peFz-NauAYeNgBcauFyX9reJpnROQ6/view?usp=drivesdk) |
| 5 | Cristo Rei · RGB | `imagens/cristo_rei_sao_leopoldo/rgb.tif` | [Drive · Cristo Rei](https://drive.google.com/file/d/1HR1PYH8T38SviYIgcOKb5y0QAag9QdKU/view?usp=drivesdk) |
| 6 | Cristo Rei · quatro bandas | `imagens/cristo_rei_sao_leopoldo/multi.tif` | [Drive · Cristo Rei](https://drive.google.com/file/d/1HR1PYH8T38SviYIgcOKb5y0QAag9QdKU/view?usp=drivesdk) |

## 7 a 11 · Limite da Área 1

O limite geográfico é um único conjunto no formato Shapefile. Mantenha os cinco arquivos com o mesmo nome base, na mesma pasta.

| Nº | Conteúdo | Caminho no acervo | Onde obter |
|---:|---|---|---|
| 7 | Codificação do texto | `imagens/area1/AOI_new.cpg` | [Drive · acesso restrito](https://drive.google.com/file/d/17L4sQOLTNUDsaj_7Ybydg_7-Va9nLfP9/view?usp=drivesdk) |
| 8 | Tabela de atributos | `imagens/area1/AOI_new.dbf` | [Drive · acesso restrito](https://drive.google.com/file/d/1rzDeQSPCKxfpqITvO1etCe1HFF6ZIHKT/view?usp=drivesdk) |
| 9 | Sistema de coordenadas | `imagens/area1/AOI_new.prj` | [Drive · acesso restrito](https://drive.google.com/file/d/1Zbr1j12sittrMlNqUwhxtOKds-qE4rz7/view?usp=drivesdk) |
| 10 | Geometria do limite | `imagens/area1/AOI_new.shp` | [Drive · acesso restrito](https://drive.google.com/file/d/1Jk7D74QKW3cBlfbgZXMofa8d-7mocZU8/view?usp=drivesdk) |
| 11 | Índice das geometrias | `imagens/area1/AOI_new.shx` | [Drive · acesso restrito](https://drive.google.com/file/d/1Djwz8IIAjLLdBn-_amr-Aq9sM7d0qfix/view?usp=drivesdk) |

## 12 a 15 · Cenas Jilin-1 para o TGDI

Procure os ZIPs internos pelo nome completo. Mantenha cada ZIP de nível L1 fechado, com os pares PAN e MSS. Lomba Grande usa as duas sequências do produto 1403957. O [guia de extração das bandas](medias/pan/README.md) explica como comparar os atributos com os registros da pesquisa.

| Nº | Conteúdo | Caminho no acervo | Onde obter |
|---:|---|---|---|
| 12 | PMSR2 · 0015 · Área 1 e Sagrada Família | `nativos/JL1KF01B_PMSR2_20250210214240_200348766_102_0015_001_L1_1405639.zip` | [Drive · Sagrada Família](https://drive.google.com/file/d/1S5gKEFuGyKZtvq4Q33xcCkndwLIrUg91/view?usp=drivesdk) |
| 13 | PMSR3 · 0020 · Lomba Grande | `nativos/JL1KF01B_PMSR3_20250210214240_200348766_102_0020_001_L1_1403957.zip` | [Drive · Lomba Grande](https://drive.google.com/file/d/1N5peFz-NauAYeNgBcauFyX9reJpnROQ6/view?usp=drivesdk) |
| 14 | PMSR3 · 0021 · Lomba Grande | `nativos/JL1KF01B_PMSR3_20250210214240_200348766_102_0021_001_L1_1403957.zip` | [Drive · Lomba Grande](https://drive.google.com/file/d/1N5peFz-NauAYeNgBcauFyX9reJpnROQ6/view?usp=drivesdk) |
| 15 | PMSL3 · 0021 · Cristo Rei | `nativos/JL1KF01B_PMSL3_20250210214240_200348766_102_0021_001_L1_1403955.zip` | [Drive · Cristo Rei](https://drive.google.com/file/d/1HR1PYH8T38SviYIgcOKb5y0QAag9QdKU/view?usp=drivesdk) |

## 16 a 18 · Altura e rede elétrica

As duas grades do CHMv2 cobrem as quatro áreas. A base da distribuidora 396 corresponde a **31/12/2025, versão V11**. Mantenha o ZIP da RGE fechado. Se o catálogo oferecer uma atualização, confirme a assinatura da versão usada na pesquisa antes de prosseguir.

| Nº | Conteúdo | Caminho no acervo | Onde obter |
|---:|---|---|---|
| 16 | CHMv2 · Área 1 e Sagrada Família | `nativos/2103121330.tif` | [Meta · TIFF](https://dataforgood-fb-data.s3.amazonaws.com/forests/v2/global/dinov3_global_chm_v2_ml3/chm/2103121330.tif) |
| 17 | CHMv2 · Lomba Grande e Cristo Rei | `nativos/2103123110.tif` | [Meta · TIFF](https://dataforgood-fb-data.s3.amazonaws.com/forests/v2/global/dinov3_global_chm_v2_ml3/chm/2103123110.tif) |
| 18 | Rede elétrica · BDGD da RGE | `nativos/RGE_396_2025-12-31_V11_20260821-0032.gdb.zip` | [ANEEL · ZIP](https://www.arcgis.com/sharing/rest/content/items/19380ec7194a49409c429a149e2c50be/data) |

[Registro do CHMv2](https://registry.opendata.aws/dataforgood-fb-forestsv2/) · [Ficha da base da RGE](https://www.arcgis.com/home/item.html?id=19380ec7194a49409c429a149e2c50be)

## Dos 18 arquivos aos 20 usados na execução

Com Python 3.12 em um ambiente virtual, execute na raiz do projeto ou na pasta `TGDM` do pacote público.

```sh
python -m pip install -r codigos/requirements-acervo.txt
python codigos/recortes/area1.py ../acervo/imagens --completar
python codigos/desde_imagens.py ../acervo ../saidas
```

O [segundo comando](recortes/README.md#como-reconstruir-as-duas-imagens-da-área-1) gera dois TIFFs na pasta `imagens/area1/`. Ele exige que ambos estejam ausentes e preserva arquivos existentes. Se já tiver o par original, pule esse comando. As cópias de referência no Drive são [AOI_RGB_NEW.tif](https://drive.google.com/file/d/1yKT4dL-nZZfKnfmJr3rQNX47Wep-mKv0/view?usp=drivesdk) e [AOI_NEW_MULTI.tif](https://drive.google.com/file/d/16HBN08OmycfoULenwtLHHQizEzJ2he3K/view?usp=drivesdk). Essas cópias também são privadas e ficam fora da lista dos 18. Mesmo com o par pronto, a verificação de entrada requer os cinco componentes do limite.

O último comando confere os 20 arquivos por SHA-256 antes de iniciar as etapas do RS. Use uma pasta de saída nova. Os registros de referência são [ortos.sha256](recortes/ortos.sha256) e as linhas `nativos/` de [fontes.sha256](fontes.sha256).

## O que cada modalidade permite conferir

- **Com as tabelas públicas**, `python codigos/conferir.py` recalcula as métricas sem as imagens comerciais.
- **Com os 18 arquivos e os dois TIFFs derivados**, o processamento do RS refaz a segmentação, os atributos, as estimativas de altura, as distâncias e a classificação com as [classes de referência publicadas](../dados/README.md).
- **Com mais 12 pacotes históricos**, a opção `--auditar` compara os resultados aos registros originais e reconstitui os vínculos entre os pontos e os segmentos. O [inventário da auditoria](README.md#dados-de-origem) identifica esses pacotes adicionais.

As medições de campo no Distrito Federal, a conferência visual dos rótulos e os resultados da literatura têm fontes próprias. Consulte a [auditoria por slide](DEFESA.md) para distinguir os cálculos das observações e das citações.
