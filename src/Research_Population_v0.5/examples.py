"""Üç ayrı çalışmada aynı nüfusun kullanımını gösterir. Gerçek veya sanal sonuç üretmez."""
from pathlib import Path
from population import create_study, select, sha, MASTER
def build(base):
    base=Path(base)
    first=base/'A_mathematics'
    other=base/'B_reading'
    third=base/'C_new_group'
    create_study(first,study_id='A_matematik',seed=101,unit='teacher_id',n_units=10,
                 arms=['standart','aralikli'])
    create_study(other,study_id='B_okuma',seed=202,include=first/'baseline.csv',
                 stratify='band',arms=['sessiz','rehberli'])
    create_study(third,study_id='C_yeni_grup',seed=303,exclude=first/'assignment.csv',
                 unit='teacher_id',n_units=10,arms=['yontem_1','yontem_2'])
    assert sha(first/'baseline.csv')==sha(other/'baseline.csv')
    a,b,c=[select(x/'baseline.csv') for x in [first,other,third]]
    for k in ['student_id','class_id','teacher_id']:
        assert {u[k] for u in a}.isdisjoint({u[k] for u in c})
    assert len(a)==len(b)==len(c)==500
    print('A ve B için aynı 500 başlangıç kaydı. C ile ortak öğrenci, sınıf veya öğretmen yok.')
if __name__=='__main__':build('new_examples')
