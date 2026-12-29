"""Independent pure-scalar rerun. Run once per source tree with exactly the same seed."""
import csv, inspect, math, sys
from pathlib import Path
import numpy as np
from pacegame.solve.engine import _max_1d, solve

def test(a, curvature, n):
    calls = 0
    def target(x):
        nonlocal calls
        calls += 1
        return max(1-4*(x-.25)**2,1.1-curvature*(x-a)**2)
    mesh = np.arange(n+1,dtype=float)/n
    high = 1.1-curvature*(mesh-a)**2
    wide = 1-4*(mesh-.25)**2
    sample = np.maximum(high, wide)
    peaks = (sample[1:-1]>sample[2:]) & (sample[1:-1]>=sample[:-2])
    visible = bool(np.any(peaks & (high[1:-1]>wide[1:-1])))
    x,v = _max_1d(target,0.,1.,n)
    # The upper bound is attained exactly at the narrow centre.
    assert v <= 1.1+1e-14
    return [n,x,v,int(abs(v-1.1)<1e-8),abs(x-a),calls,int(max(high)>max(wide)),int(visible),
            abs(round(n*a)/n-a),max(high),max(wide)]

def main(out):
    revised = 'grid' in inspect.signature(solve).parameters
    print('revision' if revised else 'release',flush=True)
    rng = np.random.Generator(np.random.PCG64(20261229))
    fresh = rng.uniform(.55,.95,1000)
    cases = [('original21',[(701+3*j)/1000 for j in range(21)], [10000]),
             ('fresh',fresh,[10000,100000,1000000])]
    with Path(out).open('w',newline='') as f:
        w = csv.writer(f)
        w.writerow('series j center curvature intervals x value hit error_x calls sampled_top visible grid_distance grid_narrow grid_broad'.split())
        for series,centres,cs in cases:
            for c in cs:
                for n in ([81] if revised else [81,221]):
                    results = [test(float(a),c,n) for a in centres]
                    for j,r in enumerate(results):
                        w.writerow([series,j,float(centres[j]),c,*r])
                    print(series,c,n,'hits, mean calls, top, visible',
                          [sum(x[i] for x in results)/(len(centres) if i==5 else 1) for i in [3,5,6,7]],flush=True)
if __name__=='__main__':
    main(sys.argv[1])
