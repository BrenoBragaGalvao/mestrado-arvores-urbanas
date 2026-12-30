"""Extrai páginas aprovadas da defesa sem alterar os slides ou seus resultados.
Dependências: PyMuPDF e utilitário pdftoppm do Poppler.
"""
from pathlib import Path
import re,subprocess,fitz
root=Path(__file__).resolve().parents[1]
docs=root/'docs'
pub=docs/'arquivos'
d=fitz.open(pub/'defesa.pdf')
pages={}
for page in d:
 match=re.search(r'(\d+)\s*/\s*59\b',page.get_text().strip())
 if match: pages[int(match[1])]=page.number
assert list(pages)==list(range(1,60)) and len(d)==68
for nome,slides,titulo in [('atlas',[33,34,35,36,37,58],'Atlas das quatro regiões e mosaico de Lomba Grande'),('auditoria',[53,54,55,58],'Aplicação dos critérios de vistoria')]:
 out=fitz.open()
 for slide in slides:
  i=pages[slide]
  out.insert_pdf(d,from_page=i,to_page=i,links=False)
  pg=out[-1]
  for link in d[i].get_links():
   if link.get('uri','').startswith('https://'):
    pg.insert_link(dict(kind=fitz.LINK_URI,uri=link['uri'],**{'from':link['from']}))
   elif link.get('kind')==fitz.LINK_GOTO:
    pg.insert_link({'kind':fitz.LINK_GOTO,'from':link['from'],'page':0,'to':fitz.Point(0,0)})
 out.set_toc([[1,"Slide "+str(n)+" · "+d[pages[n]].get_text().strip().splitlines()[0],i+1] for i,n in enumerate(slides)])
 out.set_metadata(dict(title=titulo,author='Breno Braga Galvão',subject='Páginas selecionadas da apresentação de defesa da Universidade de Brasília'))
 out.save(pub/(nome+'.pdf'),garbage=4,deflate=True,no_new_id=True)
 out.close()
subprocess.run(['pdftoppm','-scale-to','1800','-singlefile','-png',str(root/'defesa/mosaico2238.pdf'),str(docs/'figuras/mosaico')],check=True)
for i in range(4):
 p=str(pages[33+i]+1)
 subprocess.run(['pdftoppm','-f',p,'-l',p,'-scale-to','1920','-singlefile','-jpeg','-jpegopt','quality=93',str(pub/'defesa.pdf'),str(docs/'figuras'/('integracao-'+str(i)))],check=True)
