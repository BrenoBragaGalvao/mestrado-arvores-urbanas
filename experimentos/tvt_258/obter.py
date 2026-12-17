"""Leitura por intervalos das fontes compartilhadas do projeto."""
import requests,io,sys,zipfile,time,os,shutil,libarchive,json,re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
def get(url,s,e):
 for i in range(8):
  try:
   r=requests.get(url,headers={'Range':f'bytes={s}-{e-1}','Accept-Encoding':'identity'},timeout=90)
   assert r.status_code==206 and r.headers['Content-Range'].startswith('bytes '+str(s)+'-')
   n=int(r.headers['Content-Range'].split('/')[-1]);assert len(r.content)==min(n,e)-s
   return r.content,n
  except Exception as ex:
   if i==7:raise
   time.sleep(1+i)
class R(io.RawIOBase):
 def __init__(self,url):self.url=url;self.pos=0;self.n=get(url,0,64)[1]
 def read(self,n=-1):
  s=self.pos;e=self.n if n<0 else min(s+n,self.n)
  if s>=e:return b''
  b=get(self.url,s,e)[0];self.pos=e;return b
 def tell(self):return self.pos
 def seek(self,s,w=0):self.pos=[0,self.pos,self.n][w]+s;return self.pos
 def seekable(self):return True
def baixar(url,n,p,rr):
 if p.exists():return
 tmp=p.with_suffix('.part')
 step=8*1024**2
 jobs=[(s,min(e,s+step)) for a,e in rr for s in range(a,e,step)]
 with open(tmp,'wb') as f:
  f.truncate(n)
  def job(j):
   s,e=j;b,m=get(url,s,e);assert m==n;assert os.pwrite(f.fileno(),b,s)==e-s
  with ThreadPoolExecutor(6) as ex:list(ex.map(job,jobs))
 tmp.rename(p)
def main(k):
 if k=='rede':url='https://www.arcgis.com/sharing/rest/content/items/19380ec7194a49409c429a149e2c50be/data';rg=k
 else:
  a=json.loads(Path(__file__).with_name('fontes_drive.json').read_text())['arquivos'][int(k)]
  rg=a['regiao'];url='https://drive.usercontent.google.com/download?id='+a['drive_id']+'&export=download&confirm=t'
 d=Path('real')/rg;d.mkdir(exist_ok=True)
 if k=='2':
  p=d.with_suffix('.rar');baixar(url,a['bytes'],p,[(0,a['bytes'])])
  with libarchive.file_reader(str(p)) as rar:
   for f in rar:
    if str(f.pathname).lower().endswith('.tif'):
     print(f.pathname)
     with open(d/('rgb.tif' if 'RGB' in str(f.pathname) else 'multi.tif'),'wb') as out:
      for b in f.get_blocks():out.write(b)
 else:
  buf=R(url);z=zipfile.ZipFile(buf)
  pat=r'a0000003[5-8]\.(gdbtable|gdbtablx|spx)$' if k=='rede' else r'\.tiff?$'
  files=[i for i in z.infolist() if re.search(pat,i.filename,re.I)];print(rg,len(files))
  p=d.with_suffix('.zip');n=buf.n
  baixar(url,n,p,[(i.header_offset,min(n,i.header_offset+i.compress_size+1024)) for i in files]+[(z.start_dir,n)])
  with zipfile.ZipFile(p) as ar:
   for i in files:
    name=i.filename.split('/')[-1] if k=='rede' else ('rgb.tif' if 'RGB' in i.filename else 'multi.tif')
    with ar.open(i) as rd,open(d/name,'wb') as out:shutil.copyfileobj(rd,out,1024**2)
  p.unlink()
 print('ok',rg)
if __name__=='__main__':main(sys.argv[1])
