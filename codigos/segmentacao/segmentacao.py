"""Refaz Quickshift e os atributos do acervo R256 em uma amostra sistemática.
--todos verifica todos os recortes, processo demorado. --rede reconstrói as
distâncias às linhas. --chm DIRETORIO usa os GeoTIFFs originais de dossel.
"""
import hashlib,zipfile,functools,sys,argparse
from pathlib import Path
import rasterio as rio,numpy as np,pandas as pd,geopandas as gp,pyproj,shapely
from skimage.segmentation import quickshift
from skimage.feature import canny
from skimage.color import rgb2hsv
from medir_r256 import alturas,poligonos,distancia_ate_rede,fonte_chm,CHM
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--todos',action='store_true')
parser.add_argument('--rede',action='store_true')
parser.add_argument('--chm',type=Path)
args=parser.parse_args()
d=pd.read_parquet('out/segmentos.parquet',columns='tile sid brilho bordas ndvi nir_g exg pixels x y dist_ate3 h0 h1 h2 h3 h4 h5 h6 max_interno'.split()).set_index('tile').sort_index()
a=pd.read_csv('out/mapa.csv')
@functools.lru_cache(None)
def ar(f):return zipfile.ZipFile(f)
def tif(row,k):
 with rio.MemoryFile(ar(row.arquivo).read(k+'/'+row.id_recorte+'.tif')) as m,m.open() as f:
  return f.read(),f.transform
@functools.lru_cache(None)
def tree(reg):
 f=Path("prev/out/rede")/(reg+".gpkg");geo=gp.read_file(f,layer='linhas')
 assert geo.crs.to_epsg()==31982
 return shapely.STRtree(geo.geometry.to_numpy())
@functools.lru_cache(None)
def chm(reg):
 k=fonte_chm(reg);f=args.chm/(k+'.tif')
 with f.open('rb') as ff:assert hashlib.file_digest(ff,'sha256').hexdigest()==CHM[k]
 z=rio.open(f)
 return z,pyproj.Transformer.from_crs(31982,z.crs,always_xy=True),pyproj.Transformer.from_crs(z.crs,31982,always_xy=True)
total=0
for i,row in enumerate((a if args.todos else a[a.repetir]).itertuples(),1):
 rgb,tr=tif(row,'rgb');ms,tr1=tif(row,'imagens');seg,tr2=tif(row,'rotulos_qs')
 assert tr==tr1==tr2 and seg.shape==(1,256,256)
 assert hashlib.sha256(rgb.tobytes()+ms.tobytes()).hexdigest()==row.hash_pixels
 lab=quickshift(rgb.transpose(1,2,0),kernel_size=3,max_dist=5,ratio=.04,rng=42)
 q=np.unique(lab,return_inverse=True)[1].reshape(256,256)
 assert np.array_equal(seg[0],q)
 orig=d.loc[[row.tile]].sort_values('sid')
 count=np.bincount(q.ravel());assert np.array_equal(count,orig.pixels)
 R,G,B,N=ms.astype('float32')
 attrs=[rgb2hsv(ms[:3].transpose(1,2,0))[...,2].astype('float32'),canny(N/10000.,sigma=1),(N-R)/(N+R+1e-8),N>G,2*G>R+B]
 for field,x in zip('brilho bordas ndvi nir_g exg'.split(),attrs):
  m=np.bincount(q.ravel(),weights=x.ravel().astype('float64'))/count
  np.testing.assert_allclose(m,orig[field].values,atol=1e-7,rtol=1e-7)
 if args.rede or args.chm:
  geoms=poligonos(q.astype('uint16'),tr);xy=shapely.get_coordinates(shapely.point_on_surface(geoms))
  np.testing.assert_allclose(xy,orig[['x','y']],rtol=0,atol=1e-5)
  if args.rede:
   dist=distancia_ate_rede(geoms,tree(row.regiao))
   np.testing.assert_allclose(dist,orig.dist_ate3,atol=1e-6)
  if args.chm:
   z,ida,volta=chm(row.regiao);res=alturas(z,xy,ida,volta,q,tr)
   np.testing.assert_allclose(res['alt'],orig[[f'h{k}' for k in range(7)]],equal_nan=True)
   assert np.array_equal(res['interno'],orig.max_interno)
 total+=len(orig)
 if i%50==0:print(i,total,flush=True)
print('Recortes',i,'segmentos',total,'rede',args.rede,'CHMv2 recalculado nesta verificação',bool(args.chm))

