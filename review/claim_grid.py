"""Recompute all four scenario panels and nested claim grids with the selected solver."""
from pathlib import Path
from multiprocessing import Pool
import sys, csv
import pacegame as pg
from pacegame.examples.audit_preannouncement import configurations,claims
from pacegame.analyze import verify

def one(task):
    k,i,j = task
    if not hasattr(one,'cfg'):
        one.cfg=configurations()
    lab,g,p=one.cfg[k]
    a=.05+(.4-.05)*i/16
    ph=.3+(.95-.3)*j/16
    r=verify.check(g,claims(),over={},fixed=dict(p,sigma=a,phi=ph))
    flags=['P' if x.passed else 'F' if x.failed else 'S' if x.skipped else 'E' for x in r.results]
    assert len(flags)==6
    return [lab,i,j,a,ph,*flags]

def main():
    output=Path('results')
    output.mkdir(exist_ok=True)
    print(pg.__file__,flush=True)
    tasks=[(k,i,j) for i in range(17) for j in range(17) for k in range(4)]
    rows=[]
    with Pool(int(sys.argv[1]) if len(sys.argv)>1 else 4) as pool:
        with (output/'grid.csv').open('w',newline='') as h:
            w=csv.writer(h)
            w.writerow(['model','i','j','sigma','phi','C1','C2','C3','C4','C5','C6'])
            for row in pool.imap(one,tasks):
                rows.append(row)
                w.writerow(row)
                if len(rows)%40==0:
                    h.flush()
                    print(len(rows),flush=True)
    with (output/'claims.csv').open('w',newline='') as h:
        w=csv.writer(h)
        w.writerow(['axis','case','claim','passed','failed','skipped','errors'])
        for axis in (3,5,9,17):
            step=16//(axis-1)
            for name,_,_ in configurations():
                sub=[r for r in rows if r[0]==name and r[1]%step==0 and r[2]%step==0]
                assert len(sub)==axis**2
                for i in range(6):
                    vals=[r[i+5] for r in sub]
                    w.writerow([axis,name,'C'+str(i+1),*[vals.count(z) for z in 'PFSE']])
if __name__=='__main__':
    main()
