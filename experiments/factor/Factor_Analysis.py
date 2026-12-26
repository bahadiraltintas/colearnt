import numpy as np,pandas as pd
from scipy.optimize import least_squares
from pathlib import Path
import sys
src=Path(sys.argv[1]); out=Path(__file__).parent
rows=[]; loads=[]; p=26; groups=np.repeat(np.arange(3),[9,8,9]); ii,jj=np.tril_indices(p,-1)
for c in ['kor','swe','jor']:
 R=pd.read_csv(src/f'Polychoric_{c}.csv',index_col=0); S=R.values; target=S[ii,jj]
 for model in ['one','three','three_wording']:
  k=1 if model=='one' else 3; mask=np.ones((p,1),bool) if k==1 else np.eye(3,dtype=bool)[groups];
  if model=='three_wording': mask=np.column_stack([mask,[x in [1,2,10,11,15,16] for x in range(p)]])
  m=mask.sum(); q=mask.shape[1]; ncor=0 if k==1 else 3
  def unpack(x):
   L=np.zeros((p,q)); L[mask]=x[:m]; P=np.eye(q)
   if ncor:
    a,b,d=x[m:]; P[0,1]=P[1,0]=a; P[0,2]=P[2,0]=b; P[1,2]=P[2,1]=a*b+d*np.sqrt((1-a*a)*(1-b*b))
   A=L@P@L.T; return L,P,A
  def fun(x):
   L,P,A=unpack(x); return np.r_[A[ii,jj]-target,10*np.maximum(A.diagonal()-.995,0)]
  lo=np.r_[np.full(m,-.99),np.full(ncor,-.98)]; hi=-lo; x=np.r_[np.full(m,.65),np.full(ncor,.3)];
  if model=='three_wording': x[:m][np.where(mask)[1]==3]=.2
  fit=least_squares(fun,x,bounds=(lo,hi),max_nfev=1000); L,P,A=unpack(fit.x); res=A[ii,jj]-target
  rows.append(dict(country=c,model=model,parameters=m+ncor,converged=fit.success,srmr=np.sqrt(np.mean(res**2)),max_residual=max(abs(res)),min_uniqueness=min(1-A.diagonal()),rho_IC=P[0,1] if k>1 else np.nan,rho_IV=P[0,2] if k>1 else np.nan,rho_CV=P[1,2] if k>1 else np.nan));
  for name,l,u in zip(R.index,L,1-A.diagonal()): loads.append(dict(country=c,model=model,item=name,loadings=';'.join(map(str,l)),uniqueness=u))
pd.DataFrame(rows).to_csv(out/'Model_Comparison.csv',index=False); pd.DataFrame(loads).to_csv(out/'Factor_Loadings.csv',index=False); print(pd.DataFrame(rows).to_string(index=False))
