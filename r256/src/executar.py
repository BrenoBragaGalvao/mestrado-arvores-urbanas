"""Replicação R256 partindo do checkpoint geográfico e dos rótulos rastreados.
Por padrão, confira os dados sem modificar o material recebido.
--ajustar refaz os modelos em uma cópia privada em cache.
--mapas compara as 4 superfícies e recria GeoTIFF e GeoPackage em cache.
--lotes exige os sete ZIPs de recortes do acervo Jilin-1.
"""
from pathlib import Path
import os,sys,argparse,hashlib,subprocess,shutil,time,tempfile
ROOT=Path(__file__).resolve().parent.parent
os.chdir(ROOT)
for key in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ[key]='1'
from pyproj import Transformer
import rasterio as rio,pandas as pd,numpy as np
def run(name,*args,cwd=ROOT):
 print('Executando',name,*args,flush=True)
 subprocess.run([sys.executable,'-u','src/'+name+'.py',*args],check=True,cwd=cwd)
def check(path):
 for line in Path(path).read_text().splitlines():
  digest,f=line.split('  ',1)
  with open(f,'rb') as file:
   assert hashlib.file_digest(file,'sha256').hexdigest()==digest, f
def points():
 raw=pd.read_csv('out/rastreio.csv')
 ux,uy=Transformer.from_crs(4674,31982,always_xy=True).transform(raw.lon.values,raw.lat.values)
 assert np.hypot(ux-raw.x_utm,uy-raw.y_utm).max()<.01
 m=raw[raw.sid.notna()]
 with rio.open('out/geo/classes_0.tif') as src:
  sid=np.array([a[0] for a in src.sample(list(zip(m.x_utm,m.y_utm)),indexes=[4])])
 assert np.array_equal(sid,m.sid)
 ids=m.tile*10000+sid
 assert len(ids)==505 and ids.nunique()==500 and not (m.groupby(ids).y.nunique()>1).any()
 print('Pontos',len(raw),'vínculos geográficos confirmados',len(m),'objetos únicos',ids.nunique(),flush=True)
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 for k in ('ajustar','mapas','lotes'):ap.add_argument('--'+k,action='store_true')
 ar=ap.parse_args()
 if not Path('out/segmentos.parquet').is_file():ap.error('Extraia também Dados_espaciais_R256.zip na raiz, preservando a pasta out.')
 Path('cache').mkdir(exist_ok=True)
 if not Path('out/particoes.csv').exists():
  import geopandas as gp
  gp.read_file('out/particoes.gpkg').drop(columns='geometry').to_csv('out/particoes.csv',index=False)
 check('out/registro_previo.sha256')
 points()
 run('conferir',*(['--lotes'] if ar.lotes else []))
 if ar.mapas:run('mapas','--salvar')
 if ar.ajustar:
  work=Path(tempfile.mkdtemp(prefix='replica_',dir='cache')).resolve()
  print('Réplica',work,flush=True)
  (work/'cache').mkdir()
  for src in ('src','out','prev/out','suporte'):
   shutil.copytree(src,work/src,ignore=shutil.ignore_patterns('__pycache__'))
  for name in ('modelar','fonte','conferir','figuras'):run(name,cwd=work)
  for k in ('regional','contrastes','validacao','resultados','conjuntos','distribuicao'):
   cmp=lambda d:pd.read_csv(d/'out'/(k+'.csv')).drop(columns=['seg_teste','infer_s','fit_s'],errors='ignore')
   a,b=cmp(ROOT),cmp(work)
   pd.testing.assert_frame_equal(a,b,rtol=1e-10,atol=1e-10)
   print(k,len(a),'resultados conferidos')
 print('Finalizado.')
if __name__=='__main__':main()

