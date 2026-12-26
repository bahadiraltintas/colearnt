import sys, zipfile, hashlib
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import wasserstein_distance, beta
from scipy.special import ndtri
from SAV_Reader import read_numeric
out=Path(__file__).parent
source=Path(sys.argv[1]); raw=source.read_bytes(); pop=pd.read_csv(source); k=pop.k0.to_numpy(); u=beta.cdf(k,2,6); z=ndtri(u)
archive=zipfile.ZipFile(sys.argv[2]); rows=[]; profiles=[]; overlay=pop[['student_id']].copy()
def quant(x,w,p):
 i=np.argsort(x); x=x[i]; w=w[i]; return np.interp(p,(np.cumsum(w)-w/2)/w.sum(),x)
def moments(x,w):
 m=np.average(x,weights=w); return m,np.sqrt(np.average((x-m)**2,weights=w))
for c in ['kor','swe','jor']:
 d=read_numeric(archive.read(next(n for n in archive.namelist() if n.endswith('bsg'+c+'m8l.sav')))); schools=sorted(d.IDSCHOOL.unique()); rng=np.random.default_rng(20261226); test=set(rng.choice(schools,size=round(.25*len(schools)),replace=False)); hold=d.IDSCHOOL.isin(test).to_numpy(); w=d.TOTWGT.to_numpy(); assert np.all(np.isfinite(w)&(w>0)); assert not set(d.IDSCHOOL[hold])&set(d.IDSCHOOL[~hold]);
 for j in range(1,6):
  x=d[f'BSMMAT1{j}'].to_numpy(); assert np.all(np.isfinite(x)&(x>-1000)&(x<2000)); a=x[~hold]; wa=w[~hold]; m,s=moments(a,wa); pred={'linear':m+s*(k-.25)/np.sqrt(2*6/(8**2*9)), 'normal_score':m+s*z,'quantile':quant(a,wa,u)}
  for name,y in pred.items():
   for split,mask in [('development',~hold),('evaluation',hold)]:
    t=x[mask]; wt=w[mask]; mt,st=moments(t,wt); my,sy=moments(y,np.ones(len(y))); smd=(my-mt)/st; vr=(sy/st)**2; wd=wasserstein_distance(y,t,v_weights=wt)/st; rows.append(dict(country=c,pv=j,model=name,split=split,students=mask.sum(),schools=len(set(d.IDSCHOOL[mask])),smd=smd,variance_ratio=vr,standardized_wasserstein=wd,passed=abs(smd)<=.1 and .8<=vr<=1.25 and wd<=.1))
  profiles.append(dict(country=c,pv=j,mean=m,sd=s,development_schools=len(schools)-len(test),evaluation_schools=len(test)))
  overlay[f'{c}_pv{j}_normal_score']=pred['normal_score']
 assert source.read_bytes()==raw
pd.DataFrame(rows).to_csv(out/'Calibration_Results.csv',index=False); pd.DataFrame(profiles).to_csv(out/'Calibration_Profiles.csv',index=False); overlay.to_csv(out/'Illustrative_Score_Overlay.csv',index=False)
print(pd.DataFrame(rows).query('split=="evaluation"').groupby(['country','model'])[['smd','variance_ratio','standardized_wasserstein','passed']].mean().round(4).to_string()); print('source sha256',hashlib.sha256(raw).hexdigest())
