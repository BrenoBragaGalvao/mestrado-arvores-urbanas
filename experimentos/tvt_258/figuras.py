"""Pranchas científicas a partir dos arquivos conferidos, sem imagens sintéticas."""
from grade_258 import *
from PIL import Image
import rasterio as rio
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import FancyBboxPatch,Circle,Patch
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
from pyproj import Transformer
from skimage.segmentation import find_boundaries
from skimage.color import label2rgb
from medir_258 import fonte_chm
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds
P=Path('out')
F=P/'figuras';F.mkdir(exist_ok=True)
D=json.load(open(P/'resultados_consolidados.json'))
def tab(n):return pd.DataFrame(D[n])
def fmt(n):return f'{int(n):,}'.replace(',','.')
def dec(n,k=3):return f'{n:.{k}f}'.replace('.',',')
blue='#233c82';green='#07835f';orange='#b45214';ink='#142b40';light='#dce6ed';purple='#7247a0'
palette=[green,orange,blue,purple]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'text.color':ink,'axes.labelcolor':ink,'axes.titleweight':'bold','axes.titlecolor':ink,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#a9bdca','axes.facecolor':'white','xtick.color':ink,'ytick.color':ink,'pdf.fonttype':42,'svg.fonttype':'none','pdf.compression':9})
a=pd.read_csv(P/'recortes_aceitos.csv')
u=pd.read_parquet(P/'segmentos.parquet',columns=['regiao','id_recorte','sid','pred','porte','rede','interno','distmax','mx','my','h0','h5','restrito','pixels','x','y'])
def new():return plt.figure(figsize=(12,5.6))
def finish(fig,n,pdf):
    fig.savefig(F/f'{n:02d}.png',dpi=145,facecolor='white')
    pdf.savefig(fig,dpi=170);plt.close(fig)
def axes(fig,x,y,w,h):return fig.add_axes([x,y,w,h])
def grid(ax):
    ax.grid(axis='x',color=light,lw=.8);ax.set_axisbelow(True)
def chip(key):
    with rio.open(P/'rgb'/(key+'.tif')) as ds:
        rgb=ds.read().transpose(1,2,0);w=ds.bounds
    with rio.open(P/'rotulos_qs'/(key+'.tif')) as ds:seg=ds.read(1)
    return rgb,seg,[w.left,w.right,w.bottom,w.top],u[u.id_recorte==key].sort_values('sid')
def maps(ax,d,col):
    ax.scatter(d.coluna,-d.linha,s=28,marker='s',color=col,lw=0,rasterized=True)
def flow(pdf):
    fig=new();ax=axes(fig,0,0,1,1);ax.axis('off')
    for k,(title,color,steps) in enumerate([
     ('PROPOSTA 1   /   Identificação de árvores',green,[
        ('01   Quatro cenas Jilin-1','RGB e quatro bandas\n0,50 m por pixel'),
        ('02   Grade comum','258 × 258 pixels\n129 × 129 m'),
        ('03   Aceitação','Cobertura integral\nSem área repetida'),
        ('04   Quickshift','Segmentos, brilho HSV,\nbordas Canny e NDVI'),
        ('05   Referências','Vínculo ponto–segmento\nSeparação em blocos'),
        ('06   Treino · 146','Oito modelos e busca\ninterna em quatro dobras'),
        ('07   Validação · 31','F1-macro escolhe o modelo\nParâmetros congelados'),
        ('08   Teste · 29','Avaliação reservada\nAplicação nos 5.645 recortes')]),
     ('PROPOSTA 2   /   Altura, porte e proximidade da rede',orange,[
        ('09   Candidatos','Ponto no interior\nde cada segmento'),
        ('10   CHMv2','Máximo em disco de 5 m\nAuditoria de zeros'),
        ('11   Porte elegível','De 2 a 6 m\nAcima de 6 m'),
        ('12   Rede aérea','Interseção ou até 3 m\nTriagem para vistoria')])]):
        top=.965 if k==0 else .318
        ax.text(.012,top,title,fontsize=16,color=color,weight='bold',va='top')
        for j,(t,b) in enumerate(steps):
            x=.012+(j%4)*.249;y=top-.276-(j//4)*.25
            ax.add_patch(FancyBboxPatch((x,y),.226,.19,boxstyle='round,pad=0.006,rounding_size=.016',lw=1,ec=color,fc='#f4faf7' if k==0 else '#fff7ee'))
            ax.text(x+.009,y+.145,t,color=color,weight='bold',fontsize=12.2,va='center')
            ax.text(x+.009,y+.070,b,fontsize=11.1,va='center',linespacing=1.35)
            if j%4!=3:ax.text(x+.237,y+.097,'›',va='center',ha='center',fontsize=24,color=color)
    finish(fig,1,pdf)
def area(pdf):
    fig=new()
    for idx,(r,name) in enumerate(NOMES.items()):
        s=a[a.regiao==r]
        ax=axes(fig,.005+idx*.249,.14,.241,.71)
        c=s.coluna-s.coluna.min();f=s.linha-s.linha.min()
        z=np.zeros((f.max()+1,c.max()+1))
        z[f,c]=1
        ax.imshow(z,cmap=ListedColormap(['white',palette[idx]]),vmin=0,vmax=1,interpolation='nearest')
        ax.set_axis_off()
        fig.text(.125+.249*idx,.905,name,ha='center',weight='bold',size=15,color=palette[idx])
        fig.text(.125+.249*idx,.105,fmt(len(s))+' recortes',ha='center',size=14,weight='bold')
        fig.text(.125+.249*idx,.041,dec(len(s)*AREA/1e6,2)+' km²',ha='center',size=13)
    finish(fig,2,pdf)
    fig=new();ax=axes(fig,.052,.128,.465,.76)
    d=a[a.conjunto.isin(['treinamento','validacao','teste'])]
    for i,(k,b,col) in enumerate([('treinamento','Treino',blue),('validacao','Validação',green),('teste','Teste',orange)]):
        q=d[d.conjunto==k];ax.scatter(q.coluna,-q.linha,marker='s',s=113,c=col,lw=0)
        fig.text(.57,.82-.26*i,b,color=col,weight='bold',size=19)
        fig.text(.57,.73-.26*i,f'{len(q)} recortes    ·    {dec(len(q)*100/len(d),2)}%',size=17)
        fig.text(.57,.66-.26*i,f'{q.referencias.sum()} segmentos rotulados',size=13)
    ax.set_aspect('equal');ax.set_xlabel('Coluna da grade');ax.set_yticks([-5,-10,-15,-20,-25],labels=['5','10','15','20','25']);ax.set_ylabel('Linha da grade')
    ax.set_title('Área 1   /   206 recortes experimentais',size=14,pad=12)
    fig.text(.57,.045,'Separação mínima entre conjuntos de 129 m',size=12,color=ink)
    finish(fig,3,pdf)
def sample(pdf,key):
    rgb,seg,e,b=chip(key)
    with rio.open(P/'imagens'/(key+'.tif')) as ds:ms=ds.read().astype(float)
    nd=(ms[3]-ms[0])/(ms[3]+ms[0])
    from skimage.feature import canny
    edges=canny(ms[3]/10000.,sigma=1)
    bound=rgb.copy();bound[find_boundaries(seg,mode='inner')]=[255,203,28]
    fig=new()
    for i,(title,img,cmap) in enumerate([('RGB original',rgb,None),('Quickshift',bound,None),('Brilho HSV',ms[:3].max(axis=0),'gray'),('Bordas no NIR',edges,'gray_r'),('NDVI',nd,'RdYlGn'),('Candidatos',b.pred.to_numpy()[seg],ListedColormap(['#ecf0f4',green]))]):
        ax=axes(fig,.041+(i%3)*.306,.525-(i//3)*.485,.302,.392);ax.imshow(img,cmap=cmap,interpolation='nearest');ax.set_title(title,size=13);ax.axis('off')
    finish(fig,4,pdf)
def compare(pdf):
    fig=new();ax=axes(fig,.225,.115,.745,.72);m=tab('comparacao_classificadores')
    y=np.arange(8);grid(ax)
    for j,(k,n,c) in enumerate([('base','Base com NDVI','#9eacbb'),('ajustado','Ajustado com NDVI',orange),('sem_ndvi','Ajustado sem NDVI',green)]):
        ax.barh(y+(j-1)*.23,m[k],height=.2,label=n,color=c)
    ax.set_yticks(y,labels=m.nome);ax.set_xlim(0,1);ax.set_xlabel('F1-macro na validação');ax.invert_yaxis()
    ax.legend(ncol=3,loc='lower center',bbox_to_anchor=(.42,1.03),frameon=False,fontsize=12)
    finish(fig,5,pdf)
    fig=new();t=tab('metricas_teste').iloc[0];ax=axes(fig,.113,.19,.30,.64)
    z=np.array([[t.vn,t.fp],[t.fn,t.vp]])
    ax.imshow(z,cmap='Blues',vmin=0,vmax=45)
    for i,j in np.ndindex(2,2):ax.text(j,i,str(z[i,j]),weight='bold',fontsize=22,ha='center',va='center',color='white' if z[i,j]>22 else ink)
    ax.set_xticks([0,1],['Gramínea','Árvore']);ax.set_yticks([0,1],['Gramínea','Árvore']);ax.set_xlabel('Previsão');ax.set_ylabel('Referência');ax.set_title('Teste  /  Extra Trees sem NDVI',fontsize=14,pad=14)
    roc=pd.read_csv(P/'roc_teste.csv');ax=axes(fig,.585,.17,.375,.675)
    for k,name,c in [(0,'Sem NDVI',blue),(1,'Com NDVI',green)]:
        r=roc[roc.ndvi==k];ax.step(r.fpr,r.tpr,where='post',color=c,lw=2.6,label=name+'   '+dec(tab('metricas_teste').iloc[k].auc))
    ax.plot([0,1],[0,1],'--',color='#9aaabc');ax.set_xlabel('Taxa de falsos positivos');ax.set_ylabel('Sensibilidade');ax.legend(loc='lower right',frameon=False);ax.set_title('Curvas ROC e área sob a curva',pad=14,size=14);ax.grid(color=light)
    finish(fig,6,pdf)
    fig=new();d=pd.read_csv(P/'ndvi_por_bloco.csv')
    ax=axes(fig,.09,.17,.845,.69)
    ax.bar(range(1,17),d.ganho,color=np.where(d.ganho>0,green,orange),width=.65)
    ax.scatter(range(1,17),d.ganho,color=np.select([d.ganho>0,d.ganho<0],[green,orange],default=blue),s=55)
    ax.axhline(0,lw=1,c=ink);ax.set_xticks(range(1,17),labels=d.bloco.str.replace('_','·'));ax.set_xlabel('Bloco espacial (linha · coluna)');ax.set_ylabel('F1 com NDVI menos F1 sem NDVI')
    ax.set_title('Teste por bloco    /    4 ganhos, 11 empates e 1 perda',pad=15,size=17)
    finish(fig,7,pdf)

def height(pdf):
    b=tab('auditoria_chmv2').iloc[:7];fig=new()
    ax=axes(fig,.16,.14,.795,.74)
    x=np.arange(7);z=np.zeros(7)
    for k,c,n in [('porte2',blue,'Acima de 6 m'),('porte1',green,'2 a 6 m'),('abaixo',orange,'Abaixo de 2 m'),('sem_altura','#cdd7e2','Sem altura positiva')]:
        ax.barh(x,b[k]/1000,left=z,height=.62,color=c,label=n)
        z+=b[k].to_numpy()/1000
    ax.set_yticks(x,labels=['Ponto','1 m','2 m','3 m','4 m','5 m','5 m interno']);ax.invert_yaxis()
    ax.legend(ncol=4,loc='lower center',bbox_to_anchor=(.46,1),fontsize=11,frameon=False)
    ax.set_xlabel('Candidatos, em milhares');ax.set_xlim(0,735)
    for k,r in enumerate(b.itertuples()):ax.text(732-r.sem_altura/2000,k,fmt(r.sem_altura),va='center',ha='center',fontsize=11)
    finish(fig,8,pdf)
    fig=new();ax=axes(fig,.06,.10,.4,.82);z=tab('classificacao_porte').iloc[:2];ax.pie(z.total,colors=[green,blue],startangle=90,counterclock=False,wedgeprops={'width':.24,'edgecolor':'white'})
    ax.text(0,.035,fmt(z.total.sum()),fontsize=24,ha='center',weight='bold');ax.text(0,-.15,'elegíveis',ha='center',fontsize=15)
    for i,name in enumerate(['De 2 a 6 metros','Acima de 6 metros']):
        fig.text(.5,.79-i*.33,name,size=18,color=[green,blue][i],weight='bold')
        fig.text(.5,.675-i*.33,fmt(z.iloc[i].total)+'    ·    '+dec(z.iloc[i].percentual,2)+'%',size=22)
    fig.text(.5,.105,'O denominador inclui somente segmentos\ncom altura estimada de pelo menos 2 m.',size=13)
    finish(fig,9,pdf)
    fig=new();ax=axes(fig,.225,.12,.72,.735)
    z=tab('proximidade_rede');y=np.arange(4)
    for k,col,label in [(1,green,'2 a 6 m'),(2,blue,'Acima de 6 m')]:
        q=z[z.porte==k].set_index('regiao').loc[list(NOMES.keys())];x=y+(k-1.5)*.33
        ax.barh(x,q.percentual,height=.28,label=label,color=col)
        for pos,nn in zip(x,q.percentual):ax.text(nn+.23,pos,dec(nn,2)+'%',va='center',size=12,color=col)
    grid(ax);ax.set_yticks(y,labels=list(NOMES.values()));ax.set_xlim(0,24);ax.invert_yaxis();ax.set_xlabel('Percentual a até 3 m da rede aérea, por porte');ax.legend(ncol=2,frameon=False,bbox_to_anchor=(.50,1),loc='lower center')
    finish(fig,11,pdf)
    fig=new();ax=axes(fig,.09,.16,.85,.68)
    df=pd.read_csv(P/'campo.csv')
    for name,c,b,mark in [('manual_informado_m',ink,'HeightCzech','o'),('r5',green,'CHMv2 · 5 m','D'),('ETH2020_m',orange,'ETH 2020','s')]:
        ax.scatter(range(1,11),df[name],s=88,facecolors='white',edgecolors=c,lw=2.5,label=b,marker=mark)
    ax.set_xticks(range(1,11),labels=[f'{i:02d}' for i in range(1,11)]);ax.set_ylabel('Altura (m)');ax.set_xlabel('Árvore da Candangolândia');ax.legend(ncol=3,loc='lower center',bbox_to_anchor=(.5,1),frameon=False);ax.grid(axis='y',color=light);ax.set_axisbelow(True)
    finish(fig,12,pdf)
def cases(pdf):
    c=u[u.pred==1].copy()
    c['igual']=c.duplicated(['mx','my'],False)&(c.h5>0)
    c['borda']=0.
    t=a.set_index('id_recorte')
    c['borda']=np.minimum(np.abs((c.x-t.x_min.iloc[0])%129-64.5),66)
    c['borda']=np.maximum(c.borda,np.abs((c.y-t.y_min.iloc[0])%129-64.5))
    fp=pd.read_csv(P/'conferencia_referencias.csv').query("conjunto=='teste' and classe==0 and pred==1")
    fp=set(fp.id_recorte+'_'+fp.sid.astype(str))
    choices=[
        ('Porte de 2 a 6 m',0,(c.porte==1)&c.interno&(c.rede>0)),
        ('Altura acima de 6 m',1,(c.porte==2)&c.interno&(c.rede>0)),
        ('Máximo igual a zero',2,c.h5==0),
        ('Altura inferior a 2 m',3,(c.h5>0)&(c.h5<2)),
        ('Altura recuperada fora do segmento',1,(c.h0==0)&(c.h5>=5)&(c.restrito==0)),
        ('Falso positivo confirmado pelo rótulo',0,(c.id_recorte+'_'+c.sid.astype(str)).isin(fp)),
        ('Mesmo pixel máximo em vários segmentos',3,c.igual&(c.porte==2))]
    rows=[]
    for j,(title,ri,sel) in enumerate(choices):
        reg=list(NOMES)[ri]
        sub=c[sel&(c.regiao==reg)]
        options=sub[(sub.borda<43)&(sub.pixels>100)&(sub.pixels<700)]
        if not len(options):options=sub.sort_values('borda').iloc[:1]
        p=options.sample(1,random_state=42).iloc[0]
        rows.append(dict(figura=13+j,caso=title,**p.to_dict()))
        key=p.id_recorte;rgb,seg,e,b=chip(key)
        tr=Transformer.from_crs(3857,EPSG,always_xy=True)
        with rio.open('real/chm/'+fonte_chm(reg)+'.tif') as ch:
            box=transform_bounds(EPSG,ch.crs,p.x-24,p.y-24,p.x+24,p.y+24)
            w=from_bounds(*box,transform=ch.transform).round_offsets().round_lengths()
            z=ch.read(1,window=w);r,k=np.indices(np.array(z.shape)+1)
            X,Y=tr.transform(*(ch.window_transform(w)*(k,r)))
        fig=new();fig.text(.04,.90,title,size=19,weight='bold',color=blue)
        fig.text(.04,.825,f'{NOMES[reg]}    /    {key}    /    Segmento {p.sid}',size=13)
        for n,txt in enumerate(['RGB','Segmentação','Classificação','CHMv2 (m)']):
            ax=axes(fig,.03+n*.243,.242,.225,.452)
            if n<3:ax.imshow(rgb,extent=e)
            if n==1:
                edges=find_boundaries(seg,mode='inner')
                ax.imshow(np.ma.masked_where(~edges,edges.astype(float)),extent=e,cmap=ListedColormap(['#faf9c6']),alpha=.87,interpolation='none')
            if n==2:
                k=b.pred.to_numpy()[seg]
                ax.imshow(np.ma.masked_where(k==0,k),extent=e,cmap=ListedColormap(['#32de87']),alpha=.56,interpolation='none')
            if n==3:
                z=np.ma.masked_where(z==255,z)
                im=ax.pcolormesh(X,Y,z,cmap='viridis',vmin=0,vmax=max(8,int(z.max())),rasterized=True)
                cb=fig.colorbar(im,cax=axes(fig,.77,.156,.205,.022),orientation='horizontal');cb.ax.tick_params(labelsize=9)
            if n>0:
                ax.contour(np.arange(258)*.5+e[0]+.25,e[3]-.25-np.arange(258)*.5,seg==p.sid,levels=[.5],colors=['#ff802f'],linewidths=1.6)
                ax.add_patch(Circle((p.x,p.y),5,fill=False,edgecolor='white',lw=1.9));ax.plot(p.x,p.y,'o',ms=5,mec='black',mfc='white')
            if n==3 and p.h5>0:ax.plot(p.mx,p.my,'*',ms=13,mec='black',mfc='#ffca35')
            ax.set_xlim(p.x-15,p.x+15);ax.set_ylim(p.y-15,p.y+15);ax.set_aspect('equal');ax.axis('off');ax.set_title(txt,fontsize=12.5)
        fig.text(.04,.145,'Ponto e círculo de 5 m em branco. Contorno do segmento em laranja.',size=12)
        fig.text(.04,.067,f'Centro {int(p.h0)} m   /   Máximo {int(p.h5)} m   /   '+(f'Estrela a {dec(p.distmax,2)} m do ponto' if p.h5>0 else 'Zero ambíguo, sem porte atribuído'),size=13,weight='bold')
        finish(fig,13+j,pdf)
    pd.DataFrame(rows).to_csv(P/'amostras_visuais.csv',index=False)
    return rows
def network(key,pdf):
    rgb,seg,e,b=chip(key)
    reg=b.regiao.iloc[0]
    fig=new()
    g=gpd.read_file(P/'rede'/(reg+'.gpkg'),layer='linhas',bbox=(e[0],e[2],e[1],e[3]))
    for i,t in enumerate(['Imagem original','Portes elegíveis','Distância à rede']):
        ax=axes(fig,.02+i*.327,.143,.302,.705);ax.imshow(rgb,extent=e)
        if i:
            z=b.porte.to_numpy()[seg] if i==1 else np.where(b.porte>0,b.rede,0)[seg]
            ax.imshow(np.ma.masked_where(z==0,z),extent=e,cmap=ListedColormap([green,'#4786ff'] if i==1 else ['#ed2860','#ffbc2e']),alpha=.80,vmin=1,vmax=2,interpolation='none')
        if i==2:
            g.plot(ax=ax,color='white',linewidth=2.8);g.plot(ax=ax,color='#2a245a',linewidth=1.25)
        ax.set_xlim(e[:2]);ax.set_ylim(e[2:]);ax.axis('off');ax.set_title(t,fontsize=14)
    fig.legend(handles=[Patch(color=c,label=t) for c,t in [(green,'2 a 6 m'),('#4786ff','Acima de 6 m'),('#ed2860','Interseção'),('#ffbc2e','Lateral até 3 m')]]+[Line2D([0],[0],color='#2a245a',label='Rede aérea')],ncol=5,loc='lower center',frameon=False,bbox_to_anchor=(.50,.038))
    fig.text(.5,.952,NOMES[reg]+'    /    '+key,ha='center',weight='bold',fontsize=14)
    finish(fig,10,pdf)
def extra(pdf):
    fig=new()
    for i,regs in enumerate([list(NOMES)[:2],list(NOMES)[2:]]):
        ax=axes(fig,.08+.50*i,.16,.385,.68)
        for r in regs:
            s=a[a.regiao==r]
            from matplotlib.collections import PolyCollection
            q=[[(t.x_min/1000,t.y_min/1000),(t.x_max/1000,t.y_min/1000),(t.x_max/1000,t.y_max/1000),(t.x_min/1000,t.y_max/1000)] for t in s.itertuples()]
            ax.add_collection(PolyCollection(q,facecolor=palette[list(NOMES).index(r)],edgecolor='white',lw=.18,label=NOMES[r],rasterized=True))
        ax.autoscale();ax.set_aspect('equal');ax.set_xlabel('Leste (km)');ax.set_ylabel('Norte (km)');ax.legend(ncol=2,loc='lower center',bbox_to_anchor=(.5,1.02),fontsize=11,frameon=False)
        ax.ticklabel_format(useOffset=False,style='plain')
    fig.text(.5,.017,'SIRGAS 2000   /   UTM 22S     •     Cada célula mede 129 m de lado. As duas vistas usam escalas distintas.',ha='center',fontsize=11)
    finish(fig,20,pdf)
    fig=new()
    d=pd.read_csv(P/'alometria_recalculada.csv').query("bloco=='500m' and alvo=='raio5' and familia!='Selecao_aninhada'").sort_values('mae')
    ax=axes(fig,.23,.12,.735,.775)
    y=np.arange(len(d));ax.scatter(d.mae,y,s=80,c=[green]+[blue]*(len(d)-1))
    ax.set_yticks(y,labels=[{'Logaritmico':'Logarítmico','Logistico':'Logístico','Cubico':'Cúbico','Quadratico':'Quadrático','Curva_S':'Curva S','Controle_constante':'Controle constante'}.get(s,s) for s in d.familia])
    ax.axvline(d.mae.min(),color=green,ls='--');ax.invert_yaxis();grid(ax);ax.set_xlabel('Erro absoluto médio em relação ao CHMv2 de 5 m (m)')
    ax.set_title('Análise anterior   /   257 pontos e blocos de 500 m',size=15)
    finish(fig,21,pdf)

if __name__=='__main__':
    # Cada página é gravada separadamente para respeitar a ordem e permitir revisão.
    import fitz
    class Parts:
        def savefig(self,fig,dpi):pass
    original=finish
    def finish(fig,n,pdf):
        fig.savefig(F/f'{n:02d}.pdf',dpi=165)
        original(fig,n,Parts())
    pdf=None
    aa=a[(a.regiao==TREINO)&(a.porte1>=12)&(a.porte2>=20)].sort_values('proximos',ascending=False)
    key=aa.iloc[0].id_recorte;print(key)
    flow(pdf);area(pdf);sample(pdf,key);compare(pdf);height(pdf);network(key,pdf);cases(pdf);extra(pdf)
    atlas=fitz.open()
    for n in range(1,22):
        with fitz.open(F/f'{n:02d}.pdf') as sec:atlas.insert_pdf(sec)
    atlas.save(P/'atlas_258.pdf',garbage=4,deflate=True)

