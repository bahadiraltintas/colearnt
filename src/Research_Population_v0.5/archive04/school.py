"""Lower-secondary mathematics, v0.4 exploratory scenarios. NumPy only."""
from dataclasses import dataclass,replace
import numpy as np
from . import foundation as m

SEED=20261226
T,A=np.indices((5,5))
I=np.array([-.9,-.3,.3,.9])
@dataclass(frozen=True)
class Spec:
    k_mix: float=.5
    rho: float=.35
    class_sd: float=.40
    teacher_sd: float=.25
    item: float=1.
    def __post_init__(self):
        if not (0<=self.k_mix<=1 and -1<=self.rho<=1 and 0<=self.class_sd<=3
                and 0<=self.teacher_sd<=3 and 0<=self.item<=1):
            raise ValueError('Invalid scenario.')
    def shifts(self):
        return np.unique([a*self.class_sd+b*self.teacher_sd for a in [-1,1] for b in [-1,1]],return_counts=True)

@dataclass(frozen=True)
class Params:
    h: float
    tau: float
    gamma: float
    def __post_init__(self):
        if not (0<self.h<=1e5 and 0<=self.tau<=6 and 0<=self.gamma<=100):
            raise ValueError('Invalid parameter.')

@dataclass(frozen=True)
class World:
    spec: Spec
    # First n rows are topic X, next n topic Y; the same learner shares the row index.
    z: m.Profiles
    topic: np.ndarray
    k_base: np.ndarray
    @property
    def n(self):return len(self.k_base)
    def swap(self,array):
        return np.roll(array,self.n,axis=0)

def generate(spec=Spec(),n=10000,seed=SEED):
    """Preserve previous draws and add rank dependence between b and H."""
    z=m.draw(n,seed,median=1)
    rng=np.random.default_rng([seed,404])
    b=z.a*z.rate
    h=z.h
    if spec.rho!=0:
        # Mix normal scores ordered by b with independent log H.
        u=np.sort(rng.standard_normal(n))[np.argsort(np.argsort(b))]
        w=spec.rho*u+np.sqrt(1-spec.rho**2)*np.log(h)/.55
        h=np.sort(h)[np.argsort(np.argsort(w))]
    else:
        rng.standard_normal(n)
    k=(1-spec.k_mix)*np.tile(z.k,2)+spec.k_mix*rng.beta(2,6,2*n)
    # Alpha and A0 are not used separately. Normalized initial capacity is 1.
    profiles=m.Profiles(k,np.tile(b,2),np.tile(h,2),np.ones(2*n),np.tile(z.m,2))
    return World(spec,profiles,rng.standard_normal(2*n),z.k)

def probs(p,item=1.):
    p=np.asarray(p)
    if not (0<=item<=1 and np.all((p>=0)&(p<=1))):raise ValueError('Probability or difficulty out of bounds.')
    return p[...,None]+item*I*p[...,None]*(1-p[...,None])

def kernel(p,item=1.):
    """Sum of four Bernoulli variables; combine first and last two items."""
    a,b,c,d=probs(p,item).T
    l0,l2=(1-a)*(1-b),a*b
    r0,r2=(1-c)*(1-d),c*d
    l1,r1=a*(1-b)+b*(1-a),c*(1-d)+d*(1-c)
    return np.column_stack((l0*r0,l1*r0+l0*r1,l2*r0+l1*r1+l0*r2,l1*r2+l2*r1,l2*r2))

def offset(p,odds):
    return p*odds/(1-p+p*odds)

def dynamic(world,pars,gap):
    days=m.schedule([-2*gap,-gap,0],[4,4,4])
    return m.run(replace(world.z,h=world.z.h*pars.h),days,m.Settings(gain=pars.gamma))

def conditional(world,pars,states,delay,shift):
    odds=np.exp(world.topic*pars.tau+shift)
    t=offset(states[0].test(delay),odds)
    a=world.swap(offset(states[1].test(delay),odds))
    return t,a

def tables(world,pars,states,delay):
    shifts,counts=world.spec.shifts()
    for shift,w in zip(shifts,counts/4):
        t,a=conditional(world,pars,states,delay,shift)
        yield shift,w,kernel(t,world.spec.item).T@kernel(a,world.spec.item)/len(t)

def predict(world,pars,gap=7,delay=28,states=None):
    if states is None:states=dynamic(world,pars,0),dynamic(world,pars,gap)
    return sum(w*q for _,w,q in tables(world,pars,states,delay))

def summary(q):
    mt=(q*T).sum();ma=(q*A).sum()
    vt=(q*(T-mt)**2).sum()
    va=(q*(A-ma)**2).sum()
    cov=(q*(T-mt)*(A-ma)).sum()
    return np.array([25*mt,25*ma,25*(ma-mt),25*np.sqrt(vt),25*np.sqrt(va),
                     cov/np.sqrt(vt*va) if vt*va else np.nan,q[0,4]+q[4,0]])

def risk(q,v):
    return 1+(q*q).sum()-2*(q*v).sum()

def tv(q,v):
    return 25*sum(abs((q-v).sum(axis=i)).sum() for i in [0,1])

def solve(f,goal,lo,hi,steps=34):
    """Bracket a root under continuity; if unreachable, return nearest endpoint and boundary flag."""
    l,h=f(lo),f(hi)
    if l>h:raise ValueError('Reversed bounds')
    if goal<=l:return lo,'alt'
    if goal>=h:return hi,'ust'
    for _ in range(steps):
        mid=.5*(lo+hi)
        if f(mid)<goal:lo=mid
        else:hi=mid
    return (lo+hi)/2,'ic'

def fit_at_tau(world,train,tau,free=True,gain=2.):
    """Use D1 or D2 training table alone. T mean for h, A mean for gamma."""
    q=distribution(train)
    base=m.run(world.z,m.MASS)
    shift,n=world.spec.shifts()
    odds=np.exp(world.topic*tau)
    parts=[(i/4,odds*np.exp(x)) for x,i in zip(shift,n)]
    def mean(p):
        return sum(w*offset(p,o).mean() for w,o in parts)
    def mass(h):
        return base.k*np.exp2(-28/(base.h*h))
    h,hs=solve(lambda h: mean(mass(h)),(q*T).sum()/4,.001,500,40)
    gs='sabit'
    if free:
        gfun=lambda g: mean(dynamic(world,Params(h,tau,g),7).test(28))
        gain,gs=solve(gfun,(q*A).sum()/4,0.,100.)
    return Params(h,tau,gain),hs,gs

def distribution(data):
    x=np.asarray(data,dtype=float)
    if x.shape!=(5,5) or np.any(x<0) or not np.all(np.isfinite(x)) or x.sum()<=0:
        raise ValueError('A 5 by 5 count table is required.')
    return x/x.sum()

def fit(world,train,free=True):
    """Use two T moments for scale and topic spread, optionally A mean for gamma.
    If no root exists, return endpoint solution and three boundary flags.
    """
    q=distribution(train)
    def factorial(tau):
        pars,hs,_=fit_at_tau(world,train,tau,free=False)
        p=dynamic(world,pars,0).test(28)
        z=world.topic*tau
        shifts,counts=world.spec.shifts()
        v=0.
        for s,c in zip(shifts,counts):
            u=offset(p,np.exp(z+s))
            v+=c*.25*np.mean(12*u*u-1.8*world.spec.item**2*(u*(1-u))**2)
        return v
    tau,ts=solve(factorial,(q*T*(T-1)).sum(),0.,6.,steps=25)
    pars,hs,gs=fit_at_tau(world,train,tau,free)
    return pars,(hs,ts,gs)
