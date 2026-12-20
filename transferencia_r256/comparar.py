"""Análise complementar de transferência R256. Só requer atributos arquivados."""
import os
for key in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:
    os.environ[key]='1'
import json, sys, hashlib, time
from pathlib import Path
import numpy as np
import pandas as pd
import shapely as sh
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, f1_score
from familias import build, alg, nome, prediction

P=Path(os.environ.get('R256','base/out'))
D=Path(__file__).resolve().parent
O=D/'resultados'
O.mkdir(exist_ok=True)
C=D/'cache'
C.mkdir(exist_ok=True)
def read(name):
    return pd.read_csv(P/(name+'.csv'),low_memory=False)
def save(a,name):
    pd.DataFrame(a).to_csv(O/(name+'.csv'),index=False)
def sec():
    return time.perf_counter()
def dump(v,name):
    (O/(name+'.json')).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def run():
    files=['segmentos.parquet']+[f+'.csv' for f in ('mapa','rotulos','rastreio','previsoes','validacao','resultados','metricas_campo')]
    dump({f:hashlib.file_digest(open(P/f,'rb'),'sha256').hexdigest() for f in files},'entradas')
    m=read('mapa')
    assert (m.groupby('reg').size()==[675,816,2686,1521]).all()
    assert (m.epsg==31982).all() and m.hash_pixels.is_unique
    rect=sh.box(m.x_min,m.y_min,m.x_max,m.y_max)
    assert np.allclose(sh.area(rect),16384)
    assert abs(sh.union_all(rect).area-93356032)<.001
    sets={k:sh.union_all(rect[m.E2==k]) for k in 'TVEX'}
    dist={a+b:sh.distance(sets[a],sets[b]) for i,a in enumerate('TVEX') for b in 'TVEX'[i+1:]}
    assert min(dist.values())>25
    dump(dist,'separacao_m')
    d=pd.read_parquet(P/'segmentos.parquet')
    assert (d.tile*10000+d.sid==d.id).all() and d.id.is_unique
    assert d.groupby('tile').pixels.sum().eq(256**2).all()
    assert d.tile.map(m.set_index('tile').E2).eq(d.E2).all()
    # Referência comum, inclusive os casos que a máscara histórica perdeu.
    r=read('rastreio').query('status in ["referencia","mascara"]').copy()
    r['id']=(r.tile*10000+r.sid).astype(int)
    rgb=read('rotulos').query('fonte=="IA_RGB" and uso2!="reserva"')
    refs=pd.concat([r,rgb])[['id','y','fonte']]
    z=d[['id','tile','reg','sid','bloco','E2','brilho','bordas','ndvi','nir_g','exg']].merge(refs,validate='1:1')
    assert len(z)==len(refs)==1091 and z.groupby('bloco').E2.nunique().max()==1
    assert z.query('E2 in ["T","V"]').reg.eq(0).all()
    assert z.groupby('E2').size().to_dict()==dict(T=370,V=86,E=192,X=443)
    z.y=z.y.astype(int)
    human=z.query('fonte=="pesquisador" and E2=="T"')
    q1,q=human.ndvi.quantile([.01,.025])
    assert len(human)==316 and abs(q-.29039990275872274)<1e-10
    def regra(a,t):
        return (a.ndvi>=t)&(a.nir_g>=.8)&(a.exg>=.5)
    start=sec()
    d['A']=regra(d,q)
    ta=sec()-start
    assert d.A.eq(d.candidato).all()
    # Apenas dados de T na padronização, seleção de K e interpretação dos grupos.
    start=sec()
    feats=['R','G','B','N','textura']
    tr=d.E2.eq('T')
    assert tr.sum()==81192 and d.loc[tr,'reg'].eq(0).all()
    scale=StandardScaler().fit(d.loc[tr,feats].to_numpy(float))
    X=scale.transform(d.loc[tr,feats].to_numpy(float))
    idx=np.random.default_rng(42).choice(len(X),3000,replace=False)
    models={}
    stats=[]
    for k in (6,4,8):
        ini=sec()
        km=KMeans(n_clusters=k,random_state=42,n_init=10,algorithm='lloyd').fit(X)
        fit=sec()-ini
        models[k]=km
        stats.append(dict(k=k,silhueta=silhouette_score(X[idx],km.labels_[idx]),inercia=km.inertia_,ajuste_s=fit))
    save(stats,'escolha_k')
    k=max(stats,key=lambda x:x['silhueta'])['k']
    km=models[k]
    cl=np.empty(len(d),dtype=np.int16)
    for start_i in range(0,len(d),50000):
        x=d.iloc[start_i:start_i+50000][feats].to_numpy(float)
        cl[start_i:start_i+len(x)]=km.predict(scale.transform(x))
    assert np.array_equal(cl[tr],km.labels_)
    d['grupo']=cl+1
    gs=d[tr].groupby('grupo')[['ndvi','exg','nir_g','brilho']].median()
    gs['n']=d[tr].groupby('grupo').size()
    gs['verde']=regra(gs,q)
    save(gs.reset_index(),'grupos')
    d['B']=d.grupo.map(gs.verde)
    tb=sec()-start
    start=sec()
    # Confirmação individual em todos os grupos. Naqueles com suporte espectral
    # admite-se NDVI até o percentil 1, mantendo as duas condições de cor.
    d['C']=d.A | (d.B & regra(d,q1))
    tc=sec()-start
    assert (d.C|~d.A).all()
    dump(dict(atributos=feats,media=scale.mean_.tolist(),escala=scale.scale_.tolist(),
              centroides_z=km.cluster_centers_.tolist(),k=k,seed=42,n_init=10,p01=q1,p025=q,
              criterios='Medianas de treino. NDVI >= p025, fração ExG+ >= 0,50 e NIR>G >= 0,80. C reduz o corte NDVI a p01 apenas em grupo verde.'),'ajuste')
    dump(dict(A_s=ta,B_com_busca_s=tb,incremento_C_s=tc,C_com_busca_s=tb+tc+ta),'custo_selecao')
    z=z.merge(d[['id','A','B','C','grupo']],validate='1:1')
    z=z.rename(columns={'E2':'uso'})
    save(d.groupby('reg').agg(segmentos=('id','size'),A=('A','sum'),B=('B','sum'),C=('C','sum')).reset_index(),'candidatos')
    save(z[['id','reg','tile','sid','fonte','uso','y','A','B','C','grupo']],'referencias')
    ret=[]
    for tag,df in [('todas',z),('manuais',z[z.fonte=='pesquisador'])]+[(str(i)+u,g) for (i,u),g in z.groupby(['reg','uso'])]:
        for a in 'ABC':
            for y in (0,1):
                h=df[df.y==y]
                ret.append(dict(base=tag,filtro=a,classe=y,n=len(h),mantidas=h[a].sum(),perdidas=(~h[a]).sum(),retencao=h[a].mean()))
    save(ret,'retencao')
    print(pd.DataFrame(stats),gs,pd.DataFrame(ret).head(12),sep='\n',flush=True)
    avaliar(d,z)

def medidas(y,p):
    y=np.asarray(y)
    p=np.asarray(p)
    assert np.isin(p,[-1,0,1]).all()
    tn,fp,rg,fn,tp,ra=[int(((y==i)&(p==j)).sum()) for i in (0,1) for j in (0,1,-1)]
    return metricas(tn,fp,rg,fn,tp,ra)
def metricas(tn,fp,rg,fn,tp,ra):
    n=tn+fp+rg+fn+tp+ra
    a=2*tp/max(1,2*tp+fp+fn+ra)
    g=2*tn/max(1,2*tn+fp+fn+rg)
    return dict(n=n,vn=tn,fp=fp,rejeita_G=rg,fn=fn,vp=tp,rejeita_A=ra,acuracia=(tn+tp)/n,
                precisao=tp/max(1,tp+fp),revocacao=tp/max(1,tp+fn+ra),F1_arvore=a,F1_graminea=g,F1_macro=(a+g)/2)
def pares(y,p):
    ok=p>=0
    return [('fluxo',medidas(y,p)),('condicional',medidas(y[ok],p[ok]))]

def avaliar(d,z):
    val=read('validacao').query("exp=='E2' and regime=='ampliado'")
    assert len(val)==16
    save(val[['k','ndvi','modelo','params']],'parametros_fixos')
    val_res=[]
    modelos={}
    custos=[]
    def X(h,j):
        return h[['brilho','bordas','ndvi'][:2+j]].values
    v=z[z.uso=='V']
    t=z[z.uso=='T']
    assert v.A.all()
    for a in 'ABC':
        train=t[t[a]]
        for h in val.itertuples():
            j,k=h.ndvi,h.k
            tag=dict(filtro=a,k=k,modelo=nome[k],ndvi=j,treino=len(train))
            if a=='A':
                res=metricas(h.vn,h.fp,0,h.fn,h.vp,0)
                assert np.isclose(res['F1_macro'],h.f1)
                casos=[('fluxo',res),('condicional',res)]
                custos.append(dict(**tag,origem='arquivo',fit_s=h.fit_s,inferencia_V_s=h.infer_s))
            else:
                ini=sec()
                mdl=build(k,json.loads(h.params)).fit(X(train,j),train.y)
                mid=sec()
                modelos[a,k,j]=mdl
                pred=np.full(len(v),-1)
                pred[v[a]]=prediction(mdl,X(v[v[a]],j))[0]
                fim=sec()
                custos.append(dict(**tag,origem='novo',fit_s=mid-ini,inferencia_V_s=fim-mid))
                casos=pares(v.y.to_numpy(),pred)
            for modo,met in casos:
                val_res.append(dict(**tag,modo=modo,**met))
    save(custos,'custo_modelos')
    save(val_res,'validacao')
    rank=pd.DataFrame(val_res).query('modo=="fluxo"').groupby(['filtro','k'],sort=False).F1_macro.agg(['mean','min']).reset_index()
    rank=rank.sort_values(['mean','min'],ascending=False,kind='stable')
    save(rank,'ranking_validacao')
    a0,k0=rank.iloc[0][['filtro','k']]
    dump(dict(filtro=a0,modelo=k0,ndvi_mapa=1,regra='Maior média do F1 macro em V nas duas variantes do fluxo. Desempate pelo mínimo, ordem A/B/C e ordem original das famílias.'),'decisao')
    print(rank.head(6),flush=True)
    # As previsões de teste só são consultadas após a decisão.
    antigo=read('previsoes').query("exp=='E2' and regime=='ampliado'")
    w=z[z.uso.isin(['E','X'])].copy()
    teste=[]
    preds=[]
    for a in 'ABC':
        for h in val.itertuples():
            k,j=h.k,h.ndvi
            s=w[w[a]]
            pred=np.full(len(w),-1)
            if a=='A':
                arq=antigo[(antigo.k==k)&(antigo.ndvi==j)].set_index('id').loc[s.id]
                assert np.array_equal(arq.y,s.y)
                pred[w[a]]=arq.pred.to_numpy()
            else:
                pred[w[a]]=prediction(modelos[a,k,j],X(s,j))[0]
            w['pred']=pred
            tag=dict(filtro=a,k=k,modelo=nome[k],ndvi=j)
            preds.append(w[['id','reg','uso','y','fonte','pred']].assign(**tag))
            for base,g in [(str(i),u) for i,u in w.groupby('reg')]+[('externas',w[w.uso=='X']),('manuais',w[w.fonte=='pesquisador']),('todos',w)]:
                for modo,met in pares(g.y.to_numpy(),g.pred.to_numpy()):
                    teste.append(dict(**tag,base=base,modo=modo,**met))
    save(pd.concat(preds),'previsoes')
    save(teste,'teste')
    chk=pd.DataFrame(teste).query("filtro=='A' and modo=='condicional'").replace({'base':{'todos':'geral','manuais':'humanas'}})
    old=read('resultados').query("exp=='E2' and regime=='ampliado'")
    r=chk.merge(old,left_on=['k','ndvi','base'],right_on=['k','ndvi','grupo'],validate='1:1')
    assert len(r)==112 and np.allclose(r.F1_macro,r.f1)
    # Mapa selecionado e demonstração C (cada um com sua família vencedora em V).
    for a in sorted(set([a0,'C'])):
        k=rank[rank.filtro==a].iloc[0].k
        if a=='A':
            assert k=='ET'
            d['pred_A']=d.classe.astype('int8')
        else:
            r=np.zeros(len(d),dtype='int8')
            for start in range(0,len(d),50000):
                u=d.iloc[start:start+50000]
                ok=u[u[a]]
                if len(ok):
                    r[ok.index]=1+modelos[a,k,1].predict(X(ok,1)).astype(int)
            d['pred_'+a]=r
    d['final']=d['pred_'+a0]
    d['cat']=np.select([d.final!=2,d.h5<=0,d.dist_ate3>3,d.h5<=6,d.dist_ate3==0],[0,5,4,3,1],default=2)
    d[['id','grupo','A','B','C','pred_C','final','cat']].to_parquet(C/'ids.parquet',index=False)
    net=[]
    for reg,q in list(d.groupby('reg'))+[('total',d)]:
        h=q[q.final==2]
        tall=h.h5>6
        cross=h.dist_ate3==0
        lat=h.dist_ate3.between(0,3,inclusive='right')
        pri=tall&(cross|lat)
        assert (h.cat.isin([1,2])==pri).all()
        net.append(dict(reg=reg,segmentos=len(q),candidatos=q[a0].sum(),graminea=(q.final==1).sum(),arboreos=len(h),
             sem_altura=(h.h5<=0).sum(),ate6=((h.h5>0)&~tall).sum(),altos=tall.sum(),intersecao=cross.sum(),lateral=lat.sum(),
             longe=(~cross&~lat).sum(),alta_intersecao=(tall&cross).sum(),alta_lateral=(tall&lat).sum(),
             ate6_perto=(h.cat==3).sum(),prioritarios=pri.sum(),pct_altos=100*pri.sum()/tall.sum(),pct_arboreos=100*pri.mean()))
    save(net,'rede')
    print(pd.DataFrame(net).to_string(index=False))
if __name__=='__main__':
    run()
