import sys,zipfile
from pathlib import Path
import numpy as np,pandas as pd
from scipy.special import ndtri
from scipy.stats import multivariate_normal
from scipy.optimize import minimize_scalar
import inspect
_CDF_HAS_RNG = "rng" in inspect.signature(multivariate_normal.cdf).parameters
from timss_descriptives import read_numeric
out=Path(__file__).parent
cols=[]; rev=[]
for q,letters,r in [(19,'ABCDEFGHI','BC'),(22,'ABCDEFGH','BCGH'),(23,'ABCDEFGHI','')]:
 for a in letters: cols.append(f'BSBM{q}{a}'); rev.append(a in r)
rows=[]; scores=[]
with zipfile.ZipFile(sys.argv[1]) as z:
 for c in ['kor','swe','jor']:
  d=read_numeric(z.read(next(x for x in z.namelist() if x.endswith('bsg'+c+'m8l.sav')))); x=d[cols].to_numpy(); w=d.TOTWGT.to_numpy(); m=np.isin(x,[1,2,3,4]).all(1)&np.isfinite(w)&(w>0); x=x[m]; w=w[m]; x=np.where(rev,x,5-x).astype(int)-1; p=x.shape[1]; R=np.eye(p); cuts=[ndtri(np.cumsum(np.bincount(x[:,j],weights=w,minlength=4)/w.sum())[:3]) for j in range(p)]
  for i in range(p):
   for j in range(i):
    counts=np.bincount(4*x[:,i]+x[:,j],weights=w,minlength=16).reshape(4,4); a,b=np.meshgrid(cuts[i],cuts[j],indexing='ij'); pts=np.column_stack([a.ravel(),b.ravel()]);
    def loss(r):
     if not _CDF_HAS_RNG: np.random.seed(123)
     F=np.zeros((5,5)); F[1:4,1:4]=multivariate_normal.cdf(pts,mean=[0,0],cov=[[1,r],[r,1]],**({"rng": np.random.default_rng(123)} if _CDF_HAS_RNG else {})).reshape(3,3); from scipy.special import ndtr
     F[4,1:4]=ndtr(cuts[j]); F[1:4,4]=ndtr(cuts[i]); F[4,4]=1; probs=np.diff(np.diff(F,axis=0),axis=1); return -np.sum(counts*np.log(np.maximum(probs,1e-12)))
    R[i,j]=R[j,i]=minimize_scalar(loss,bounds=(-.98,.98),method='bounded',options={'xatol':1e-4}).x
  ev=np.linalg.eigvalsh(R)[::-1]; pd.DataFrame(R,index=cols,columns=cols).to_csv(out/f'Polychoric_{c}.csv'); rows.append(dict(country=c,n=len(x),total=len(d),min_eigen=ev[-1],eigen1=ev[0],eigen2=ev[1],eigen3=ev[2],eigen4=ev[3],first_share=ev[0]/p)); s=np.column_stack([x[:,:9].mean(1),x[:,9:17].mean(1),x[:,17:].mean(1)]); a=s-np.average(s,axis=0,weights=w); C=(a.T*w)@a/w.sum(); C=C/np.sqrt(np.outer(C.diagonal(),C.diagonal())); scores.append(dict(country=c,interest_confidence=C[0,1],interest_value=C[0,2],confidence_value=C[1,2])); print(rows[-1],scores[-1],flush=True)
pd.DataFrame(rows).to_csv(out/'Ordinal_Dimensionality.csv',index=False); pd.DataFrame(scores).to_csv(out/'Scale_Correlations.csv',index=False)
