"""Alternative allocations of 1-D evaluation budgets, with the same objectives."""
from benchmark_revision import _max_1d, record, legacy, rows, csv, sys, shgo

for c in (10000, 100000, 1000000):
    for j in range(100):
        a = (650+2*j)/1000
        calls = 0
        def f(t):
            global calls
            calls += 1
            return max(1-4*(t-.25)**2,1.1-c*(t-a)**2)
        for n in [221,640]:
            calls = 0
            x,v = _max_1d(f,0,1,n)
            record('budget',a,n,curvature=c,entry=x,focal_net=v,
                   hit=abs(v-1.1)<1e-8,evaluations=calls)
        if not legacy:
            calls = 0
            res = shgo(lambda z:-f(z[0]),[(0.,1.)],n=350,iters=1,
                       sampling_method='simplicial')
            record('budget',a,'',curvature=c,method='SciPy_SHGO_n350',entry=res.x[0],
                   focal_net=-res.fun,hit=abs(-res.fun-1.1)<1e-8,evaluations=calls)
with open(sys.argv[1],'w',newline='') as f:
    w = csv.DictWriter(f,list(rows[0]))
    w.writeheader()
    w.writerows(rows)
