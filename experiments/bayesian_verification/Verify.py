import numpy as np,pandas as pd
from scipy.special import expit,logit
from scipy.stats import rankdata,norm
from pathlib import Path
out=Path(__file__).parent
# Noncentered parameterization, elliptical slice for student effects and slice sampling for hyperparameters.
def fit(i,z,y,n,seed,scale=0.5,steps=2400):
 r=np.random.default_rng(seed); e=r.normal(size=(n,2)); h=np.array([0.,0.,-.5,-.5])+r.normal(0,.2,4); draws=[]
 def ll(e,h):
  u=h[:2]+e*np.exp(h[2:]); a=u[i,0]+u[i,1]*z; return np.bincount(i,weights=y*a-np.logaddexp(0,a),minlength=n)
 def lp(h):
  if np.any(abs(h[2:])>8): return -np.inf
  return ll(e,h).sum()-.5*np.sum((h[:2]/2)**2)+np.sum(h[2:]-.5*(np.exp(h[2:])/scale)**2)
 for k in range(steps):
  nu=r.normal(size=e.shape); threshold=ll(e,h)+np.log(r.random(n)); a=r.uniform(0,2*np.pi,n); lo=a-2*np.pi; hi=a.copy(); active=np.ones(n,bool); old=e.copy()
  while active.any():
   p=old*np.cos(a[:,None])+nu*np.sin(a[:,None]); ok=active&(ll(p,h)>=threshold); e[ok]=p[ok]; active[ok]=False; lo=np.where(active&(a<0),a,lo); hi=np.where(active&(a>=0),a,hi); a[active]=r.uniform(lo[active],hi[active])
  for j in range(4):
   level=lp(h)+np.log(r.random()); old=h[j]; w=.4; l=old-r.random()*w; u=l+w
   for _ in range(30):
    h[j]=l
    if lp(h)<=level: break
    l-=w
   for _ in range(30):
    h[j]=u
    if lp(h)<=level: break
    u+=w
   while True:
    h[j]=r.uniform(l,u)
    if lp(h)>=level: break
    if h[j]<old:l=h[j]
    else:u=h[j]
  if k>=800 and k%2==0:
   v=h[:2]+e*np.exp(h[2:]); p=expit(v[i,0]+v[i,1]*z); draws.append([*h[:2],*np.exp(h[2:]),r.binomial(1,p).mean()])
 return np.array(draws)
def rhat(a):
 b=a.reshape(8,-1); m=b.shape[1]; W=b.var(1,ddof=1).mean(); return np.sqrt((m-1)/m+b.mean(1).var(ddof=1)/W)
def rank(a):return norm.ppf((rankdata(a.ravel()).reshape(a.shape)-.375)/(a.size+.25))
def ess(a):
 b=a.reshape(8,-1); m=b.shape[1]; W=b.var(1,ddof=1).mean(); V=(m-1)/m*W+b.mean(1).var(ddof=1); c=b-b.mean(1,keepdims=True); ac=np.fft.irfft(abs(np.fft.rfft(c,n=2*m))**2,n=2*m)[:,:m].mean(0)/m; rho=1-(W-ac)/V; rho[0]=1; pairs=rho[:m//2*2].reshape(-1,2).sum(1); pairs=pairs[:next((j for j,v in enumerate(pairs) if v<0),len(pairs))]; return min(a.size,a.size/max(1,2*np.minimum.accumulate(pairs).sum()-1))
def summarize(a,label,truth):
 rows=[]
 for j,name in enumerate(['intercept_mean','slope_mean','intercept_sd','slope_sd','replicated_accuracy']):
  v=a[:,:,j]; q=np.quantile(v,[.025,.975]); rows.append(dict(case=label,parameter=name,truth=truth[j],mean=v.mean(),lo=q[0],hi=q[1],rhat=max(rhat(rank(v)),rhat(rank(abs(v-np.median(v))))),bulk_ess=ess(rank(v)),tail_ess=min(ess((v<=np.quantile(v,.05)).astype(float)),ess((v>=np.quantile(v,.95)).astype(float)))))
 return rows
if __name__=='__main__':
 r=np.random.default_rng(42); n=100; i=np.repeat(np.arange(n),20); z=np.tile(np.minimum(np.log(np.arange(1,21)),np.log(4)),n); truth=[.2,.5,.6,.4]; u=r.normal(truth[:2],truth[2:],(n,2)); y=r.binomial(1,expit(u[i,0]+u[i,1]*z)); a=np.array([fit(i,z,y,n,s) for s in [11,22,33,44]]); np.save(out/'Synthetic_Draws.npy',a); pd.DataFrame(summarize(a,'synthetic',truth+[y.mean()])).to_csv(out/'Verification_Results.csv',index=False); print(pd.read_csv(out/'Verification_Results.csv').to_string(index=False))
