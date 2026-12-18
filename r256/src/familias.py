"""Ajuste em quatro dobras espaciais, seleção na validação externa às dobras e teste reservado."""
import numpy as np
SEMENTE=42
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
