"""Verificacoes com exemplos sinteticos; nao substituem a reexecucao cientifica."""
from pathlib import Path
import sys
import pandas as pd
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dividir_tvt_256 import dividir

def montar():
    am, inv = [], []
    for linha in range(24):
        for coluna in range(24):
            chave = f"{linha}_{coluna}"
            inv.append(dict(regiao="area1_caxias",motivo="aceito",id_recorte=chave,linha=linha,coluna=coluna))
            for sid,classe in enumerate(("arvore","graminea")):
                am.append(dict(regiao="area1_caxias",id_recorte=chave,sid=sid,
                               classe=classe,referencia=True))
    return pd.DataFrame(am),pd.DataFrame(inv)

def test_independencia_e_reproducibilidade():
    am, inv = montar()
    a, r, meta = dividir(am,inv)
    b, _, _ = dividir(am,inv)
    assert a.conjunto.tolist() == b.conjunto.tolist()
    assert set(a.conjunto) == {"treino","validacao","teste","excluido_embargo"}
    assert r.segmentos.sum() == len(am)
    assert meta["pixels"] == [256,256]
    tiles = a[["id_recorte","linha","coluna","conjunto"]].drop_duplicates()
    tiles = tiles[tiles.conjunto!="excluido_embargo"]
    for t in tiles.itertuples():
        vizinhos=tiles[(abs(tiles.linha-t.linha)<=1)&(abs(tiles.coluna-t.coluna)<=1)]
        assert set(vizinhos.conjunto)=={t.conjunto}

def test_sem_referencia_nao_vira_teste():
    am,inv=montar()
    inv=pd.concat([inv,pd.DataFrame([dict(regiao="area1_caxias",motivo="aceito",
                id_recorte="sem_rotulo",linha=30,coluna=30)])],ignore_index=True)
    a,_,_=dividir(am,inv)
    assert "sem_rotulo" not in a.id_recorte.values

def test_rejeita_duplicatas():
    am,inv=montar()
    with pytest.raises(ValueError,match="duplicados"):
        dividir(pd.concat([am,am.iloc[:1]],ignore_index=True),inv)

def test_rejeita_rotulos_sem_referencia():
    am,inv=montar()
    am.loc[0,"referencia"]=False
    with pytest.raises(ValueError,match="sem referência"):
        dividir(am,inv)
