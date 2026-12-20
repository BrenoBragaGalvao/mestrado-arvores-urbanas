"""Verificação independente das tabelas e dos mapas da defesa. Sem ajuste de modelos."""
from comparar import P,O,C,read,dump
import pandas as pd,numpy as np
from sklearn.metrics import precision_recall_fscore_support
from sklearn.metrics import accuracy_score
import hashlib,json
def saved(s):return pd.read_csv(O/(s+'.csv'))
for f,expected in json.loads((O/'entradas.json').read_text()).items():
    with (P/f).open('rb') as file:
        assert hashlib.file_digest(file,'sha256').hexdigest()==expected
refs=saved('referencias')
assert refs.id.is_unique and refs.loc[refs.A,'id'].size==1079
assert np.array_equal(refs.A,refs.C)
assert set(read('rotulos').query("uso2!='reserva'").id)==set(refs[refs.A].id)
assert refs[refs.uso.isin(['T','V'])].reg.eq(0).all()
assert refs[refs.reg!=0].fonte.eq('IA_RGB').all()
assert refs.groupby('tile').uso.nunique().max()==1
raw=saved('previsoes')
t=saved('teste')
assert len(raw)==635*48 and len(t)==672
assert len(saved('validacao'))==96
def select(g,b):
    if b=='manuais':return g[g.fonte=='pesquisador']
    if b=='externas':return g[g.uso=='X']
    if b=='todos':return g
    return g[g.reg==int(b)]
refs=refs.set_index('id')
for (f,k,j),g in raw.groupby(['filtro','k','ndvi']):
    assert g.id.is_unique and set(g.id)==set(refs[refs.uso.isin(['E','X'])].index)
    assert np.array_equal(g.pred>=0,refs.loc[g.id,f])
    assert np.array_equal(g.y,refs.loc[g.id,'y'])
    for a in t.query('filtro==@f and k==@k and ndvi==@j').itertuples():
        h=select(g,a.base)
        if a.modo=='condicional':h=h[h.pred>=0]
        p,r,s,_=precision_recall_fscore_support(h.y,h.pred,labels=[0,1],zero_division=0)
        assert len(h)==a.n
        np.testing.assert_allclose([a.acuracia,a.precisao,a.revocacao,a.F1_arvore,a.F1_graminea,a.F1_macro],
            [accuracy_score(h.y,h.pred),p[1],r[1],s[1],s[0],s.mean()],atol=1.e-13)
v=saved('validacao').query("modo=='fluxo'").groupby(['filtro','k']).F1_macro.mean()
assert v.loc['A','ET']==v.loc['C','ET']==v.max()
data=pd.read_parquet(P/'segmentos.parquet',columns='id classe tile sid reg h5 dist_ate3 E2 ndvi nir_g exg R G B N textura'.split())
z=data.merge(pd.read_parquet(C/'ids.parquet').rename(columns={'B':'filtro_B'}),on='id',validate='1:1')
s=json.loads((O/'ajuste.json').read_text())
centers=np.array(s['centroides_z'])
tr=z[z.E2=='T']
x=tr[s['atributos']].to_numpy(float)
np.testing.assert_allclose(x.mean(axis=0),s['media'])
np.testing.assert_allclose(x.std(axis=0),s['escala'])
for start in range(0,len(z),50000):
    h=z.iloc[start:start+50000]
    x=(h[s['atributos']].to_numpy(float)-s['media'])/s['escala']
    assert np.array_equal(((x[:,None,:]-centers)**2).sum(axis=2).argmin(axis=1)+1,h.grupo)
med=tr.groupby('grupo')[['ndvi','exg','nir_g']].median()
assert med.index[(med.ndvi>=s['p025'])&(med.exg>=.5)&(med.nir_g>=.8)].tolist()==[3]
assert z.filtro_B.eq(z.grupo==3).all()
assert z.C.eq((z.ndvi>=np.where(z.filtro_B,s['p01'],s['p025']))&(z.exg>=.5)&(z.nir_g>=.8)).all()
assert z.final.eq(z.classe).all() and (z.C&~z.A).sum()==56
assert np.array_equal(z.loc[z.A,'pred_C'],z.loc[z.A,'classe'])
tot=saved('rede').iloc[-1]
h=z[z.final==2]
assert len(h)==643402 and (h.h5<=0).sum()==146249 and (h.h5>6).sum()==372115
assert ((h.h5>=2)&(h.dist_ate3<=3)).sum()==19116
assert ((h.h5>6)&(h.dist_ate3<=3)).sum()==tot.prioritarios==10613
for a in saved('rede').iloc[:-1].itertuples():
    q=h[h.reg==int(a.reg)]
    assert len(q)==a.arboreos==a.intersecao+a.lateral+a.longe
    assert ((q.h5>6)&(q.dist_ate3==0)).sum()==a.alta_intersecao
    assert ((q.h5>6)&(q.dist_ate3>0)&(q.dist_ate3<=3)).sum()==a.alta_lateral
for r in saved('destaques').itertuples():
    o=h[(h.tile==r.tile)&(h.sid==r.sid)].iloc[0]
    assert o.h5==r.altura_m and o['cat']==r.cat
    assert (r.d_m>3 and np.isinf(o.dist_ate3)) or np.isclose(r.d_m,o.dist_ate3)
for r in read('metricas_campo').itertuples():
    b=read('campo')
    e=b[r.metodo]-b.manual_informado_m
    np.testing.assert_allclose([r.mae,r.rmse,r.vies],[e.abs().mean(),(e**2).mean()**.5,e.mean()])
dump(dict(recortes=5698,segmentos=len(z),rotulos_comuns=len(refs),rotulos_finais=int(refs.A.sum()),previsoes_verificadas=len(raw),
          avaliacoes_teste=len(t),ajustes_area1=True,grupo_selecionado=3,destaques=8,prioritarios=10613,resultado='OK'),'auditoria')
print('Conferência concluída. Todas as verificações passaram.')
