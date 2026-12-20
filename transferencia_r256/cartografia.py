"""Mapas de recortes arquivados e gráficos da defesa. Não refaz a segmentação."""
import os,zipfile
from pathlib import Path
import numpy as np,pandas as pd,rasterio as rio,shapely as sh,geopandas as gp
from rasterio.features import shapes
from shapely.geometry import shape
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.collections import LineCollection
import matplotlib.patheffects as pe
from comparar import P,C,O,D,read,save
mpl.rcParams.update({'pdf.fonttype':42,'font.family':'DejaVu Sans','pdf.compression':9,'text.color':'#183859','axes.titlecolor':'#183859','font.size':12})
F=D/'fig'
F.mkdir(exist_ok=True)
region=['Área 1','Sagrada Família','Lomba Grande','Cristo Rei']
m=read('mapa').set_index('tile')
d=pd.read_parquet(C/'ids.parquet').merge(pd.read_parquet(P/'segmentos.parquet',columns='tile sid id reg pixels x y dist_ate3 h5'.split()),validate='1:1')
d=d[d.tile.isin([107,871,2345,4252,222,1028,240,411,1144,2366,4917])]
def tile(i):
    row=m.loc[i]
    ar=Path(os.getenv('LOTES',str(Path(row.arquivo).parent)))/Path(row.arquivo).name
    def raster(k):
        with zipfile.ZipFile(ar) as z, rio.MemoryFile(z.read(k+'/'+row.id_recorte+'.tif')) as mem,mem.open() as src:
            assert src.crs.to_epsg()==31982 and src.width==src.height==256
            assert np.allclose(src.bounds,[row.x_min,row.y_min,row.x_max,row.y_max],atol=1e-5,rtol=0)
            return src.read(),src.transform
    rgb,tr=raster('rgb')
    qs,tr2=raster('rotulos_qs')
    assert tr==tr2 and tr.a==.5 and tr.e==-.5
    q=d[d.tile==i].sort_values('sid').reset_index(drop=True)
    assert np.array_equal(np.bincount(qs.ravel()),q.pixels)
    return rgb.transpose(1,2,0),qs[0].astype('int32'),tr,q
def finish(name,dpi=175):
    plt.savefig(F/(name+'.pdf'),bbox_inches='tight',pad_inches=.04,dpi=dpi)
    plt.close()
def boundaries(a,L):
    lines=[]
    for Y,X in [(0,1),(1,0)]:
        y,x=np.nonzero(np.diff(L,axis=Y))
        v=np.array([x-.5+X,y-.5+Y]).T
        lines.append(np.stack((v,v+[Y,X]),axis=1))
    a.add_collection(LineCollection(np.vstack(lines),colors='#ffeb77',lw=.36,rasterized=True))
def mosaico(i=222):
    rgb,L,tr,q=tile(i)
    fig,ax=plt.subplots(2,3,figsize=(10.7,7.0),gridspec_kw={'wspace':.04,'hspace':.205})
    for j,a in enumerate(ax.flat):
        a.axis('off')
        a.set_title(['1   Imagem RGB','2   Segmentos Quickshift','3   Quatro grupos','4   Grupo 3 pelos índices','5   Candidatos do filtro C','6   Extra Trees sobre C'][j],weight='bold',fontsize=14,pad=6)
        if j in [0,1,3,4]:
            a.imshow(rgb,interpolation='none')
        if j==1:
            boundaries(a,L)
        if j==2:
            a.imshow(q.grupo.to_numpy()[L],cmap=ListedColormap(['#678fd1','#ba5388','#008659','#ffb544']),vmin=1,vmax=4,interpolation='none')
            for grp in range(1,5):
                part=q[q.grupo==grp]
                if len(part):
                    sid=part.pixels.idxmax()
                    a.text((q.x[sid]-tr.c)*2,(tr.f-q.y[sid])*2,str(grp),weight='bold',size=13,ha='center',va='center',bbox=dict(boxstyle='circle,pad=.16',fc='white',ec='#173a5a'))
        if j in [3,4]:
            a.imshow(np.where(q['B' if j==3 else 'C'].to_numpy()[L],1,0),cmap=ListedColormap(['#edf1f6','#1bd182']),interpolation='none',alpha=np.where(q['B' if j==3 else 'C'].to_numpy()[L],.34,.895))
        if j==5:
            a.imshow(q.pred_C.to_numpy()[L],cmap=ListedColormap(['#edf1f6','#b1d758','#00664b']),vmin=0,vmax=2,interpolation='none')
    finish('hibrida')
    print('Sequência',i,q.grupo.value_counts().to_dict(),q[['A','B','C']].sum().to_dict())
def geometria(L,tr,q):
    parts=[[] for _ in q.index]
    for g,sid in shapes(L,transform=tr):
        parts[int(sid)].append(shape(g))
    geom=sh.make_valid(np.array([sh.union_all(p) for p in parts]))
    assert np.allclose(sh.area(geom),q.pixels*.25)
    np.testing.assert_allclose(sh.get_coordinates(sh.point_on_surface(geom)),q[['x','y']],atol=1e-5,rtol=0)
    return geom
def rede(i,exemplos):
    rgb,L,tr,q=tile(i)
    row=m.loc[i]
    reg=row.reg
    bb=sh.box(row.x_min,row.y_min,row.x_max,row.y_max)
    geom=geometria(L,tr,q)
    caminho=Path(os.getenv('REDE',str(P.parent/'prev/out/rede')))/(row.regiao+'.gpkg')
    ln=gp.read_file(caminho,layer='linhas')
    po=gp.read_file(caminho,layer='postes',bbox=bb.bounds)
    assert ln.crs.to_epsg()==po.crs.to_epsg()==31982
    tree=sh.STRtree(ln.geometry.array)
    dist=sh.distance(geom,ln.geometry.to_numpy()[tree.nearest(geom)])
    np.testing.assert_allclose(np.where(dist>3,np.inf,dist),q.dist_ate3,atol=1e-6)
    ln=ln.clip(bb)
    q['dist']=dist
    col=['#000000','#ff3661','#ffb800','#15e3ff','#85edaf','#bdc6d8']
    fig=plt.figure(figsize=(13.4,5.53))
    axes=[fig.add_axes([u,.109,.337,.816]) for u in [0,.348]]
    for a,titulo in zip(axes,['Imagem de satélite','Porte e proximidade']):
        a.imshow(rgb,extent=[row.x_min,row.x_max,row.y_min,row.y_max],interpolation='none')
        a.axis('off')
        a.set_title(titulo,fontsize=15,weight='bold',pad=7)
        a.plot([.01,.26],[-.045,-.045],lw=3,color='#183859',transform=a.transAxes,clip_on=False)
        a.text(.284,-.045,'32 m',transform=a.transAxes,va='center',fontsize=12)
        a.text(.99,-.045,'N ↑',ha='right',va='center',transform=a.transAxes,fontsize=12,weight='bold')
    a=axes[1]
    for c in (5,4,3,2,1):
        sel=geom[q.cat==c]
        if len(sel)==0:continue
        g=gp.GeoSeries(sel,crs=31982)
        g.plot(ax=a,facecolor=mpl.colors.to_rgba(col[c],.10 if c>=4 else .32),
               edgecolor=col[c],linewidth=.63 if c>=4 else 1.45,linestyle='--' if c==5 else '-')
    if len(ln):
        ln.plot(ax=a,color='#112243',linewidth=3.25)
        ln.plot(ax=a,color='white',linewidth=1.5)
    if len(po):po.plot(ax=a,color='#152947',edgecolor='white',linewidth=.88,markersize=28,zorder=5)
    a.set(xlim=(row.x_min,row.x_max),ylim=(row.y_min,row.y_max))
    l=fig.add_axes([.708,.022,.292,.968])
    l.set(xlim=(0,1),ylim=(0,1))
    l.axis('off')
    l.text(0,.93,region[reg]+'   /   '+str(i),weight='bold',fontsize=16)
    for j,name in enumerate(['Acima de 6 m, interseção','Acima de 6 m, até 3 m ao lado','Até 6 m, a até 3 m da linha','Mais de 3 m da linha¹','Altura nula ou ausente']):
        y=.843-.069*j
        l.plot([.005,.077],[y,y],color=col[j+1],lw=6,solid_capstyle='butt')
        l.text(.11,y,name,va='center',fontsize=12.5)
    l.plot([.01,.105],[.494,.494],color='#152947',lw=4)
    l.plot([.01,.105],[.494,.494],color='white',lw=1.5)
    l.scatter([.056],[.494],s=55,edgecolor='white',color='#152947',zorder=3)
    l.text(.14,.494,'Poste e linha aérea',va='center',fontsize=12.5)
    l.plot([0,1],[.434,.434],color='#bccbd7',lw=1)
    l.text(0,.366,'Altura estimada e distância',fontsize=13,weight='bold')
    ann=[]
    for j,c in enumerate(exemplos):
        ok=q[q.cat==c].copy()
        ok['cx']=(ok.x-row.x_min)/128
        ok['cy']=(ok.y-row.y_min)/128
        ok['margem']=np.minimum.reduce([ok.cx,ok.cy,1-ok.cx,1-ok.cy])
        ok['nota']=np.minimum(ok.margem/.1,1)*np.sqrt(ok.pixels)
        for r in ann:
            ok.loc[np.hypot(ok.x-r.x,ok.y-r.y)<30,'nota']*=.01
        r=ok.nlargest(1,'nota').iloc[0]
        ann.append(r)
        letter='AB'[j]
        a.text(r.x,r.y,letter,color='white',va='center',ha='center',size=11.5,weight='bold',zorder=7,bbox=dict(boxstyle='circle,pad=.16',fc='#102642',ec=col[c],lw=2))
        u=.272-j*.091
        l.text(.045,u,letter,size=11.5,va='center',ha='center',weight='bold',color='white',bbox=dict(boxstyle='circle,pad=.16',fc='#102642',ec=col[c],lw=2))
        l.text(.135,u,('H = %.0f m      d = %.2f m'%(r.h5,r.dist)).replace('.',','),fontsize=13,va='center')
        detalhes.append(dict(reg=region[reg],tile=i,letra=letter,sid=r.sid,altura_m=r.h5,d_m=r.dist,cat=c,postes=len(po),linhas=len(ln),x=r.x,y=r.y))
    l.text(0,.062,'¹ Com altura positiva. SIRGAS 2000 / UTM 22S.',fontsize=10)
    l.text(0,.002,'Rede aérea e postes da BDGD (RGE, 2025).',fontsize=10)
    print(i,'postes',len(po),'linhas',len(ln),'geo',len(geom),'contagens',np.bincount(q.cat))
    finish('mapa'+str(reg))
def amostras():
    z=pd.read_csv(O/'referencias.csv').query('A').rename(columns={'y':'alvo'}).merge(pd.read_parquet(P/'segmentos.parquet',columns=['id','x','y']),on='id')
    fig,ax=plt.subplots(1,4,figsize=(13.6,3.2))
    for i,a in enumerate(ax):
        v=m[m.reg==i]
        u=z[z.reg==i]
        bb=sh.union_all(sh.box(v.x_min,v.y_min,v.x_max,v.y_max))
        gp.GeoSeries([bb]).plot(ax=a,color='#e1eaf0',edgecolor='#a3b6c2',lw=.65)
        for j,col in enumerate(['#d17b02','#027453']):
            sub=u[u.alvo==j]
            a.scatter(sub.x,sub.y,color=col,s=8 if i==0 else 14,edgecolor='white',lw=.28,alpha=.94)
        a.axis('off')
        a.set_title(region[i],weight='bold',fontsize=15,pad=3)
        a.set_aspect('equal')
        x,y=bb.bounds[:2]
        a.plot([x,x+1000],[y-150]*2,lw=2,color='#183859',clip_on=False)
    finish('referencias')
def matrizes():
    t=pd.read_csv(O/'teste.csv').query('k=="ET" and filtro=="A" and modo=="fluxo" and ndvi==1').set_index('base')
    fig,ax=plt.subplots(1,4,figsize=(14,2.57))
    for i,a in enumerate(ax):
        v=t.loc[['manuais','1','2','3'][i]]
        b=v[['vn','fp','rejeita_G','fn','vp','rejeita_A']].to_numpy(float).reshape(2,3)
        h=b/b.sum(axis=1,keepdims=True)
        a.imshow(h,aspect='auto',vmin=0,vmax=1,cmap=mpl.colors.LinearSegmentedColormap.from_list('pal',['#eaf0f2','#006f50']))
        for ix,num in np.ndenumerate(b):
            a.text(ix[1],ix[0],str(int(num)),va='center',ha='center',size=18,color='white' if h[ix]>.53 else '#183859',weight='bold')
        a.set(xticks=range(3),xticklabels=['G','A','Fora'],yticks=[0,1],yticklabels=['G','A'])
        a.tick_params(length=0,labelsize=13)
        for s in a.spines.values():s.set_visible(False)
        a.set_title((region[i] if i else 'Área 1 manual'),weight='bold',fontsize=15,pad=9)
        a.set_xlabel(('F1-macro   %.4f'%v.F1_macro).replace('.',','),labelpad=9,weight='bold',fontsize=14,color='#087553')
    finish('matrizes')
if __name__=='__main__':
    detalhes=[]
    for i,cat in [(107,[1,2]),(871,[3,1]),(2345,[2,4]),(4252,[1,3])]:
        rede(i,cat)
    save(detalhes,'destaques')
    mosaico()
    amostras()
    matrizes()
