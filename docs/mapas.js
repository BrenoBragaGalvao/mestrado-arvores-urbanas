"use strict";

const regioes = [
  {
    nome: "Área 1, Caxias do Sul",
    recorte: 107,
    caso: "A (7 m) cruza a linha e B (8 m) fica a 1,49 m dela. Na rua, os segmentos 68 e 59 têm 1 m e ficam fora da seleção.",
  },
  {
    nome: "Sagrada Família, Caxias do Sul",
    recorte: 871,
    caso: "A tem 1 m de altura. B (9 m) cruza a linha e entra na triagem. A sombra dificulta reconhecer a copa de B.",
  },
  {
    nome: "Lomba Grande, Novo Hamburgo",
    recorte: 2345,
    caso: "A (11 m) fica a 0,47 m da linha. B (8 m) fica a 3,62 m e sai da faixa de triagem.",
  },
  {
    nome: "Cristo Rei, São Leopoldo",
    recorte: 4252,
    caso: "A (11 m) e B (3 m) cruzam a linha. Só A supera 6 m. O contorno de B inclui parte da rua.",
  },
];

const el = id => document.getElementById(id);
const origem = el("origem");
const corte = el("corte");

function comparar() {
  const valor = Number(corte.value);
  el("janela").style.setProperty("--pos", valor + "%");
  el("janela").style.setProperty("--offset", valor === 0 ? "19px" : valor === 100 ? "-19px" : "0px");
  el("janela").querySelector(".foto").hidden = valor < 25;
  el("janela").querySelector(".tema").hidden = valor > 70;
  corte.setAttribute("aria-valuetext", valor + "% de imagem de satélite, " + (100 - valor) + "% de mapa");
}

function mudarRegiao() {
  const i = Number(origem.value);
  const regiao = regioes[i];
  el("janela").dataset.regiao = String(i);
  el("mapa").src = "figuras/mapa-" + i + ".jpg";
  el("satelite").src = "figuras/satelite-" + i + ".jpg";
  el("mapa").alt = "Mapa de triagem de " + regiao.nome + ", recorte " + regiao.recorte;
  el("recorte").textContent = "Recorte " + regiao.recorte;
  const local = document.createElement("strong");
  local.textContent = regiao.nome + ". ";
  el("caso").replaceChildren(local, regiao.caso);
  // A troca de região deixa os marcadores A e B visíveis.
  corte.value = i === 3 ? 27 : 0;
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
    : "A Área 1 tem a maior proporção. Ali, cerca de 14 em cada 100 segmentos com mais de 6 m ficam a até 3 m da rede.";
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
