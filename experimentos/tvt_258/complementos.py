"""Diagnósticos de estabilidade, geometria e evidência histórica."""
from modelos import *
from medir_258 import poligonos,fonte_chm
from pyproj import Transformer
from rasterio.windows import Window
def diagnosticar():
    b=pd.read_csv(P/'blocos_teste.csv')
    delta=b.pivot(index='bloco',columns='ndvi',values='f1')
    delta['ganho']=delta[1]-delta[0];delta.to_csv(P/'ndvi_por_bloco.csv')
    r=np.random.default_rng(42).integers(0,len(delta),(4000,len(delta)))
    def boot(v):
        return macro(b[b.ndvi==v].sort_values('bloco')[['vn','fp','fn','vp']].to_numpy()[r].sum(axis=1))
    ic=np.quantile(boot(1)-boot(0),[.025,.975])
    ant=pd.read_csv('prev/antigo/resultados/pontos.csv').query('motivo=="aceito"')
    a=pd.read_csv('prev/treino/referencias_treino_area1.csv')
    print('delta IC',ic)
    ref=pd.read_csv(P/'particoes.csv')
    sm=pd.read_csv(P/'recortes_aceitos.csv')
    km=[]
    for reg,s in sm.groupby('regiao'):
        mask=gpd.read_file(P/'recortes_aceitos.gpkg').query('regiao==@reg').geometry.union_all()
        path=P/'rede'/(reg+'.gpkg')
        rede=gpd.read_file(path,layer='linhas')
        postes=gpd.read_file(path,layer='postes')
        km.append(dict(regiao=reg,linhas_km=rede.geometry.intersection(mask).length.sum()/1000,postes=int(postes.geometry.intersects(mask).sum())))
    pd.DataFrame(km).to_csv(P/'cobertura_rede.csv',index=False)
    orig=pd.read_csv(P/'todos_pontos.csv')
    values=[]
    for p in ant.itertuples():
        d=orig[(np.abs(orig.x_utm-p.x)<.01)&(np.abs(orig.y_utm-p.y)<.01)]
        if len(d)!=1 or d.iloc[0].situacao!='aceito':continue
        q=d.iloc[0]
        with np.load('prev/antigo/resultados/atributos/'+p.id_recorte+'.npz') as f:
            values.append([q.ref,int(f['n'][int(p.sid)]),int(q.n_pixels),*np.abs(f['X'][int(p.sid)]-q[CAMPOS].to_numpy(float))])
    dif=pd.DataFrame(values,columns=['ref','px256','px258']+CAMPOS);dif.to_csv(P/'sensibilidade_grade.csv',index=False)
    print('pares',len(dif),'mudam',sum(dif.px256!=dif.px258),'medianas',dif[['px256','px258']].median().to_dict())
    # Distorção da comparação histórica: recontagem das discordâncias nos mesmos objetos.
    o=pd.read_csv('prev/externos/validacao_previsoes.csv').query("ndvi=='com'")
    rows=[]
    for reg,sub in o.groupby('regiao'):
        base=sub.query('modelo=="Regressão logística"').set_index('id_segmento')
        for name,d in sub.groupby('modelo'):
            d=d.set_index('id_segmento').loc[base.index]
            y=(d.classe=='arvore')
            a=(base.arvore==y);e=(d.arvore==y)
            rows.append(dict(regiao=reg,modelo=name,so_lr=int((a&~e).sum()),so_modelo=int((e&~a).sum()),ambos=int((a&e).sum()),nenhum=int((~a&~e).sum())))
    pd.DataFrame(rows).to_csv(P/'historico_discordancias.csv',index=False)
    # Releitura circular das alturas históricas por cena, usando pontos, não recortes antigos.
    audit=[]
    for reg,d in pd.read_csv('prev/antigo/resultados/inferencia.csv').groupby('regiao'):
        with rio.open(R/'chm'/(fonte_chm(reg)+'.tif')) as ch:
            ida=Transformer.from_crs(EPSG,ch.crs,always_xy=True)
            volta=Transformer.from_crs(ch.crs,EPSG,always_xy=True)
            n=er=0
            for p in d.itertuples():
                with np.load('prev/antigo/resultados/medidas/'+p.id_recorte+'.npz') as old:
                    x,y=old['xy'][0]
                    rr,cc=ch.index(*ida.transform(x,y))
                    t=Window(cc-10,rr-10,21,21);a=ch.read(1,window=t)
                    yy,xx=np.indices(a.shape)
                    u,v=volta.transform(*(ch.window_transform(t)*(xx+.5,yy+.5)))
                    h=a[(np.hypot(u-x,v-y)<=5)&(a!=255)].max()
                    n+=1;er+=int(h!=old['h'][0])
            audit.append(dict(regiao=reg,n=n,divergencias=er))
    pd.DataFrame(audit).to_csv(P/'conferencia_raio_anterior.csv',index=False)
    print(audit,km)
    salvar_json(P/'complementos.json',dict(ic_delta=ic.tolist(),pares=len(dif),mudam=int((dif.px256!=dif.px258).sum()),conferencia_256=audit,ndvi_melhora=int((delta.ganho>0).sum()),ndvi_empata=int((delta.ganho==0).sum()),ndvi_piora=int((delta.ganho<0).sum())))
if __name__=='__main__':diagnosticar()
