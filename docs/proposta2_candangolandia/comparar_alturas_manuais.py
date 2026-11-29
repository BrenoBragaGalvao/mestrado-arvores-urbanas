"""Compare paired model predictions with reported manual calculations.

These descriptive differences are not instrumentally validated field errors.
No model is trained or calibrated here. Uses the Python standard library only.
"""
from pathlib import Path
import csv,json,math

def main():
    base=Path(__file__).resolve().parent
    with(base/'alturas_10_can_chmv2_eth_manual.csv').open(encoding='utf-8-sig',newline='')as f:
        rows=list(csv.DictReader(f,delimiter=';'))
    expected=[f'CAN-{i:02}'for i in range(1,11)]
    if[r['arvore']for r in rows]!=expected:
        raise ValueError('Expected all 10 CAN records in their registered order')
    def number(s):return float(s.replace(',','.'))
    paired=[];errors={'CHMv2':[],'ETH2020':[]}
    for r in rows:
        manual=number(r['manual_informado_m']);meta=number(r['CHMv2_m']);eth=number(r['ETH2020_m'])
        if not all(math.isfinite(v)for v in(manual,meta,eth)):
            raise ValueError('Only the complete paired dataset may be compared')
        dm=meta-manual;de=eth-manual
        errors['CHMv2'].append(dm);errors['ETH2020'].append(de)
        closest='Empate'if abs(abs(dm)-abs(de))<1e-12 else('CHMv2'if abs(dm)<abs(de)else'ETH2020')
        paired.append({'arvore':r['arvore'],'manual_informado_m':manual,'CHMv2_m':meta,'ETH2020_m':eth,'diferenca_CHMv2_m':round(dm,12),'diferenca_ETH2020_m':round(de,12),'absoluta_CHMv2_m':round(abs(dm),12),'absoluta_ETH2020_m':round(abs(de),12),'mais_proximo_do_manual':closest})
    summary={'n':len(rows),'referencia':'Estimativas manuais com HeightCzech, segundo relato do pesquisador; metadados de aquisição e incerteza não documentados','sinal_diferenca':'modelo - manual informado','unidade':'m','escopo':'Comparação descritiva da amostra dirigida; não validação independente de altura real','ajuste_de_modelos':False,'modelos':{}}
    for name,es in errors.items():
        summary['modelos'][name]={'n':len(es),'MAE_m':math.fsum(abs(e)for e in es)/len(es),'RMSE_m':math.sqrt(math.fsum(e*e for e in es)/len(es)),'vies_m':math.fsum(es)/len(es)}
    summary['mais_proximo_do_manual']={name:sum(r['mais_proximo_do_manual']==name for r in paired)for name in['CHMv2','ETH2020','Empate']}
    with(base/'comparacao_pareada_10_can_manual.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(paired[0]),delimiter=';');w.writeheader();w.writerows(paired)
    (base/'resumo_comparacao_manual_10_can.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False))

if __name__=='__main__':main()
