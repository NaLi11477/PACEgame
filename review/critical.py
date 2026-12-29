"""Choice at the estimated branch switch and just above/below it."""
from benchmark_revision import pg, solve, record, csv, sys, rows, legacy
assert not legacy
g=pg.models.logistic_entry()
for delta in (-1.e-10,0.,1.e-10):
    k=.06410275305857684+delta
    for tol in ([1.e-12,1.e-9] if delta else [0.,1.e-12]):
        for pol in ['first','optimistic','pessimistic','report']:
            s=solve(g,'DF',dict(pg.models.LOGISTIC_POINT,kappa_t=k),81,pol) if tol==1.e-12 else pg.solve(
                g,next(t for t in g.strategies if t.name=='DF'),
                g.numeric(dict(pg.models.LOGISTIC_POINT,kappa_t=k)),grid=81,
                follower_policy=pol,follower_atol=tol)
            record('critical', delta,81,s,policy=pol,kappa_t=k,atol=tol)
            print(delta,tol,pol,len(s.follower_responses),float(s.point[g.entry]),s.payoffs,s.rankable,flush=True)
with open(sys.argv[1],'w',newline='') as f:
    w=csv.DictWriter(f,list(rows[0]))
    w.writeheader()
    w.writerows(rows)
