from familias import *
from sklearn.metrics import auc,precision_recall_curve,average_precision_score,accuracy_score
from sklearn.model_selection import GroupKFold
import pandas as pd,json,hashlib
from pathlib import Path
P=Path('out');(P/'modelos').mkdir(exist_ok=True)
a=pd.read_csv(P/'mapa.csv');d=pd.read_parquet(P/'segmentos.parquet',columns='tile sid id brilho bordas ndvi E1 E2 reg bloco candidato E10 E11 E20 E21'.split())
p=pd.read_csv(P/'rastreio.csv').query("status=='referencia'").copy()
p['id']=(p.tile*10000+p.sid).astype(int);p['fase']='originais';p['peso']=1
l=pd.read_csv(P/'leitura_visual.csv');b=d.merge(pd.concat([p,l[l.y.notna()]])[['id','y','fase','fonte','peso']],validate='1:1')
b.y=b.y.astype(int);b['uso1']=np.where(b.fase=='externa','reserva',b.E1);b['uso2']=np.where((b.reg!=0)&(b.fase=='ampliacao'),'reserva',b.E2)
b.to_csv(P/'rotulos.csv',index=False)
def X(g,j):return g[['brilho','bordas','ndvi'][:2+j]].values
def met(b,p,s):
 v=metric(b.y.values,p,s);u,w,_=precision_recall_curve(b.y,s)
 return dict(**v,ap=average_precision_score(b.y,s),auc_pr=auc(w,u),f1w=f1_score(b.y,p,average='weighted'),prec_g=v['vn']/max(1,v['vn']+v['fn']))
def semi(t,e):
 u=d[d.candidato&(d[e]=='T')&~d.id.isin(set(b.id)|set(l.id))].pipe(lambda ss:ss.sample(min(50000,len(ss)),random_state=2026)).copy()
 q=np.zeros((len(t),2))
 for i,k in enumerate(['LR','ET']):
  for h,z in GroupKFold(5).split(t,groups=t.bloco):
   m=build(k,antes[k]).fit(X(t.iloc[h],1),t.y.iloc[h]);q[z,i]=prediction(m,X(t.iloc[z],1))[1]
  u[k]=prediction(build(k,antes[k]).fit(X(t,1),t.y),X(u,1))[1]
 u['duvida']=abs(u.ET-.5);u['discordancia']=abs(u.ET-u.LR)
 at=[]
 for _,v in u.groupby('reg'):
  for mot,x in [('incerteza',v.nsmallest(6,'duvida')),('discordancia',v.nlargest(6,'discordancia')),('confianca',v.nlargest(6,'duvida')),('graminea',v.nsmallest(6,'ET'))]:at.append(x.assign(motivo=mot))
 pd.concat(at).drop_duplicates('id').to_csv(P/f'ativos_{e}.csv',index=False)
 r=[]
 for y in (0,1):
  vv=u[['LR','ET']].values;z=np.min(q if y else 1-q,axis=1);s=np.min(vv if y else 1-vv,axis=1)
  for h in [.95,.9,.85,.8,.75,.7,.65,.6,.55,.5]:
   a1=z>=h;prec=(t.y.values[a1]==y).mean() if a1.any() else 0
   limites.append([e,y,h,a1.sum(),prec,(s>=h).sum()])
   if a1.sum()>=10 and prec>=.8:
    r.append(u[s>=h].assign(y=y,fonte='pseudo',limiar=h,confianca=s[s>=h],confirmado=False));break
 n=min(len(t)//4,*map(len,r));z=pd.concat([v.sample(n,random_state=42) for v in r])
 assert z.id.is_unique and (z[e]=='T').all()
 z.to_csv(P/f'pseudo_{e}.csv',index=False);return z
busca=[];vld=[];limites=[];curva=[];cong={};escolhas={};sets=[]
for e,col in [('E2','uso2'),('E1','uso1')]:
 t=b[b[col]=='T'];v=b[b[col]=='V'];test=b[b[col].isin(['E','X'])]
 assert not set(t.bloco)&set(v.bloco) and not set(test.bloco)&(set(t.bloco)|set(v.bloco))
 if e=='E2':assert not t.reg.any() and not v.reg.any()
 rank={}
 for k in alg:
  pars=[antes[k]]+([] if k=='Dummy' else list(ParameterSampler(grids[k],n_iter=6,random_state=2026)))
  scores=[]
  for i,h in enumerate(pars):
   sub=[]
   for j in [0,1]:
    o=time.monotonic();m=build(k,h).fit(X(t,j),t.y);o1=time.monotonic();p1,s=prediction(m,X(v,j));o2=time.monotonic()
    res=met(v,p1,s);sub.append(res['f1'])
    busca.append(dict(exp=e,k=k,ndvi=j,config=i,modelo=nome[k],h=json.dumps(h),fit_s=o1-o,infer_s=o2-o1,**res))
   scores.append((np.mean(sub),min(sub),-i))
  x,y,z=max(scores);rank[k]=(x,y,z,pars[-z])
 pk=max(rank,key=lambda k:rank[k][:2]);assert pk=='ET'
 escolhas[e]=pk;z=semi(t,e);print(e,pk,len(z),rank[pk],flush=True)
 for (i,g),vs in a.groupby(['reg',e]):
  y=b[(b.reg==i)&(b[col]==g)];ps=z[z.tile.isin(vs.tile)];ori=y[y.fonte=='pesquisador'];ia=y[y.fonte=='IA_RGB']
  sets.append(dict(exp=e,reg=i,uso=g,tiles=len(vs),segmentos=vs.segmentos.sum(),candidatos=vs.candidatos.sum(),pontos=pd.read_csv(P/'rastreio.csv').tile.isin(vs.tile).sum(),originais=len(ori),origA=ori.y.sum(),origG=len(ori)-ori.y.sum(),ia=len(ia),iaA=ia.y.sum(),iaG=len(ia)-ia.y.sum(),novas_humanas=0,n=len(y),A=y.y.sum(),G=len(y)-y.y.sum(),pseudo=len(ps),pseudoA=ps.y.sum(),pseudoG=len(ps)-ps.y.sum(),rec_ref=y.tile.nunique(),rec_orig=ori.tile.nunique(),blocos=vs.bloco.nunique(),bl_ref=y.bloco.nunique(),sem_rotulo=vs.segmentos.sum()-len(y)))
 for k in alg:
  for j in [0,1]:
   h=rank[k][-1]
   for reg,tt in [('ampliado',t)]+([('originais',t[t.fonte=='pesquisador']),('semi',pd.concat([t,z]))] if k==pk else []):
    o=time.monotonic();m=build(k,h).fit(X(tt,j),tt.y);o1=time.monotonic();pr,s=prediction(m,X(v,j));o2=time.monotonic()
    f=P/'modelos'/f'{e}_{k}_{j}_{reg}.joblib';joblib.dump(m,f,compress=3)
    tag=dict(exp=e,k=k,ndvi=j,regime=reg,modelo=nome[k],treino=len(tt),params=json.dumps(h))
    vld.append(dict(**tag,**met(v,pr,s),fit_s=o1-o,infer_s=o2-o1))
    cong[str(f)]=dict(**tag,sha256=hashlib.sha256(f.read_bytes()).hexdigest())
 for j in [0,1]:
  for seed in range(5):
   bl=np.random.default_rng(seed).permutation(t.bloco.unique())
   for frac in [.25,.5,.75,1]:
    u=t[t.bloco.isin(bl[:int(len(bl)*frac)])];m=build(pk,rank[pk][-1]).fit(X(u,j),u.y);pr,s=prediction(m,X(v,j));curva.append(dict(exp=e,ndvi=j,seed=seed,fracao=frac,nt=len(u),**met(v,pr,s)))
for filename,r in [('busca',busca),('validacao',vld),('aprendizado',curva),('conjuntos',sets)]:pd.DataFrame(r).to_csv(P/(filename+'.csv'),index=False)
pd.DataFrame(limites,columns=['exp','y','limiar','n','precisao','pool']).to_csv(P/'limiares.csv',index=False)
json.dump(dict(escolhas=escolhas,modelos=cong),open(P/'congelamento.json','w'),indent=1)
res=[];pred=[];curvas=[]
for file,r in cong.items():
 e=r['exp'];j=r['ndvi'];k=r['k'];reg=r['regime']
 q=b[b['uso'+e[-1]].isin(['E','X'])].copy()
 m=joblib.load(file);t0=time.monotonic();q['pred'],q['score']=prediction(m,X(q,j));dt=time.monotonic()-t0
 if k=='ET' and reg=='ampliado':assert np.allclose(q.score,q[e+str(j)])
 tags=dict(exp=e,ndvi=j,k=k,regime=reg)
 pred.append(q.assign(**tags))
 for gr,v in list(q.groupby('reg'))+[('externas',q[q.reg!=0]),('geral',q),('humanas',q[q.fonte=='pesquisador'])]:
  res.append(dict(**tags,grupo=gr,seg_teste=dt,blocos=v.bloco.nunique(),recortes=v.tile.nunique(),**met(v,v.pred.values,v.score.values)))
  if k=='ET' and reg=='ampliado':
   for tipo,(u,w,z) in [('ROC',roc_curve(v.y,v.score)),('PR',precision_recall_curve(v.y,v.score))]:
    if tipo=='PR':u,w,z=w,u,np.r_[z,np.nan]
    curvas.append(pd.DataFrame(dict(**tags,grupo=gr,tipo=tipo,x=u,y=w,limiar=z)))
pd.DataFrame(res).to_csv(P/'resultados.csv',index=False)
pd.concat(pred).to_csv(P/'previsoes.csv',index=False);pd.concat(curvas).to_csv(P/'curvas.csv',index=False)
print('Conferido contra a rodada salva')
