"""Restore the v0.4 model from CSV and the legacy study layer."""
import csv,json,hashlib
from pathlib import Path
import numpy as np
from archive04 import school,foundation
from population import ROOT,PID,load,attach,sha
from generate import legacy_csv

def rebuild():
    base=ROOT/'data'
    meta=json.loads((base/'manifest.json').read_text())
    for k,v in meta['sha256'].items():
        if sha(base/k)!=v:raise ValueError('Study layer mismatch: '+k)
    topics=base/'mathematics04'
    r=attach(load(),topics/'topics.csv',prefix='math')
    r=attach(r,topics/'assignment.csv',prefix='old')
    def vec(k):return np.array([float(p[k]) for p in r])
    def pair(col):return np.concatenate([vec('math__'+col+'_x'),vec('math__'+col+'_y')])
    n=len(r)
    z=foundation.Profiles(pair('k'),np.tile(vec('b'),2),np.tile(vec('h_relative'),2),np.ones(2*n),np.tile(vec('m0'),2))
    w=school.World(school.Spec(),z,pair('z'),vec('k0'))
    cfg=json.loads((topics/'settings.json').read_text())
    pars=school.Params(cfg['h_days'],cfg['tau'],cfg['gamma'])
    if cfg['population_id']!=PID:raise ValueError('Incorrect version.')
    q=school.predict(w,pars,gap=cfg['gap_days'],delay=cfg['test_delay_days'])
    with (topics/'context.csv').open(encoding='utf8') as f:contexts=list(csv.DictReader(f))
    ctx={p['class_id']:p for p in contexts}
    if len(ctx)!=400 or any(ctx[p['class_id']]['teacher_id']!=p['teacher_id'] for p in r):
        raise ValueError('Cluster assignment mismatch.')
    cl=np.array([float(ctx[f'C{i+1:03d}']['class_shift']) for i in range(400)])
    te=np.array([float(ctx[f'C{2*i+1:03d}']['teacher_shift']) for i in range(200)])
    seq=np.arange(n)+n*np.array([p['old__topic_massed']=='Y' for p in r])
    rng=np.random.default_rng([school.SEED,411])
    rng.choice([-1,1],400)
    rng.choice([-1,1],200)
    np.testing.assert_array_equal(seq,np.arange(n)+n*rng.integers(2,size=n))
    sample=legacy_csv(w,seq,cl,te,rng)
    assert hashlib.sha256(sample).hexdigest()==cfg['legacy_sample_sha256']=='b84167064fbb928affdfe3d4a379021866fb64ddc9e12f9fb59669936b9c1b13'
    return q
if __name__=='__main__':
    q=rebuild()
    print('v0.4 sample file reproduced exactly. Two assignments and four context means.')
    print(school.summary(q))
