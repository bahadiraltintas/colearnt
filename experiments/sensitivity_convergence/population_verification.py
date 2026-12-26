import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import chisquare
from archive04.school import generate
out=Path(__file__).parent
rows=[]
for seed in range(100):
 w=generate(seed=seed); n=w.n
 k=w.k_base; b=w.z.rate[:n]; m=w.z.m[:n]; h=w.z.h[:n]
 bands=np.searchsorted([.2,.4,.6,.8],1-(1-k)**6*(1+6*k))
 r={'seed':seed,'band_p':chisquare(np.bincount(bands,minlength=5)).pvalue,'correlation':np.corrcoef(b,np.log(h))[0,1]}
 for name,x in zip(['K','B','M','H'],[k,b,m,h]):
  assert np.isfinite(x).all() and (x>0).all() and (name=='H' or (x<1).all())
  r[name+'_mean']=x.mean();r[name+'_sd']=x.std(ddof=1)
 rows.append(r)
d=pd.DataFrame(rows);d.to_csv(out/'population_verification_results.csv',index=False)
print(d.mean());print('band rejections',sum(d.band_p<.05))
