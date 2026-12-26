import pandas as pd,numpy as np,hashlib,sys
from pathlib import Path
from scipy.sparse import hstack,csr_matrix
from sklearn.preprocessing import OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss,brier_score_loss,roc_auc_score
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/mnt/data'); out=Path(__file__).parent
a=pd.read_csv(root/'skill_builder_data_corrected_collapsed.csv.zip',encoding='latin1',low_memory=False)
a=a.loc[a.original.eq(1)&a.skill_id.notna()&a.correct.isin([0,1])&a.opportunity.ge(1)&a.school_id.notna()].copy()
a['holdout']=a.school_id.map(lambda x:int(hashlib.sha256(str(x).encode()).hexdigest(),16)%5==0)
tr=a.loc[~a.holdout]; te=a.loc[a.holdout]; assert not set(tr.user_id)&set(te.user_id)
cols=['user_id','problem_id','skill_id','school_id']; enc=OneHotEncoder(handle_unknown='ignore'); X=enc.fit_transform(tr[cols]); Y=enc.transform(te[cols]); n=len(enc.categories_[0]);
def features(x,d,slope):
 t=np.log(d.opportunity.to_numpy()); z=np.minimum(t,np.log(4)); late=np.maximum(t-np.log(4),0); parts=[x,csr_matrix(np.column_stack([z,late]))];
 if slope: parts.append(x[:,:n].multiply(z[:,None]))
 return hstack(parts,format='csr')
rows=[]
for slope in [False,True]:
 for C in [.1,1]:
  m=LogisticRegression(C=C,solver='liblinear',max_iter=300).fit(features(X,tr,slope),tr.correct); p=m.predict_proba(features(Y,te,slope))[:,1]; r=dict(random_slope=slope,C=C,log_loss=log_loss(te.correct,p),brier=brier_score_loss(te.correct,p),auc=roc_auc_score(te.correct,p),early=m.coef_[0][X.shape[1]],late=m.coef_[0][X.shape[1]+1]);
  if slope:
   v=r['early']+m.coef_[0][-n:]; r.update(slope_mean=v.mean(),slope_sd=v.std(),slope_p05=np.quantile(v,.05),slope_p95=np.quantile(v,.95),negative_fraction=(v<0).mean())
  rows.append(r); print(r,flush=True)
pd.DataFrame(rows).to_csv(out/'Random_Slope_Results.csv',index=False)
