import pandas as pd, numpy as np, zipfile, hashlib, sys
from pathlib import Path
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/mnt/data'); out=Path(__file__).parent
files=[root/'TIMSS_Longitudinal_Research.zip',root/'skill_builder_data_corrected_collapsed.csv.zip']
for f in files:
 with zipfile.ZipFile(f) as z: assert z.testzip() is None
pd.DataFrame([{'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()} for f in files]).to_csv(out/'Source_Manifest.csv',index=False)
with zipfile.ZipFile(files[0]) as z:
 x=pd.ExcelFile(z.open(next(n for n in z.namelist() if n.endswith('Codebook_G8-9.xlsx')))); rows=[]
 for s in x.sheet_names:
  d=pd.read_excel(x,sheet_name=s); v=d.Variable.astype(str); m=v.str.match(r'^(IDCNTRY|IDSCHOOL|IDCLASS|IDSTUD|IDTEACH.*|IDGRADE.*|TOTWGT|JKZONE|JKREP|BSMMAT[12][1-5]|BSMCHG0[1-5]|BSBGSLM|BSBGSCM|BSBGSVM|BSBLGSLM|BSBLGSCM|BSBLGSVM|MATWGT_.*)$'); t=d.loc[m,['Variable','Label','Missing Scheme Detailed: SPSS']].copy(); t.insert(0,'sheet',s); rows.append(t)
 pd.concat(rows).to_csv(out/'TIMSS_Variable_Map.csv',index=False)
a=pd.read_csv(files[1],encoding='latin1',low_memory=False); b=a.loc[a.original.eq(1)&a.skill_id.notna()&a.correct.isin([0,1])].copy(); b['split']=b.user_id.map(lambda u:'holdout' if int(hashlib.sha256(str(u).encode()).hexdigest(),16)%5==0 else 'development'); b['opportunity_group']=pd.cut(b.opportunity,[0,1,2,4,9,19,np.inf],labels=['1','2','3-4','5-9','10-19','20+']); r=b.groupby(['split','opportunity_group'],observed=True).agg(records=('correct','size'),students=('user_id','nunique'),accuracy=('correct','mean')).reset_index(); r.to_csv(out/'ASSISTments_Opportunity_Descriptives.csv',index=False); print(r.to_string(index=False)); print('eligible',len(b),'students',b.user_id.nunique(),'skills',b.skill_id.nunique(),'duplicates',b.order_id.duplicated().sum()); print(b.groupby('split').user_id.nunique()); assert not set(b.loc[b.split=='holdout','user_id'])&set(b.loc[b.split=='development','user_id'])
