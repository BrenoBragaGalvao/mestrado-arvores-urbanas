import matplotlib.pyplot as plt
from pathlib import Path
import numpy as np,pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
P=Path('out')
val=pd.read_csv(P/'metricas_validacao.csv').query("tipo=='ajustado'")
roc=pd.read_csv(P/'roc_validacao.csv').query("tipo=='ajustado'")
with PdfPages(P/'modelos_258.pdf') as pdf:
 for k in (0,1):
    fig,axs=plt.subplots(2,4,figsize=(12,6),layout='constrained')
    for ax,t in zip(axs.ravel(),val[val.ndvi==k].itertuples()):
        z=np.array([[t.vn,t.fp],[t.fn,t.vp]])
        ax.imshow(z,cmap='Blues',vmin=0,vmax=42)
        for i,j in np.ndindex(2,2):ax.text(j,i,str(z[i,j]),weight='bold',fontsize=16,ha='center',va='center',color='white' if z[i,j]>21 else '#142b40')
        ax.set_xticks([0,1],['Gramínea','Árvore']);ax.set_yticks([0,1],['Gramínea','Árvore']);ax.set_title(t.modelo,weight='bold',color='#233c82')
    pdf.savefig(fig);plt.close(fig)
 fig,axs=plt.subplots(1,2,figsize=(12,5),layout='constrained')
 for i,ax in enumerate(axs):
    for t in val[val.ndvi==i].itertuples():
        r=roc[(roc.modelo==t.modelo)&(roc.ndvi==i)]
        ax.step(r.fpr,r.tpr,where='post',lw=1.8,label=t.modelo+'   '+f'{t.auc:.3f}'.replace('.',','))
    ax.set_xlabel('Taxa de falsos positivos');ax.set_ylabel('Sensibilidade');ax.legend(loc='lower right',frameon=False,fontsize=9);ax.set_title(['Sem NDVI','Com NDVI'][i],weight='bold');ax.grid(color='#dce6ed')
 pdf.savefig(fig);plt.close(fig)
