import numpy as np
import pandas as pd
from scipy.special import betaincinv, ndtri
from scipy.stats import qmc
from pathlib import Path
OUT=Path(__file__).resolve().parent
names=['K_mean','L_mean','M_mean','H_scale_days','H_log_sd','rho']
lo=np.array([.15,.15,.55,3,.30,-.35]); hi=np.array([.35,.35,.85,14,.80,.70])
outputs=['post8','day7','day14','loss14']
def model(x, u):
 k=betaincinv(8*x[0],8*(1-x[0]),u[:,0]); l=betaincinv(12*x[1],12*(1-x[1]),u[:,1]); a=betaincinv(8,2,u[:,2]); m=betaincinv(10*x[2],10*(1-x[2]),u[:,3]); b=l*a
 z=np.empty(len(b)); z[np.argsort(b)]=np.sort(ndtri(u[:,4])); h=np.exp(x[4]*(x[5]*z+np.sqrt(1-x[5]**2)*ndtri(u[:,5])))
 post=1-(1-k)*(1-b*m)**8; d7=post*2**(-7/(x[3]*h)); d14=post*2**(-14/(x[3]*h)); return np.array([post.mean(),d7.mean(),d14.mean(),(post-d14).mean()])
def run():
 rows=[]; ranges=[]
 for seed in range(3):
  u=qmc.Sobol(6,scramble=True,seed=100+seed).random_base2(8)
  ab=qmc.Sobol(12,scramble=True,seed=200+seed).random_base2(7); A=lo+(hi-lo)*ab[:,:6]; B=lo+(hi-lo)*ab[:,6:]
  fa=np.array([model(x,u) for x in A]); fb=np.array([model(x,u) for x in B]); v=np.var(np.vstack([fa,fb]),axis=0,ddof=1)
  for j,n in enumerate(names):
   C=A.copy(); C[:,j]=B[:,j]; fc=np.array([model(x,u) for x in C]); st=np.mean((fa-fc)**2,axis=0)/(2*v); s=1-np.mean((fb-fc)**2,axis=0)/(2*v)
   for o,si,ti in zip(outputs,s,st): rows.append([seed,n,o,si,ti])
  for j,o in enumerate(outputs):
   for value in np.r_[fa[:,j],fb[:,j]]: ranges.append([seed,o,value])
 d=pd.DataFrame(rows,columns=['seed','parameter','output','S1','ST']); d.to_csv(OUT/'global_sensitivity_indices.csv',index=False)
 r=pd.DataFrame(ranges,columns=['seed','output','value']); r.to_csv(OUT/'global_sensitivity_outputs.csv',index=False)
 print(d.groupby(['output','parameter'])[['S1','ST']].mean().round(3).to_string()); print(r.groupby('output').value.quantile([.025,.5,.975]).unstack().round(4)); print('reference',model(np.array([.25,.25,.7,7,.55,.35]),qmc.Sobol(6,scramble=True,seed=100).random_base2(12)))
if __name__=='__main__': run()
