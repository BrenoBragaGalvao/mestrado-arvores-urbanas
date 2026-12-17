"""Conferência dos produtos digitais e dos valores que devem coincidir."""
from pathlib import Path
import os,re,json,fitz,sys,hashlib
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import pandas as pd
from urllib.parse import urljoin
def run():
    site=Path('publish/docs')
    html=BeautifulSoup((site/'index.html').read_text(),'html.parser')
    for a in html.select('a[href],img[src]'):
        h=a.get('href',a.get('src'))
        if h.startswith('#'):assert html.find(id=h[1:])
        elif not h.startswith('http'):assert (site/h).is_file(),h
    assert len(html.select('table'))==6
    files={'README':Path('publish/README.md').read_text(),'Site':html.get_text()}
    for f in site.glob('tvt_258/*.pdf'):
        if f.name.startswith('Atlas'):continue
        doc=fitz.open(f);files[f.stem]=' '.join(p.get_text() for p in doc)
        assert '??' not in files[f.stem]
        for p in doc:
            assert all(x[0]>=-.5 and x[1]>=-.5 and x[2]<=p.rect.width+.5 and x[3]<=p.rect.height+1 for x in p.get_text('blocks'))
    assert len(files)==5
    d=json.loads((site/'tvt_258/resultados_consolidados.json').read_text())
    stats=d['auditoria_chmv2'][5];net=d['proximidade_rede'][1];t=d['metricas_teste'][0]
    assert stats['sem_altura']+stats['porte1']+stats['porte2']+stats['abaixo']==stats['candidatos']
    assert net['intersecao']+net['lateral']==net['proximos'] and net['total']==stats['porte2']
    ch=[d['espacial']['recortes'],stats['candidatos'],stats['zero'],stats['porte1'],stats['porte2'],net['intersecao'],net['lateral'],net['proximos'],d['diagnostico'][-1]['recuperado']]
    should=[f'{n:,}'.replace(',','.') for n in ch]+[f'{m:.4f}'.replace('.',',') for m in [t['f1'],t['auc'],d['metricas_teste'][1]['f1'],max(x['f1'] for x in d['metricas_validacao'] if x['tipo']=='ajustado')]]+['258','129','146','31','29','76','81.124']
    rows=[]
    for k,s in files.items():
        assert not any(x in s for x in ['P3 —','exclusivamente treinamento','256 × 256','128 × 128','0,7939 no teste']),k
        for v in dict.fromkeys(should):
            assert v in s,(k,v)
            rows.append(dict(material=k,valor=v,conferido=True))
    pd.DataFrame(rows).to_csv('out/auditoria_consistencia.csv',index=False)
    print('Materiais verificados',len(files),'conferências',len(rows))
def browser(url):
    with sync_playwright() as api:
        c=api.chromium.launch(executable_path=os.getenv('CHROMIUM'),args=['--no-sandbox'])
        for w,h in [(1360,850),(390,844)]:
            p=c.new_page(viewport={'width':w,'height':h},ignore_https_errors=True)
            p.on('pageerror',lambda e:print('ERRO JS',e))
            p.goto(url,wait_until='load',timeout=65000)
            assert p.locator('h1').count()==1 and p.locator('section').count()==9
            assert p.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
            assert p.evaluate('[...document.images].every(x=>x.naturalWidth>0)')
            assert '10.798' in p.locator('output').inner_text()
            p.screenshot(path=f'check/tela_{w}.png')
            p.locator('#origem').select_option('Área 1');p.locator('#porte').select_option('1')
            assert '1.854' in p.locator('output').inner_text()
            p.locator('#origem').select_option('Lomba Grande');p.locator('#porte').select_option('2')
            assert '2.605' in p.locator('output').inner_text()
            print(w,'OK',p.locator('output').inner_text())
            p.close()
        c.close()
if __name__=='__main__':
    run()
    browser(sys.argv[1] if len(sys.argv)>1 else Path('publish/docs/index.html').resolve().as_uri())
