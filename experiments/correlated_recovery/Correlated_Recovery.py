import numpy as np,pandas as pd
from scipy.special import expit,logsumexp
from scipy.optimize import minimize
from numpy.polynomial.hermite import hermgauss
from pathlib import Path
rng=np.random.default_rng(20261228); rows=[]
q,w=hermgauss(25); A,B=np.meshgrid(q*np.sqrt(2),q*np.sqrt(2)); A=A.ravel(); B=B.ravel(); lw=np.log(np.outer(w,w).ravel()/np.pi)
x=np.log(4); cnt=50
for N in [100,500]:
 for rho in [-.6,0,.6]:
  for rep in range(5):
   z=rng.normal(size=(N,2)); a=.2+.6*z[:,0]; b=.5+.4*(rho*z[:,0]+np.sqrt(1-rho*rho)*z[:,1]); y=rng.binomial(cnt,expit(np.column_stack([a,a+x*b]))); y,freq=np.unique(y,axis=0,return_counts=True)
   def fun(t):
    sa,sb=np.exp(t[2:4]); r=np.tanh(t[4]); aa=t[0]+sa*A; bb=t[1]+sb*(r*A+np.sqrt(1-r*r)*B); eta=np.column_stack([aa,aa+x*bb]); ll=y@eta.T-cnt*np.logaddexp(0,eta).sum(1); return -freq@logsumexp(ll+lw,axis=1)
   fit=minimize(fun,[.2,.5,-.5,-1,0],method='L-BFGS-B',bounds=[(-3,3),(-3,3),(-5,1),(-5,1),(-2.65,2.65)],options={'ftol':1e-10,'maxiter':200}); t=fit.x; rows.append([N,rho,rep,fit.success,t[0],t[1],*np.exp(t[2:4]),np.tanh(t[4])]); pd.DataFrame(rows,columns=['N','rho_true','rep','success','mu_a','mu_b','sd_a','sd_b','rho_hat']).to_csv(Path(__file__).with_name('Correlated_Results.csv'),index=False)
