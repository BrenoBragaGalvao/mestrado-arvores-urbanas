from common import *
import fitz,unicodedata,hashlib,sys
from bs4 import BeautifulSoup
from sklearn.metrics import f1_score,roc_auc_score,confusion_matrix,accuracy_score,balanced_accuracy_score,precision_score,recall_score,auc,precision_recall_curve
from pathlib import Path
import pyarrow.parquet as pq
L=Path('auditoria');L.mkdir(exist_ok=True)
def save(df,name):df.to_csv(L/(name+'.csv'),index=False,encoding='utf-8-sig')
def norm(x):return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',str(x).lower()))
md=Path('release/README.md').read_text()
site=BeautifulSoup(Path('release/docs/index.html').read_text(),'html.parser')
for path in re.findall(r'\]\(([^)]+)\)',md):
 if path.startswith('#'):assert 'id="'+path[1:]+'"' in md
 elif not path.startswith('http'):assert (Path('release')/path).exists()
for x in site.find_all(['img','a']):
 u=x.get('src',x.get('href'))
 if u.startswith('#'):assert site.find(id=u[1:]) is not None
 elif not u.startswith('http'):assert (Path('release/docs')/u).is_file()
for path in ('release','site_local'):
 for link in BeautifulSoup(Path(path+'/docs/index.html').read_text(),'html.parser').find_all(['a','img']):
  href=link.get('href',link.get('src'))
  if not href.startswith(('http','#')):assert Path(path+'/docs/'+href).exists()
docs={}
for k,name in [('Artigo','Artigo_IEEE'),('Dissertação','Dissertacao'),('Defesa','Defesa')]:
 doc=fitz.open('saida/'+name+'_R256.pdf');docs[k]=[norm(x.get_text()) for x in doc]
 for x in doc:
  assert x.get_text().strip()
  for a1 in x.get_links():
   if a1['kind']==1:assert 0<=a1['page']<len(doc)
 if k=='Defesa':
  assert len(doc)==58 and len(doc[1].get_links())>=8
  print('Índice',[(i.get('page',-1)+1) for i in doc[1].get_links()])
docs['Site']=[norm(site.get_text())];docs['README']=[norm(md)]
checks=[
('Título',tit),('Áreas','Sagrada Família|Lomba Grande|Cristo Rei'),('Dimensões','256|128'),('Recortes','5.698|5.023'),('Segmentos','1.179.357|861.435'),('Classes','árvore|gramínea'),('Rotulagem','510|468|1.200'),('Divisão espacial','3.813|780|853|252'),('Classificadores','KNN|SVM|Gaussian|HistGradientBoosting|Random Forest|Dummy|Regressão logística|Extra Trees'),('Modelo escolhido','Extra Trees|0,8879'),('Experimento 1','0,8242|0,8274'),('Experimento 2','0,8313|0,8954|443'),('F1-macro interno','0,7818|0,8403'),('AUC-ROC externa','0,9726'),('Efeito do NDVI','NDVI|6,41|5,85'),('Altura','1,60|2,76|1,30'),('Alometria','alom|11|257'),('Rede','19.116|8.503|10.613'),('Limitações','provis|extern'),('Conclusões','vistoria|campo'),('Originalidade','originalidade|contribui'),('Evidência pareada','260|0,8558|0,8952'),('Referências','Roberts|Tuia|Qian|Ploton'),('Autoria e fontes','Breno Braga Galvão|ANEEL|Jilin'),('Validade externa','147|34|IA')]
items=[]
for k,crit in checks:
 entry=dict(item=k,marcadores=crit)
 for d,pgs in docs.items():
  hit=[];missing=[]
  for g in crit.split('|'):
   hits=[i+1 for i,s in enumerate(pgs) if norm(g) in s]
   if hits:hit.append(hits[0])
   else:missing.append(g)
  entry[d]='p. '+', '.join(str(i) for i in sorted(set(hit))) if len(pgs)>1 else 'texto'
  if missing:print('Verificar',k,d,missing);entry[d]='rever '+','.join(missing)
 items.append(entry)
save(pd.DataFrame(items),'matriz_cinco_materiais')
orig=pd.read_csv('prev/out/previsoes_teste.csv')
for j in [0,1]:
 b=orig.query("modelo=='ET' and ndvi==@j and tipo=='ajustado'")
 print('Histórico',len(b),f1_score(b.y,b.pred,average='macro'),roc_auc_score(b.y,b.score))
assert len(b)==76
# Reproducibility of raw reference-level metrics and extended weighted summaries.
pr=pd.read_csv(P/'previsoes.csv').query("regime=='ampliado' and k=='ET'")
summary=[];byset=[];bytile=[]
for e in ['E1','E2']:
 for j in [0,1]:
  local=pd.read_csv(P/f'{e}_recortes_{j}.csv')
  for key in ['0','1','2','3','externas','geral','humanas']:
   u=pr[(pr.exp==e)&(pr.ndvi==j)];v=local[local.em_teste]
   if key.isdigit():u=u[u.reg==int(key)];v=v[v.reg==int(key)]
   elif key=='externas':u=u[u.reg>0];v=v[v.reg>0]
   elif key=='humanas':u=u[u.fonte=='pesquisador'];v=v[v.reg==0]
   assert u.id.is_unique
   ix=u.groupby('tile').y.nunique()
   for wt in ([False,True] if key in ['1','2','3','externas'] else [False]):
    w=u.peso if wt else None
    tp=confusion_matrix(u.y,u.pred,labels=[0,1],sample_weight=w).ravel()
    cr=precision_recall_curve(u.y,u.score,sample_weight=w)
    result=dict(experimento=e,ndvi=j,regiao=nome(key),peso_inverso=wt,recortes_validos=int(a.validos.iloc[int(key)]) if key.isdigit() else (5023 if key=='externas' else (675 if key=='humanas' else 5698)),teste=len(v),com_leitura=len(ix),com_metrica=(ix==2).sum(),cobertura_pct=100*len(ix)/len(v),cobertura_duas_classes_pct=100*(ix==2).sum()/len(v),blocos_com_leitura=u.bloco.nunique(),segmentos=len(u),arvores=u.y.sum(),gramineas=len(u)-u.y.sum(),originais=(u.fonte=='pesquisador').sum(),ia=(u.fonte=='IA_RGB').sum(),vn=tp[0],fp=tp[1],fn=tp[2],vp=tp[3],f1_macro=f1_score(u.y,u.pred,average='macro',sample_weight=w),auc_roc=roc_auc_score(u.y,u.score,sample_weight=w),auc_pr=auc(cr[1],cr[0]),acuracia=accuracy_score(u.y,u.pred,sample_weight=w),balanceada=balanced_accuracy_score(u.y,u.pred,sample_weight=w))
    for i,cl in enumerate(['graminea','arvore']):
     for metric,fn in [('precisao',precision_score),('recall',recall_score),('f1',f1_score)]:result[metric+'_'+cl]=fn(u.y,u.pred,pos_label=i,sample_weight=w,zero_division=0)
    # Same stratification and same draws as fonte.py
    rng=np.random.default_rng(8801);tab=np.zeros((1000,4))
    for _,grp in u.groupby('reg'):
     bk,ii=np.unique(grp.bloco,return_inverse=True);m=len(bk);ww=rng.multinomial(m,np.ones(m)/m,size=1000)
     mat=np.zeros((m,4));np.add.at(mat,(ii,grp.y.values*2+grp.pred.values),grp.peso.values if wt else 1);tab+=ww@mat
    tn,fp,fn1,tp=tab.T
    with np.errstate(divide='ignore',invalid='ignore'): boot=tp/(2*tp+fp+fn1)+tn/(2*tn+fp+fn1)
    boot[(tp+fn1==0)|(tn+fp==0)]=np.nan
    result['ic95_inf'],result['ic95_sup']=np.nanpercentile(boot,[2.5,97.5]);result['reamostragens_validas']=np.isfinite(boot).sum()
    if not wt:
     rr1=R[(R.exp==e)&(R.grupo==key)].iloc[0]
     assert np.isclose(result['f1_macro'],rr1['com' if j else 'sem'])
     if j:assert np.isclose(result['ic95_inf'],rr1.li)
    summary.append(result)
  filt=pr[(pr.exp==e)&(pr.ndvi==j)]
  assert np.array_equal(local[local.em_teste].tile.sort_values().values, np.sort(local.loc[local.em_teste,'tile'].unique()))
  assert local.n.sum()==len(filt)
  for tile,v in filt.groupby('tile'):
   line=local[local.tile==tile].iloc[0]
   assert len(v)==line.n and np.array_equal(confusion_matrix(v.y,v.pred,labels=[0,1]).ravel(),line[['vn','fp','fn','vp']].values)
   if v.y.nunique()==2:assert np.isclose(f1_score(v.y,v.pred,average='macro'),line.f1) and np.isclose(roc_auc_score(v.y,v.score),line.auc)
   else:assert pd.isna(line.f1) and pd.isna(line.auc)
  assert (local.loc[local.n==0,['f1','acuracia','auc']].isna()).all().all()
  bytile.append(local.assign(experimento=e,ndvi=j))
save(pd.DataFrame(summary),'desempenho_regional');save(pd.concat(bytile),'metricas_por_recorte')
v=pd.read_csv('prev/out/recortes_aceitos.csv');k=pd.read_csv('prev/out/todos_pontos.csv');rows=[]
for i,z in enumerate(pd.read_csv(P/'mapa.csv').groupby('reg').regiao.first()):
 for j,st in ([('T','treinamento'),('V','validacao'),('E','teste'),('B','faixa'),('M','mapeamento')] if not i else [('X','mapeamento')]):
  old=v[(v.regiao==z)&(v.conjunto==st)]
  no=k[k.id_recorte.isin(old.id_recorte)]
  new=C.query("exp=='E2' and uso==@j and reg==@i").sum(numeric_only=True)
  row={'regiao':nome(i),'grupo':j,'uso_258':st,'uso_256':dict(T='treino',V='validação',E='teste interno',B='separação',M='redistribuídos',X='teste externo')[j]}
  for nm,first,second in [('recortes',len(old),new.tiles),('segmentos',old.segmentos.sum(),new.segmentos),('pontos',len(no),new.pontos),('unicos',no.id_seg.nunique(),new.originais+new.ia*0+(20 if j=='B' else 8 if j=='T' else 4 if j=='E' else 0)),('originais_utilizados',no.id_seg.nunique() if j!='B' else 0,new.originais),('novas_humanas',0,0),('IA',0,new.ia),('pseudo_auxiliar',0,new.pseudo),('leitura',old.referencias.gt(0).sum() if j!='B' else 0,new.rec_ref),('blocos',old.bloco.nunique(),new.blocos),('blocos_com_leitura',old.bloco.nunique() if j!='B' else 0,new.bl_ref),('n',int(old.referencias.sum()) if j!='B' else 0,new.n),('A',int(old.arvores.sum()) if j!='B' else 0,new.A),('G',int(old.gramineas.sum()) if j!='B' else 0,new.G)]:
   row.update({nm+'_258':int(first),nm+'_256':int(second),nm+'_dif':int(second-first),nm+'_pct':(second-first)/first*100 if first else np.nan})
  rows.append(row)
save(pd.DataFrame(rows),'comparacao_historica_e2')
geo=pd.read_parquet(P/'segmentos.parquet',columns=['reg','classe','h0','h1','h2','h3','h4','h5','h6','rede','max_interno','ndvi','mascara_rgbnir','candidato'])
assert geo.candidato.sum()==861435
print('RGB NIR sem NDVI',geo.mascara_rgbnir.sum())
sens=[]
for k in range(7):
 for idx in [0,1,2,3,4]:
  obj=geo[(geo.classe==2)&((geo.reg==idx) if idx<4 else True)];ht=obj['h'+str(k)]
  sens.append(dict(regiao=nome(idx) if idx<4 else 'Total',raio=['ponto','1 m','2 m','3 m','4 m','5 m','5 m interno'][k],arvores=len(obj),zero=(ht==0).sum(),ausente=ht.isna().sum(),medios=ht.between(2,6).sum(),altos=(ht>6).sum(),triagem=((ht>=2)&(obj.rede>0)).sum(),alto_proximo=((ht>6)&(obj.rede>0)).sum()))
save(pd.DataFrame(sens),'sensibilidade_altura')
print(pd.DataFrame(sens).query("regiao=='Total'")[['raio','triagem','alto_proximo']])
print('Fim da conferência quantitativa')

