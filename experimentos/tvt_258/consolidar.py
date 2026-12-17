"""Consolidação dos recortes aceitos. Reutiliza o modelo congelado sem retreinamento."""
from modelos import *
from pyproj import Transformer
from scipy.spatial import cKDTree
import os
def csv(tab,n):
    tab.to_csv(P/(n+'.csv'),index=False)
    return tab
def porte(h):
    return np.select([np.isfinite(h)&(h>=2)&(h<=6),np.isfinite(h)&(h>6)],[1,2],default=0).astype('int8')
def rede(d):return np.select([d==0,(d>0)&(d<=3)],[1,2],default=0).astype('int8')
def inferir(a,cfg):
    model=joblib.load(P/f"congelado_{cfg['ndvi']}.joblib")
    assert assinatura(P/f"congelado_{cfg['ndvi']}.joblib")==cfg['modelos'][str(cfg['ndvi'])]['sha256']
    frames=[]
    for reg,rows in a.groupby('regiao',sort=False):
        acc=[]
        for t in rows.itertuples():
            f=t.id_recorte+'.npz'
            with np.load(P/'atributos'/f) as at,np.load(P/'medidas'/f) as ms:
                n=at['n'];z=ms['alt']
                assert len(n)==t.segmentos==len(z) and n.sum()==66564 and np.isfinite(at['X']).all()
                assert t.hash_pixels==str(at['hash'])
                x=ms['xy'];loc=ms['localmax'];d=ms['d']
                acc.append(pd.DataFrame(dict(id_recorte=t.id_recorte,sid=np.arange(len(n),dtype='int16'),pixels=n.astype('int32'),**dict(zip(CAMPOS,at['X'].T)),
                    x=x[:,0],y=x[:,1],**dict(zip(['h0','h1','h2','h3','h4','h5','restrito'],z.T)),distmax=ms['distmax'],mx=loc[:,0],my=loc[:,1],interno=ms['interno'],
                    validos=ms['validos'],dentro=ms['dentro'],sentinela=ms['sentinela'],dist_ate3=np.where(np.isfinite(d),d,np.nan).astype('float32'),rede=rede(d))))
        u=pd.concat(acc,ignore_index=True)
        u['regiao']=reg
        X=u[cfg['atributos']].to_numpy()
        u['score']=model.predict_proba(X)[:,1];u['pred']=(u.score>cfg['limiar']).astype('int8')
        u['porte']=porte(u.h5)*u.pred
        u['sit']=np.select([u.pred==0,u.porte==1,u.porte==2,u.h5>0,u.h5==0],['negativo','2 a 6','acima de 6','abaixo de 2','zero ambiguo'],default='ausente')
        u['proximo']=((u.rede>0)&(u.porte>0))
        u['zero']=u.sit.eq('zero ambiguo')
        print(reg,len(u),u.pred.sum(),flush=True)
        frames.append(u)
    tab=pd.concat(frames,ignore_index=True)
    assert not tab.duplicated(['id_recorte','sid']).any()
    assert tab.distmax.max()<=5 and (tab.h5>=tab.h0).all()
    tab.to_parquet(P/'segmentos.parquet',index=False,compression='zstd')
    return tab
def montar():
    grade=gpd.read_file(P/'grade.gpkg')
    a=grade[grade.motivo=='aceito'].copy().set_index('id_recorte')
    assert len(a)==a.index.nunique() and (a.pixels_validos==66564).all()
    meta=json.load(open(P/'origens.json'))
    gt=Grade(*meta['origem'])
    esp=validar_grade(grade,gt,gpd.read_file(P/'area_original.gpkg').geometry.iloc[0])
    pares=[]
    for r,s in combinations(NOMES,2):
        g,h=[shapely.box(*meta['imagens'][k]['rgb']['limites']) for k in [r,s]]
        pares.append(dict(a=r,b=s,intersecao_original_m2=g.intersection(h).area,intersecao_aceita_m2=a[a.regiao==r].geometry.union_all().intersection(a[a.regiao==s].geometry.union_all()).area))
    csv(pd.DataFrame(pares),'intersecoes')
    pts=pd.read_csv(P/'particoes.csv')
    x=a.geometry.centroid
    a['longitude'],a['latitude']=Transformer.from_crs(EPSG,4326,always_xy=True).transform(x.x.to_numpy(),x.y.to_numpy())
    a=a.join(pts.groupby('id_recorte').agg(referencias=('y','size'),arvores=('y','sum'),conjunto=('conjunto','first'),bloco=('bloco','first')))
    a[['referencias','arvores']]=a[['referencias','arvores']].fillna(0).astype(int)
    a['gramineas']=a.referencias-a.arvores
    a['conjunto']=a.conjunto.fillna('mapeamento')
    q=a[a.conjunto.isin(ROLES)].groupby('conjunto')[['segmentos','referencias','arvores','gramineas']].sum().reindex(ROLES)
    q.insert(0,'sub_regioes',a.groupby('conjunto').size().reindex(ROLES))
    q.insert(1,'percentual',q.sub_regioes/q.sub_regioes.sum()*100)
    q.loc['total']=q.sum()
    csv(q.reset_index(),'distribuicao_experimental')
    print(q)
    cfg=json.load(open(P/'selecao.json'))
    u=pd.read_parquet(P/'segmentos.parquet') if (P/'segmentos.parquet').exists() else inferir(a.reset_index(),cfg)
    cand=u[u.pred==1].copy()
    cand['maior_fora']=cand.h5>cand.restrito.fillna(-1)
    cand['recuperado']=(cand.h5>0)&(cand.h0.fillna(0)==0)
    cand['mesmo_maximo']=cand.duplicated(['mx','my'],False)&(cand.h5>0)
    cand['externo_positivo']=(cand.h5>0)&(~cand.interno)
    cand['novo_elegivel']=(cand.h5>=2)&(cand.h0.fillna(0)<2)
    cand['sem_no_segmento']=cand.restrito.isna()
    cand['neg_ndvi']=cand.mean_ndvi<=0
    cand['zero_sensor']=cand.h5==0
    cand['maximo_maior']=(cand.h5>cand.restrito)&(cand.h5>0)
    fields=['recuperado','mesmo_maximo','externo_positivo','novo_elegivel','sem_no_segmento','neg_ndvi','zero_sensor','maximo_maior']
    diag=cand.groupby('regiao')[fields].sum()
    diag.loc['total']=diag.sum()
    csv(diag.reset_index(),'diagnostico')
    print(diag.loc['total'].to_dict())
    # 'dist_ate3' é censurada. Sem vizinho até 3 m equivale à categoria mais distante.
    alt=[];redes=[]; auditoria=[]
    for key,b in [('total',cand)]+list(cand.groupby('regiao')):
        for t in ('h0','h1','h2','h3','h4','h5','restrito'):
            h=b[t]
            al=dict(regiao=key,metodo=t,candidatos=len(b),positivos=int((h>0).sum()),zero=int((h==0).sum()),ausentes=int(h.isna().sum()),sem_altura=int((h.fillna(0)==0).sum()),abaixo=int(((h>0)&(h<2)).sum()),porte1=int(((h>=2)&(h<=6)).sum()),porte2=int((h>6).sum()))
            assert al['abaixo']+al['porte1']+al['porte2']+al['sem_altura']==len(b)
            alt.append(al)
        for i in [1,2]:
            m=b[b.porte==i];inter=(m.rede==1).sum();lateral=(m.rede==2).sum()
            redes.append(dict(regiao=key,porte=i,total=len(m),intersecao=inter,lateral=lateral,proximos=inter+lateral,percentual=100*(inter+lateral)/len(m),distantes=len(m)-inter-lateral))
        counts=b.sit.value_counts()
        for kind in ['abaixo de 2','2 a 6','acima de 6','zero ambiguo','ausente']:
            n=int(counts.get(kind,0));auditoria.append(dict(regiao=key,categoria=kind,n=n,percentual=100*n/len(b)))
    ah=csv(pd.DataFrame(alt),'auditoria_chmv2');au=csv(pd.DataFrame(auditoria),'auditoria_candidatos')
    net=csv(pd.DataFrame(redes),'proximidade_rede')
    print(ah.head(7).to_string(index=False));print(net.head(2).to_string(index=False))
    classes=net[['regiao','porte','total']].copy()
    classes['percentual']=classes.total*100/classes.groupby('regiao').total.transform('sum')
    csv(classes,'classificacao_porte')
    labels=pts[['id_recorte','sid','y','conjunto','ref']].rename(columns={'y':'classe'})
    lig=labels.merge(u,on=['id_recorte','sid'],validate='1:1')
    assert len(lig)==len(labels)
    csv(lig,'conferencia_referencias')
    check=pd.read_csv(P/'previsoes_teste.csv')
    check=check[check.ndvi==cfg['ndvi']].merge(lig,on=['id_recorte','sid'])
    assert len(check)==76 and (check.pred_x==check.pred_y).all()
    pseudo=u.assign(faixa=np.select([u.h5==0,u.h5>=5],['zero ambíguo','ao menos 5 m'],default='intermediário ou ausente'))
    csv(pseudo.groupby(['regiao','faixa','pred']).size().rename('n').reset_index(),'auditoria_proxy')
    csv(lig.groupby(['conjunto','classe','pred','sit']).size().rename('n').reset_index(),'diagnostico_referencias')
    a=a.join(u.groupby('id_recorte').agg(candidatos=('pred','sum'),sem_sinal=('zero','sum'),proximos=('proximo','sum')))
    a=a.join(pd.crosstab(u.id_recorte,u.porte).rename(columns={0:'fora_porte',1:'porte1',2:'porte2'}))
    a.to_file(P/'recortes_aceitos.gpkg',index=True)
    csv(a.drop(columns='geometry').reset_index(),'recortes_aceitos')
    suma=csv(a.groupby('regiao').agg(aceitos=('segmentos','size'),segmentos=('segmentos','sum'),candidatos=('candidatos','sum'),zero=('sem_sinal','sum'),p1=('porte1','sum'),p2=('porte2','sum'),proximos=('proximos','sum')).reset_index(),'regioes')
    print(suma.to_string(index=False))
    aud=[]
    for reg,g in [('total',u)]+list(u.groupby('regiao')):
        aud.append(dict(regiao=reg,n=len(g),px=int(g.pixels.sum()),pequenos=int((g.pixels<=4).sum()),grandes=int((g.pixels>4000).sum()),mediana_px=float(g.pixels.median()),maximo=int(g.pixels.max()),nodata=int((g.validos==0).sum()),sem_cobertura=0,invalidos=int((g.validos<g.dentro).sum())))
    csv(pd.DataFrame(aud),'segmentacao')
    csv(pts.groupby(['conjunto','y'])[CAMPOS].agg(['mean','std','min','median','max']).reset_index(),'atributos_classes')
    pts.query("conjunto=='treinamento'")[CAMPOS].corr().to_csv(P/'correlacoes_treino.csv')
    tables=['distribuicao_experimental','regioes','auditoria_chmv2','proximidade_rede','comparacao_classificadores','metricas_validacao','metricas_teste','metricas_contraste','impacto_ndvi','classificacao_porte','diagnostico','metricas_campo','segmentacao','intersecoes','auditoria_candidatos']
    obj=dict(espacial=esp,particao=json.load(open(P/'particao.json')),selecao=cfg,**{t:pd.read_csv(P/(t+'.csv')).to_dict('records') for t in tables})
    salvar_json(P/'resultados_consolidados.json',obj)
if __name__=='__main__':montar()
