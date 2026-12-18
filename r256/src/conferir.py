"""Verificação independente da execução R256 salva, antes de qualquer novo ajuste.
Use --lotes para reler os pixels RGB, multiespectrais e os segmentos nos sete ZIPs.
"""
from pathlib import Path
import sys,hashlib,zipfile,functools,json,itertools
import pandas as pd,numpy as np,shapely
from sklearn.metrics import f1_score,roc_auc_score
P=Path("out")
def csv(n):return pd.read_csv(P/(n+".csv"))
a=csv("mapa");g=csv('grade');r=csv('rastreio');s=csv('rotulos')
assert len(a)==a.hash_pixels.nunique()==a.tile.nunique()==a.id_recorte.nunique()==5698
assert len(g)==8867 and set(g[g.motivo=="aceito"].id_recorte)==set(a.id_recorte)
assert (a.epsg==31982).all() and (a.resolucao_m==.5).all() and (a.pixels_lado==256).all()
assert (a.area_valida_m2==16384).all() and not a.area_sobreposta_m2.any()
assert a[a.reg!=0].distancia_area1_m.min()>25
b=shapely.box(a.x_min.values,a.y_min.values,a.x_max.values,a.y_max.values)
assert np.allclose(shapely.area(b),16384) and abs(shapely.union_all(b).area-93356032)<.001
for i,(u,l,h,order) in enumerate([('linha',19,23,'TVE'),('coluna',12,24,'EVT'),('linha',494,530,'VTE'),('coluna',11,18,'VET')]):
 v=a[a.reg==i];x=v[u]
 split=np.select([x<l,(x>l)&(x<h),x>h],list(order),default='B')
 assert np.all(v.E1==split) and np.all(v.E2==(split if i==0 else 'X'))
assert np.array_equal(a.comum,a.E1=='E')
for col in ['E1','E2']:
 zz={k:shapely.union_all(b[a[col]==k]) for k in ('TVEX' if col=='E2' else 'TVE')}
 for x,y in itertools.combinations(zz,2):
  assert zz[x].distance(zz[y])>=127.99999
assert len(r)==510 and (r.status=='referencia').sum()==468
assert s.id.is_unique and len(s[s.fonte=='pesquisador'])==468
assert not len(s.query("reg>0 and uso2 in ['T','V']"))
d=pd.read_parquet(P/'segmentos.parquet')
assert d.id.is_unique and len(d)==1179357 and (d.sid+10000*d.tile==d.id).all()
assert d.groupby('tile').pixels.sum().eq(65536).all()
assert set(s.id)<=set(d[d.candidato].id)
assert (d.candidato==((d.ndvi>=.29039990275872274)&(d.nir_g>=.8)&(d.exg>=.5))).all()
assert np.array_equal(d.classe,np.where(d.candidato,1+(d.E21>.5).astype(int),0))
assert (d.incerto==(d.candidato&d.E21.between(.4,.6))).all()
assert np.array_equal(d.porte,np.select([d.classe!=2,d.h5>6,d.h5>=2,d.h5>0],[0,2,1,3],default=4))
z=d[d.porte.isin([1,2])]; assert len(z)==481888 and (z.dist_ate3<=3).sum()==19116
assert (z.dist_ate3==0).sum()==12265 and (z.rede>0).sum()==19116
v=csv("previsoes");mm=csv('resultados')
for exp in ['E1','E2']:
 ps=csv('pseudo_'+exp);assert set(ps.id)<=set(d[d[exp]=='T'].id)
 assert set(ps.id).isdisjoint(s[s['uso'+exp[-1]].isin(['V','E','X'])].id)
 for j in [0,1]:
  w=csv(exp+'_recortes_'+str(j));assert len(w)==5698 and w.tile.is_unique
  for i in mm[(mm.exp==exp)&(mm.ndvi==j)].itertuples():
   u=v[(v.exp==exp)&(v.ndvi==j)&(v.k==i.k)&(v.regime==i.regime)]
   assert set(u[exp])<=set(['E','X']) and u.id.is_unique
   if i.grupo=='humanas':u=u[u.fonte=='pesquisador']
   elif i.grupo=='externas':u=u[u.reg>0]
   elif i.grupo!='geral':u=u[u.reg==int(i.grupo)]
   assert len(u)==i.n and abs(f1_score(u.y,u.pred,average='macro')-i.f1)<1e-10
   assert abs(roc_auc_score(u.y,u.score)-i.auc)<1e-10
  assert w.loc[(w.arvores==0)|(w.gramineas==0),'f1'].isna().all()
print('Geometria, partições, objetos, máscaras, escores, porte e rede. OK')
print(len(mm),'resultados com F1 e AUC reproduzidos a partir das previsões.')
if '--lotes' in sys.argv:
 from rasterio.io import MemoryFile
 @functools.lru_cache(None)
 def archive(f):return zipfile.ZipFile(f)
 def tif(row,folder):
  with MemoryFile(archive(row.arquivo).read(folder+'/'+row.id_recorte+'.tif')) as m,m.open() as src:
   assert src.shape==(256,256) and src.crs.to_epsg()==31982
   return src.read()
 for n,row in enumerate(a.itertuples(),1):
  rgb=tif(row,'rgb');multi=tif(row,'imagens')
  assert hashlib.sha256(rgb.tobytes()+multi.tobytes()).hexdigest()==row.hash_pixels
  lab=tif(row,'rotulos_qs')[0]
  assert lab.min()==0 and lab.max()+1==row.segmentos
  if n%500==0: print(n,flush=True)
 print('Lotes OK',n)

