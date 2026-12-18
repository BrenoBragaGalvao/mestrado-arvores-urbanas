import zipfile,io,numpy as np,rasterio as rio,pandas as pd,functools,json,base64
from pathlib import Path
from PIL import Image
from scipy.ndimage import binary_dilation
from skimage.segmentation import mark_boundaries
import matplotlib.pyplot as plt,geopandas as gp
P=Path('out');a=pd.read_csv(P/'mapa.csv')
@functools.lru_cache(None)
def ar(f):return zipfile.ZipFile(f)
def ler(t,g):
 with rio.MemoryFile(ar(t.arquivo).read(g+'/'+t.id_recorte+'.tif')) as m,m.open() as f:return f.read()
def crop(r):
 t=a.loc[r.tile];q=ler(t,'rotulos_qs')[0]==r.sid;y,x=np.where(q);w=int(min(256,max(42,1.7*max(np.ptp(y),np.ptp(x)))))
 def off(v):return max(0,min(256-w,(v.min()+v.max())//2-w//2))
 i,j=off(y),off(x)
 def pic(b):return Image.fromarray(b[i:i+w,j:j+w]).resize((228,228),Image.Resampling.NEAREST if b.dtype==bool else Image.Resampling.BICUBIC)
 def jpg(im):
  buf=io.BytesIO();im.save(buf,format='JPEG',quality=84);return base64.b64encode(buf.getvalue()).decode()
 img=pic(ler(t,'rgb').transpose(1,2,0));mask=np.array(pic(q));x=np.array(img);x[binary_dilation(mask,iterations=2)^mask]=[255,46,153]
 return [str(r.id),r.tipo,r.leitura,jpg(img),jpg(Image.fromarray(x)),r.reg]
for i in [0,3]:
 s=pd.read_parquet(P/'segmentos.parquet',columns=['tile','sid','classe','porte','rede'])
 r=a[a.reg==i].nlargest(1,'proximos').iloc[0];v=s[s.tile==r.tile];q=ler(r,'rotulos_qs')[0];raw=ler(r,'rgb').transpose(1,2,0)
 f,ax=plt.subplots(1,4,figsize=(13,4.28))
 for x,ti in zip(ax,['Imagem RGB','Quickshift','Cobertura prevista','Porte e rede']):x.axis('off');x.set_title(ti,fontweight='bold',color='#17374a',fontsize=15)
 ax[0].imshow(raw);ax[1].imshow(mark_boundaries(raw,q,color=(1,.82,.2)))
 from matplotlib.colors import to_rgba_array
 ax[2].imshow(to_rgba_array(['#cbd5dc','#a7cf49','#087553'])[v.classe.values[q]])
 ext=[r.x_min,r.x_max,r.y_min,r.y_max];ax[3].imshow(raw,extent=ext)
 ax[3].imshow(to_rgba_array(np.select([(v.porte==1)&(v.rede>0),(v.porte==2)&(v.rede>0)],['#ffdb47','#fe4d53'],default='#ffffff00'))[q],extent=ext,alpha=.84)
 gp.read_file('prev/out/rede/'+r.regiao+'.gpkg',layer='linhas',bbox=(r.x_min,r.y_min,r.x_max,r.y_max)).plot(ax=ax[3],color='#6ae3ff',linewidth=1.5)
 ax[3].set_xlim(ext[:2]);ax[3].set_ylim(ext[2:])
 from matplotlib.patches import Patch
 f.legend(handles=[Patch(color=c,label=l) for c,l in zip(['#cbd5dc','#a7cf49','#087553','#ffdb47','#fe4d53','#6ae3ff'],['Fora da máscara','Gramínea','Árvore','2 a 6 m','Acima de 6 m','Rede aérea'])],loc='lower center',ncols=6,frameon=False,fontsize=12)
 f.subplots_adjust(left=.01,right=.99,top=.86,bottom=.17,wspace=.06);f.savefig(P/f'fig/ex{i}.png',dpi=135);plt.close(f)
l=pd.read_csv(P/'leitura_visual.csv');l['tipo']=np.select([l.fase=='externa',l.fase=='nucleo'],['Transferência','Teste comum'],default='Desenvolvimento')
l=l.sort_values(['tipo','numero'],ascending=[False,True])
z=[]
for e in ('E2','E1'):
 t=pd.read_csv(P/f'ativos_{e}.csv');t['tipo']='Treino '+e;t['leitura']=np.where(t.ET>.5,'A','G');z.append(t)
rows=[crop(v) for v in pd.concat([l,*z]).drop_duplicates('id').itertuples()]
Path('cache/lote.json').write_text(json.dumps(rows,ensure_ascii=False));print(len(rows))
