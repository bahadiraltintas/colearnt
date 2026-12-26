import numpy as np,pandas as pd
from scipy.special import expit,logit
from scipy.optimize import least_squares,brentq
from scipy.stats import wasserstein_distance
from pathlib import Path
import sys
out=Path(__file__).parent
D=pd.read_csv(sys.argv[1] if len(sys.argv)>1 else out/'reference_population.csv')
t=np.array([0,1,2,4,8]); delay=np.array([1,3,7,14]); rows=[]
for seed in range(42,47):
 r=np.random.default_rng(seed); k,b,m,h=D.iloc[r.choice(len(D),200,replace=False)][['k0','b','m0','h_relative']].to_numpy().T
 L=1-(1-k[:,None])*(1-(b*m)[:,None])**t; R=L[:,-1,None]*2**(-delay/(7*h[:,None])); truth=np.c_[L,R]; y=r.binomial(50,truth)/50; w=r.binomial(50,m)/50; u=r.random((len(k),8))
 for mode in ['Complete','MCAR','MAR','MNAR']:
  z={'Complete':np.zeros((len(k),8)),'MCAR':np.zeros((len(k),8)),'MAR':np.broadcast_to(-4*(y[:,0,None]-.25),(len(k),8)),'MNAR':-4*(truth[:,1:]-.5)}[mode]
  p=np.zeros_like(z) if mode=='Complete' else expit(z+brentq(lambda a:expit(z+a).mean()-.3,-20,20)); mask=np.c_[np.ones(len(k),bool),u>=p]; est=[]
  for i in range(len(k)):
   def f(x):
    K,Q,H=x; l=1-(1-K)*(1-Q)**t; rr=l[-1]*2**(-delay/(7*H)); return (np.r_[l,rr]-y[i])[mask[i]]
   est.append(least_squares(f,[.25,.14,1],bounds=([0,0,.03],[1,.999,30])).x)
  K,Q,H=np.array(est).T; B=np.clip(Q/np.maximum(w,1e-8),0,1); valid=mask[:,5:].any(axis=1)
  for name,a,v,ok in [('K',K,k,np.ones(len(k),bool)),('B',B,b,np.ones(len(k),bool)),('logH',np.log(H),np.log(h),valid)]:
   e=a[ok]-v[ok]; rows.append(dict(seed=seed,mechanism=mode,parameter=name,rmse=np.sqrt(np.mean(e**2)),bias=e.mean(),n=len(e),missing=1-mask[:,1:].mean(),no_delay=(~valid).mean()))
pd.DataFrame(rows).to_csv(out/'missing_data_results.csv',index=False)
# Compare moment-matched logit-normal and beta using numerical quadrature, not empirical fit.
from numpy.polynomial.hermite import hermgauss
x,w=hermgauss(80); w=w/np.sqrt(np.pi); x=x*np.sqrt(2); r=np.random.default_rng(81); n=200000; results=[]
for name,a,b in [('K',2,6),('M',7,3)]:
 mu=a/(a+b); var=a*b/((a+b)**2*(a+b+1)); fit=least_squares(lambda p: [np.dot(w,expit(p[0]+np.exp(p[1])*x))-mu,np.dot(w,(expit(p[0]+np.exp(p[1])*x)-mu)**2)-var],[logit(mu),0],xtol=1e-13,gtol=1e-13,ftol=1e-13); A=r.beta(a,b,n); B=expit(fit.x[0]+np.exp(fit.x[1])*r.normal(size=n)); results.append(dict(parameter=name,logit_mean=fit.x[0],logit_sd=np.exp(fit.x[1]),wasserstein=wasserstein_distance(A,B),beta_q05=np.quantile(A,.05),logit_q05=np.quantile(B,.05),beta_q95=np.quantile(A,.95),logit_q95=np.quantile(B,.95)))
pd.DataFrame(results).to_csv(out/'distribution_comparison.csv',index=False)
print(pd.DataFrame(rows).groupby(['mechanism','parameter']).rmse.agg(['mean','min','max']).round(4)); print(pd.DataFrame(results).round(4))
