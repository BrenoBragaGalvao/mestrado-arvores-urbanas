"""Gera pares RGB original × porte previsto, usando os resultados já executados.

Uso: python gerar_comparacoes_rgb_porte_readme.py --execucao PASTA_EXECUCAO --saida PASTA_DOCS
"""
from pathlib import Path
import argparse,sys,json,hashlib
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--execucao',type=Path,required=True);parser.add_argument('--saida',type=Path,required=True)
args=parser.parse_args();base=args.execucao.resolve();out=args.saida.resolve();out.mkdir(parents=True,exist_ok=True)
deps=base.parent/'p2_runtime_deps'
if deps.is_dir():sys.path.insert(0,str(deps))
import numpy as np
import pandas as pd
import rasterio
from rasterio.enums import Resampling
from rasterio.warp import reproject
from rasterio.transform import from_bounds
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap,BoundaryNorm
from matplotlib.patches import Patch
from PIL import Image
regions={'area1_caxias':'Area1 — Caxias do Sul','sagrada_familia_caxias':'Sagrada Família — Caxias do Sul','lomba_grande_novo_hamburgo':'Lomba Grande — Novo Hamburgo','cristo_rei_sao_leopoldo':'Cristo Rei — São Leopoldo'}
colors=['#00000000','#f2ca20','#28a745','#e3342f']
legend=[Patch(facecolor=colors[1],label='P1 — Porte baixo: <3 m'),Patch(facecolor=colors[2],label='P2 — Porte intermediário: 3–6 m'),Patch(facecolor=colors[3],label='P3 — Porte alto: >6 m')]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10})
metadata={}
for slug,label in regions.items():
 classes=base/'saidas'/slug/'ARVORES_P1_AMARELO_P2_VERDE_P3_VERMELHO.tif';rgbpath=base/'fontes'/slug/'RGB_contexto.tif'
 summary=pd.read_csv(base/'saidas'/slug/'RESUMO_PORTE.csv',sep=';').set_index('classe').segmentos_n
 height=1500
 with rasterio.open(classes)as ds:
  width=round(height*ds.width/ds.height);bounds=ds.bounds;crs=ds.crs;display=ds.read(1,out_shape=(height,width),resampling=Resampling.nearest)
 grid=from_bounds(*bounds,width,height);rgb=np.zeros((3,height,width),dtype='uint8')
 with rasterio.open(rgbpath)as ds:
  original_bounds=ds.bounds;rgb_crs=ds.crs;original_shape=ds.shape;resolution=ds.res
  assert rgb_crs==crs and np.allclose(original_bounds,bounds,rtol=0,atol=1e-6)
  for b in range(3):reproject(rasterio.band(ds,b+1),rgb[b],src_transform=ds.transform,src_crs=ds.crs,dst_transform=grid,dst_crs=crs,resampling=Resampling.bilinear)
 valid=rgb.sum(axis=0)>0
 rgba=np.dstack([np.moveaxis(rgb,0,-1),np.where(valid,255,0).astype('uint8')])
 gray=.38+.62*np.tensordot(np.array([.2126,.7152,.0722]),rgb,axes=(0,0))/255;gray[~valid]=1
 fig,axes=plt.subplots(1,2,figsize=(18,10.5));fig.subplots_adjust(left=.06,right=.98,bottom=.16,top=.87,wspace=.15)
 extent=[bounds.left,bounds.right,bounds.bottom,bounds.top]
 axes[0].imshow(rgba,extent=extent)
 axes[1].imshow(gray,extent=extent,cmap='gray',vmin=0,vmax=1)
 axes[1].imshow(np.ma.masked_equal(display,0),extent=extent,cmap=ListedColormap(colors),norm=BoundaryNorm(np.arange(-.5,4.5,1),4),interpolation='nearest')
 for i,ax in enumerate(axes):
  ax.set_xlim(bounds.left,bounds.right);ax.set_ylim(bounds.bottom,bounds.top)
  ax.set_xlabel('E — SIRGAS 2000 / UTM 22S (m)');ax.set_ylabel('N (m)');ax.ticklabel_format(style='plain',useOffset=False);ax.tick_params(labelsize=8)
  x0=bounds.left+.04*(bounds.right-bounds.left);y0=bounds.top-.075*(bounds.top-bounds.bottom)
  c='white'if i==0 else'black'
  ax.plot([x0,x0+500],[y0,y0],color=c,lw=4,solid_capstyle='butt')
  ax.text(x0+250,y0+.017*(bounds.top-bounds.bottom),'500 m',ha='center',color=c,weight='bold',bbox={'facecolor':'black'if i==0 else'white','alpha':.7,'edgecolor':'none'})
  ax.annotate('N',xy=(.95,.95),xytext=(.95,.84),xycoords='axes fraction',ha='center',va='center',color=c,weight='bold',arrowprops={'arrowstyle':'-|>','color':c,'lw':1.8})
 axes[0].set_title('A — Ortoimagem RGB original do projeto',fontsize=15)
 axes[1].set_title('B — Árvores previstas, divididas por porte',fontsize=15)
 fig.suptitle(label,fontsize=22,y=.98)
 fig.text(.52,.925,'Mesmo recorte e enquadramento | Proposta 1: máscara árvore | Proposta 2: CHMv2 máximo em 5 m',ha='center',fontsize=12)
 fig.legend(handles=legend,loc='lower center',bbox_to_anchor=(.52,.065),ncol=3,fontsize=12,frameon=True)
 counts=f'P1: {int(summary.P1):,} | P2: {int(summary.P2):,} | P3: {int(summary.P3):,} segmentos previstos'.replace(',','.')
 fig.text(.52,.03,counts+'\nPorte somente nas árvores previstas. Zero e ausência de dado não são coloridos; 3 e 6 m pertencem a P2.',ha='center',fontsize=10)
 png=out/(slug+'_rgb_porte.png');fig.savefig(png,dpi=150,facecolor='white');plt.close(fig)
 webp=out/(slug+'_rgb_porte.webp')
 im=Image.open(png).convert('RGB');im.save(webp,format='WEBP',lossless=False,quality=90,method=6)
 preview=out/(slug+'_previa.png');im.thumbnail((1500,950));im.save(preview)
 metadata[slug]={'title':label,'bounds_UTM_m':list(bounds),'CRS':str(crs),'RGB_contexto_shape':list(original_shape),'RGB_contexto_pixel_UTM_m':list(resolution),'visualizacao_reduzida':True,'data_aquisicao_RGB':'não verificada nesta etapa','classificacao_modificada':False,'P1_n':int(summary.P1),'P2_n':int(summary.P2),'P3_n':int(summary.P3),'zero_n':int(summary.ZERO_MODELADO),'sem_dado_n':int(summary.SEM_DADO),'fonte_RGB_sha256':hashlib.sha256(rgbpath.read_bytes()).hexdigest(),'fonte_porte_sha256':hashlib.sha256(classes.read_bytes()).hexdigest(),'webp_sha256':hashlib.sha256(webp.read_bytes()).hexdigest(),'webp_bytes':webp.stat().st_size}
 print(slug,webp.stat().st_size,flush=True)
(out/'metadados_comparacoes_rgb_porte.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n')
