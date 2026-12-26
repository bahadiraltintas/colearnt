import sys,zipfile
from pathlib import Path
import numpy as np,pandas as pd
from timss_descriptives import read_numeric
out=Path(__file__).parent
rows=[]; audit=[]
with zipfile.ZipFile(sys.argv[1]) as z:
 for c in ['kor','swe','jor']:
  d=read_numeric(z.read(next(x for x in z.namelist() if x.endswith('bsg'+c+'m8l.sav'))))
  w=d.TOTWGT.to_numpy(); zone=d.JKZONE.to_numpy(); rep=d.JKREP.to_numpy(); ok=(w>0)&np.isfinite(w)&np.isin(rep,[0,1])&np.isfinite(zone)&(zone>0)
  zones=np.unique(zone[ok]); print(c,len(d),ok.sum(),len(zones),np.unique(rep),flush=True)
  def calc(label,cols,fn):
   est=[]; var=[]; ns=[]
   for cs in cols:
    a=d[list(cs)].to_numpy(); mask=ok&np.all(np.isfinite(a)&(a>-1000)&(a<2000),axis=1); x=a[mask]; ww=w[mask]; zz=zone[mask]; rr=rep[mask]; t=fn(x,ww); v=0
    for j in zones:
     rw=ww*np.where(zz==j,2*rr,1); v+=(fn(x,rw)-t)**2
    est.append(t); var.append(v); ns.append(mask.sum())
   m=len(est); imp=(1+1/m)*np.var(est,ddof=1) if m>1 else 0; se=np.sqrt(np.mean(var)+imp); t=np.mean(est)
   rows.append(dict(country=c,measure=label,n_min=min(ns),estimate=t,sampling_variance=np.mean(var),imputation_variance=imp,se=se,ci_low=t-1.96*se,ci_high=t+1.96*se))
  def mean(x,w): return np.average(x[:,0],weights=w)
  def corr(x,w):
   a=x-np.average(x,axis=0,weights=w); v=np.average(a*a,axis=0,weights=w); return np.average(a[:,0]*a[:,1],weights=w)/np.sqrt(v.prod())
  for label,prefix in [('baseline','BSMMAT1'),('followup','BSMMAT2'),('growth','BSMCHG0')]: calc(label,[(prefix+str(i),) for i in range(1,6)],mean)
  for label,col in [('liking','BSBGSLM'),('confidence','BSBGSCM'),('value','BSBGSVM')]:
   for target,prefix in [('baseline','BSMMAT1'),('growth','BSMCHG0')]: calc(label+'_'+target,[(col,prefix+str(i)) for i in range(1,6)],corr)
  for level in ['IDCLASS','IDSCHOOL']:
   shares=[]
   for i in range(1,6):
    x=d['BSMMAT1'+str(i)].to_numpy(); g=d[level].to_numpy(); m=ok&np.isfinite(x)&(x>-1000)&(x<2000)&np.isfinite(g); a=pd.DataFrame({'g':g[m],'w':w[m],'wx':w[m]*x[m]}); b=a.groupby('g').sum(); mu=np.average(x[m],weights=w[m]); shares.append(np.sum(b.w*(b.wx/b.w-mu)**2)/np.sum(w[m]*(x[m]-mu)**2))
   audit.append(dict(country=c,level=level,groups=len(b),weighted_between_share=np.mean(shares),valid_design_records=ok.sum(),zones=len(zones)))
pd.DataFrame(rows).to_csv(out/'Measurement_Results.csv',index=False); pd.DataFrame(audit).to_csv(out/'Cluster_Descriptives.csv',index=False)
print(pd.DataFrame(rows).round(4).to_string(index=False)); print(pd.DataFrame(audit).to_string(index=False))
