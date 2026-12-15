"""Recupera arquivos externos publicamente legíveis e processa uma região.
Nenhum dado bruto privado da Área 1 é enviado ao runner.
"""
import argparse, json, os, shutil, subprocess, zipfile, pathlib, traceback
from datetime import datetime, timezone
import requests
import pandas as pd
import geopandas as gpd
import shapely
from grade_256 import TREINO, EXTERNAS, assinatura, salvar_json, validar_grade
from recortar_256 import executar as recortar
from medir_256 import CHM, fonte_chm, rede_regional, medir
from calcular_transferencia import amostrar, validar_amostras, grade_validada

ROOT=pathlib.Path(__file__).resolve().parents[2]
META=json.loads((ROOT/"docs/grade_256/origens.json").read_text())
FONTES={
    EXTERNAS[0]:("1S5gKEFuGyKZtvq4Q33xcCkndwLIrUg91",1771082301,"zip",816),
    EXTERNAS[1]:("1N5peFz-NauAYeNgBcauFyX9reJpnROQ6",3117343825,"zip",2686),
    EXTERNAS[2]:("1HR1PYH8T38SviYIgcOKb5y0QAag9QdKU",1563064317,"rar",1521),
}
# Envoltória da união da imagem RGB com a AOI original, verificada localmente.
# A extensão extra em relação à RGB é inferior a 0,5 m por lado.
RESERVA=(481965.5566301494,6772044.638082532,485437.341954567,6775692.249327994)
BDGD="https://www.arcgis.com/sharing/rest/content/items/19380ec7194a49409c429a149e2c50be/data"
BDGD_SHA="48b86175c59683f5639dd013e1708a2ef64648ede7771bf91302d7d40f000c68"

def baixar(url,dst,bytes_esperados=None,sha=None):
    dst.parent.mkdir(parents=True,exist_ok=True)
    if not dst.exists():
        tmp=dst.with_suffix(dst.suffix+".part")
        subprocess.run(["curl","--fail","--location","--retry","5","--retry-delay","3","--connect-timeout","30","--max-time","1800","-o",str(tmp),url],check=True)
        tmp.replace(dst)
    if bytes_esperados is not None and dst.stat().st_size!=bytes_esperados:
        raise ValueError("Tamanho divergente: "+str(dst))
    if sha is not None and assinatura(dst)!=sha:
        raise ValueError("SHA-256 divergente: "+str(dst))
    return dst

def extrair_imagens(reg,arq,pasta):
    pasta.mkdir(parents=True,exist_ok=True)
    if arq.suffix==".zip":
        with zipfile.ZipFile(arq) as z:
            for sufixo,nome in [("_ortho_rgb.tif","rgb.tif"),("_ortho_4bandas.tif","multi.tif")]:
                m=[i for i in z.infolist() if not i.is_dir() and i.filename.lower().endswith(sufixo)]
                if len(m)!=1: raise ValueError("TIFF ambiguo: "+sufixo)
                with z.open(m[0]) as a,open(pasta/nome,"wb") as b: shutil.copyfileobj(a,b,8*1024*1024)
    else:
        subprocess.run(["7z","e","-y","-r","-o"+str(pasta),str(arq),"*_ORTHO_4BANDAS.tif","*_ORTHO_RGB.tif"],check=True)
        for pattern,nome in [("*_ORTHO_RGB.tif","rgb.tif"),("*_ORTHO_4BANDAS.tif","multi.tif")]:
            m=list(pasta.glob(pattern))
            if len(m)!=1: raise ValueError("TIFF ambiguo: "+pattern)
            m[0].rename(pasta/nome)
    for k,nome in [("rgb","rgb.tif"),("multiespectral","multi.tif")]:
        if assinatura(pasta/nome)!=META["imagens"][reg][k]["sha256"]:
            raise ValueError("Identidade TIFF divergente "+reg+" "+nome)

def executar(reg,base,processos):
    base=base.resolve();base.mkdir(parents=True,exist_ok=True)
    dados=base/"dados";grade=base/"grade";audit=base/"avaliacao";audit.mkdir(exist_ok=True)
    status={"regiao":reg,"etapas":{}}
    def marca(etapa,estado,erro=None):
        status["etapas"][etapa]={"estado":estado,"utc":datetime.now(timezone.utc).isoformat()}
        if erro: status["etapas"][etapa]["erro"]=erro
        salvar_json(audit/"status_execucao.json",status)
        print(etapa,estado,flush=True)
    etapa="originais"
    try:
        marca(etapa,"executando")
        fid,nbytes,fmt,esperado=FONTES[reg]
        arq=baixar("https://drive.usercontent.google.com/download?id="+fid+"&export=download&confirm=t",base/("pacote."+fmt),nbytes)
        extrair_imagens(reg,arq,dados/reg);arq.unlink()
        marca(etapa,"concluido")
        etapa="recortar";marca(etapa,"executando")
        inv=recortar(dados,grade,processos,regioes=[reg],reserva=(META["origem"],RESERVA))
        inv,g,zona=grade_validada(grade)
        aceitos=inv[inv.motivo=="aceito"].copy()
        salvar_json(audit/"conferencia_espacial.json",validar_grade(inv,g,zona))
        salvar_json(audit/"cobertura.json",{"regiao":reg,"aceitos":len(aceitos),"historico":esperado,"reserva_conservadora":list(RESERVA)})
        shutil.copyfile(grade/"grade.csv",audit/"grade.csv")
        shutil.copyfile(grade/"origens.json",audit/"origens.json")
        marca(etapa,"concluido")
        # Preserva um exemplo RGB real, sem manter cópias RGB e multibanda de todos os recortes.
        exemplo=aceitos.id_recorte.iloc[len(aceitos)//2]
        (base/"exemplo").mkdir(exist_ok=True)
        shutil.copyfile(grade/"rgb"/(exemplo+".tif"),base/"exemplo"/(exemplo+".tif"))
        shutil.rmtree(grade/"imagens");shutil.rmtree(grade/"rgb")
        etapa="chm_bdgd";marca(etapa,"executando")
        nome=fonte_chm(reg)
        dst=dados/"chm"/(nome+".tif")
        urls=["https://data.source.coop/tge-labs/meta-chm-v2/chm/","https://dataforgood-fb-data.s3.us-east-1.amazonaws.com/forests/v2/global/dinov3_global_chm_v2_ml3/chm/"]
        for url in urls:
            try: baixar(url+nome+".tif",dst,sha=CHM[nome]);break
            except Exception: dst.unlink(missing_ok=True)
        else: raise RuntimeError("CHMv2 não recuperado com hash exato")
        bdgd=baixar(BDGD,base/"bdgd.zip",920692886,BDGD_SHA)
        bdgd_root=base/"bdgd";bdgd_root.mkdir(exist_ok=True)
        with zipfile.ZipFile(bdgd) as z:
            for item in z.infolist():
                if not any(x.lower().endswith(".gdb") for x in pathlib.Path(item.filename).parts): continue
                if not (bdgd_root/item.filename).resolve().is_relative_to(bdgd_root.resolve()): raise ValueError("Caminho inválido")
                # Apenas tabelas geográficas usadas e arquivos de sistema da GDB.
                p=pathlib.Path(item.filename).name.lower()
                if p.startswith("a000000") and not p.startswith(tuple("a000000"+x for x in ["01","02","03","04","05","06","07","08","09","35","36","37","38"])): continue
                z.extract(item,bdgd_root)
        bdgd.unlink()
        hits=[p.parent for p in bdgd_root.rglob("a00000035.gdbtable") if all((p.parent/f"a000000{n}.gdbtable").is_file() for n in ("36","37","38"))]
        if len(hits)!=1: raise ValueError("Geodatabase nao identificada")
        rede_regional(dados,hits[0],grade/"rede",regioes=[reg])
        shutil.rmtree(bdgd_root)
        marca(etapa,"concluido")
        etapa="medidas";marca(etapa,"executando")
        medir(dados,grade,inv,processos)
        marca(etapa,"concluido")
        etapa="referencias";marca(etapa,"executando")
        # A função amostrar mantém as sementes e a seleção histórica por recorte.
        vazio=pd.DataFrame(columns=["motivo","regiao","id_recorte","sid","classe"])
        am=amostrar(grade,aceitos,vazio)
        validar_amostras(am,aceitos)
        am.to_csv(audit/"amostras.csv",index=False)
        resumo=am.groupby("classe").size().to_dict()
        salvar_json(audit/"referencias.json",{"candidatos":len(am),"por_classe":resumo,"recortes_referenciados":int(am[am.referencia].id_recorte.nunique())})
        cobertura=shapely.union_all(aceitos.geometry.to_numpy())
        postes=gpd.read_file(grade/"rede"/(reg+".gpkg"),layer="postes").geometry.to_numpy()
        linhas=gpd.read_file(grade/"rede"/(reg+".gpkg"),layer="linhas").geometry.to_numpy()
        linhas=shapely.intersection(linhas[shapely.intersects(cobertura,linhas)],cobertura)
        salvar_json(audit/"infraestrutura.json",{"postes_distintos_coordenadas":len(set(shapely.to_wkb(postes[shapely.covers(cobertura,postes)]))),"extensao_cadastral_km":float(shapely.length(linhas).sum()/1000),"extensao_geometrica_unica_km":float(shapely.length(shapely.union_all(linhas))/1000)})
        marca(etapa,"concluido")
        print("RESULTADO REGIONAL",reg,len(aceitos),resumo,flush=True)
    except BaseException:
        marca(etapa,"erro",traceback.format_exc());raise

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("regiao",choices=EXTERNAS);p.add_argument("saida",type=pathlib.Path)
    p.add_argument("--processos",type=int,default=4)
    a=p.parse_args();executar(a.regiao,a.saida,a.processos)
