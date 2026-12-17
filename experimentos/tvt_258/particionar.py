"""Partição espacial pela geometria e frequência dos rótulos, sem pontuações de modelos."""
from grade_258 import *
from itertools import combinations,permutations
from scipy.spatial.distance import cdist
import rasterio as rio
P,R=Path('out'),Path('real')
ROLES=['treinamento','validacao','teste']
def rotular():
    grade=Grade(*json.loads((P/"origens.json").read_text())["origem"])
    manifest=pd.read_csv(P/'parcial_area1_caxias.csv').set_index('id_recorte')
    pts=[]
    for y,name in enumerate(['Grama','Arvores']):
        orig=gpd.read_file(R/'area1'/(name+'.gpkg'))
        assert orig.is_valid.all() and (orig.geom_type=='Point').all()
        for num,p in enumerate(orig.to_crs(EPSG).geometry):
            i,j=grade.celula(p.x,p.y)
            sr=grade.chave(i,j)
            motivo=manifest.at[sr,'motivo'] if sr in manifest.index else 'fora'
            rec=dict(ref=f'{name}_{num+1:03d}',y=y,x_utm=p.x,y_utm=p.y,id_recorte=sr,linha=i,coluna=j,situacao=motivo,origem='ponto fornecido no projeto')
            if motivo=='aceito':
                with rio.open(P/'rotulos_qs'/(sr+'.tif')) as ds:
                    ci,cj=ds.index(p.x,p.y)
                    sid=int(ds.read(1)[ci,cj])
                with np.load(P/'atributos'/(sr+'.npz')) as a:
                    rec.update(sid=sid,id_seg=f'{sr}_{sid}',n_pixels=int(a['n'][sid]),**dict(zip(CAMPOS,a['X'][sid])))
            pts.append(rec)
    pts=pd.DataFrame(pts)
    aceito=pts.situacao.eq('aceito')
    confl=pts.id_seg.isin(pts[aceito].groupby('id_seg').y.nunique().loc[lambda x:x>1].index)
    pts.loc[aceito&pts.id_seg.duplicated(),'situacao']='repetido_no_segmento'
    pts.loc[confl,'situacao']='rotulos_conflitantes'
    pts.to_csv(P/'todos_pontos.csv',index=False)
    print(pts.groupby(['situacao','y']).size())
    df=pts[pts.situacao=='aceito'].copy()
    df.sid=df.sid.astype(int)
    assert not df.duplicated(['x_utm','y_utm']).any() and df.id_seg.is_unique
    return df.sort_values(['linha','coluna','sid']).reset_index(drop=True)
def dividir(df):
    sr=df.groupby('id_recorte').agg(linha=('linha','first'),coluna=('coluna','first'),arvores=('y','sum'),n=('y','size'))
    sr['gramineas']=sr.n-sr.arvores
    counts=np.column_stack([np.ones(len(sr)),sr.arvores,sr.gramineas])
    rng=np.random.default_rng(SEMENTE)
    best=(np.inf,)
    for axis in ['linha','coluna']:
        pos=sr[axis].to_numpy()
        for lo,hi in combinations(np.unique(pos),2):
            masks=np.array([pos<lo,(pos>lo)&(pos<hi),pos>hi])
            sums=masks@counts
            if sums.min()<10:continue
            for ix in permutations(range(3)):
                frac=sums[list(ix)]/sums.sum(axis=0)
                err=np.abs(frac-np.array([.70,.15,.15])[:,None])
                score=err[:,0].sum()+.25*err[:,1:].sum()+.55*(1-sums[:,0].sum()/len(sr))+rng.random()*1e-9
                if score<best[0]:
                    best=(score,axis,int(lo),int(hi),ix,masks[list(ix)])
    score,axis,lo,hi,ix,masks=best
    sr['conjunto']='faixa'
    for m,role in zip(masks,ROLES):sr.loc[m,'conjunto']=role
    df=df.join(sr.conjunto,on='id_recorte')
    df['bloco']=(df.linha//2).astype(str)+'_'+(df.coluna//2).astype(str)
    assert df.groupby('bloco').conjunto.apply(lambda a:a[a!='faixa'].nunique()).max()==1
    info={'eixo':axis,'faixas':[lo,hi],'ordem':[ROLES[ix.index(k)] for k in range(3)],'semente':SEMENTE,'separacao_m':{},'bloco_lados_em_unidades':2}
    grade=gpd.read_file(P/'parcial_area1_caxias.gpkg').set_index('id_recorte')
    for a,b in combinations(ROLES,2):
        pols=[grade.loc[sr.index[sr.conjunto==t]].geometry.union_all() for t in (a,b)]
        d=pols[0].distance(pols[1])
        assert d>=LADO-1e-6
        info['separacao_m'][a+'_'+b]=d
    train=df[df.conjunto==ROLES[0]].copy()
    ortho='linha' if axis=='coluna' else 'coluna'
    keys=train[ortho]//2
    grupos=[g for g in np.array_split(np.unique(keys),4)]
    for k,g in enumerate(grupos):
        va=keys.isin(g).to_numpy()
        xy=train[['linha','coluna']].to_numpy()
        far=cdist(xy,xy[va],'chebyshev').min(1)>1
        assert train.y[far].nunique()==train.y[va].nunique()==2 and far.sum()>=36
        assert not set(train.bloco[far])&set(train.bloco[va])
        df.loc[train.index,'cv'+str(k)]=np.select([va,far],['avaliar','ajustar'],'faixa')
    df.to_csv(P/'particoes.csv',index=False)
    for role in ROLES+['faixa']:
        df[df.conjunto==role].to_csv(P/('referencias_'+role+'.csv'),index=False)
    info['sha256']=assinatura(P/'particoes.csv')
    info['antes_do_teste']='Base histórica e busca com 4 dobras espaciais no treino. Critério interno F1 macro médio, menor DP, índice. Seleção na validação por F1 macro, AUC, menor DP entre blocos e ordem fixa. Limiar padrão. Ambas as versões de NDVI concorrem. Teste uma vez apenas do escolhido e sua ablação pré-especificada.'
    salvar_json(P/'particao.json',info)
    print(info)
    print(df.groupby('conjunto').agg(sr=('id_recorte','nunique'),n=('y','size'),arv=('y','sum'),blocos=('bloco','nunique')))
if __name__=='__main__':dividir(rotular())

