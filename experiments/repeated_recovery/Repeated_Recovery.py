import numpy as np,pandas as pd
from scipy.special import expit,logsumexp
from numpy.polynomial.hermite import hermgauss
from scipy.optimize import minimize
from pathlib import Path
# Marginal maximum likelihood, independent normal intercept and slope.
rng=np.random.default_rng(20261226); q,w=hermgauss(15); a,b=np.meshgrid(q*np.sqrt(2),q*np.sqrt(2)); a=a.ravel(); b=b.ravel(); lw=np.log(np.outer(w,w).ravel()/np.pi)
rows=[]
for n in [20,100]:
 for design in ['capped','balanced','uncapped']:
  z=np.minimum(np.log(np.arange(1,n+1)),np.log(4)) if design=='capped' else np.resize([0.,np.log(4)],n) if design=='balanced' else np.log(np.arange(1,n+1))
  x,inv,cnt=np.unique(z,return_inverse=True,return_counts=True)
  for rep in range(12):
   N=100; truth=np.array([.2,.5,.6,.4]); aa=rng.normal(.2,.6,N); bb=rng.normal(.5,.4,N); y=rng.binomial(cnt,expit(aa[:,None]+bb[:,None]*x))
   def fun(t):
    eta=t[0]+np.exp(t[2])*a[:,None]+(t[1]+np.exp(t[3])*b[:,None])*x
    ll=y@eta.T-(cnt*np.logaddexp(0,eta)).sum(1)
    return -logsumexp(ll+lw,axis=1).sum()
   fit=minimize(fun,[.2,.5,-.5,-1],method='L-BFGS-B',bounds=[(-3,3),(-3,3),(-5,1),(-5,1)],options={'maxiter':100})
   est=fit.x.copy(); est[2:]=np.exp(est[2:]); rows.append(dict(n=n,design=design,rep=rep,success=fit.success,**dict(zip(['mu_a','mu_b','sd_a','sd_b'],est))))
pd.DataFrame(rows).to_csv(Path(__file__).with_name('Recovery_Results.csv'),index=False)
df=pd.DataFrame(rows); print(df.groupby(['n','design']).agg(success=('success','sum'),slope_bias=('sd_b',lambda v:(v-.4).mean()),slope_rmse=('sd_b',lambda v:np.sqrt(np.mean((v-.4)**2))),mean_rmse=('mu_b',lambda v:np.sqrt(np.mean((v-.5)**2)))).to_string())
