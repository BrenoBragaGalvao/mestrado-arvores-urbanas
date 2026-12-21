"""Regenera os quatro gráficos vetoriais do artigo com os CSV do repositório."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from matplotlib.ticker import FuncFormatter

if __package__:
    from .incerteza import analisar
else:
    from incerteza import analisar

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "artigo" / "fig"
AZUL, VERDE, LARANJA = "#205580", "#006F66", "#C15410"
CINZA, TINTA, CLARO = "#586D7C", "#152F42", "#DBE4E9"
mpl.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "pdf.fonttype": 42,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.spines.left": False, "axes.spines.bottom": False,
                     "axes.labelcolor": TINTA, "xtick.color": CINZA, "ytick.color": TINTA,
                     "text.color": TINTA, "axes.axisbelow": True, "legend.frameon": False,
                     "xtick.major.size": 0, "ytick.major.size": 0, "axes.titlecolor": TINTA})


def salvar(fig, nome):
    DESTINO.mkdir(parents=True, exist_ok=True)
    fig.savefig(DESTINO / f"{nome}.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def dec(x, n=2):
    return f"{x:.{n}f}".replace(".", ",")


def mapas(amostra):
    """Projeção UTM. Cada célula mede 128 m, com a linha crescente para sul."""
    df = pd.read_csv(RAIZ / "dados/recortes.csv")
    ref = pd.read_csv(RAIZ / "dados/referencias.csv")
    df["rotulo"] = df.tile.isin(ref.tile[ref.passa])
    assert df.rotulo.sum() == 412 and not df.duplicated(["linha", "coluna"]).any()
    cores = {"T": "#80C8B7", "V": "#799FC5", "E": "#E6A868", "B": "#F0F2F4", "X": "#D4DDE3"}
    if amostra:
        df["cor"] = df.uso.map(cores)
        nomes = ["Treino", "Validação", "Teste interno", "Separação", "Teste externo"]
        itens = [Patch(fc=c, label=n) for c, n in zip(cores.values(), nomes)]
        itens.append(Line2D([], [], color=TINTA, marker="o", ls="", ms=4, label="Com rótulo"))
    else:
        df["cor"] = np.select([df.inter > 0, df.lat > 0], [AZUL, "#E5791E"], default=CLARO)
        itens = [Patch(fc=c, label=n) for c, n in [(AZUL, "Com interseção"),
                 ("#E5791E", "Somente lateral"), (CLARO, "Sem indicação")]]
    fig, axs = plt.subplots(1, 3, figsize=(7.14, 2.79))
    fig.subplots_adjust(left=.007, right=.993, top=.832, bottom=.184, wspace=.066)
    regioes = [([0, 1], "Caxias do Sul", "Área 1 e Sagrada Família"),
               ([2], "Novo Hamburgo", "Lomba Grande"), ([3], "São Leopoldo", "Cristo Rei")]
    for i, (ax, (cod, cidade, nome)) in enumerate(zip(axs, regioes)):
        s = df.loc[df.reg.isin(cod)]
        a, b, c, d = s.coluna.min(), s.coluna.max()+1, s.linha.min(), s.linha.max()+1
        ax.set(xlim=(a, b), ylim=(d, c), aspect="equal")
        ax.set_axis_off()
        for x, y, cor in zip(s.coluna, s.linha, s.cor):
            ax.add_patch(Rectangle((x, y), 1, 1, facecolor=cor, edgecolor=cor, lw=.10))
        if amostra:
            rot = s[s.rotulo]
            ax.scatter(rot.coluna+.5, rot.linha+.5, color=TINTA, s=3.15 if i != 1 else 2.45,
                       edgecolors="white", linewidths=.15, zorder=3)
        tx = ax.transAxes
        ax.text(.5, 1.137, f"({chr(97+i)})  {cidade}", transform=tx, ha="center",
                va="bottom", weight="bold", fontsize=8.7)
        ax.text(.5, 1.036, nome, transform=tx, ha="center", va="bottom", fontsize=8, color=CINZA)
        largo = 1000/(128*(b-a))
        ax.plot([.005, .005+largo], [-.078]*2, lw=1.7, transform=tx,
                solid_capstyle="butt", clip_on=False, color=TINTA)
        ax.text(.04+largo, -.078, "1 km", transform=tx, va="center", fontsize=7.45)
        ax.text(.995, -.078, "N ↑", transform=tx, va="center", ha="right", weight="bold")
    fig.legend(handles=itens, loc="lower center", ncol=len(itens), bbox_to_anchor=(.5, .002),
               handlelength=1.15, handletextpad=.48, columnspacing=1.48, borderaxespad=.1)
    salvar(fig, "amostragem" if amostra else "vistoria")


def variacao(df):
    fig, axs = plt.subplots(1, 2, figsize=(7.14, 1.93))
    fig.subplots_adjust(left=.155, right=.985, top=.788, bottom=.185, wspace=.58)
    for i, (ax, indicador, titulo) in enumerate(zip(
            axs, ["F1_ET_NDVI", "ET_NDVI_menos_ET_sem_NDVI"],
            ["(a)  F1-macro do Extra Trees com NDVI", "(b)  Efeito do NDVI no F1-macro"])):
        sub = df[df.indicador == indicador].set_index("regiao")
        nomes = ["Sagrada Família", "Lomba Grande", "Cristo Rei", "Conjunto"]
        ax.set(ylim=(-.56, 3.56), yticks=[3, 2, 1, 0], yticklabels=nomes if i == 0 else [""]*4)
        ax.axhspan(-.46, .46, color="#EDF4F6", lw=0)
        ax.grid(axis="x", color=CLARO, lw=.58)
        ax.set_title(titulo, weight="bold", fontsize=8.15, pad=7)
        ax.set_xlim((.5, 1.01) if i == 0 else (-.20, .25))
        ax.set_xticks(np.arange(.5, 1.01, .1) if i == 0 else np.arange(-.2, .21, .1))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: dec(x, 1).replace("-", "−")))
        if i:
            ax.axvline(0, lw=1, color=CINZA)
        for j, nome in enumerate(nomes):
            r = sub.loc[nome]
            y = 3-j
            cor = VERDE if j == 3 else AZUL
            ax.plot([r.p025, r.p975], [y, y], "-", color=cor, lw=1.45,
                    marker="|", markersize=5, markeredgewidth=1.0)
            ax.scatter(r.estimativa, y, color=cor, s=29, edgecolors="white",
                       linewidths=.55, marker="D" if j == 3 else "o", zorder=4)
            ax.text(1.04 if not i else -.036, y, ("+" if i and r.estimativa > 0 else "") +
                    dec(r.estimativa, 4), transform=ax.get_yaxis_transform(), va="center",
                    ha="left" if not i else "right", color=cor,
                    weight="bold" if j == 3 else "normal", fontsize=7.85)
        if not i:
            ax.get_yticklabels()[-1].set_weight("bold")
    salvar(fig, "variacao")


def alturas():
    df = pd.read_csv(RAIZ / "dados/campo.csv")
    fig, (ax, ar) = plt.subplots(1, 2, figsize=(7.14, 2.74), gridspec_kw={"width_ratios": [1.24, 1]})
    fig.subplots_adjust(left=.103, right=.98, bottom=.239, top=.865, wspace=.32)
    ax.set_title("(a)  Altura por árvore (m)", weight="bold", fontsize=8.6, pad=8)
    ax.set(xlim=(2.9, 24.6), ylim=(9.57, -.57), yticks=np.arange(10), yticklabels=df.arvore,
           xticks=np.arange(4, 25, 4))
    ax.axhspan(6.5, 7.5, color="#FCF0E3", lw=0)
    ax.grid(axis="x", color=CLARO, lw=.56)
    ax.axvline(6, ls=(0, (3, 2)), lw=.85, color=CINZA)
    ref = df.manual_informado_m
    ax.hlines(df.index, np.minimum(ref, df.r5), np.maximum(ref, df.r5), lw=1.2, color=CINZA)
    ax.scatter(ref, df.index, color=AZUL, s=21, label="Campo", zorder=4)
    ax.scatter(df.r5, df.index, marker="D", facecolor="white", edgecolor=LARANJA,
               linewidth=1.15, s=16, label="CHMv2 em 5 m", zorder=5)
    ax.legend(loc="upper center", ncol=2, bbox_to_anchor=(.5, -.169),
              handletextpad=.2, columnspacing=.9, borderaxespad=0)
    ar.set_title("(b)  Erro por raio de busca (m)", weight="bold", fontsize=8.6, pad=8)
    erros = df[[f"r{r}" for r in range(6)]].values - ref.values[:, None]
    ar.grid(axis="y", lw=.5, color=CLARO)
    ar.set(xlim=(-.25, 5.25), ylim=(-2.25, 3), xticks=np.arange(6), yticks=np.arange(-2, 4))
    ar.set_xticklabels(["Ponto", "1 m", "2 m", "3 m", "4 m", "5 m"])
    ar.axhline(0, color=CINZA, linewidth=.82)
    for valores, cor, simbolo, nome in [(abs(erros).mean(axis=0), VERDE, "o", "MAE"),
                                        (np.sqrt((erros**2).mean(axis=0)), AZUL, "s", "RMSE"),
                                        (erros.mean(axis=0), LARANJA, "^", "Viés")]:
        ar.plot(np.arange(6), valores, marker=simbolo, color=cor, lw=1.10, ms=4.25, label=nome)
    ar.legend(loc="upper center", ncol=3, bbox_to_anchor=(.5, -.169), handlelength=1.33,
              handletextpad=.5, columnspacing=1.1, borderaxespad=0)
    salvar(fig, "alturas")


if __name__ == "__main__":
    mapas(True)
    mapas(False)
    variacao(analisar())
    alturas()
