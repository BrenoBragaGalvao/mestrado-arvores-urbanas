"""Ajuste em quatro dobras espaciais, seleção na validação externa às dobras e teste reservado."""
from particionar import *
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier,ExtraTreesClassifier,HistGradientBoostingClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import ParameterSampler
from sklearn.metrics import roc_auc_score,roc_curve,f1_score,confusion_matrix
from concurrent.futures import ProcessPoolExecutor
import warnings,joblib,time,sys
alg={'LR':LogisticRegression,'KNN':KNeighborsClassifier,'ET':ExtraTreesClassifier,'HGB':HistGradientBoostingClassifier,'SVM':SVC,'NB':GaussianNB,'RF':RandomForestClassifier,'Dummy':DummyClassifier}
historico=dict(zip(alg,[.7939,.6982,.6512,.6303,.5270,.5214,.4837,.3201]))
nome=dict(zip(alg,['Regressão logística','KNN','Extra Trees','HistGradientBoosting','SVM RBF','Gaussian Naive Bayes','Random Forest','Dummy']))
tree=dict(n_estimators=100,max_depth=4,min_samples_leaf=15,max_features=1.)
antes=dict(LR=dict(C=.1,max_iter=3000,escala=True),KNN=dict(n_neighbors=35,escala=True),ET=tree,RF=tree,HGB=dict(max_leaf_nodes=3,max_iter=60,learning_rate=.05,min_samples_leaf=30,l2_regularization=5.),SVM=dict(C=.2,escala=True),NB=dict(var_smoothing=.001),Dummy=dict(strategy='most_frequent'))
pesos=[None,'balanced']
T=dict(n_estimators=[80,150,250],max_depth=[2,4,8,None],min_samples_leaf=[1,3,8,15,24],min_samples_split=[2,5,12,25],max_features=['sqrt',.67,1.0],class_weight=pesos)
grids=dict(
 LR=[dict(C=[.001,.01,.05,.1,.5,1,5,10,100],l1_ratio=[0.],solver=['lbfgs','liblinear'],max_iter=[1000,3000],class_weight=pesos,escala=[True]),
     dict(C=[.01,.1,.5,1,5,10,100],l1_ratio=[1.,.5],solver=['saga'],max_iter=[2000,4000],class_weight=pesos,escala=[True])],
 KNN=dict(n_neighbors=[3,5,9,11,15,19,25,31,35,45,53,65],weights=['uniform','distance'],p=[1,2],escala=[False,True]),
 ET=T, RF={**T,'bootstrap':[True,False]},
 HGB=dict(learning_rate=[.02,.05,.1,.2],max_iter=[40,80,150],max_depth=[2,4,8,None],max_leaf_nodes=[3,7,15,31],min_samples_leaf=[5,10,20,30],l2_regularization=[0.,.1,1.,5.,10.]),
 SVM=dict(C=[.01,.05,.1,.2,.5,1,5,10,50,100],gamma=['scale','auto',.001,.01,.1,.5,1.,5.],class_weight=pesos,escala=[False,True]),
 NB=dict(var_smoothing=list(map(float,np.logspace(-12,-1,12))),priors=[None,[.5,.5]],escala=[False,True]))
def build(k,params):
    p=params.copy()
    scaler=StandardScaler() if p.pop('escala',False) else 'passthrough'
    if k not in ('KNN','NB'):p.update(random_state=SEMENTE)
    return Pipeline([('escala',scaler),('modelo',alg[k](**p))])
def prediction(m,x):
    assert list(m.classes_)==[0,1]
    s=m.decision_function(x) if isinstance(m[-1],SVC) else m.predict_proba(x)[:,1]
    pred=m.predict(x).astype(int)
    assert np.isfinite(s).all()
    if not isinstance(m[-1],SVC):assert np.array_equal(pred,s>.5)
    return pred,s
def metric(y,p,s):
    tn,fp,fn,tp=confusion_matrix(y,p,labels=[0,1]).ravel().tolist()
    a=2*tp/max(1,2*tp+fp+fn);g=2*tn/max(1,2*tn+fp+fn)
    sen=tp/max(1,tp+fn); spe=tn/max(1,tn+fp)
    f1=(a+g)/2
    assert abs(f1-f1_score(y,p,average='macro',labels=[0,1],zero_division=0))<1e-10
    return dict(n=len(y),arvores=int(sum(y)),gramineas=int(len(y)-sum(y)),vn=tn,fp=fp,fn=fn,vp=tp,f1=f1,f1_arvore=a,f1_graminea=g,acuracia=(tn+tp)/len(y),balanceada=(sen+spe)/2,precisao=tp/max(1,tp+fp),revocacao=sen,especificidade=spe,auc=roc_auc_score(y,s) if np.unique(y).size==2 else np.nan)
def macro(t):
    a,b,c,d=np.moveaxis(t,-1,0)
    return d/np.maximum(1,2*d+b+c)+a/np.maximum(1,2*a+b+c)
def atest(df,m,k,ndvi,tipo,role):
    conf=dict(modelo=k,ndvi=ndvi,tipo=tipo,conjunto=role)
    x=df[CAMPOS[:2+ndvi]].to_numpy();y=df.y.to_numpy()
    pred,s=prediction(m,x)
    prev=df[['id_seg','id_recorte','sid','bloco','y']].copy().assign(pred=pred,score=s,**conf)
    res={**conf,**metric(y,pred,s)}
    block=[]
    for id,b in prev.groupby('bloco'):
        block.append(dict(bloco=id,**conf,**metric(b.y.to_numpy(),b.pred.to_numpy(),b.score.to_numpy())))
    B=pd.DataFrame(block)
    counts=B[['vn','fp','fn','vp']].to_numpy()
    boot=macro(counts[np.random.default_rng(42).integers(0,len(B),(4000,len(B)))].sum(1))
    res.update(blocos=len(B),dp_blocos=B.f1.std(),ic_inf=np.quantile(boot,.025),ic_sup=np.quantile(boot,.975))
    fpr,tpr,thr=roc_curve(y,s)
    return res,prev,B,pd.DataFrame(dict(fpr=fpr,tpr=tpr,limiar=thr,**conf))
def train(arg):
    k,ndvi=arg
    arq=P/'treinos'/(k+str(ndvi)+'.joblib')
    df=pd.read_csv(P/'referencias_treinamento.csv')
    x=df[CAMPOS[:2+ndvi]].to_numpy();y=df.y.to_numpy()
    assert np.isfinite(x).all() and df.id_seg.is_unique
    params=[antes[k]]+([] if k=='Dummy' else list(ParameterSampler(grids[k],n_iter=32,random_state=42)))
    folds=[(df['cv'+str(i)]=='ajustar',df['cv'+str(i)]=='avaliar') for i in range(4)]
    resultados=[]
    for i,p in enumerate(params):
        scores=[];auc=[];treino=[]
        with warnings.catch_warnings(record=True) as log:
            warnings.simplefilter("always")
            for tr,va in folds:
                m=build(k,p).fit(x[tr],y[tr])
                pred,s=prediction(m,x[va])
                scores.append(f1_score(y[va],pred,average="macro"))
                auc.append(roc_auc_score(y[va],s))
                treino.append(f1_score(y[tr],m.predict(x[tr]),average='macro'))
        resultados.append(dict(modelo=k,ndvi=ndvi,i=i,parametros=json.dumps(p,ensure_ascii=False,sort_keys=True),f1_ajuste=np.mean(treino),media=np.mean(scores),dp=np.std(scores,ddof=1),auc=np.mean(auc),alertas=' | '.join(sorted(set(str(w.message) for w in log))),**{f'dobra{j+1}':v for j,v in enumerate(scores)}))
    best=min(resultados,key=lambda t:(-t['media'],t['dp'],t['i']))
    modelos={}
    for tipo,i in [('base',0),('ajustado',best['i'])]:modelos[tipo]=build(k,params[i]).fit(x,y)
    joblib.dump((resultados,best,modelos),arq)
    print(k,ndvi,best['i'],round(best['media'],4),flush=True)
def salvar(res,role):
    tab=pd.DataFrame([r[0] for r in res])
    tab.to_csv(P/f'metricas_{role}.csv',index=False)
    for i,n in enumerate(['previsoes','blocos','roc'],1):pd.concat([r[i] for r in res]).to_csv(P/f'{n}_{role}.csv',index=False)
    return tab
def validar():
    df=pd.read_csv(P/'referencias_validacao.csv')
    res=[];busca=[];otimos=[]
    for k in alg:
        for ndvi in (0,1):
            trials,best,models=joblib.load(P/'treinos'/(k+str(ndvi)+'.joblib'))
            busca+=trials;otimos.append(best)
            for tipo,m in models.items():res.append(atest(df,m,k,ndvi,tipo,'validacao'))
    pd.DataFrame(busca).to_csv(P/'busca.csv',index=False)
    pd.DataFrame(otimos).to_csv(P/'hiperparametros_otimizados.csv',index=False)
    tab=salvar(res,'validacao')
    a=tab.query("tipo=='ajustado' and modelo!='Dummy'").sort_values(['f1','auc','dp_blocos'],ascending=[False,False,True],kind='stable').iloc[0]
    print(tab.query("tipo=='ajustado'")[['modelo','ndvi','f1','auc']])
    comp=[]
    for k in alg:
        b=tab.query('modelo==@k and ndvi==1').set_index('tipo').f1
        comp.append(dict(modelo=k,nome=nome[k],historico=historico[k],base=b['base'],ajustado=b.ajustado,ganho=b.ajustado-b['base'],sem_ndvi=tab.query("modelo==@k and ndvi==0 and tipo=='ajustado'").iloc[0].f1))
    pd.DataFrame(comp).to_csv(P/'comparacao_classificadores.csv',index=False)
    cfg=dict(modelo=a.modelo,nome=nome[a.modelo],ndvi=int(a.ndvi),atributos=CAMPOS[:2+int(a.ndvi)],limiar=0 if a.modelo=='SVM' else .5,particao=assinatura(P/'particoes.csv'),validacao=assinatura(P/'metricas_validacao.csv'),modelos={})
    for use in (0,1):
        model=joblib.load(P/'treinos'/(a.modelo+str(use)+'.joblib'))[2]['ajustado']
        dest=P/f'congelado_{use}.joblib'
        joblib.dump(model,dest)
        cfg['modelos'][str(use)]=dict(sha256=assinatura(dest),pipeline=str(model),parametros=next(x['parametros'] for x in otimos if x['modelo']==a.modelo and x['ndvi']==use))
    salvar_json(P/'selecao.json',cfg)
    b=1-cfg['ndvi']
    tr=pd.read_csv(P/'referencias_treinamento.csv')
    p=json.loads(cfg['modelos'][str(1-b)]['parametros'])
    m=build(cfg['modelo'],p).fit(tr[CAMPOS[:2+b]].to_numpy(),tr.y.to_numpy())
    joblib.dump(m,P/'contraste.joblib')
    salvar_json(P/'plano_ablacao.json',dict(ndvi=b,parametros=p,sha256=assinatura(P/'contraste.joblib'),selecao=assinatura(P/'selecao.json')))
def teste():
    cfg=json.loads((P/'selecao.json').read_text())
    assert assinatura(P/'particoes.csv')==cfg['particao'] and assinatura(P/'metricas_validacao.csv')==cfg['validacao']
    if (P/'metricas_teste.csv').exists():raise FileExistsError('Teste já registrado')
    ab=json.loads((P/'plano_ablacao.json').read_text())
    assert assinatura(P/'contraste.joblib')==ab['sha256'] and assinatura(P/'selecao.json')==ab['selecao']
    df=pd.read_csv(P/'referencias_teste.csv')
    res=[]
    for b in (0,1):
        destino=P/f'congelado_{b}.joblib'
        assert assinatura(destino)==cfg['modelos'][str(b)]['sha256']
        res.append(atest(df,joblib.load(destino),cfg['modelo'],b,'ajustado','teste'))
    fix=atest(df,joblib.load(P/'contraste.joblib'),cfg['modelo'],ab['ndvi'],'parametros_fixos','teste')
    salvar([fix],'contraste')
    t=salvar(res,'teste')
    print(t.to_string(index=False))
    t=t[['ndvi','f1','acuracia','auc']].copy()
    t.loc[2]=[2]+(t.iloc[1,1:]-t.iloc[0,1:]).tolist()
    t.ndvi=['sem','com','com menos sem']
    t.to_csv(P/'impacto_ndvi.csv',index=False)
if __name__=='__main__':
    assert assinatura(P/'particoes.csv')==json.loads((P/'particao.json').read_text())['sha256']
    if sys.argv[1]=='ajustar':
        (P/'treinos').mkdir(exist_ok=True)
        tasks=[(k,i) for k in alg for i in (0,1) if not (P/'treinos'/(k+str(i)+'.joblib')).exists()]
        with ProcessPoolExecutor(4) as pool:list(pool.map(train,tasks))
        validar()
    elif sys.argv[1]=='teste':teste()

