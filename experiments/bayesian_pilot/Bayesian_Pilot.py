import numpy as np,pandas as pd,hashlib
from scipy.special import expit
from pathlib import Path
# Reduced pilot: one well-observed skill; no item or school effects.
root=Path('/mnt/data'); out=Path(__file__).parent
x=pd.read_csv(root/'skill_builder_data_corrected_collapsed.csv.zip',encoding='latin1',low_memory=False)
x=x[x.original.eq(1)&x.skill_id.notna()&x.correct.isin([0,1])&x.opportunity.ge(1)&x.school_id.notna()].copy()
x=x[~x.school_id.map(lambda v:int(hashlib.sha256(str(v).encode()).hexdigest(),16)%5==0)]
skill=x.skill_id.value_counts().index[0]; x=x[x.skill_id.eq(skill)]
# Pilot restricted to students with >= 4 responses and >=2 distinct opportunities.
g=x.groupby('user_id').opportunity.agg(['size','nunique']); ids=g[(g['size']>=4)&(g['nunique']>=2)].index
x=x[x.user_id.isin(ids)]; rng=np.random.default_rng(42); ids=rng.permutation(ids); ids=ids[:min(150,len(ids))]; x=x[x.user_id.isin(ids)]
i=pd.Categorical(x.user_id,categories=ids).codes; z=np.log(x.opportunity.to_numpy()); z=np.minimum(z,np.log(4)); y=x.correct.to_numpy(); n=len(ids)
# Independent Gaussian random intercept and slope; Gibbs for population means/variances, vectorized MH for student effects.
def run(seed,scale):
 r=np.random.default_rng(seed); u=np.zeros((n,2)); mu=np.zeros(2); var=np.ones(2); draws=[]; accept=0
 def ll(v):
  eta=v[i,0]+v[i,1]*z; return np.bincount(i,weights=y*eta-np.logaddexp(0,eta),minlength=n)
 for k in range(5000):
  prop=u+r.normal(0,.35,(n,2)); delta=ll(prop)-ll(u)-.5*np.sum(((prop-mu)**2-(u-mu)**2)/var,axis=1); ok=np.log(r.random(n))<delta; u[ok]=prop[ok]; accept+=ok.mean()
  vv=1/(n/var+1/4); mu=r.normal(vv*u.sum(0)/var,np.sqrt(vv)); var=1/r.gamma(3+n/2,1/(scale+((u-mu)**2).sum(0)/2));
  if k>=2000 and k%5==0: draws.append([*mu,*np.sqrt(var),expit(u[i,0]+u[i,1]*z).mean()])
 return np.array(draws),accept/5000
rows=[]
for scale in [.25,1.]:
 a=np.array([run(s,scale)[0] for s in [11,22,33,44]]); np.save(out/f'Posterior_Draws_{scale}.npy',a)
 # classical split Rhat (not rank normalized)
 b=a.reshape(8,300,5); W=b.var(1,ddof=1).mean(0); B=300*b.mean(1).var(0,ddof=1); rh=np.sqrt((299/300*W+B/300)/W)
 for j,name in enumerate(['intercept_mean','slope_mean','intercept_sd','slope_sd','fitted_mean']):
  v=a[:,:,j].ravel(); rows.append(dict(prior_scale=scale,parameter=name,mean=v.mean(),q025=np.quantile(v,.025),q975=np.quantile(v,.975),split_rhat=rh[j]))
pd.DataFrame(rows).to_csv(out/'Posterior_Summary.csv',index=False); print('skill',skill,'students',n,'records',len(x),'observed',y.mean()); print(pd.DataFrame(rows).to_string(index=False))
(out/'Pilot_Metadata.txt').write_text(f'Skill: {skill}\nStudents: {n}\nRecords: {len(x)}\nObserved accuracy: {y.mean()}\n')
