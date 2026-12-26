import numpy as np,pandas as pd
from scipy.optimize import minimize_scalar
from pathlib import Path
p=Path('/mnt/data/files/Reference_Student_Population_v1.0.0.csv')
d=pd.read_csv(p); rng=np.random.default_rng(42); n=1000; d=d.iloc[rng.choice(len(d),n,replace=False)]; k,b,m,h=d[['k0','b','m0','h_relative']].to_numpy().T
# Independent binomial probes, no feedback, assumed perfect measurement link.
t=np.array([0,1,2,4,8]); delay=np.array([1,3,7,14]); q=b*m; learn=1-(1-k[:,None])*(1-q[:,None])**t; retain=learn[:,-1,None]*2**(-delay/(7*h[:,None]));
from scipy.optimize import least_squares
for J in [10,50,200]:
 y=rng.binomial(J,learn)/J; z=rng.binomial(J,retain)/J; w=rng.binomial(J,m)/J
 est=[]
 for i in range(n):
  def residual(x):
   K,Q,H=x; L=1-(1-K)*(1-Q)**t; R=L[-1]*2**(-delay/(7*H)); return np.r_[L-y[i],R-z[i]]
  x=least_squares(residual,[.25,.14,1],bounds=([0,0,.03],[1,.999,30])).x; est.append(x)
 K,Q,H=np.array(est).T; B=np.clip(Q/np.maximum(w,1e-8),0,1)
 print(J,[(name,round(np.sqrt(np.mean((a-v)**2)),4),round(np.corrcoef(a,v)[0,1],3)) for name,a,v in [('K',K,k),('Q',Q,q),('M',w,m),('B',B,b),('logH',np.log(H),np.log(h))]],'Hbounds',sum((H<.03001)|(H>29.999)))
