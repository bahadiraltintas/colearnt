import numpy as np,pandas as pd
from scipy.special import expit
from pathlib import Path
# Expected conditional Fisher information at fixed intercept and slope.
rows=[]
for n in [4,10,20,50,100]:
 for design in ['capped','balanced','uncapped']:
  z=np.minimum(np.log(np.arange(1,n+1)),np.log(4)) if design=='capped' else (np.resize([0.,np.log(4)],n) if design=='balanced' else np.log(np.arange(1,n+1)))
  X=np.column_stack([np.ones(n),z]); p=expit(.2+.5*z); I=X.T@((p*(1-p))[:,None]*X); V=np.linalg.inv(I)
  rows.append(dict(observations=n,design=design,slope_se=np.sqrt(V[1,1]),intercept_se=np.sqrt(V[0,0]),correlation=V[0,1]/np.sqrt(V[0,0]*V[1,1]),condition=np.linalg.cond(I)))
pd.DataFrame(rows).to_csv(Path(__file__).with_name('Design_Information.csv'),index=False)
print(pd.DataFrame(rows).round(3).to_string(index=False))
