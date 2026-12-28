# Médias de classificação e comparação com o TGDI

## Reproduzir as tabelas com o clone público

A partir da raiz do repositório, use um ambiente virtual com Python 3.12 e instale as [dependências](../requirements.txt). O segundo comando refaz os ajustes dos slides 20 a 24 e as comparações no RS dos slides 41, 42 e 46. Ele funciona sem internet depois da instalação.

```sh
python -m pip install -r codigos/requirements.txt
python codigos/medias/reproduzir.py
```

[reproduzir.py](reproduzir.py) usa [referências](../../dados/referencias.csv), [percentis](../../dados/percentis.csv), [parâmetros](../../dados/parametros.csv) e [atributos do TGDI](../../dados/tgdi.csv). A opção `--processos` aceita de 1 a 4 e usa 2 por padrão. O programa confere as métricas nas casas exibidas na defesa e o SHA-256 das **536.300 previsões individuais**. Uma troca de previsões que preserve as médias também faz a conferência falhar.

O autor conferiu visualmente os 443 segmentos externos nas imagens RGB e confirmou os rótulos sugeridos com auxílio de IA. Em todas as execuções, o programa compara as previsões com essas mesmas [classes de referência](../amostras/README.md#conferência-visual-dos-443-segmentos-externos).

## O que o programa calcula

1. Aplica o corte de NDVI com a precisão do arquivo de percentis e confere o filtro de NIR e ExG. Verifica a divisão do slide 9, inclusive a separação dos recortes entre grupos.
2. Usa uma divisão fixa. Os 365 segmentos de treino da Área 1 servem para ajuste. Os 86 de validação e os 443 externos ficam fora do treino. Os 188 de teste interno fazem parte da divisão, mas não entram nessas comparações.
3. Avalia oito classificadores com e sem o atributo NDVI na validação. No teste externo, avalia os oito com NDVI e também o Extra Trees sem NDVI. Aplica as sementes de 1 a 100 quando o estimador aceita esse parâmetro. Para os demais, repete o ajuste com os mesmos parâmetros. A padronização de cada configuração é ajustada apenas no treino.
4. Calcula as métricas por execução antes de obter as médias. Para o F1-macro externo conjunto, os 443 segmentos são avaliados juntos. As médias regionais aparecem separadamente. Nas matrizes GG, GA, AG e AA, a primeira letra representa a referência e a segunda, a previsão. G indica gramínea e A, árvore.
5. Reajusta a SVM com e sem TGDI. Compara o limiar de 380 ao limiar obtido ao testar 366 cortes no treino da Área 1. O melhor F1-macro de treino ocorre no corte exibido como **486,29**. A classificação usa o valor de precisão integral. Os números de Pequim são resultados da literatura.

No teste externo, o TGDI com limiar recalibrado atingiu 77,88% de acurácia e F1-macro de 0,6858. O TGDM atingiu 91,50% e 0,8610 em média. A diferença de 13,62 pontos percentuais de acurácia é calculada antes do arredondamento.

## De onde vêm os atributos do TGDI

A tabela pública contém os **894** identificadores de treino, validação e teste externo que passaram pelo filtro, os dez atributos da SVM e o TGDI. São estatísticas por segmento, sem coordenadas nem imagens. As médias das bandas R, G, B, N e PAN e a fração de bordas na PAN vêm dos quatro pares de imagens originais Jilin-1. O programa valida o SHA-256 da tabela e vincula cada linha a uma referência pelo campo `id`.

Para conferir a tabela a partir das imagens, siga a [extração PAN e MSS](pan/README.md). O arquivo integral `atributos.csv` contém as 1.091 referências anteriores ao filtro. Também é possível usar a cópia de `reproducao/tgdi/atributos.csv` do pacote de 100 execuções. As duas fontes coincidiram byte a byte.

```sh
ORIGEM=../acervo/resultados/pan/extracao/atributos.csv
python codigos/medias/preparar_tgdi.py "$ORIGEM"
python codigos/medias/reproduzir.py --atributos-tgdi "$ORIGEM"
```

[preparar_tgdi.py](preparar_tgdi.py) confere o SHA-256 do CSV integral e as condições de [criterios_tgdi.py](criterios_tgdi.py). Ele recria a seleção sem arredondar os valores, compara o conteúdo com a tabela publicada e verifica a igualdade das 2.116 previsões das quatro variantes em 86 + 443 segmentos. Para gravar uma cópia da seleção em vez de compará-la, acrescente `--saida ../acervo/tgdi.csv` e use um arquivo novo. O segundo comando acima repete o cálculo das médias com o CSV integral.

## Conferir a origem do SHA-256 com o arquivo privado

O resumo de referência foi calculado diretamente dos três arquivos `validacao.npz`, `et0.npz` e `externo.npz` em `reproducao/controles/` no ZIP das 100 execuções. Para verificá-lo sem treinar os modelos, execute

```sh
DADOS=../acervo/lotes
python codigos/medias/comparar_controles.py \
  "$DADOS/Calculos_teste_externo_100_execucoes.zip" --somente-assinatura
```

O SHA-256 esperado é `6acefaebc6beff1dd0644b6ce4608396a52a1ad01971959317732bf9bb6d15ed`. O cálculo ordena os 2.500 vetores pela tupla de código do classificador, indicador numérico de NDVI, semente numérica e grupo (V ou X). Para cada vetor, acrescenta ao mesmo resumo, em sequência,

1. O cabeçalho ASCII `codigo|ndvi|semente|grupo|quantidade` com os valores da chave e o tamanho do grupo em decimal, seguido por um único byte LF.
2. Os identificadores na ordem original das referências do grupo, como inteiros de 64 bits com sinal em ordem little-endian.
3. As classes previstas na mesma ordem, como inteiros de 8 bits com sinal, sem separador adicional.

O grupo V usa os códigos, indicadores e sementes do controle de validação. No grupo X, `externo.npz` usa NDVI e as sementes registradas. Já `et0.npz` contém o Extra Trees sem NDVI, com sementes de 1 a 100 na ordem dos vetores.

## Comparar vetor a vetor com os dois arquivos privados

Mantenha os dois ZIPs originais na pasta de lotes fora do repositório. [comparar_controles.py](comparar_controles.py) confere os hashes, lê os dados em uma pasta temporária e compara as previsões dos modelos reajustados com as do experimento.

```sh
DADOS=../acervo/lotes
python codigos/medias/comparar_controles.py \
  "$DADOS/Calculos_teste_externo_100_execucoes.zip" \
  --pan "$DADOS/TGDI_RS_PAN_codigo_e_resultados.zip"
```

| Controle de 100 execuções | Previsões comparadas |
|---|---:|
| Validação de oito classificadores com e sem NDVI | 137.600 |
| Teste externo dos oito classificadores com NDVI | 354.400 |
| Teste externo do Extra Trees sem NDVI | 44.300 |
| Total | 536.300 |

O primeiro ZIP também fornece as previsões externas das quatro variantes de [Qian et al. (2020)](https://doi.org/10.1016/j.ufug.2020.126661) adaptadas ao RS. A opção `--pan` acrescenta a comparação das 86 referências de validação e das 443 externas com o segundo arquivo, confirma a igualdade dos dois CSVs integrais e verifica os 366 valores de F1-macro de treino.

O verificador adapta `comparar_controles_100.py` da auditoria da defesa. As condições de validação e calibração foram recuperadas de `reproducao/tgdi/base.py`. Os verificadores foram usados para reproduzir os resultados preservados.
