"""Recria os mapas R256 a partir da medição preservada e dos IDs de segmentos.
Não substitui os dados recebidos. Use --salvar para gravar em cache/mapas.
"""
from pathlib import Path
import sys,numpy as np,pandas as pd,rasterio as rio,geopandas as gp,joblib,hashlib,shapely,json
from rasterio.windows import Window
from rasterio.features import shapes
from shapely.geometry import shape
from contextlib import nullcontext
P=Path('out');N=Path('cache/mapas');N.mkdir(exist_ok=True,parents=True)
m=pd.read_csv(P/'mapa.csv')
d=pd.read_parquet(P/'segmentos.parquet').sort_values(['tile','sid']).reset_index(drop=True)
cong=json.load(open(P/'congelamento.json'))['modelos']
for name,model in cong.items():
 assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==model['sha256']
 if model['k']!='ET' or model['regime']!='ampliado':continue
 j=model['ndvi'];field=model['exp']+str(j)
 clf=joblib.load(name)
 c=d[d.candidato]
 cols=['brilho','bordas','ndvi'][:2+j]
 for lo in range(0,len(c),50000):
  v=c.iloc[lo:lo+50000]
  s=clf.predict_proba(v[cols].values)[:,1]
  np.testing.assert_allclose(v[field],s,rtol=1e-10,atol=1e-10)
 print(field,len(c),'escores reproduzidos',flush=True)
d['cod']=np.where(d.candidato,np.rint(d.E21*10000),65535).astype('uint16')
d['classe']=np.where(d.candidato,1+(d.E21>.5).astype(int),0)
d['incerto']=d.candidato&d.E21.between(.4,.6)
d['porte']=np.select([d.classe!=2,d.h5>6,d.h5>=2,d.h5>0],[0,2,1,3],default=4)
d['rede']=np.select([d.dist_ate3==0,d.dist_ate3<=3],[1,2],default=0)
sel=d.porte.isin([1,2])&(d.rede!=0)
start=m.segmentos.cumsum()-m.segmentos;arr=d[['classe','cod','incerto','sid','porte']].to_numpy(dtype='uint16')
for i,r in m.groupby('reg'):
 objects=[];polys=[]
 with rio.open(P/'geo'/f'classes_{i}.tif') as src:
  out=N/f'classes_{i}.tif'
  with (rio.open(out,'w',**src.profile) if '--salvar' in sys.argv else nullcontext()) as dst:
   if dst:dst.descriptions=src.descriptions
   for row in r.itertuples():
    w=Window(256*(row.coluna-r.coluna.min()),256*(row.linha-r.linha.min()),256,256)
    old=src.read(window=w);sid=old[3];offset=start.iloc[row.tile]
    pix=arr[offset+sid.astype(int)].transpose(2,0,1)
    if not np.array_equal(pix,old):
     print('Divergência',i,row.tile,[int((x!=y).sum()) for x,y in zip(pix,old)]);raise ValueError('Rever camadas')
    if dst:
     dst.write(pix,window=w);projected=sel.iloc[offset:offset+row.segmentos].values
     if not projected.any():continue
     parts={}
     for poly,j in shapes(sid,mask=projected[sid],transform=src.window_transform(w)):
      parts.setdefault(int(j),[]).append(shape(poly))
     for j,geoms in parts.items():
      objects.append(offset+j);polys.append(shapely.make_valid(shapely.union_all(geoms)))
 old=gp.read_file(P/'geo'/f'vistoria_{i}.gpkg')
 assert old.id.is_unique and set(old.id)==set(d[sel&(d.reg==i)].id)
 if '--salvar' in sys.argv:
  cols='tile sid id h5 porte rede dist_ate3 E21 incerto'.split()
  new=gp.GeoDataFrame(d.loc[objects,cols].reset_index(drop=True),geometry=polys,crs=31982)
  assert set(new.id)==set(old.id) and len(new)==len(old)
  areas=old.set_index('id').geometry.area.sort_index()
  assert np.allclose(new.set_index('id').geometry.area.sort_index(),areas,atol=.001)
  new.to_file(N/f'vistoria_{i}.gpkg',driver='GPKG')
 print('Região',i,'recortes',len(r),'vetores',len(old),flush=True)

