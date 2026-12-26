import argparse, csv, hashlib, json, math, sys, tempfile
from pathlib import Path
from collections import Counter

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(); p.add_argument('source',type=Path); p.add_argument('output',type=Path); a=p.parse_args(); sys.path.insert(0,str(a.source.resolve()))
 from population import load, select, create_study, MASTER, sha
 from examples import build
 a.output.mkdir(parents=True,exist_ok=True)
 before=sha(MASTER); checks={}; results=[]
 with tempfile.TemporaryDirectory() as tmp:
  root=Path(tmp); build(root/'original'); base=root/'original'/'A_mathematics'/'baseline.csv'; independent=root/'original'/'C_new_group'/'baseline.csv'; rows=select(base); other=select(independent)
  for key in ('student_id','class_id','teacher_id'): checks['disjoint_'+key]=not ({r[key] for r in rows}&{r[key] for r in other})
  checks['same_A_B']=sha(base)==sha(root/'original'/'B_reading'/'baseline.csv')
  def run(name,rs):
   out=[]
   for r in rs:
    k,b,m,h=(r[x] for x in ('k0','b','m0','h_relative')); q=b*m
    v={'math':lambda:1-(1-k)*(1-q)**8,'reading':lambda:1-(1-k)/(1+8*q),'retention':lambda:(1-(1-k)*(1-q)**8)*2**(-14/(7*h)),'heterogeneity':lambda:q,'adaptive_fixture':lambda:1-(1-k)*(1-q)**(12 if k<.25 else 4)}[name]()
    out.append((r['student_id'],v))
   return out
  names=['math','reading','retention','heterogeneity','adaptive_fixture']; first={n:run(n,rows) for n in names}; second={n:run(n,rows) for n in reversed(names)}
  checks['order_independence']=first==second
  checks['immutable_rows']=False
  try: rows[0]['k0']=0
  except TypeError: checks['immutable_rows']=True
  for n in names:
   values=first[n]; checks['bounded_'+n]=all(math.isfinite(v) and 0<=v<=1 for _,v in values)
   checks['same_ids_'+n]=[s for s,v in values]==[r['student_id'] for r in rows]
   results.append({'fixture':n,'n':len(values),'mean':sum(v for _,v in values)/len(values),'min':min(v for _,v in values),'max':max(v for _,v in values)})
  build(root/'repeat'); checks['repeat_baseline']=sha(base)==sha(root/'repeat'/'A_mathematics'/'baseline.csv'); checks['repeat_assignment']=sha(base.parent/'assignment.csv')==sha(root/'repeat'/'A_mathematics'/'assignment.csv')
  tampered=root/'tampered.csv'; tampered.write_text(base.read_text().replace(str(rows[0]['k0']),'0.999999',1)); checks['reject_tampered']=False
  try: select(tampered)
  except ValueError: checks['reject_tampered']=True
  checks['baseline_unchanged']=sha(base)==sha(root/'repeat'/'A_mathematics'/'baseline.csv')
 checks['master_unchanged']=before==sha(MASTER)
 report={'source_sha256':before,'checks':checks,'fixtures':results,'empirical_validation':False,'note':'Fixtures are arbitrary mathematical integration tests, not domain models or intervention efficacy evidence.'}
 (a.output/'report.json').write_text(json.dumps(report,indent=2)); print(json.dumps(report,indent=2)); assert all(checks.values())
if __name__=='__main__': main()
