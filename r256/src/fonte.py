import pandas as pd,numpy as np,json,hashlib,geopandas as gp
from pathlib import Path
from sklearn.metrics import f1_score
P=Path('out');Path('cache').mkdir(exist_ok=True)
def read(f):return pd.read_csv(P/(f+'.csv'))
a=read('mapa');a.iloc[:,:28].to_csv('cache/meta.csv',index=False)
g=gp.read_file(P/'recorte/grade.gpkg');g.drop(columns='geometry').to_csv(P/'grade.csv',index=False)
v=read('previsoes').query("k=='ET'");rr=read('resultados')
def bs(t,cols,weight=False):
 rng=np.random.default_rng(8801);tot=np.zeros((1001,len(cols),4))
 for i,s in t.groupby('reg'):
  un,ind=np.unique(s.bloco,return_inverse=True);n=len(un);W=rng.multinomial(n,np.ones(n)/n,size=1000)
  for j,c in enumerate(cols):
   mat=np.zeros((n,4));np.add.at(mat,(ind,s.y.values*2+s[c].values),s.peso.values if weight else 1)
   tot[0,j]+=mat.sum(axis=0);tot[1:,j]+=W@mat
 vn,fp,fn,vp=tot.T
 with np.errstate(invalid='ignore',divide='ignore'):f=vp/(2*vp+fp+fn)+vn/(2*vn+fp+fn)
 f[(vp+fn==0)|(vn+fp==0)]=np.nan;return f
def ci(x):
 li,ls=np.nanpercentile(x[1:],[2.5,97.5]);return dict(valor=x[0],li=li,ls=ls,validos=np.isfinite(x[1:]).sum())
def groups(t):
 yield from t.groupby('reg');yield 'externas',t[t.reg!=0];yield 'geral',t
comp=[];regional=[];dist=[];tests={}
for e in ('E1','E2'):
 q=v[v.exp==e];t=q[(q.regime=='ampliado')&(q.ndvi==1)].copy().set_index('id')
 for (k,j),u in q.groupby(['regime','ndvi']):t[k+str(j)]=u.set_index('id').pred
 tests[e]=t
 for j in (0,1):
  x=read(e+'_recortes_'+str(j))
  for gr,u in groups(x[x.em_teste]):
   for met in ('f1','acuracia','auc','auc_pr','bal'):
    w=u[met].dropna();dist.append(dict(exp=e,grupo=gr,ndvi=j,metrica=met,teste=len(u),com_ref=(u.n>0).sum(),duas=u.f1.count(),n=len(w),media=w.mean(),dp=w.std(),q25=w.quantile(.25),mediana=w.median(),q75=w.quantile(.75),minimo=w.min(),maximo=w.max()))
 for gr,u in list(groups(t))+[('humanas',t[t.fonte=='pesquisador'])]:
  r=rr[(rr.exp==e)&(rr.k=='ET')&(rr.regime=='ampliado')&(rr.grupo==str(gr))].sort_values('ndvi')
  f0,f1,o,s=bs(u,['ampliado0','ampliado1','originais1','semi1'])
  assert np.allclose([f0[0],f1[0]],r.f1)
  for k,x,y in [('NDVI',f1,f0),('expansao',f1,o),('semi',s,f1)]:
   comp.append(dict(exp=e,grupo=gr,tipo=k,n=len(u),A=x[0],B=y[0],**ci(100*(x-y))))
  if gr=='externas':
   w0,w1=bs(u,['ampliado0','ampliado1'],True);comp.append(dict(exp=e,grupo=gr,tipo='ponderado',n=len(u),A=w1[0],B=w0[0],**ci(100*(w1-w0))))
  y=r.iloc[1]
  regional.append(dict(exp=e,grupo=gr,n=len(u),recortes=u.tile.nunique(),A=u.y.sum(),G=len(u)-u.y.sum(),sem=f0[0],com=f1[0],delta=(f1[0]-f0[0])*100,auc=y.auc,acu=y.acuracia,**ci(f1)))
t=tests['E1'].join(tests['E2'][['ampliado0','ampliado1']],rsuffix='_e2',how='inner')
assert len(t)==448 and (t.E1=='E').all()
for gr,u in groups(t):
 for j in ('0','1'):
  x,y=bs(u,['ampliado'+j,'ampliado'+j+'_e2'])
  comp.append(dict(exp='comum',grupo=gr,tipo=j,n=len(u),A=x[0],B=y[0],**ci(100*(x-y))))
rs=[]
for i,u in a.groupby('reg'):
 b=g[g.regiao==u.regiao.iloc[0]];rs.append(dict(reg=i,grade=len(b),validos=len(u),excluidos=len(b)-len(u),**{k:(u.E1==k).sum() for k in 'TVEB'},**{k:u[k].sum() for k in ['segmentos','candidatos','n_0','n_1','n_2','m2_0','m2_1','m2_2','incerto','proximos']}))
for k,x in [('regioes',rs),('contrastes',comp),('regional',regional),('distribuicao',dist)]:pd.DataFrame(x).to_csv(P/(k+'.csv'),index=False)
z=read('aprendizado');z.groupby(['exp','ndvi','fracao']).f1.agg(['mean','median','std','min','max']).to_csv(P/'curva.csv')
h=[]
for t in ['treinamento','validacao','teste']:
 x=pd.read_csv('prev/out/referencias_'+t+'.csv');y=pd.read_csv('prev/out/recortes_aceitos.csv');y=y[y.conjunto==t]
 assert x.id_seg.is_unique and set(x.id_recorte)==set(y.id_recorte)
 h.append(dict(uso=t,rec=len(y),segmentos=y.segmentos.sum(),n=len(x),A=x.y.sum(),G=len(x)-x.y.sum(),blocos=x.bloco.nunique()))
pd.DataFrame(h).to_csv(P/'historico.csv',index=False)
pub='regioes historico conjuntos validacao resultados regional contrastes distribuicao curva rede_resultados raios metricas_campo limiares'.split()
F=dict(versao='R256 • estudo em revisão',titulo='Identificação de Árvores Urbanas e Análise Exploratória de Porte e Proximidade com a Rede Elétrica',espaco=json.load(open(P/'auditoria_espacial.json')),tabelas={k:json.loads(read(k).to_json(orient='records',double_precision=13)) for k in pub},sha256={k:hashlib.sha256((P/(k+'.csv')).read_bytes()).hexdigest() for k in pub})
json.dump(F,open(P/'fonte.json','w'),ensure_ascii=False,indent=1)
print(pd.DataFrame(regional).iloc[-3:].round(4))
