"""Regressão do erro observado no runner regional (sid de dtype object)."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from calcular_transferencia import amostrar
from grade_256 import EXTERNAS, CAMPOS

def test_sem_pontos_da_area1(tmp_path):
    for sub in ("atributos","medidas"):
        (tmp_path/sub).mkdir()
    np.savez(tmp_path/"atributos"/"a.npz",X=np.ones((3,3)),n=np.array([10,11,12]))
    np.savez(tmp_path/"medidas"/"a.npz",xy=np.array([[1,2],[2,3],[3,4]]),h=np.array([0.,5.,2.]))
    pts=pd.DataFrame(columns=["motivo","regiao","id_recorte","sid","classe"])
    aceitos=pd.DataFrame([dict(regiao=EXTERNAS[0],id_recorte="a",segmentos=3)])
    df=amostrar(tmp_path,aceitos,pts)
    assert len(df)==3
    assert df.sid.dtype.kind=="i"
    assert df.referencia.sum()==2
    assert set(df.classe)=={"arvore","graminea","intermediaria"}
    assert df[CAMPOS].notna().all().all()
