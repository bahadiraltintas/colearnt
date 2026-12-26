import numpy as np,pandas as pd
from scipy.optimize import least_squares
from pathlib import Path
import sys
src=Path(sys.argv[1]); out=Path(__file__).parent
countries=['kor','swe','jor']; frames=[pd.read_csv(src/f'Polychoric_{c}.csv',index_col=0) for c in countries]; R=np.array([f.values for f in frames]); p=26; ii,jj=np.tril_indices(p,-1); mask=np.column_stack([np.eye(3,dtype=bool)[np.repeat(np.arange(3),[9,8,9])],[i in [1,2,10,11,15,16] for i in range(p)]]); m=mask.sum(); rows=[]; loads=[]
for mode in ['configural','shared_substantive','partial_4','partial_6']:
 idx=np.arange(3*m).reshape(3,m)
 if mode!='configural':
  shared=np.where(np.where(mask)[1]<3)[0] if mode=='shared_substantive' else np.where((np.where(mask)[1]<3) & ~np.isin(np.where(mask)[0], [10,11,15,16] if mode=='partial_4' else [1,2,10,11,15,16]))[0]
  idx[:,shared]=idx[0,shared]
 _,idx=np.unique(idx,return_inverse=True); idx=idx.reshape(3,m); n=idx.max()+1
 def unpack(x):
  L=np.zeros((3,p,4)); L[:,mask]=x[idx]; P=np.repeat(np.eye(4)[None],3,axis=0)
  for g,(a,b,d) in enumerate(x[n:].reshape(3,3)):
   P[g,0,1]=P[g,1,0]=a; P[g,0,2]=P[g,2,0]=b; P[g,1,2]=P[g,2,1]=a*b+d*np.sqrt((1-a*a)*(1-b*b))
  return L,P,L@P@L.transpose(0,2,1)
 def fun(x):
  L,P,A=unpack(x); return np.r_[(A[:,ii,jj]-R[:,ii,jj]).ravel(),(10*np.maximum(A.diagonal(axis1=1,axis2=2)-.995,0)).ravel()]
 x=np.r_[np.full(n,.65),np.full(9,.3)]; x[idx[:,np.where(mask)[1]==3].ravel()]=.2
 bound=np.r_[np.full(n,.99),np.full(9,.98)]; fit=least_squares(fun,x,bounds=(-bound,bound),max_nfev=1000); L,P,A=unpack(fit.x)
 for g,c in enumerate(countries):
  res=A[g,ii,jj]-R[g,ii,jj]; rows.append(dict(model=mode,country=c,parameters=n+9,converged=fit.success,srmr=np.sqrt(np.mean(res**2)),min_uniqueness=min(1-A[g].diagonal())))
  for i,item in enumerate(frames[g].index): loads.append(dict(model=mode,country=c,item=item,substantive=L[g,i,:3].sum(),wording=L[g,i,3]))
pd.DataFrame(rows).to_csv(out/'Invariance_Results.csv',index=False); pd.DataFrame(loads).to_csv(out/'Loading_Comparison.csv',index=False); print(pd.DataFrame(rows).to_string(index=False))
