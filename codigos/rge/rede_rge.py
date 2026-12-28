"""BDGD RGE 396. Leitura pelo nome das camadas da edição de 31/12/2025."""

from pathlib import Path
import geopandas as gpd
import pandas as pd
import pyogrio
from rasterio.warp import transform_bounds
import shapely

EPSG = 31982
NIVEIS = {"SSDAT": "AT", "SSDBT": "BT", "SSDMT": "MT"}
AEREAS_ORIGINAIS = ("RD_AER_URB", "LD_AER_AT")
AEREAS = (*AEREAS_ORIGINAIS, "RD_AER_RUR")


def localizar_gdb(fonte):
    raiz = Path(fonte)
    candidatas = [raiz] if raiz.suffix.lower() == ".gdb" else sorted(raiz.glob("*.gdb"))
    if len(candidatas) != 1:
        raise ValueError(
            "Indique uma geodatabase .gdb com catálogo. Extraia o ZIP original da ANEEL antes de continuar."
        )
    origem = candidatas[0]
    camadas = {nome: tipo for nome, tipo in pyogrio.list_layers(origem)}
    for nome in (*NIVEIS, "PONNOT"):
        if nome not in camadas:
            raise ValueError(f"Camada ausente na BDGD: {nome}")
        esperado = "Point" if nome == "PONNOT" else "LineString"
        if esperado not in camadas[nome] or pyogrio.read_info(origem, layer=nome)["crs"] != "EPSG:4674":
            raise ValueError(f"Geometria ou CRS inesperado em {nome}")
    return origem


def ler_rge(fonte, limites):
    """Preserva a janela original com margem de 100 m. Devolve os tipos antes do filtro."""
    origem = localizar_gdb(fonte)
    l, b, r, t = limites
    bbox = transform_bounds(EPSG, 4674, l - 100, b - 100, r + 100, t + 100)

    def ler(nome, campo):
        dados = pyogrio.read_dataframe(
            origem, layer=nome, columns=[campo, "DIST"], bbox=bbox, fid_as_index=True
        )
        if not dados["DIST"].eq(396).all():
            raise ValueError(f"Distribuidora inesperada em {nome}")
        dados["fid_rge"] = dados.index
        return dados.drop(columns="DIST").to_crs(EPSG)

    partes = []
    for camada, nivel in NIVEIS.items():
        linhas = ler(camada, "TIP_INST")
        linhas["nivel"] = nivel
        linhas["camada"] = camada
        partes.append(linhas)
    linhas = gpd.GeoDataFrame(pd.concat(partes, ignore_index=True), crs=EPSG)
    pontos = ler("PONNOT", "TIP_PN")
    postes = pontos.loc[pontos.TIP_PN.eq("POS") & pontos.intersects(shapely.box(*limites))]
    return linhas, postes.reset_index(drop=True)


def selecionar(linhas, incluir_rurais=True):
    tipos = AEREAS if incluir_rurais else AEREAS_ORIGINAIS
    extra = {t for t in linhas.TIP_INST.dropna().unique() if "AER" in t} - set(AEREAS)
    if extra:
        raise ValueError(f"Revisar tipos de rede aérea não previstos: {sorted(extra)}")
    rede = linhas.loc[linhas.TIP_INST.isin(tipos)].copy()
    if rede.empty or not rede.is_valid.all() or rede.geometry.is_empty.any():
        raise ValueError("Verifique os segmentos da RGE")
    return rede.reset_index(drop=True)


def gravar(arquivo, linhas, postes):
    arquivo = Path(arquivo)
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    temporario = arquivo.with_suffix(".novo.gpkg")
    if temporario.exists():
        raise FileExistsError(temporario)
    linhas.to_file(temporario, layer="linhas", index=False)
    postes.to_file(temporario, layer="postes", index=False)
    temporario.replace(arquivo)
