"use strict";

const regioes = [
  {
    nome: "Área 1, Caxias do Sul",
    recorte: 99,
    intersecao: 12,
    lateral: 2,
    alturaA: 7,
    alturaB: 18,
    distanciaB: "2,22",
    caso: "À esquerda do polígono B, o segmento 94 cruza a linha e tem 14 m de altura estimada. Os contornos sobre a via exigem conferência em campo.",
  },
  {
    nome: "Sagrada Família, Caxias do Sul",
    recorte: 871,
    intersecao: 10,
    lateral: 5,
    alturaA: 8,
    alturaB: 7,
    distanciaB: "1,71",
    caso: "Em 7 dos 15 segmentos, a imagem deixa dúvida sobre a presença de uma copa. Três ficam junto a vias e quatro em áreas de sombra.",
  },
  {
    nome: "Lomba Grande, Novo Hamburgo",
    recorte: 2345,
    intersecao: 3,
    lateral: 2,
    alturaA: 10,
    alturaB: 11,
    distanciaB: "0,47",
    caso: "Em um dos cinco segmentos prioritários, a sombra dificulta identificar a copa.",
  },
  {
    nome: "Cristo Rei, São Leopoldo",
    recorte: 4252,
    intersecao: 10,
    lateral: 5,
    alturaA: 12,
    alturaB: 10,
    distanciaB: "1,60",
    caso: "Dos 15 segmentos, 10 exigem atenção na vistoria. Seis ficam junto a vias, três em áreas de sombra e um em uma borda de difícil interpretação.",
  },
];

const el = id => document.getElementById(id);
const origem = el("origem");
const corte = el("corte");

function comparar() {
  const valor = Number(corte.value);
  el("janela").style.setProperty("--pos", valor + "%");
  el("janela").toggleAttribute("data-dividida", valor > 0 && valor < 100);
  corte.setAttribute("aria-valuetext", valor + "% de imagem de satélite, " + (100 - valor) + "% de mapa");
}

function mudarRegiao() {
  const i = Number(origem.value);
  const regiao = regioes[i];
  el("janela").dataset.regiao = String(i);
  el("mapa").src = "figuras/mapa-" + i + ".jpg?v=49";
  el("satelite").src = "figuras/satelite-" + i + ".jpg?v=49";
  const quantidade = regiao.intersecao + regiao.lateral;
  const resumo = regiao.intersecao + " em interseção e " + regiao.lateral + " na faixa lateral.";
  el("quantidade").textContent = quantidade + " segmentos prioritários";
  el("distribuicao").textContent = resumo;
  el("mapa").alt = regiao.nome + ", recorte " + regiao.recorte + ". " + quantidade +
    " segmentos prioritários, " + resumo.slice(0, -1) +
    ". A cruza a linha em planta. B fica a " + regiao.distanciaB + " m da linha.";
  el("medida-a").textContent = "H = " + regiao.alturaA + " m   d = 0,00 m";
  el("medida-b").textContent = "H = " + regiao.alturaB + " m   d = " + regiao.distanciaB + " m";
  el("recorte").textContent = "Recorte " + regiao.recorte;
  const local = document.createElement("strong");
  local.textContent = regiao.nome + ". ";
  el("caso").replaceChildren(local, regiao.caso);
  // A troca de região mostra a triagem inteira, inclusive junto às bordas.
  corte.value = 0;
  comparar();
}

corte.disabled = origem.disabled = false;
origem.addEventListener("change", mudarRegiao);
corte.addEventListener("input", comparar);
mudarRegiao();

const botoes = document.querySelectorAll(".alternar button");
const lista = el("comparacao");
const linhas = Array.from(lista.children);
const total = new Intl.NumberFormat("pt-BR");
const percentual = new Intl.NumberFormat("pt-BR", {minimumFractionDigits: 2, maximumFractionDigits: 2});

function ordenar(modo) {
  const contagem = modo === "n";
  const maximo = contagem ? 5000 : 15;
  for (const botao of botoes) {
    botao.setAttribute("aria-pressed", String(botao.dataset.modo === modo));
  }
  el("criterio").textContent = contagem
    ? "Número de segmentos prioritários por região"
    : "Proporção de prioritários entre os segmentos acima de 6 m";
  linhas.sort((a, b) => Number(b.dataset[modo]) - Number(a.dataset[modo]));
  for (const linha of linhas) {
    const valor = Number(linha.dataset[modo]);
    linha.querySelector("i").style.setProperty("--l", (100 * valor / maximo) + "%");
    linha.querySelector("b").textContent = contagem ? total.format(valor) : percentual.format(valor) + "%";
  }
  lista.replaceChildren(...linhas);
  el("interpretacao").textContent = contagem
    ? "Cristo Rei concentra o maior número de segmentos prioritários. A Área 1 tem a maior proporção entre os segmentos acima de 6 m."
    : "Na Área 1, cerca de 14 em cada 100 segmentos acima de 6 m ficam a até 3 m da rede. É a maior proporção entre as quatro regiões.";
}

for (const botao of botoes) {
  botao.addEventListener("click", () => ordenar(botao.dataset.modo));
}
document.querySelector(".alternar").hidden = false;

function abrirDetalhes() {
  const alvo = document.getElementById(location.hash.slice(1));
  if (alvo && alvo.tagName === "DETAILS") alvo.open = true;
}
window.addEventListener("hashchange", abrirDetalhes);
abrirDetalhes();
