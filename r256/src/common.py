from pathlib import Path
import numpy as np,pandas as pd,re,json,shutil
P=Path('out');D=json.load(open(P/'fonte.json'));T=Path('templates');s=(T/'defesa.tex').read_text()
tit=D['titulo'];secs=re.findall(r'\\section\{([^}]+)\}',s)[:8]
def data(k):return pd.DataFrame(D['tabelas'][k])
def n(v):return f'{int(v):,}'.replace(',','.')
def f(v,d=4):return f'{v:.{d}f}'.replace('.',',')
def ic(r,d=3):return f(r.li,d)+' a '+f(r.ls,d)
def nome(i):return names[int(i)] if str(i).isdigit() else {'externas':'Externas','geral':'Total','humanas':'Pesquisador'}[i]
a=data('regioes');names=['Área 1','Sagrada Família','Lomba Grande','Cristo Rei']
R=data('regional');C=data('conjuntos');M=data('resultados');V=data('validacao').query("regime=='ampliado'");H=data('contrastes')
Q={}
def q(k,head,rows):Q[k]=[head.split('|')]+[[str(t) for t in row] for row in rows]
q('base','Região|Grade|Excluídos|Válidos|Segmentos|Candidatos',[[nome(r.reg),*map(n,[r.grade,r.excluidos,r.validos,r.segmentos,r.candidatos])] for r in a.itertuples()]+[['Total','8.867','3.169','5.698','1.179.357','861.435']])
q('div','Região|Treino|Validação|Teste|Faixa|Total',[[nome(r.reg),*map(n,[r.T,r.V,r.E,r.B,r.validos])] for r in a.itertuples()]+[['Total','3.813','780','853','252','5.698']])
q('orig','Conjunto|Rec. 258|Rec. 256|Ref. 258|Ref. 256|IA|Uso atual',[[x,n(r.rec),n(t.tiles),n(r.n),n(t.originais),n(t.ia),n(t.n)] for x,r,t in zip(['Treino','Validação','Teste'],data('historico').itertuples(),C.query("exp=='E2' and reg==0").set_index('uso').loc[list('TVE')].itertuples())]+[['Total','206','623','463','468','168','636']])
q('val','Classificador|E1 sem|E1 com|E2 sem|E2 com',[[r.modelo]+[f(V.query('exp==@e and k==@r.k and ndvi==@j').iloc[0].f1) for e in ['E1','E2'] for j in [0,1]] for r in V.query("exp=='E2' and ndvi==0").itertuples()])
q('ref','Exp.|Conjunto|Rec. rotulados|Originais|IA|Uso|Pseudo*',[[e,dict(T='Treino',V='Validação',E='Teste comum',X='Externo')[k],*map(n,t[['rec_ref','originais','ia','n','pseudo']])] for e in ['E1','E2'] for k in ('TVE' if e=='E1' else 'TVEX') for t in [C[(C.exp==e)&(C.uso==k)].sum(numeric_only=True)]])
for e in ['E1','E2']:
 ids=['0','1','2','3','geral' if e=='E1' else 'externas']
 v=R[R.exp==e].set_index('grupo').loc[ids]
 q(e,'Região|n|F1 sem|F1 com|Δ pp|AUC-ROC|Acurácia',[[nome(i),n(r.n),f(r['sem']),f(r['com']),f(r.delta,2),f(r.auc),f(r.acu)] for i,r in v.iterrows()])
 w=data('distribuicao').query("exp==@e and ndvi==1 and metrica=='f1'").set_index('grupo').loc[ids]
 q('cob'+e,'Região|Teste|Com leitura|Duas classes|A / G|IC 95% do F1',[[nome(i),n(w.loc[i].teste),n(r.recortes),n(w.loc[i].duas),n(r.A)+' / '+n(r.G),ic(r)] for i,r in v.iterrows()])
 q('pp'+e,'Região|F1 sem|F1 com|Δ pp|IC 95% de Δ|Δ vs. Área 1',[[nome(i),f(r['sem']),f(r['com']),f(r.delta,2),ic(H.query("exp==@e and grupo==@i and tipo=='NDVI'").iloc[0],2),f(100*(r['com']-v.loc['0','com']),2)] for i,r in v.iterrows()])
 for j in [0,1]:
  q('det'+e+str(j),'Região|F1 A|F1 G|Prec. A|Rec. A|Ac. bal.|AUC-PR|F1 pond.',[[nome(i),*[f(r[x],3) for x in ['f1_arvore','f1_graminea','precisao','revocacao','balanceada','auc_pr','f1w']]] for i,r in M.query("exp==@e and regime=='ampliado' and k=='ET' and ndvi==@j").set_index('grupo').loc[ids].iterrows()])
q('comum','Teste compartilhado|n|E1|E2|Δ pp|IC 95% de Δ',[[nome(r.grupo),n(r.n),f(r.A),f(r.B),f(r.valor,2),ic(r,2)] for r in H.query("exp=='comum' and tipo=='1'").itertuples()])
q('hum','Treino do E2|n treino|Sem NDVI|Com NDVI|Variação (pp)',[[lab,nt,f(y.f1.iloc[0]),f(y.f1.iloc[1]),f(100*y.f1.diff().iloc[1],2)] for lab,nt,k in [('Originais','308','originais'),('Originais e IA','362','ampliado'),('Com pseudo','542','semi')] for y in [M.query("exp=='E2' and grupo=='humanas' and k=='ET' and regime==@k").sort_values('ndvi')]])
q('area','Região|Árvores|Gramíneas|Fora|Incertos|Árvores (ha)',[[nome(r.reg),*map(n,[r.n_2,r.n_1,r.n_0,r.incerto]),f(r.m2_2/10000,2)] for r in a.itertuples()]+[['Total','643.402','218.033','317.922','164.603','4751,80']])
w=data('rede_resultados').query("porte<=2 and rede>0").pivot_table(index='reg',columns=['porte','rede'],values='n',aggfunc='sum')
q('rede','Região|2 a 6 m|Acima de 6 m|Interseção|Lateral|Total',[[nome(i),*map(n,[x+y,u+v,x+u,y+v,x+y+u+v])] for i,(x,y,u,v) in enumerate(w.values)]+[['Total','8.503','10.613','12.265','6.851','19.116']])
q('altura','Estimativa|MAE (m)|RMSE (m)|Viés (m)',[[x,*[f(v,2) for v in [r.mae,r.rmse,r.vies]]] for x,r in zip(['CHMv2 original','ETH 2020','Centro','Raio de 1 m','Raio de 2 m','Raio de 3 m','Raio de 4 m','Raio de 5 m'],data('metricas_campo').itertuples())])
q('porte','Região|Zero|Abaixo de 2 m|2 a 6 m|Acima de 6 m',[[nome(r.reg),*map(n,[r.zero,r.abaixo,r.medio,r.alto])] for r in data('raios').query("raio==5").itertuples()]+[['Total','146.249','15.265','109.773','372.115']])
def esc(s):return str(s).replace('&',r'\&').replace('%',r'\%').replace('_',r'\_').replace('Δ',r'$\Delta$').replace('≥',r'$\geq$').replace('≤',r'$\leq$').replace('−','$-$').replace('‐','-')
def table(k):
 a=Q[k]
 return r'\begin{adjustbox}{max width=\linewidth}\begin{tabular}{@{}l'+'r'*(len(a[0])-1)+r'@{}}\toprule '+' & '.join([r'\textbf{'+esc(v)+'}' for v in a[0]])+r'\\\midrule '+'\n'.join(' & '.join(map(esc,row))+r'\\' for row in a[1:])+r'\bottomrule\end{tabular}\end{adjustbox}'
def fig(k):return r'\includegraphics[width=\linewidth,keepaspectratio]{fig/'+k+'.png}'
def prep(k):
 d=Path('papel')/k;shutil.copytree(P/'fig',d/'fig',dirs_exist_ok=True);return d
if __name__=='__main__':print(Q['comum'][-2:],Q['hum'])

