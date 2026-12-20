"""Síntese visual. Mesmas classes, alturas e geometrias da cartografia."""
from cartografia import *
from matplotlib.patches import FancyArrowPatch
def fluxo():
    i=107
    rgb,L,tr,q=tile(i)
    row=m.loc[i]
    bb=sh.box(row.x_min,row.y_min,row.x_max,row.y_max)
    caminho=Path(os.getenv('REDE',str(P.parent/'prev/out/rede')))/(row.regiao+'.gpkg')
    ln=gp.read_file(caminho,layer='linhas',bbox=bb.bounds).clip(bb)
    po=gp.read_file(caminho,layer='postes',bbox=bb.bounds)
    geom=geometria(L,tr,q)
    fig=plt.figure(figsize=(16,7.35))
    names=['Dados de entrada','Vegetação','Altura','Rede elétrica','Vistoria']
    cores=['#315884','#077653','#ac4b14','#315884','#077653']
    textos=['Jilin-1 e referências\n256 × 256 pixels\npor recorte',
            'Quickshift e atributos\nÍndices e K-means\nSeleção de candidatos',
            'CHMv2 e ETH 2020\n10 medições de campo\nMáximo local em 5 m',
            'Linhas e postes\nDistância do polígono\nà linha em planta',
            'Mapa temático\nPorte acima de 6 m\na até 3 m da rede']
    rodape=['Área 1   /   recorte 107','Árvore e gramínea','Altura por segmento','Cadastro da RGE','13 segmentos prioritários']
    for j in range(5):
        x=.015+.201*j
        col=cores[j]
        fig.text(x,.951,str(j+1).zfill(2),fontsize=15,weight='bold',color=col)
        fig.text(x+.027,.951,names[j],fontsize=16.5,weight='bold',color=col)
        a=fig.add_axes([x,.513,.166,.361])
        a.axis('off')
        ex=(row.x_min,row.x_max,row.y_min,row.y_max)
        if j in [0,4]:
            a.imshow(rgb,extent=ex,interpolation='none')
        if j==1:
            a.imshow(q.final.to_numpy()[L],vmin=0,vmax=2,cmap=ListedColormap(['#edf1f6','#b1d758','#00664b']),interpolation='none')
        if j==2:
            h=np.where(q.final!=2,0,np.select([q.h5<=0,q.h5<=6],[1,2],default=3))
            a.imshow(h[L],vmin=0,vmax=3,cmap=ListedColormap(['#edf1f6','#c4d1dc','#ffcb69','#b7490a']),interpolation='none')
        if j==3:
            a.add_patch(plt.Rectangle((ex[0],ex[2]),128,128,fc='#edf1f6'))
            ln.plot(ax=a,color='#30698c',linewidth=1.7)
            po.plot(ax=a,color='#182d4d',edgecolor='white',linewidth=.65,markersize=30,zorder=3)
        if j==4:
            for c,cl in [(1,'#ff3661'),(2,'#ffb800')]:
                gp.GeoSeries(geom[q.cat==c],crs=31982).plot(ax=a,facecolor=mpl.colors.to_rgba(cl,.46),edgecolor=cl,linewidth=1.3)
            ln.plot(ax=a,color='white',linewidth=1.05)
            po.plot(ax=a,color='#152947',edgecolor='white',linewidth=.65,markersize=14,zorder=3)
        if j in [0,3,4]: a.set(xlim=(ex[0],ex[1]),ylim=(ex[2],ex[3]))
        fig.text(x+.083,.461,rodape[j],ha='center',fontsize=13.6,weight='bold',color=col)
        fig.text(x+.083,.397,textos[j],ha='center',va='top',fontsize=15.6,linespacing=1.37)
        if j<4:
            fig.add_artist(FancyArrowPatch((x+.167,.695),(x+.201,.695),transform=fig.transFigure,arrowstyle='-|>',mutation_scale=22,color=cores[j+1],lw=2.4))
    fig.add_artist(plt.Line2D([.015,.985],[.214,.214],transform=fig.transFigure,color='#b2c9d8',lw=1.5))
    fig.text(.016,.145,'Transferência geográfica',fontsize=17,weight='bold',color='#077653')
    fig.text(.016,.064,'Treino e validação na Área 1. Modelo fixo nas três regiões externas.',fontsize=15)
    fig.text(.604,.145,'Critério de vistoria',fontsize=17,weight='bold',color='#ac4b14')
    fig.text(.604,.064,'Vermelho indica interseção. Amarelo indica proximidade.',fontsize=14)
    finish('pipeline')
def calor():
    t=pd.read_csv(O/'teste.csv').query('filtro=="A" and modo=="fluxo" and ndvi==1')
    rank=pd.read_csv(O/'ranking_validacao.csv').query('filtro=="A"')
    col=['manuais','1','2','3','externas']
    s=t.pivot(index='k',columns='base',values='F1_macro').loc[rank.k,col]
    fig,a=plt.subplots(figsize=(10.7,4.76))
    a.imshow(s.values,cmap=mpl.colors.LinearSegmentedColormap.from_list('pal',['#f4f0df','#dfefee','#86caba','#026347']),vmin=.3,vmax=.99,aspect='auto')
    for ix,num in np.ndenumerate(s.values):
        a.text(ix[1],ix[0],('%.4f'%num).replace('.',','),color='white' if num>.83 else '#163b58',weight='bold' if ix[0]==0 else 'normal',size=14,ha='center',va='center')
    a.set_xticks(range(5),['Área 1\nmanual','Sagrada\nFamília','Lomba\nGrande','Cristo\nRei','Externas\nreunidas'])
    a.set_yticks(range(8),[dict(ET='Extra Trees',RF='Random Forest',SVM='SVM RBF',LR='Reg. logística',HGB='Hist. Gradient Boosting',NB='Bayes gaussiano',Dummy='Dummy',KNN='KNN')[k] for k in s.index])
    a.xaxis.tick_top()
    a.tick_params(length=0,labelsize=13,pad=7)
    a.axvline(.5,color='white',linewidth=3)
    a.axvline(3.5,color='white',linewidth=3)
    for side in a.spines.values():side.set_visible(False)
    finish('calor')
if __name__=='__main__':
    fluxo()
    calor()
