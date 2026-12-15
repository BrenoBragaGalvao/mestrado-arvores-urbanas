"""Figuras da transferência. Gera um único atlas PDF e imagens para o portal."""
import argparse
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Patch
import matplotlib.colors as colors
import geopandas as gpd
import numpy as np
import pandas as pd
from PIL import Image
import rasterio as rio
from skimage.segmentation import find_boundaries
from grade_256 import NOMES, EXTERNAS, TREINO, PIXELS
from calcular_transferencia import PRINCIPAL

VERDE,AZUL,OURO,ROXO,TINTA = "#007663","#3154ae","#df761f","#793d98","#172e45"
CORES = [VERDE,AZUL,OURO]
PORTES = ["#e6ebed","#ecbb34","#31a368","#c42e45","#8193a0"]
plt.rcParams.update({"font.family":"DejaVu Sans","text.color":TINTA,"axes.labelcolor":TINTA,
                     "font.size":13,"axes.titleweight":600,"pdf.fonttype":42,"axes.titlecolor":TINTA})


def mil(n):
    return f"{n:,}".replace(",",".")


def dec(n):
    return f"{n:.4f}".replace(".",",")


def legenda(fig,leg):
    fig.legend(handles=[Patch(color=c,label=k) for k,c in leg],loc="lower center",
               ncol=min(len(leg),4),frameon=False,fontsize=13,columnspacing=1.3,
               handlelength=1.1,handleheight=.92,borderaxespad=.3)


def paineis():
    fig,axx = plt.subplots(2,2,figsize=(11.2,8.4))
    fig.subplots_adjust(left=.015,right=.985,bottom=.13,top=.944,wspace=.035,hspace=.23)
    return fig,axx.ravel()


def mostrar(ax,dados,titulo):
    ax.imshow(dados,interpolation="nearest")
    ax.set_title(titulo,fontsize=15,pad=6)
    ax.axis("off")


def gerar(pasta,destino):
    destino.mkdir(parents=True,exist_ok=True)
    inv = pd.read_csv(pasta/"inventario.csv")
    inf = pd.read_csv(pasta/"inferencia.csv")
    met = pd.read_csv(pasta/"metricas.csv")
    roc = pd.read_csv(pasta/"roc.csv")
    pdft = PdfPages(destino/"atlas_grade.pdf")
    def salvar(fig,nome):
        pdft.savefig(fig,dpi=115)
        fig.savefig(destino/(nome+".webp"),dpi=142,pil_kwargs={"lossless":True})
        plt.close(fig)

    fig,axx = paineis()
    leg = [("Treino",VERDE),("Teste",AZUL),("Só inferência","#adceca"),
           ("Sobreposição","#be4435"),("Faixa de 25 m","#ffae47"),
           ("Borda","#8894a7"),("Sem cobertura válida","#dedfe3")]
    def tinta(r):
        if r.motivo=="aceito":
            return {"teste":1,"treino":0,"inferencia":2}[r.funcao]
        return {"sobreposicao_area1":3,"faixa_25m":4,"borda_incompleta":5}.get(r.motivo,6)
    for ax,(reg,nome) in zip(axx,NOMES.items()):
        f = inv[inv.regiao==reg]
        tons = np.full((f.linha.nunique(),f.coluna.nunique()),6)
        for a in f.itertuples():
            tons[a.linha-f.linha.min(),a.coluna-f.coluna.min()] = tinta(a)
        ax.pcolormesh(tons,cmap=colors.ListedColormap([c for k,c in leg]),vmin=0,vmax=6,
                      edgecolors="#ffffff",lw=.27,rasterized=True)
        ax.set_aspect("equal")
        ax.invert_yaxis()
        ax.set_title(f"{nome}  ·  {mil((f.motivo=='aceito').sum())} aceitos",fontsize=15,pad=6)
        ax.axis("off")
    legenda(fig,leg)
    salvar(fig,"grade")

    # Exemplo de uma só janela. Seleção pela existência de ambos os tipos de proximidade.
    linha = inf[(inf.regiao==TREINO)&(inf.intersecao>=3)&(inf.lateral>=2)].sort_values(
        ["proximos","id_recorte"],ascending=[False,True]).iloc[0]
    chave = linha.id_recorte
    with rio.open(pasta/"rgb"/(chave+".tif")) as d:
        im = np.moveaxis(d.read(),0,-1)
        limites = d.bounds
    with rio.open(pasta/"rotulos_qs"/(chave+".tif")) as d:
        seg = d.read(1)
    with np.load(pasta/"previsao"/(chave+".npz")) as d:
        porte,rede = d["porte"][seg],d["rede"][seg]
    contorno = im.copy()
    contorno[find_boundaries(seg,mode="inner")] = (255,230,104)
    fig,axx = plt.subplots(1,3,figsize=(12,5.2))
    fig.subplots_adjust(left=.012,right=.988,top=.90,bottom=.122,wspace=.045)
    mostrar(axx[0],im,"RGB  ·  128 m de lado")
    mostrar(axx[1],contorno,f"Quickshift  ·  {linha.segmentos} segmentos")
    mostrar(axx[2],colors.ListedColormap([VERDE,"#b6d783"])((porte==0).astype(int)),
            f"{linha.arvores} segmentos de árvore")
    legenda(fig,[("Árvore",VERDE),("Gramínea","#b6d783"),("Limites dos segmentos","#ffc343")])
    salvar(fig,"exemplo")
    (destino/"exemplo.txt").write_text(chave+"\n",encoding="utf8")

    r = met[met.modelo==PRINCIPAL]
    fig,(ax,bx) = plt.subplots(1,2,figsize=(12,5.8))
    fig.subplots_adjust(left=.083,right=.975,bottom=.18,top=.87,wspace=.27)
    ax.plot([0,1],[0,1],color="#a4b1bd",lw=1.3,ls="--")
    for reg,t in zip(EXTERNAS,CORES):
        c = roc[(roc.modelo==PRINCIPAL)&(roc.ndvi=="com")&(roc.regiao==reg)]
        auc = r[(r.regiao==reg)&(r.ndvi=="com")].auc_total.item()
        ax.step(c.fpr,c.tpr,where="post",color=t,lw=2,label=NOMES[reg]+"  "+dec(auc))
    ax.set(xlim=(0,1),ylim=(0,1.01),xlabel="Taxa de falsos positivos",
           ylabel="Taxa de verdadeiros positivos",title="Curvas ROC do teste completo")
    ax.legend(loc="lower right",fontsize=11,frameon=False)
    y = np.arange(3)
    for tag,off,t in [("com",-.16,VERDE),("sem",.16,OURO)]:
        u = r[r.ndvi==tag].set_index("regiao").loc[EXTERNAS]
        bx.errorbar(u.f1,y+off,xerr=u.f1_dp,fmt="o",ms=8,lw=2,capsize=4,color=t,
                    label=tag.capitalize()+" NDVI")
        for pos,num in zip(y+off,u.f1):
            bx.text(num+.017,pos,dec(num),va="center",color=t,fontweight="bold",fontsize=11)
    bx.set(xlim=(.695,.95),ylim=(2.76,-.45),yticks=y,yticklabels=["Sagrada\nFamília","Lomba\nGrande","Cristo Rei"],
           title="F1-macro médio e desvio-padrão",xlabel="100 reamostragens por região")
    bx.legend(loc="lower center",ncol=2,frameon=False,fontsize=11)
    for a in (ax,bx):
        a.set_axisbelow(True)
        a.grid(color="#dae1e8",lw=.6)
        a.spines[["top","right"]].set_visible(False)
        a.tick_params(labelsize=11)
    salvar(fig,"desempenho")

    fig,axx = plt.subplots(1,3,figsize=(12,5))
    fig.subplots_adjust(left=.10,right=.985,bottom=.18,top=.86,wspace=.24)
    for j,(reg,ax) in enumerate(zip(EXTERNAS,axx)):
        f = r[(r.ndvi=="com")&(r.regiao==reg)].iloc[0]
        mat = np.array([[f.vp,f.fn],[f.fp,f.vn]])
        ax.imshow(mat,cmap="BuGn",vmin=0,vmax=1900)
        ax.set(xticks=[0,1],xticklabels=["Árvore","Gramínea"],yticks=[0,1],
               yticklabels=["Árvore","Gramínea"] if not j else [],title=NOMES[reg],xlabel="Previsão")
        if not j:
            ax.set_ylabel("CHMv2")
        for (i,k),n in np.ndenumerate(mat):
            ax.text(k,i,mil(n),color="white" if n>1050 else TINTA,fontsize=19,
                    ha="center",va="center",fontweight="bold")
    salvar(fig,"matrizes")

    fp,ap = paineis()
    fr,ar = paineis()
    for reg,ax,bx in zip(NOMES,ap,ar):
        f = inv[inv.regiao==reg]
        i0,j0 = f.linha.min(),f.coluna.min()
        s = 8
        p = np.full((s*f.linha.nunique(),s*f.coluna.nunique()),5,dtype=np.uint8)
        v = p.copy()
        for a in f[f.motivo=="aceito"].itertuples():
            i,j = (a.linha-i0)*s,(a.coluna-j0)*s
            with rio.open(pasta/"rotulos_qs"/(a.id_recorte+".tif")) as d:
                si = d.read(1)
            with np.load(pasta/"previsao"/(a.id_recorte+".npz")) as d:
                bloco = PIXELS//s
                # Classe central para o painel de porte. A triagem destaca ocorrências em cada área de exibição.
                p[i:i+s,j:j+s] = d["porte"][si[bloco//2::bloco,bloco//2::bloco]]
                q = d["rede"][si].reshape(s,bloco,s,bloco)
                v[i:i+s,j:j+s] = np.where((q==1).any((1,3)),1,(q==2).any((1,3))*2)
        mostrar(ax,colors.ListedColormap(PORTES+["#fff"])(p),NOMES[reg])
        mostrar(bx,colors.ListedColormap(["#cddbe2","#b21d45","#f29319","white","white","white"])(v),NOMES[reg])
    legenda(fp,list(zip(["Gramínea","P1","P2","P3","Árvore sem porte"],PORTES)))
    legenda(fr,[("Área analisada","#cddbe2"),("Interseção","#b21d45"),("Proximidade lateral","#f29319")])
    salvar(fp,"porte")
    salvar(fr,"triagem")
    linhas = gpd.read_file(pasta/"rede"/(TREINO+".gpkg"),layer="linhas",bbox=tuple(limites))
    fig,axx = plt.subplots(1,2,figsize=(10.5,6.1))
    fig.subplots_adjust(left=.025,right=.975,bottom=.13,top=.88,wspace=.06)
    l,b,r,t = limites
    for k,ax in enumerate(axx):
        dados = im if k==0 else colors.ListedColormap(["#eef1f2","#bd1740","#ffaf1d"])(rede)
        ax.imshow(dados,extent=[l,r,b,t],interpolation="nearest")
        linhas.plot(ax=ax,color="cyan" if not k else "#223455",lw=1.)
        ax.set(xlim=(l,r),ylim=(b,t),title=["Rede aérea no RGB","Segmentos P3 selecionados"][k])
        ax.axis("off")
    legenda(fig,[("Interseção","#bd1740"),("Proximidade lateral","#ffaf1d"),("Rede no RGB","#00dede"),("Rede no mapa","#223455")])
    salvar(fig,"rede")
    pdft.close()


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pasta",type=Path)
    cli.add_argument("destino",type=Path)
    args = cli.parse_args()
    gerar(args.pasta,args.destino)
