"""Execução controlada em pasta nova. O modo conferir preserva o teste reservado."""
from pathlib import Path
from datetime import datetime, timezone
from importlib import metadata
import argparse, json, hashlib, subprocess, sys, time, os, csv

BASE=Path(__file__).resolve().parent
ETAPAS=[
 ('recorte',['recortar_258.py','real','out','--processos','8'],['origens.json','grade.csv','conferencia_espacial.json']),
 ('medidas',['medir_258.py'],['rede/rede.json']),
 ('particao',['particionar.py'],['particao.json','particoes.csv']),
 ('validacao',['modelos.py','ajustar'],['selecao.json','metricas_validacao.csv','busca.csv','plano_ablacao.json','congelado_0.joblib','congelado_1.joblib','contraste.joblib']),
 ('teste',['modelos.py','teste'],['previsoes_teste.csv','metricas_teste.csv','metricas_contraste.csv']),
 ('historico',['retro.py'],['metricas_campo.csv','historico_zeros.csv','historico_validacao.csv']),
 ('consolidacao',['consolidar.py'],['segmentos.parquet','recortes_aceitos.gpkg','resultados_consolidados.json']),
 ('contrastes',['complementos.py'],['complementos.json','ndvi_por_bloco.csv']),
 ('auditoria',['auditoria.py'],['verificacao_independente.csv'])]
def hora():
    return datetime.now(timezone.utc).isoformat()
def sha(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def conferir():
    p=Path('out')
    r=json.loads((p/'resultados_consolidados.json').read_text())
    assert sha(p/'particoes.csv')==r['particao']['sha256']==r['selecao']['particao']
    assert sha(p/'metricas_validacao.csv')==r['selecao']['validacao']
    for i,m in r['selecao']['modelos'].items():
        assert sha(p/f'congelado_{i}.joblib')==m['sha256']
    assert r['espacial']['sobreposicoes']==r['espacial']['duplicatas']==0
    assert r['espacial']['recortes']==sum(x['aceitos'] for x in r['regioes'])
    with (p/'particoes.csv').open() as f:refs=list(csv.DictReader(f))
    assert len({x['id_seg'] for x in refs})==len(refs)
    refs=[x for x in refs if x['conjunto']!='faixa']
    for tipo in ('bloco','id_recorte'):
        assert len({x[tipo] for x in refs})==len({(x[tipo],x['conjunto']) for x in refs})
    print('Conferidos conjuntos, modelos e assinaturas. Nenhum ajuste executado.')
def executar():
    hist=Path('status_execucao.json')
    if hist.exists():
        dados=json.loads(hist.read_text())
        if dados.get('protocolo')!='execucao_nova_258':raise SystemExit('Preserve o pacote de referência. Use outra pasta para reprocessar.')
    else:
        if Path('out').exists():raise SystemExit('A saída já existe. Use conferir ou prepare outra pasta.')
        dados={'protocolo':'execucao_nova_258','inicio':hora(),'semente':42,
               'bibliotecas':{x.metadata['Name']:x.version for x in metadata.distributions() if x.metadata['Name']},
               'etapas':{k:{'estado':'pendente'} for k,_,_ in ETAPAS}}
    def registrar():
        tmp=hist.with_suffix('.tmp')
        tmp.write_text(json.dumps(dados,indent=2,ensure_ascii=False));tmp.replace(hist)
    registrar()
    for k,args,files in ETAPAS:
        st=dados['etapas'][k]
        paths=[Path('out')/f for f in files]
        if st['estado']=='concluida':
            if not all(p.is_file() and sha(p)==st['hashes'][str(p)] for p in paths):
                raise SystemExit(f'Divergência em {k}. Não é seguro continuar.')
            continue
        inicio=time.monotonic()
        st.update(estado='em andamento',inicio=hora(),comando=args);registrar()
        try:
            subprocess.run([sys.executable,str(BASE/args[0]),*args[1:]],check=True)
            st.update(hashes={str(p):sha(p) for p in paths},estado='concluida')
            st.pop('erro',None)
        except Exception as exc:
            st.update(estado='erro',erro=str(exc));raise
        finally:
            st.update(fim=hora(),segundos=time.monotonic()-inicio);registrar()
    conferir()
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('modo',choices=['conferir','processar'])
    for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[key]='1'
    if parser.parse_args().modo=='conferir':conferir()
    else:executar()
