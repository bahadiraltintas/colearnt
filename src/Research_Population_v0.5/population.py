"""Sürümü sabit ORTA-001 kohortu. Temel işlemler yalnız Python standart kütüphanesini kullanır."""
import argparse,csv,hashlib,io,json,math,re,shutil,tempfile
from collections import Counter
from pathlib import Path
from types import MappingProxyType
from sampling import plan

ROOT=Path(__file__).resolve().parent
PID='ORTA-001-v1.0.0'
MASTER=ROOT/'data'/'Reference_Student_Population_v1.0.0.csv'
HASH='c25b36d7a29fa546d1521466ebf62ad43921e7648072bcb283094d6f4c85cbdf'
KEY=('population_id','student_id')
HEADER=KEY+('class_id','teacher_id','band','k0','b','m0','h_relative')
VERSION='0.5.0'

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def _read(path,header=None):
    raw=Path(path).read_bytes()
    reader=csv.DictReader(io.StringIO(raw.decode('utf-8-sig'),newline=''))
    labels=reader.fieldnames or []
    if (not labels or not all(labels) or len(set(labels))!=len(labels)
        or (header and tuple(labels)!=tuple(header)) or not set(KEY).issubset(labels)):
        raise ValueError('Başlıkta eksik, yinelenen veya beklenmeyen alan var.')
    rec={}
    for row in reader:
        sid=row['student_id']
        if (None in row or None in row.values() or row['population_id']!=PID or
            not re.fullmatch(r'S[0-9]{5}',sid) or sid in rec):
            raise ValueError('Eksik alan, sürüm uyuşmazlığı veya geçersiz/tekrarlı öğrenci kodu.')
        rec[sid]=row
    if not rec: raise ValueError('Boş veri tablosu.')
    return rec

def load(path=MASTER):
    """Referans nüfusunun yeni, salt okunur görünümü. Katılım ve sonuç dosyalarına bakmaz."""
    if sha(path)!=HASH:raise ValueError('Ana CSV sürümü veya bütünlüğü değişmiş.')
    records=_read(path,HEADER)
    if len(records)!=10000:raise ValueError('Eksik nüfus.')
    result=[]
    for idx,(sid,row) in enumerate(sorted(records.items())):
        if (sid!=f'S{idx+1:05d}' or row['class_id']!=f'C{idx//25+1:03d}'
            or row['teacher_id']!=f'T{idx//50+1:03d}'):
            raise ValueError('Öğrenci, sınıf veya öğretmen ilişkisi değişmiş.')
        for key in HEADER[-4:]:
            val=float(row[key])
            if not math.isfinite(val) or not (val>0 if key=='h_relative' else 0<=val<=1):
                raise ValueError('Geçersiz sayısal değer.')
            row[key]=val
        k=row['k0']
        band=1+sum(1-(1-k)**6*(1+6*k)>v for v in (.2,.4,.6,.8))
        if row['band']!='A'+str(band):raise ValueError('Başlangıç dilimi hatalı.')
        result.append(MappingProxyType(row))
    return tuple(result)

def select(path):
    """Dışa aktarılan bir alt kümeyi öğrenci kimliği ve barındırdığı başlangıç alanlarıyla doğrula."""
    seen=_read(path)
    index={r['student_id']:r for r in load()}
    if not set(seen)<=set(index):raise ValueError('Bilinmeyen öğrenci kimliği.')
    for sid,row in seen.items():
        for key in set(row)&set(HEADER):
            v=float(row[key]) if key in HEADER[-4:] else row[key]
            if v!=index[sid][key]:raise ValueError('Alt kümede başlangıç değeri değişmiş.')
    return tuple(index[i] for i in sorted(seen))

def attach(rows,path,*,prefix):
    """Tek satır/öğrenci biçiminde ek bir çalışma katmanını eksiksiz anahtarla ekler."""
    if not re.fullmatch('[a-z][a-z0-9_]*',prefix):raise ValueError('Geçersiz katman adı.')
    rows=tuple(rows)
    rec=_read(path)
    if (len(rec)!=len(rows) or set(rec)!={r['student_id'] for r in rows} or
        any(r['population_id']!=PID for r in rows)):
        raise ValueError('Katman ve beklenen öğrenci anahtarları eşit değil.')
    out=[]
    for r in rows:
        extra={prefix+'__'+k:v for k,v in rec[r['student_id']].items() if k not in KEY}
        if not extra or set(extra)&set(r):raise ValueError('Katman boş veya ad çakışması var.')
        out.append(MappingProxyType({**r,**extra}))
    return tuple(out)

def _write(path,fields,rows):
    with Path(path).open('x',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def _allowed(label):
    if not isinstance(label,str) or not re.fullmatch(r'[^\W_][\w.-]{0,63}',label):
        raise ValueError('Çalışma ve grup kodları harf veya rakamla başlamalı, boşluk içermemeli.')

def create_study(output,*,study_id,seed,unit='student_id',n_units=None,arms=('A','B'),
                 stratify=None,exclude=None,include=None):
    """Çalışma alanına yalnızca başlangıç, atama, boş sonuç şablonu ve kayıt bilgileri yazılır."""
    _allowed(study_id)
    if not isinstance(arms,(list,tuple)):raise ValueError('Grup adlarını liste olarak verin.')
    for code in arms:_allowed(code)
    out=Path(output)
    if out.exists():raise FileExistsError('Yeni bir klasör belirtin. Önceki çalışmalara yazılmaz.')
    all_rows=load()
    rows=select(include) if include is not None else all_rows
    if unit in ['class_id','teacher_id'] and include is not None:
        sizes=Counter(r[unit] for r in rows)
        if set(sizes.values())!={25 if unit=='class_id' else 50}:
            raise ValueError('Küme düzeyinde çalışmada tam sınıf veya öğretmen grupları gereklidir.')
    prior=select(exclude) if exclude is not None else ()
    blocked={r['student_id'] for r in prior}&{r['student_id'] for r in rows}
    choices=plan(rows,seed=seed,unit=unit,n_units=n_units,arms=arms,stratify=stratify,exclude=blocked)
    allowed={r['student_id'] for r in choices}
    people=[r for r in rows if r['student_id'] in allowed]
    meta=dict(study_id=study_id,population_id=PID,population_sha256=HASH,software_version=VERSION,
              unit=unit,seed=seed,n_units=n_units,selected_units=len({r['unit_id'] for r in choices}),
              n=len(people),arms=arms,stratify=stratify,arm_person_counts=dict(Counter(r['arm'] for r in choices)),
              algorithm_sha256=sha(ROOT/'sampling.py'),source_sha256=sha(ROOT/'population.py'),
              excluded_from_eligible=len(blocked),selection_sha256=sha(include) if include else None,
              exclusion_sha256=sha(exclude) if exclude else None)
    out.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(dir=out.parent))
    try:
        _write(tmp/'baseline.csv',HEADER,people)
        _write(tmp/'assignment.csv',(*KEY,'study_id','unit_id','arm'),
                (dict(population_id=PID,study_id=study_id,**x) for x in choices))
        _write(tmp/'outcome_template.csv',(*KEY,'study_id','outcome','time','value'),
                (dict(population_id=PID,student_id=x['student_id'],study_id=study_id) for x in choices))
        for tag,src in [('include',include),('exclude',exclude)]:
            if src is not None:
                _write(tmp/(tag+'.csv'),KEY,({k:r[k] for k in KEY} for r in (rows if tag=='include' else prior)))
        meta['tables']={f.name:sha(f) for f in sorted(tmp.glob('*.csv'))}
        (tmp/'study.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
        if out.exists():raise FileExistsError('Çalışma klasörü mevcut.')
        tmp.rename(out)
    except BaseException:
        shutil.rmtree(tmp,ignore_errors=True)
        raise
    return meta

def rerun(original,target):
    base=Path(original)
    meta=json.loads((base/'study.json').read_text(encoding='utf8'))
    if (meta['population_sha256']!=HASH or meta['population_id']!=PID or
        meta['algorithm_sha256']!=sha(ROOT/'sampling.py') or meta['source_sha256']!=sha(ROOT/'population.py')):
        raise ValueError('Nüfus veya yazılım sürümü uyuşmuyor.')
    for key in ['include.csv','exclude.csv','baseline.csv','assignment.csv']:
        if key in meta['tables'] and sha(base/key)!=meta['tables'][key]:
            raise ValueError('Çalışma girdisi değişti. '+key)
    kwargs={k:meta[k] for k in ('study_id','unit','seed','n_units','arms','stratify')}
    new=create_study(target,**kwargs,
        include=base/'include.csv' if 'include.csv' in meta['tables'] else None,
        exclude=base/'exclude.csv' if 'exclude.csv' in meta['tables'] else None)
    if new['tables']!=meta['tables']:raise RuntimeError('Yeniden üretim uyuşmazlığı.')
    return new

if __name__=='__main__':
    cmd=argparse.ArgumentParser(description=__doc__)
    p=cmd.add_subparsers(dest='action',required=True)
    p.add_parser('kontrol')
    new=p.add_parser('yeni')
    new.add_argument('output')
    new.add_argument('--ad',dest='study_id',required=True)
    new.add_argument('--tohum',dest='seed',type=int,required=True)
    new.add_argument('--birim',dest='unit',choices=['student_id','teacher_id','class_id'],default='student_id')
    new.add_argument('--sayi',dest='n_units',type=int)
    new.add_argument('--gruplar',dest='arms',nargs='+',default=['A','B'])
    new.add_argument('--dilimli',dest='stratify',action='store_const',const='band')
    new.add_argument('--haric',dest='exclude')
    new.add_argument('--dahil',dest='include')
    again=p.add_parser('tekrar')
    again.add_argument('original')
    again.add_argument('target')
    kwargs=vars(cmd.parse_args())
    op=kwargs.pop('action')
    if op=='kontrol':
        rows=load()
        print(PID,len(rows),dict(sorted(Counter(r['band'] for r in rows).items())))
    else:
        print(json.dumps((create_study if op=='yeni' else rerun)(**kwargs),indent=2,ensure_ascii=False))
