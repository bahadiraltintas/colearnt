import struct,zipfile,sys
import numpy as np,pandas as pd
from pathlib import Path

def read_numeric(b):
    layout,width,compression,_,n=struct.unpack_from('<5i',b,64); bias=struct.unpack_from('<d',b,84)[0]
    assert b[:4]==b'$FL2' and layout==2 and compression==1 and n>0
    p=176; names=[]; types=[]; longnames={}
    while True:
        r=struct.unpack_from('<i',b,p)[0]; p+=4
        if r==2:
            typ,label,miss,_,_=struct.unpack_from('<5i',b,p); name=b[p+20:p+28].decode('ascii').strip(); p+=28
            names.append(name); types.append(typ)
            if label:
                l=struct.unpack_from('<i',b,p)[0]; p+=4+(l+3)//4*4
            p+=8*abs(miss)
        elif r==3:
            count=struct.unpack_from('<i',b,p)[0]; p+=4
            for _ in range(count):
                l=b[p+8]; p+=8+(l+1+7)//8*8
        elif r==4:
            count=struct.unpack_from('<i',b,p)[0]; p+=4+4*count
        elif r==6:
            count=struct.unpack_from('<i',b,p)[0]; p+=4+80*count
        elif r==7:
            sub,size,count=struct.unpack_from('<3i',b,p); p+=12
            if sub==13:
                longnames.update(x.split('=',1) for x in b[p:p+size*count].decode('ascii').strip('\x00').split('\t') if '=' in x)
            p+=size*count
        elif r==999:
            p+=4; break
        else: raise ValueError((r,p))
    assert len(names)==width
    out=np.empty(n*width); i=0
    while i<len(out):
        codes=b[p:p+8]; p+=8
        for c in codes:
            if c==0: continue
            if c==252: raise ValueError('early end')
            if c==253: v=struct.unpack_from('<d',b,p)[0]; p+=8
            elif c in (254,255): v=np.nan
            else: v=c-bias
            out[i]=v; i+=1
            if i==len(out): break
    a=out.reshape(n,width); cols={longnames.get(name,name).upper():a[:,j] for j,(name,t) in enumerate(zip(names,types)) if t==0}; return pd.DataFrame(cols)

def main():
    z=zipfile.ZipFile(sys.argv[1]); rows=[]
    for c in ['kor','swe','jor']:
        f=next(x for x in z.namelist() if x.endswith('bsg'+c+'m8l.sav')); d=read_numeric(z.read(f)); print(c,d.shape, d[['IDSTUD','TOTWGT','BSMMAT11','BSBGSLM']].describe())
        assert d.IDSTUD.is_unique
        w=d.TOTWGT; w=w.where((w>0)&(w<999999));
        for label,cols in [('math_2023',[f'BSMMAT1{i}' for i in range(1,6)]),('math_2024',[f'BSMMAT2{i}' for i in range(1,6)]),('math_change',[f'BSMCHG0{i}' for i in range(1,6)]),('liking',['BSBGSLM']),('confidence',['BSBGSCM']),('value',['BSBGSVM'])]:
            vals=[]
            for col in cols:
                x=d[col]; ok=w.notna() & x.between(-1000,2000); a=x[ok]; ww=w[ok]; m=np.average(a,weights=ww); sd=np.sqrt(np.average((a-m)**2,weights=ww)); vals.append((ok.sum(),m,sd))
            n,m,sd=np.mean(vals,axis=0); rows.append(dict(country=c,measure=label,records=len(d),valid_mean=n,weighted_mean=m,mean_weighted_sd=sd))
    pd.DataFrame(rows).to_csv(Path(__file__).with_name('TIMSS_Descriptives.csv'),index=False)
if __name__=='__main__': main()
