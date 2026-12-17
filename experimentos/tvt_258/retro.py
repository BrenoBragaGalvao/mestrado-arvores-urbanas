"""Controles em bases anteriores, independentes dos classificadores atuais."""
from modelos import *
from pyproj import Transformer
from rasterio.windows import Window
H=Path('prev/antigo/resultados')
def campo():
    df=pd.read_csv('suporte/candangolandia.csv',sep=';',decimal=',')
    df['manual_informado_m']=df.manual_informado_m.astype(str).str.replace(',','.').astype(float)
    m=Transformer.from_crs(4326,31983,always_xy=True)
    to=Transformer.from_crs(4326,3857,always_xy=True)
    inv=Transformer.from_crs(3857,31983,always_xy=True)
    dados=[]
    with rio.open('real/chm/2101312313.tif') as ds:
        assert ds.crs.to_epsg()==3857
        for i,d in df.iterrows():
            x,y=m.transform(d.longitude,d.latitude)
            r,c=ds.index(*to.transform(d.longitude,d.latitude))
            w=Window(c-9,r-9,19,19); z=ds.read(1,window=w)
            j,k=np.indices(z.shape)
            a,b=inv.transform(*(ds.window_transform(w)*(k+.5,j+.5)))
            dist=np.hypot(x-a,y-b)
            dados.append([z[9,9]]+[z[(dist<=l)&(z<255)].max() for l in range(1,6)])
    df[[f'r{i}' for i in range(6)]]=np.array(dados)
    df.drop(columns=['google_maps']).to_csv(P/'campo.csv',index=False)
    res=[]
    for method in ['CHMv2_m','ETH2020_m']+[f'r{i}' for i in range(6)]:
        diff=df[method]-df.manual_informado_m
        res.append(dict(metodo=method,n=len(diff),mae=diff.abs().mean(),rmse=np.sqrt(np.mean(diff**2)),vies=diff.mean()))
    pd.DataFrame(res).to_csv(P/'metricas_campo.csv',index=False)
    print(res[-1])
def anteriores():
    df=pd.read_csv(H/'inferencia.csv')
    model=json.load(open(H/'modelo.json'))
    assert model['classes']==['arvore','graminea']
    dados=[]
    for r in df.itertuples():
        with np.load(H/'atributos'/(r.id_recorte+'.npz')) as a, np.load(H/'medidas'/(r.id_recorte+'.npz')) as m:
            x=(a['X']-model['media'])/model['escala']
            tree=x@model['coeficientes'][0]+model['intercepto'][0]<=0
            h=m['h'][tree]
            assert tree.sum()==r.arvores and sum(~(h>0))==r.sem_porte
            dados.append([r.regiao,r.arvores,r.sem_porte,(h==0).sum(),(~np.isfinite(h)).sum()])
    out=pd.DataFrame(dados,columns=['regiao','candidatos','sem_porte','zero','ausente']).groupby('regiao').sum()
    out.to_csv(P/'historico_zeros.csv')
    print(out.sum())
def verificar_alometria():
    # Recalcula MAE preservando as dobras históricas, inclusive empates do GroupKFold.
    df=pd.read_csv("suporte/previsoes_alometria.csv")
    runs=[]
    for k in [c for c in df if c.startswith(('pixel_','raio5_'))]:
        q,b,m=k.split('_',2)
        diff=df[k]-df['altura_meta_pixel_m' if q=='pixel' else 'altura_meta_max_5m_m']
        runs.append(dict(alvo=q,bloco=b,familia=m,mae=diff.abs().mean(),rmse=np.sqrt(np.mean(diff**2)),vies=diff.mean()))
    pd.DataFrame(runs).to_csv(P/'alometria_recalculada.csv',index=False)
def historico():
    old=pd.read_csv('prev/externos/validacao_previsoes.csv').query("ndvi=='com'")
    val=pd.read_csv('prev/externos/referencias_externas_particionadas.csv')
    human=pd.read_csv('prev/treino/referencias_treino_area1.csv')
    old_metrics=[]
    for (reg,k),d in old.groupby(['regiao','modelo']):
        score=metric((d.classe=='arvore').to_numpy().astype(int),d.arvore.to_numpy().astype(int),d.score.to_numpy())
        old_metrics.append(dict(regiao=reg,modelo=k,**score))
    tab=pd.DataFrame(old_metrics)
    tab.to_csv(P/'historico_validacao.csv',index=False)
    shift=[]
    for reg,d in [('originais',human)]+list(val.query("conjunto=='validacao'").groupby('regiao')):
        for k,v in d.groupby('classe'):shift.append(dict(regiao=reg,classe=k,n=len(v),**{c:v[c].mean() for c in CAMPOS}))
    pd.DataFrame(shift).to_csv(P/'historico_atributos.csv',index=False)
if __name__=='__main__':campo();historico();verificar_alometria();anteriores()
