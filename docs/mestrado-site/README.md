# Atlas Urbano — portal acadêmico do mestrado

Site público: https://brenobragagalvao.github.io/mestrado-arvores-urbanas/

O portal apresenta a página inicial, os oito capítulos do [README principal](../../README.md) e 27 subtópicos navegáveis. A Proposta 1 trata da transferência do modelo ajustado na Área 1 para Sagrada Família, Lomba Grande e Cristo Rei.

## Conteúdo da Proposta 1

- O [fluxograma](../fluxograma_transferencia_geografica.svg) representa o treino na Área 1 e os três testes externos.
- O [resumo](../proposta1_505_100/resumo.csv) contém apenas as três regiões externas. Os indicadores da Área 1 estão identificados separadamente como referência interna na seção 4.6.
- A [comparação com e sem NDVI](../proposta1_505_100/resumo_transferencia_externa.csv) usa os mesmos sorteios de blocos com as duas configurações ajustadas na Área 1. As variações são calculadas antes de arredondar.
- O [guia de execução](../../experimentos/validacao_externa_regioes/README.md) descreve as bases, a verificação das geometrias e a reprodução dos resultados.

## Atualização do portal

A página inicial e seus destaques ficam em [index.html](../index.html). O arquivo [readme-content.js](readme-content.js) contém os capítulos e subtópicos exibidos por [portal.js](portal.js) e pesquisados por [search.js](search.js). O GitHub Pages publica os arquivos sem regenerá-los a partir do README. Ao atualizar resultados, sincronize o texto, os gráficos e as tabelas e verifique os links das figuras em tela grande e celular.

Os estilos ficam em `portal.css`, `research-dashboard.css` e `styles.css`. Os gráficos históricos de `app.js` estão fora da navegação científica atual.

## Publicação

O GitHub Pages utiliza a branch `main` e a pasta `/docs`. Alterações de HTML, CSS e JavaScript nestes arquivos são publicadas pelo fluxo de implantação do Pages.

Para conferir ou alterar a configuração: **Settings → Pages** no repositório GitHub, fonte **Deploy from a branch**, branch **main**, pasta **/docs**.

## Observações científicas e institucionais

- O desempenho do método original (acurácia histórica) não pode ser comparado diretamente com o F1-macro das avaliações espaciais atuais.
- A Meta/WRI fornece estimativas de altura de dossel, não medições de campo.
- C1–C6 são índices exploratórios, não alturas reais validadas.
- Proximidade bidimensional com postes não demonstra risco elétrico.
- O portal é um projeto independente: **não pertence à FGV nem é um portal institucional da UnB**. Seu tema segue a referência visual fornecida pelo autor e não utiliza código ou infraestrutura da FGV.
- O cabeçalho usa uma versão vetorial local do símbolo azul e verde da UnB, baseada na imagem fornecida pelo autor e associada à [marca registrada na Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Webysther_20160322_-_Logo_UnB.svg). O uso da marca não indica vínculo ou endosso da universidade, e deve observar as regras de uso aplicáveis.
