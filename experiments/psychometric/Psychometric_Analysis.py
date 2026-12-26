import sys,zipfile
from pathlib import Path
import numpy as np,pandas as pd
from timss_descriptives import read_numeric
from scipy.linalg import eigh
out=Path(__file__).parent
scales={'liking':(19,'ABCDEFGHI','BC'),'confidence':(22,'ABCDEFGH','BCGH'),'value':(23,'ABCDEFGHI','')}
rows=[]; regs=[]; items=[]
with zipfile.ZipFile(sys.argv[1]) as z:
 for c in ['kor','swe','jor']:
  d=read_numeric(z.read(next(x for x in z.namelist() if x.endswith('bsg'+c+'m8l.sav')))); w=d.TOTWGT.to_numpy()
  for name,(q,letters,reverse) in scales.items():
   cols=[f'BSBM{q}{a}' for a in letters]; x=d[cols].to_numpy(); valid=np.isin(x,[1,2,3,4]); mask=valid.all(1)&np.isfinite(w)&(w>0)
   for j,col in enumerate(cols): items.append(dict(country=c,scale=name,item=col,valid=int(valid[:,j].sum()),reverse=letters[j] in reverse))
   x=x[mask]; ww=w[mask]; x=np.column_stack([x[:,j] if a in reverse else 5-x[:,j] for j,a in enumerate(letters)]); mu=np.average(x,axis=0,weights=ww); a=x-mu; cov=(a.T*ww)@a/ww.sum(); p=len(cols); alpha=p/(p-1)*(1-np.trace(cov)/cov.sum()); R=cov/np.sqrt(np.outer(cov.diagonal(),cov.diagonal())); ev=eigh(R,eigvals_only=True)[::-1]; score=x.mean(1); official=d.loc[mask,{'liking':'BSBGSLM','confidence':'BSBGSCM','value':'BSBGSVM'}[name]].to_numpy(); m=np.isfinite(official)&(official>0)&(official<30); aa=np.column_stack([score[m],official[m]]); aa-=np.average(aa,axis=0,weights=ww[m]); cv=(aa.T*ww[m])@aa/ww[m].sum(); rows.append(dict(country=c,scale=name,n=len(x),total=len(d),alpha=alpha,eigen1=ev[0],eigen2=ev[1],pc1_share=ev[0]/p,official_correlation=cv[0,1]/np.sqrt(cv[0,0]*cv[1,1])))
   estimates=[]; variances=[]; ns=[]
   for i in range(1,6):
    k=d.loc[mask,f'BSMMAT1{i}'].to_numpy(); y=d.loc[mask,f'BSMMAT2{i}'].to_numpy(); zone=d.loc[mask,'JKZONE'].to_numpy(); rep=d.loc[mask,'JKREP'].to_numpy(); m=np.isfinite(k)&np.isfinite(y)&(k>-1000)&(k<2000)&(y>-1000)&(y<2000)&np.isin(rep,[0,1])&(zone>0)&np.isfinite(zone); v=ww[m]; s=score[m]; s=(s-np.average(s,weights=v))/np.sqrt(np.average((s-np.average(s,weights=v))**2,weights=v)); X=np.column_stack([np.ones(m.sum()),k[m],s]); Y=y[m]; zz=zone[m]; rr=rep[m]
    def fit(v): return np.linalg.solve((X.T*v)@X,(X.T*v)@Y)[2]
    b=fit(v); estimates.append(b); variances.append(sum((fit(v*np.where(zz==j,2*rr,1))-b)**2 for j in np.unique(zz))); ns.append(m.sum())
   b=np.mean(estimates); se=np.sqrt(np.mean(variances)+1.2*np.var(estimates,ddof=1)); regs.append(dict(country=c,scale=name,n_min=min(ns),coefficient=b,se=se,low=b-1.96*se,high=b+1.96*se))
for name,data in [('Scale_Reliability',rows),('Adjusted_Achievement',regs),('Item_Audit',items)]:
 df=pd.DataFrame(data); df.to_csv(out/(name+'.csv'),index=False); print(df.round(4).to_string(index=False) if name!='Item_Audit' else len(df))
