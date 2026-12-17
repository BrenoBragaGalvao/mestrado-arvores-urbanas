"""Verificações independentes dos arquivos reabertos e dos cálculos espaciais."""
from modelos import *
from medir_258 import fonte_chm,poligonos
from recortar_258 import segmentar
from consolidar import porte,rede
from pyproj import Transformer
from rasterio.windows import Window
from scipy.stats import rankdata
from pathlib import Path
import hashlib,os,tempfile
def confirmar_amostra(path,row):
    with rio.open(path) as ds:
        assert ds.shape==(258,258) and ds.res==(.5,.5) and ds.crs.to_epsg()==31982
        assert tuple(ds.bounds)==(row.x_min,row.y_min,row.x_max,row.y_max) and ds.transform.a==.5
        assert ds.dataset_mask().min()==255
        return ds.read(),ds.transform
def lote(rows):
    logs=[]
    for k,r in enumerate(rows):
        name=r.id_recorte
        rgb,tr=confirmar_amostra(P/'rgb'/(name+'.tif'),r)
        ms,_=confirmar_amostra(P/'imagens'/(name+'.tif'),r)
        seg,_=confirmar_amostra(P/'rotulos_qs'/(name+'.tif'),r)
        seg=seg[0]
        assert hashlib.sha256(rgb.tobytes()+ms.tobytes()).hexdigest()==r.hash_pixels
        N=ms[3].astype(float);Red=ms[0].astype(float)
        assert (N+Red>0).all()
        ndvi=(N-Red)/(N+Red)
        with np.load(P/'atributos'/(name+'.npz')) as at:
            assert np.array_equal(np.bincount(seg.ravel()),at['n'])
            assert np.max(np.abs(np.bincount(seg.ravel(),ndvi.ravel())/at['n']-at['X'][:,2]))<1e-6
            if k%120==0:
                labels,count,x=segmentar(rgb,ms)
                assert np.array_equal(labels,seg) and np.allclose(x,at['X'])
        with np.load(P/'medidas'/(name+'.npz')) as m:
            assert np.nanmax(m['distmax'])<=5
            assert np.allclose(np.linalg.norm(m['xy']-m['localmax'],axis=1),m['distmax'],atol=1e-6,equal_nan=True)
            assert np.all(m['alt'][:,5]>=m['alt'][:,0])
            if k%60==0:
                gs=poligonos(seg,tr)
                assert shapely.contains(gs,shapely.points(m['xy'])).all()
                with rio.open(R/'chm'/(fonte_chm(r.regiao)+'.tif')) as ch:
                    ida=Transformer.from_crs(31982,ch.crs,always_xy=True)
                    volta=Transformer.from_crs(ch.crs,31982,always_xy=True)
                    for i in [0,len(gs)//2,len(gs)-1]:
                        x,y=m['xy'][i]
                        rr,cc=ch.index(*ida.transform(x,y))
                        t=Window(cc-10,rr-10,21,21)
                        a=ch.read(1,window=t)
                        yy,xx=np.indices(a.shape)
                        u,v=volta.transform(*(ch.window_transform(t)*(xx+.5,yy+.5)))
                        d=np.hypot(u-x,v-y)
                        for j in range(1,6):
                            good=(d<=j)&(a!=255)
                            assert a[good].max()==m['alt'][i,j]
                        valid=shapely.contains_xy(gs[i],u,v)&good
                        assert np.isclose(a[valid].max() if valid.any() else np.nan,m['alt'][i,6],equal_nan=True)
        logs.append((name,r.hash_pixels,r.segmentos,k%120==0,k%60==0))
    return logs
def provas():
    grade=gpd.read_file(P/'grade.gpkg')
    s=grade.query("motivo=='aceito'")
    assert s.id_recorte.is_unique and s.hash_pixels.is_unique and s.geometry.area.eq(16641).all()
    assert abs(s.geometry.union_all().area-len(s)*16641)<.001
    pos=pd.read_csv(P/'particoes.csv')
    assert pos.ref.is_unique and pos.id_seg.is_unique
    assert pos.groupby('id_recorte').conjunto.nunique().max()==1
    assert set(pos.id_recorte)<=set(s.id_recorte)
    for a,b in combinations(ROLES,2):
        x,y=[pos[pos.conjunto==r] for r in (a,b)]
        assert set(x.bloco).isdisjoint(y.bloco)
        assert cdist(x[['linha','coluna']],y[['linha','coluna']],'chebyshev').min()>=2
    import particionar as part
    with tempfile.TemporaryDirectory() as tmp:
        for f in ['origens.json','parcial_area1_caxias.csv','parcial_area1_caxias.gpkg','atributos','rotulos_qs']:
            (Path(tmp)/f).symlink_to((P/f).resolve())
        part.P=Path(tmp)
        part.dividir(part.rotular())
        assert assinatura(P/'particoes.csv')==assinatura(Path(tmp)/'particoes.csv')
        part.P=P
    assert list(porte(np.array([np.nan,-1,0,1,1.9999,2,6,6.001,np.inf])))==[0,0,0,0,0,1,1,2,0]
    assert list(rede(np.array([0,.0001,3,3.0001,np.inf])))==[1,2,2,0,0]
    for role in ('teste','validacao','contraste'):
        preds=pd.read_csv(P/f'previsoes_{role}.csv')
        for t in pd.read_csv(P/f'metricas_{role}.csv').itertuples():
            d=preds.query("modelo==@t.modelo and tipo==@t.tipo and ndvi==@t.ndvi")
            assert len(d)==t.n and d.id_seg.is_unique
            v=d.y.to_numpy()==1
            auc=(rankdata(d.score)[v].sum()-v.sum()*(v.sum()+1)/2)/(v.sum()*(~v).sum())
            assert np.isclose(auc,t.auc) and np.isclose(t.f1,f1_score(d.y,d.pred,average='macro'))
    # Usa registros simples serializáveis nos processos trabalhadores.
    from types import SimpleNamespace
    items=[SimpleNamespace(**k) for k in s.drop(columns='geometry').to_dict('records')]
    with ProcessPoolExecutor(4) as ex:
        rows=sum(list(ex.map(lote,[items[i::4] for i in range(4)])),[])
    df=pd.DataFrame(rows,columns=['id_recorte','hash_pixels','n','segmentacao_repetida','raios_conferidos'])
    df.to_csv(P/'verificacao_independente.csv',index=False)
    print('OK',len(df),'recortes',df.n.sum(),'segmentos',df.segmentacao_repetida.sum(),'Quickshift e',3*df.raios_conferidos.sum(),'comparações diretas em todos os raios')
if __name__=='__main__':provas()
