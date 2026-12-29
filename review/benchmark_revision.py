"""Run from repo root with PYTHONPATH=. Select either original or patched source."""
import csv
import inspect
import sys
from pathlib import Path

import mpmath as mp
from scipy.optimize import shgo
from test_search_revision import pg, sp, problem, get, d, e, params, _max_1d

legacy = 'grid' not in inspect.signature(pg.solve).parameters
version = 'original' if legacy else 'revision'
rows = []


def solve(g, name, values, n=81, policy='first'):
    original = _max_1d.__defaults__
    try:
        kwargs = {}
        if legacy:
            _max_1d.__defaults__ = (n,)
        else:
            kwargs = dict(grid=n, follower_policy=policy)
        return pg.solve(g, get(name), g.numeric(values), **kwargs)
    finally:
        _max_1d.__defaults__ = original


def record(group, case, grid, solution=None, **extra):
    data = dict(series=group, case=case, method=version, grid=grid)
    if solution is not None:
        s = solution
        data.update(entry=float(s.point[e]), signal=float(s.point[d]) if d in s.point else '',
                    focal_net=s.payoffs['x'], rival_net=s.payoffs['y'], rankable=s.rankable)
        if not legacy and s.follower_responses:
            data.update(responses=len(s.follower_responses), tie=s.tie_encountered)
    rows.append(dict(data, **extra))


def holdout():
    # Count objective calls at the search-kernel level, excluding game diagnostics.
    for c in (10000, 100000, 1000000):
        for j in range(100):
            a = (650+2*j)/1000
            calls = 0
            def f(t):
                nonlocal calls
                calls += 1
                return max(1-4*(t-.25)**2, 1.1-c*(t-a)**2)
            x, value = _max_1d(f,0,1,81)
            record('width', a, 81, curvature=c, entry=x, focal_net=value,
                   hit=abs(value-1.1)<1e-8, evaluations=calls)
            if not legacy:
                calls = 0
                result = shgo(lambda t: -f(t[0]), [(0.,1.)], n=82, iters=1,
                              sampling_method='simplicial')
                record('width',a,81,curvature=c,method='SciPy_SHGO_n82',entry=result.x[0],
                       focal_net=-result.fun,hit=abs(-result.fun-1.1)<1e-8,evaluations=calls)


def double():
    for j in range(21):
        a = sp.Rational(701+3*j,1000)
        w = 1-4*(e-sp.Rational(1,4))**2
        h = sp.Rational(11,10)-10000*(e-a)**2
        g = problem(sp.Piecewise((w,w>=h),(h,True)),0,(0,1))
        for n in (20,40,81,160,320,640):
            s = solve(g,'DL',params,n)
            record('double',float(a),n,s,hit=abs(s.payoffs['x']-1.1)<1e-8, curvature=10000)


def branch():
    mp.mp.dps = 65
    def stock(t):
        return 1/(1+mp.exp(-8*(t-mp.mpf('.5'))))
    def primitive(t):
        return mp.log1p(mp.exp(8*(t-mp.mpf('.5'))))/8
    def gross(t):
        flow = primitive(1)-primitive(t)-(1-t)*stock(t)
        return flow/(4*(1+mp.exp(mp.mpf('1.2')*(stock(t)-stock(0)))))
    def ratio(t):
        return gross(t)/(1-t)
    at = mp.findroot(lambda t:mp.diff(ratio,t),.16)
    crit = ratio(at)
    total = (primitive(1)-primitive(0)-stock(0))/4
    g = pg.models.logistic_entry()
    for delta in ['0.000001','0.0000001','0.00000001']:
        k = float(crit-mp.mpf(delta))
        K = mp.mpf(k)
        x = mp.findroot(lambda t:mp.diff(gross,t)+K,at)
        net = gross(x)-K*(1-x)
        lead = total-gross(x)-K
        assert net>0 and mp.diff(gross,x,2)<0
        for n in (81,160,640,1280,2560,5120):
            s = solve(g,'DF',dict(pg.models.LOGISTIC_POINT,kappa_t=k),n)
            err = abs(float(lead)-s.payoffs['x'])
            record('logistic',delta,n,s,kappa_t=k,ref_entry=float(x),ref_focal=float(lead),
                   ref_rival=float(net),focal_abs_error=err,hit=abs(float(s.point[g.entry])-float(x))<1e-6)


def ties():
    half = sp.Rational(1,2)
    for label,X,Y in [('switch',d-e,(d-half)*e),
                      ('isolated',d+e,-((e-sp.Rational(1,4))*(e-sp.Rational(3,4)))**2),
                      ('flat',1-(e-sp.Rational(37,100))**2,0),
                      ('leader',1-(d-e)**2,-e*(1-e))]:
        for fixed in ([.49999,.5,.50001] if label=='switch' else [.5]):
            domain = (0,.8) if label=='leader' else (fixed,fixed)
            for pol in (['first'] if legacy else ['first','optimistic','pessimistic','report']):
                s = solve(problem(X,Y,domain),'RF',params,policy=pol)
                record('response',label,81,s,policy=pol if not legacy else 'implicit')


if __name__=='__main__':
    print(version,pg.__file__,flush=True)
    for func in (holdout,double,branch,ties):
        func()
        print(func.__name__,len(rows),flush=True)
        keys = list(dict.fromkeys(k for r in rows for k in r))
        with Path(sys.argv[1]).open('w',newline='') as f:
            writer = csv.DictWriter(f,keys)
            writer.writeheader()
            writer.writerows(rows)
