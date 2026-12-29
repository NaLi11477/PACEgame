"""Adoption thresholds and entry map. Roots are numerical references, not proofs."""
from pathlib import Path
import math, csv, sys
import numpy as np
from scipy.optimize import brentq
from pacegame.solve.engine import _max_1d

A0=1/(1+math.exp(4))
H1=math.log1p(math.exp(4))/8
market=(H1-math.log1p(math.exp(-4))/8-A0)/4

def values(e,b):
    x=8*(e-.5)
    L=1/(1+math.exp(-x))
    p=1/(1+math.exp(b*(L-A0)))
    G=p*(H1-math.log1p(math.exp(x))/8-(1-e)*L)/4
    Gp=-8*L*(1-L)*(p*(1-e)/4+b*(1-p)*G)
    return G,Gp

def mesh(b,n):
    t=np.arange(n+1)/n
    x=8*(t-.5)
    L=1/(1+np.exp(-x))
    p=1/(1+np.exp(b*(L-A0)))
    g=p*(H1-np.logaddexp(0,x)/8-(1-t)*L)/4
    gp=-8*L*(1-L)*(p*(1-t)/4+b*(1-p)*g)
    return t,g,gp

def roots(t,y,f):
    idx=np.where((y[1:]*y[:-1]<0))[0]
    yield from (float(t[i]) for i in np.where(y==0)[0] if 0<t[i]<1)
    for j in idx:
        yield brentq(f,t[j],t[j+1],xtol=2e-14)

def boundary(b):
    t,g,gp=mesh(b,16384)
    r=lambda z: (1-z)*values(z,b)[1]+values(z,b)[0]
    candidates=[0.,*roots(t[:-1],((1-t)*gp+g)[:-1],r)]
    k,e=max((values(z,b)[0]/(1-z),z) for z in candidates)
    return -values(0,b)[1],k,e

def reference(b,k,table):
    t,g,gp=table
    opts=[0.,1.,*roots(t,gp+k,lambda z:values(z,b)[1]+k)]
    v,x=max((values(z,b)[0]-k*(1-z),z) for z in opts)
    return x,v

def branch(x):
    return 'early' if x<1.e-7 else 'terminal' if x>1-1.e-7 else 'interior'

def map_grid():
    with open('results/phase.csv','w',newline='') as f, open('results/boundaries.csv','w',newline='') as out:
        w=csv.writer(f)
        w.writerow('beta kappa_t reference_e follower_net pioneer_net regime e81 value81 e320 value320 ref_coarse_e'.split())
        q=csv.writer(out)
        q.writerow('beta initial_cost terminal_cost tied_interior'.split())
        for i in range(61):
            b=(6+i)/20
            low,high,at=boundary(b)
            q.writerow([b,low,high,at])
            fine=mesh(b,4096)
            coarse=mesh(b,1024)
            for j in range(281):
                k=j/4000
                x,v=reference(b,k,fine)
                z,_=reference(b,k,coarse)
                def payoff(e):
                    return values(e,b)[0]-k*(1-e)
                r1=_max_1d(payoff,0,1,81)
                r2=_max_1d(payoff,0,1,320)
                leader=market-values(x,b)[0]-k
                w.writerow([b,k,x,v,leader,branch(x),*r1,*r2,z])
            f.flush()
            out.flush()
            print(b,low,high,at,flush=True)

def spot():
    import pacegame as pg
    g=pg.models.logistic_entry()
    df=next(st for st in g.strategies if st.name=='DF')
    with open('results/spot.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow('beta kappa_t e ref_e focal ref_focal follower ref_follower tie rankable'.split())
        for b in (.6,1.2,2.4):
            for k in (0.,.05,.064,.07):
                x,v=reference(b,k,mesh(b,16384))
                s=pg.solve(g,df,g.numeric(dict(pg.models.LOGISTIC_POINT,beta=b,kappa_t=k)),grid=81)
                w.writerow([b,k,float(s.point[g.entry]),x,s.payoffs['x'],market-values(x,b)[0]-k,
                            s.payoffs['y'],v,s.tie_encountered,s.rankable])
                f.flush()
if __name__=='__main__':
    Path('results').mkdir(exist_ok=True)
    if sys.argv[1:] == ['--spot']:
        spot()
    else:
        map_grid()
