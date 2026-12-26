import pandas as pd, numpy as np, hashlib, sys
from pathlib import Path
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, roc_auc_score, brier_score_loss
from scipy.sparse import hstack
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/mnt/data'); out=Path(__file__).parent
a=pd.read_csv(root/'skill_builder_data_corrected_collapsed.csv.zip',encoding='latin1',low_memory=False)
print(a.columns.tolist())
a=a.loc[a.original.eq(1)&a.skill_id.notna()&a.correct.isin([0,1])&a.opportunity.ge(1)&a.school_id.notna()].copy()
a['school_split']=a.school_id.map(lambda x:int(hashlib.sha256(str(x).encode()).hexdigest(),16)%5==0)
a['log_opportunity']=np.log(a.opportunity); a['late']=np.maximum(a.log_opportunity-np.log(4),0)
for c in ['user_id','problem_id','skill_id']: a[c]=a[c].astype(str)
tr=a.loc[~a.school_split]; te=a.loc[a.school_split]; print(len(tr),len(te),tr.school_id.nunique(),te.school_id.nunique(),tr.user_id.nunique(),te.user_id.nunique()); assert not set(tr.user_id)&set(te.user_id)
rows=[]; co=[]
for name,features in [('baseline',[]),('log_learning',['log_opportunity']),('piecewise_learning',['log_opportunity','late'])]:
 enc=ColumnTransformer([('categories',OneHotEncoder(handle_unknown='ignore'),['user_id','problem_id','skill_id'])]+([('learning','passthrough',features)] if features else [])); X=enc.fit_transform(tr); Y=enc.transform(te)
 model=LogisticRegression(C=1,solver='liblinear',max_iter=200).fit(X,tr.correct); p=model.predict_proba(Y)[:,1]
 rows.append(dict(model=name,train_records=len(tr),test_records=len(te),train_schools=tr.school_id.nunique(),test_schools=te.school_id.nunique(),train_students=tr.user_id.nunique(),test_students=te.user_id.nunique(),log_loss=log_loss(te.correct,p),brier=brier_score_loss(te.correct,p),auc=roc_auc_score(te.correct,p),unseen_items=(~te.problem_id.isin(tr.problem_id)).mean(),unseen_skills=(~te.skill_id.isin(tr.skill_id)).mean()))
 for f,v in zip(features,model.coef_[0][-len(features):] if features else []): co.append(dict(model=name,feature=f,coefficient=v))
pd.DataFrame(rows).to_csv(out/'Model_Comparison.csv',index=False); pd.DataFrame(co).to_csv(out/'Learning_Coefficients.csv',index=False); print(pd.DataFrame(rows).to_string(index=False)); print(co)
