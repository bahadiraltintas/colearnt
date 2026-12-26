"""Run archived experiments in isolated output directories, without editing originals."""
import argparse, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
CORE=ROOT/'src/Research_Population_v0.5'
POP=ROOT/'data/Reference_Student_Population_v1.0.0.csv'
ENTRIES=json.loads((ROOT/'experiments.json').read_text())
QUICK={'population_verification','architecture','reuse','identifiability'}
def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument('--mode',choices=['quick','all'],default='quick');p.add_argument('--experiment',action='append');p.add_argument('--external-data',type=Path,default=ROOT/'data/external');p.add_argument('--polychoric-dir',type=Path,help='Locally regenerated latent matrices');p.add_argument('--output',type=Path,default=ROOT/'results');p.add_argument('--timeout',type=int,default=1800);p.add_argument('--list',action='store_true');a=p.parse_args()
 if a.list:
  for e in ENTRIES:print(e['id'],e['external'] or 'bundled inputs')
  return 0
 known={e['id'] for e in ENTRIES}
 if a.experiment and set(a.experiment)-known:p.error('Unknown experiment')
 external=a.external_data.resolve(); out=a.output.resolve();out.mkdir(parents=True,exist_ok=True); report=[]
 assert hashlib.sha256(POP.read_bytes()).hexdigest()=='c25b36d7a29fa546d1521466ebf62ad43921e7648072bcb283094d6f4c85cbdf'
 env=dict(os.environ,PYTHONPATH=str(CORE)+os.pathsep+os.environ.get('PYTHONPATH',''),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
 def run(name,cmd,cwd):
  try:
   r=subprocess.run(cmd,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=a.timeout);status='passed' if r.returncode==0 else 'failed';log=r.stdout
  except subprocess.TimeoutExpired as e:status='timeout';log=e.stdout or b''
  (out/(name+'.log')).write_bytes(log);report.append({'id':name,'status':status});print(name,status,flush=True)
 if not a.experiment:run('core_tests',[sys.executable,'-m','pytest','-q','-p','no:cacheprovider'],CORE)
 latent_work=None
 for e in ENTRIES:
  name=e['id']
  if name not in (set(a.experiment) if a.experiment else (QUICK if a.mode=='quick' else known)):continue
  timss=external/'TIMSS_Longitudinal_Research.zip'; assist=external/'skill_builder_data_corrected_collapsed.csv.zip'
  if (e['external']=='timss' and not timss.is_file()) or (e['external']=='assistments' and not assist.is_file()):report.append({'id':name,'status':'skipped_missing_external_data'});continue
  matrices=None
  if e['external']=='local_polychoric':
   matrices=a.polychoric_dir or latent_work or out/'latent'
   if not all((matrices/f'Polychoric_{c}.csv').is_file() for c in ['kor','swe','jor']):
    report.append({'id':name,'status':'skipped_missing_local_matrices'});continue
  work=out/name
  if work.exists():
   # Never delete an existing run; use a new directory.
   i=2
   while (out/f'{name}_{i}').exists():i+=1
   work=out/f'{name}_{i}'
  shutil.copytree(ROOT/'experiments'/name,work,ignore=shutil.ignore_patterns('__pycache__'))
  if matrices is not None:
   for c in ['kor','swe','jor']:shutil.copy2(matrices/f'Polychoric_{c}.csv',work)
  script=work/e['script'];s=script.read_text();s=s.replace("Path('/mnt/data/files/Reference_Student_Population_v1.0.0.csv')",f'Path({str(POP)!r})').replace("Path('/mnt/data')",f'Path({str(external)!r})');script.write_text(s)
  args=[x.format(population=POP,core=CORE,work=work,external=external,timss=timss,inputs=work) for x in e['args']]
  run(name,[sys.executable,str(script),*args],work)
  if name=='latent' and report[-1]['status']=='passed':latent_work=work
 (out/'Run_Report.json').write_text(json.dumps(report,indent=2));return int(any(r['status']!='passed' for r in report))
if __name__=='__main__':sys.exit(main())
