import sys
from pathlib import Path
from global_sensitivity import *
rows=[]
for power in [6,7,8]:
 for seed in range(2):
  u=qmc.Sobol(6,scramble=True,seed=100+seed).random_base2(6)
  ab=qmc.Sobol(12,scramble=True,seed=200+seed).random_base2(power); A=lo+(hi-lo)*ab[:,:6]; B=lo+(hi-lo)*ab[:,6:]
  fa=np.array([model(x,u) for x in A]); fb=np.array([model(x,u) for x in B]); v=np.var(np.vstack([fa,fb]),axis=0,ddof=1)
  for j,n in enumerate(names):
   C=A.copy(); C[:,j]=B[:,j]; fc=np.array([model(x,u) for x in C]); st=np.mean((fa-fc)**2,axis=0)/(2*v); s=1-np.mean((fb-fc)**2,axis=0)/(2*v)
   for o,si,ti in zip(outputs,s,st): rows.append([2**power,seed,n,o,si,ti])
d=pd.DataFrame(rows,columns=['base_size','seed','parameter','output','S1','ST']);d.to_csv(Path(__file__).parent/'sensitivity_convergence_results.csv',index=False)
print(d.groupby(['base_size','output','parameter']).ST.mean().unstack().round(4).to_string())
