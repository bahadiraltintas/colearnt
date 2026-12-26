import numpy as np,pandas as pd
from scipy.optimize import least_squares
from pathlib import Path
import argparse
p=argparse.ArgumentParser();p.add_argument('--csv',default=str(Path(__file__).parent/'files/Reference_Student_Population_v1.0.0.csv'));p.add_argument('--output',default=str(Path(__file__).parent/'robustness_results.csv'));a=p.parse_args()
d=pd.read_csv(a.csv); t=np.array([0,1,2,4,8]); delay=np.array([1,3,7,14]); J=50; rows=[]
for seed in [42,43,44,45,46]:
 rng=np.random.default_rng(seed); k,b,m,h=d.iloc[rng.choice(len(d),300,replace=False)][['k0','b','m0','h_relative']].to_numpy().T; q=b*m
 for s in range(7):
  L=1-(1-k[:,None])*(1-q[:,None])**t
  if s in [1,6]: L=1-(1-k[:,None])/(1+q[:,None]*t)
  R=L[:,-1,None]*2**(-delay/(7*h[:,None]))
  if s in [5,6]: R=L[:,-1,None]/(1+delay/(7*h[:,None]))
  bias={2:.1,3:-.1,6:.1}.get(s,0)
  # Common random numbers across scenarios.
  r=np.random.default_rng(seed+1000); y=r.binomial(J,L)/J; z=r.binomial(J,R)/J; w=r.binomial(J,np.clip(m+bias,0,1))/J
  mask=np.ones((len(k),9),bool)
  if s in [4,6]: mask=r.random(mask.shape)>=.3; mask[:,0]=True
  est=[]
  for i in range(len(k)):
   def residual(x):
    K,Q,H=x; l=1-(1-K)*(1-Q)**t; rr=l[-1]*2**(-delay/(7*H)); return np.r_[l-y[i],rr-z[i]][mask[i]]
   fit=least_squares(residual,[.25,.14,1],bounds=([0,0,.03],[1,.999,30])); est.append(fit.x)
  K,Q,H=np.array(est).T; B=np.clip(Q/np.maximum(w,1e-8),0,1)
  for name,hat,true in [('K',K,k),('Q',Q,q),('M',w,m),('B',B,b),('logH',np.log(H),np.log(h))]:
   e=hat-true; rows.append(dict(seed=seed,scenario=s,parameter=name,rmse=np.sqrt(np.mean(e**2)),bias=np.mean(e),boundary_H=np.mean((H<.03001)|(H>29.999)),no_delay=np.mean(~mask[:,5:].any(axis=1))))
 pd.DataFrame(rows).to_csv(a.output,index=False)
r=pd.DataFrame(rows); print(r.groupby(['scenario','parameter']).rmse.mean().unstack().round(4)); print(r.groupby(['scenario','parameter']).bias.mean().unstack().round(4)); print(r.groupby('scenario')[['boundary_H','no_delay']].mean())
