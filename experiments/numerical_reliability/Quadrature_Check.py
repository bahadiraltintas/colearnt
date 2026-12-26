import numpy as np,pandas as pd
from scipy.special import expit,logsumexp
from scipy.optimize import minimize
from numpy.polynomial.hermite import hermgauss
from pathlib import Path
rng=np.random.default_rng(20261227); rows=[]
for N in [100,500,1000]:
 for rep in range(3):
  x=np.array([0.,np.log(4)]); cnt=np.array([50,50]); a=rng.normal(.2,.6,N); b=rng.normal(.5,.4,N); y=rng.binomial(cnt,expit(a[:,None]+b[:,None]*x)); y,freq=np.unique(y,axis=0,return_counts=True)
  for order in [15,30,45]:
   q,w=hermgauss(order); A,B=np.meshgrid(q*np.sqrt(2),q*np.sqrt(2)); A=A.ravel(); B=B.ravel(); lw=np.log(np.outer(w,w).ravel()/np.pi)
   def fun(t):
    eta=t[0]+np.exp(t[2])*A[:,None]+(t[1]+np.exp(t[3])*B[:,None])*x
    ll=y@eta.T-(cnt*np.logaddexp(0,eta)).sum(1)
    return -freq@logsumexp(ll+lw,axis=1)
   for start in [[.2,.5,-.5,-1],[-.3,.1,-1,-.3]]:
    fit=minimize(fun,start,method='L-BFGS-B',bounds=[(-3,3),(-3,3),(-5,1),(-5,1)],options={'maxiter':150,'ftol':1e-10}); t=fit.x.copy(); t[2:]=np.exp(t[2:]); rows.append([N,rep,order,start[0],fit.success,fit.fun,*t])
   pd.DataFrame(rows,columns=['N','rep','order','start','success','nll','mu_a','mu_b','sd_a','sd_b']).to_csv(Path(__file__).with_name('Quadrature_Results.csv'),index=False)
