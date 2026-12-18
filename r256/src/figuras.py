import numpy as np,matplotlib as mpl,matplotlib.pyplot as plt,geopandas as gp,pandas as pd
from pathlib import Path
from matplotlib.patches import Patch
import fitz
P=Path('out');D=P/'fig';D.mkdir(exist_ok=True)
nom=['Área 1','Sagrada Família','Lomba Grande','Cristo Rei'];a=pd.read_csv(P/'mapa.csv')
g,o,b,h,z='#087553','#ce6314','#305884','#153850','#c6d4da'
plt.rcParams.update({'font.size':13,'axes.titlesize':15,'text.color':h,'axes.titleweight':'bold','axes.titlecolor':h,'axes.spines.right':False,'axes.spines.top':False,'axes.edgecolor':z,'pdf.fonttype':42})
def finish(f,k,note=''):
 if note:f.text(.5,.035,note,ha='center',fontsize=12)
 f.savefig(D/(k+'.png'),dpi=135);plt.close(f)
def mapa(k,u,fn,cc,labels,sub,ext=False):
 ix=range(1,4) if ext else range(4)
 f,ax=plt.subplots(1,len(ix),figsize=(13,5.1))
 for j,i in enumerate(ix):
  x=ax[j];t=u[u.reg==i];l=t.linha-t.linha.min();c=t.coluna-t.coluna.min();ar=np.full((l.max()+1,c.max()+1),np.nan);ar[l,c]=fn(t)
  x.imshow(ar,interpolation='nearest',cmap=mpl.colors.ListedColormap(cc),vmin=-.5,vmax=len(cc)-.5)
  x.set_title(nom[i],pad=9);x.axis('off');x.text(.5,-.08,sub(t),ha='center',transform=x.transAxes,fontsize=12)
 f.subplots_adjust(left=.02,right=.98,bottom=.22,top=.86,wspace=.19);f.legend(handles=[Patch(color=c,label=s) for c,s in zip(cc,labels)],loc='lower center',ncols=len(cc),frameon=False,fontsize=12,columnspacing=1.35);finish(f,k)
mapa('div',a,lambda r:r.E1.map({'T':0,'V':1,'E':2,'B':3}),[g,'#eba037',b,z],['Treino','Validação','Teste comum','Separação'],lambda r:f'{len(r)} recortes')
mapa('rede',a,lambda r:np.digitize(r.proximos,[1,3,6,11]),['#dce6eb','#f4c65c','#e68639','#bc4241','#762849'],['Nenhum','1 a 2','3 a 5','6 a 10','Mais de 10'],lambda r:f'{r.proximos.sum()} segmentos')
for k,x in [('arvores',a.m2_2/16384),('incertos',a.incerto/a.candidatos.clip(lower=1))]:
 mapa(k,a.assign(v=x),lambda r:np.digitize(r.v,[.2,.4,.6,.8],right=True),['#e1eee9','#addbc8','#72b8a4','#339578','#066649'],['Até 20%','20 a 40%','40 a 60%','60 a 80%','Acima de 80%'],lambda r:f'{100*r.v.mean():.1f}% em média'.replace('.',','))
for e in ('E1','E2'):
 for j in [0,1]:
  r=gp.read_file(P/f'{e}_recortes_{j}.gpkg').drop(columns='geometry');r.to_csv(P/f'{e}_recortes_{j}.csv',index=False)
  f,axes=plt.subplots(1,4,figsize=(13,4.25))
  for i,x in enumerate(axes):
   m=r[r.reg==i][['vn','fp','fn','vp']].sum().to_numpy().reshape(2,2);v=m/m.sum(axis=1)[:,None]
   x.imshow(v,cmap=mpl.colors.LinearSegmentedColormap.from_list('v',['#eff7f7',g]),vmin=0,vmax=1)
   for (u,w),n in np.ndenumerate(m):x.text(w,u,str(int(n)),color='white' if v[u,w]>.54 else h,fontweight='bold',fontsize=22,ha='center',va='center')
   x.set_title(nom[i]);x.set_xticks([0,1],['G','A']);x.set_yticks([0,1],['G','A'])
  f.subplots_adjust(bottom=.2,top=.86,left=.045,right=.97,wspace=.24);finish(f,'mat'+e+str(j),'Linhas = referência ou leitura visual   •   Colunas = previsão   •   G = gramínea   •   A = árvore')
 for k,fn,cc,labels,sub in [('cobertura',lambda t:np.select([~t.em_teste,t.n==0,t.f1.isna()],[0,1,2],default=3),['#eff1f2',z,'#eda133',g],['Fora do teste','Sem leitura','Uma classe','Duas classes'],lambda t:f'{(t.n>0).sum()} de {t.em_teste.sum()} recortes'),('erros',lambda t:np.select([~t.em_teste,t.n==0,t.erros==0,t.erros==1],[0,1,2,3],default=4),['#eff1f2',z,g,'#f7a222','#ac2541'],['Fora do teste','Sem leitura','0 divergências','1 divergência','2 ou mais'],lambda t:f'{int(t.erros.sum())} em {t.n.sum()} segmentos'),('local',lambda t:np.select([~t.em_teste,t.n==0,t.f1.isna(),t.f1<.7,t.f1<1],[0,1,2,3,4],default=5),['#eff1f2',z,'#9b85b2','#ae2943','#ec9523',g],['Fora do teste','Sem leitura','Uma classe','F1 < 0,70','0,70 a < 1','F1 = 1'],lambda t:f'{t.f1.count()} com duas classes')]:
  mapa(k+e,r,fn,cc,labels,sub,e=='E2')
 f,ax=plt.subplots(1,4,figsize=(13,4.6),sharey=True)
 for i,x in enumerate(ax):
  for j,color in enumerate([b,g]):
   q=pd.read_csv(P/f'{e}_recortes_{j}.csv');v=q[q.reg==i].f1.dropna()
   x.scatter(j+np.random.default_rng(2).uniform(-.12,.12,len(v)),v,color=color,s=52,alpha=.7)
   x.hlines(v.median(),j-.22,j+.22,color=h,linewidth=2.5)
  x.set(xticks=[0,1],xticklabels=['Sem','Com'],xlabel=f'{len(v)} recortes',ylim=(-.05,1.05),xlim=(-.4,1.4),title=nom[i]);x.grid(axis='y',alpha=.2)
 ax[0].set_ylabel('F1-macro local');f.subplots_adjust(bottom=.25,left=.075,right=.975)
 finish(f,'dist'+e,'Comparação com e sem NDVI nos recortes com as duas classes. O traço indica a mediana.')
c=pd.read_csv(P/'curvas.csv')
for e in ('E1','E2'):
 f,ax=plt.subplots(1,2,figsize=(13,5.1))
 for t,x in zip(['ROC','PR'],ax):
  for i,color in enumerate([h,g,o,'#934491']):
   v=c[(c.exp==e)&(c.grupo==str(i))&(c.ndvi==1)&(c.tipo==t)]
   x.plot(v.x,v.y,lw=2.2,c=color,label=nom[i])
  x.grid(alpha=.24);x.set(xlim=(0,1),ylim=(0,1.02),xlabel='Taxa de falsos positivos' if t=='ROC' else 'Revocação',ylabel='Sensibilidade' if t=='ROC' else 'Precisão',title='Curva ROC' if t=='ROC' else 'Precisão e revocação')
 ax[0].legend(loc='lower right',frameon=False,fontsize=11);f.subplots_adjust(left=.07,right=.978,bottom=.215,wspace=.28);finish(f,'curva'+e,'Extra Trees com NDVI   •   Classe positiva = árvore   •   Leituras externas provisórias')
f,ax=plt.subplots(1,2,figsize=(13,4.95));v=pd.read_csv(P/'campo.csv')
for m,label,color,mark in [('manual_informado_m','Campo',h,'o'),('r5','Máximo em 5 m',g,'s'),('ETH2020_m','ETH 2020',o,'^')]:ax[0].scatter(range(1,11),v[m],c=color,label=label,s=60,marker=mark)
ax[0].set(xticks=range(1,11),xlabel='Árvore medida',ylabel='Altura (m)',title='Candangolândia, DF');ax[0].legend(frameon=False,fontsize=10,loc='lower right');ax[0].grid(axis='y',alpha=.2)
v=pd.read_csv(P/'metricas_campo.csv').iloc[2:];ax[1].bar(range(6),v.mae,color=[b]*5+[g],width=.64)
for i,t in enumerate(v.mae):ax[1].text(i,t+.05,f'{t:.2f}'.replace('.',','),ha='center')
ax[1].set(ylim=(0,2.48),title='Sensibilidade ao raio',xlabel='Raio (m), com zero no pixel central',ylabel='Erro absoluto médio (m)')
f.subplots_adjust(bottom=.24,left=.075,right=.97,wspace=.3);finish(f,'campo','O menor MAE ocorreu em 2 m. O protocolo conservou o raio de 5 m.')

