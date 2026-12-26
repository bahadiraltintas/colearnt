"""ORTA-001 v1.0.0 anlık görüntüsünü v0.4 üreticisinden yeniden kurar."""
import csv, json,hashlib,io,sys,os
from pathlib import Path
import numpy as np
from archive04.school import SEED,generate,Params,conditional,dynamic,probs
PID='ORTA-001-v1.0.0'
CSV='Reference_Student_Population_v1.0.0.csv'
PARS=Params(14.583784286907633,1.6161048710346222,72.4004754825728)
def sid(i):return f'S{i+1:05d}'
def cid(i):return f'C{i+1:03d}'
def tid(i):return f'T{i+1:03d}'
def band(k): return 'A'+str(1+sum(1-(1-k)**6*(1+6*k)>x for x in (.2,.4,.6,.8)))
def write(path,cols,rows):
    with path.open('x',newline='',encoding='utf8') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(cols.split())
        writer.writerows(rows)
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def legacy_csv(w,seq,cl,te,rng):
    """Yalnızca geçmiş kontrolü için eski tek atamalı örnek CSV'yi bellekte aynen üret."""
    n=w.n
    group=np.arange(n)//25
    teacher=group//2
    shift=cl[group]+te[teacher]
    t,a=conditional(w,PARS,[dynamic(w,PARS,0),dynamic(w,PARS,7)],28,np.tile(shift,2))
    pt,pa=t[seq],a[seq]
    st=(rng.random((n,4))<probs(pt)).sum(1)
    sa=(rng.random((n,4))<probs(pa)).sum(1)
    buf=io.StringIO(newline='')
    cw=csv.writer(buf,lineterminator='\n')
    cw.writerow('sanal_no sinif ogretmen sinif_kayma ogretmen_kayma K0 K_T K_A b H0 M0 olasilik_T olasilik_A puan_T puan_A'.split())
    for row in zip(np.arange(n)+1,group+1,teacher+1,cl[group],te[teacher],w.k_base,w.z.k[seq],
                   w.swap(w.z.k)[seq],w.z.rate[:n],w.z.h[:n]*PARS.h,w.z.m[:n],pt,pa,st,sa):
        cw.writerow([round(float(v),11) if isinstance(v,(float,np.floating)) else v for v in row])
    return buf.getvalue().encode()
def produce(out):
    out=Path(out)
    if out.exists() and any(out.iterdir()):raise FileExistsError('Yalnızca boş veya yeni klasöre yazılır.')
    out.mkdir(parents=True,exist_ok=True)
    w=generate()
    n=w.n
    rng=np.random.default_rng([SEED,411])
    cl=rng.choice([-1,1],400)*w.spec.class_sd
    te=rng.choice([-1,1],200)*w.spec.teacher_sd
    seq=np.arange(n)+rng.integers(2,size=n)*n
    write(out/CSV,'population_id student_id class_id teacher_id band k0 b m0 h_relative',
          ([PID,sid(i),cid(i//25),tid(i//50),band(w.k_base[i]),w.k_base[i],w.z.rate[i],w.z.m[i],w.z.h[i]] for i in range(n)))
    extra=out/'mathematics04'
    extra.mkdir()
    write(extra/'topics.csv','population_id student_id k_x k_y z_x z_y',
          ([PID,sid(i),w.z.k[i],w.z.k[i+n],w.topic[i],w.topic[i+n]] for i in range(n)))
    write(extra/'context.csv','population_id class_id teacher_id class_shift teacher_shift',
          ([PID,cid(i),tid(i//2),cl[i],te[i//2]] for i in range(400)))
    write(extra/'assignment.csv','population_id student_id topic_massed topic_spaced',
          ([PID,sid(i),*('XY' if seq[i]<n else 'YX')] for i in range(n)))
    (extra/'settings.json').write_text(json.dumps(dict(study='matematik04',population_id=PID,h_days=PARS.h,
            tau=PARS.tau,gamma=PARS.gamma,practice_count=12,gap_days=7,test_delay_days=28,
            legacy_sample_sha256=hashlib.sha256(legacy_csv(w,seq,cl,te,rng)).hexdigest()),indent=2)+'\n')
    files={str(p.relative_to(out)):digest(p) for p in sorted(out.rglob('*')) if p.is_file()}
    meta=dict(population_id=PID,version='1.0.0',stage='ortaokul',synthetic=True,person_count=n,
              class_count=400,teacher_count=200,rng_seed=SEED,source_release='v0.4',
              core=CSV,join_key=['population_id','student_id'],sha256=files)
    (out/'manifest.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('Kullanım: python generate.py YENI_KLASOR')
    produce(sys.argv[1])
