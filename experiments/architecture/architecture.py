import argparse, hashlib, json
from pathlib import Path
import pandas as pd

STAGES={'OKULONCESI':[-2,-1,0],'ILK':[1,2,3,4],'ORTA':[5,6,7,8],'LISE':[9,10,11,12]}

def stage(grade):
    return next(s for s,gs in STAGES.items() if grade in gs)

def build(source,out):
    out.mkdir(parents=True,exist_ok=True)
    d=pd.read_csv(source,dtype=str)
    assert len(d)==10000 and d.student_id.is_unique
    assert d.groupby('class_id').teacher_id.nunique().max()==1
    p=d[['population_id','student_id']].copy()
    p['learner_key']=p.population_id+':'+p.student_id
    p['stage']='ORTA'; p['grade']=pd.NA; p['age_years']=pd.NA
    e=d[['population_id','student_id','class_id','teacher_id']].copy()
    e['school_id']=pd.NA; e['wave']=0
    traits=d[['population_id','student_id','band','k0','b','m0','h_relative']].copy()
    traits['evidence']='E0_assumption'; traits['profile_version']='1.0.0'
    p.to_csv(out/'learners.csv',index=False); e.to_csv(out/'enrollment.csv',index=False); traits.to_csv(out/'baseline.csv',index=False)
    keys=['population_id','student_id']
    joined=p[keys].merge(e.drop(columns=['school_id','wave']),on=keys,validate='one_to_one').merge(traits.drop(columns=['evidence','profile_version']),on=keys,validate='one_to_one')
    assert joined[d.columns].equals(d)
    transitions=[(g,g+1) for g in range(-2,12)]
    assert all(stage(a) and stage(b) for a,b in transitions)
    pd.DataFrame([(a,b,stage(a),stage(b)) for a,b in transitions],columns=['from_grade','to_grade','from_stage','to_stage']).to_csv(out/'nominal_transitions.csv',index=False)
    report={'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'learners':len(p),'classes':e.class_id.nunique(),'teachers':e.teacher_id.nunique(),'roundtrip_exact_fields':True,'unknown_age':int(p.age_years.isna().sum()),'unknown_grade':int(p.grade.isna().sum()),'unknown_school':int(e.school_id.isna().sum()),'nominal_transitions':len(transitions),'empirical_validation':False}
    (out/'report.json').write_text(json.dumps(report,indent=2)); print(report)
if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('source',type=Path); a.add_argument('out',type=Path); x=a.parse_args(); build(x.source,x.out)
