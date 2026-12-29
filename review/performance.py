"""Linux timing suite. Use an idle host and separate baseline/revision directories."""
from pathlib import Path
import csv, os, subprocess, sys, statistics as stats
from collections import defaultdict

def main():
    here=Path(__file__).resolve().parent
    base=Path(os.environ['BASE']).resolve()
    revision=here.parent
    assert (base/'pacegame').is_dir() and base!=revision
    target=Path('results/performance')
    target.mkdir(parents=True,exist_ok=True)
    summaries=[]
    records=[]
    for strategy,methods in [('DL',('release','direct','revision')),
                             ('RL',('revision','release','direct')),
                             ('RF',('direct','revision','release'))]:
        for method in methods:
            root=base if method=='release' else revision
            mode='scipy' if method=='direct' else 'pg'
            env=dict(os.environ,PYTHONPATH=str(root),OPENBLAS_NUM_THREADS='1',
                     OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
            print(strategy,method,flush=True)
            folder=target/method
            folder.mkdir(exist_ok=True)
            subprocess.run([sys.executable,str(here/'perf.py'),mode,strategy],env=env,cwd=folder,check=True)
            grouped=defaultdict(list)
            with (folder/'results'/f'speed_{mode}_{strategy}.csv').open(newline='') as f:
                for r in csv.DictReader(f):
                    assert int(r['n'])==int(r['valid'])
                    r['method']=method
                    records.append(r)
                    if r['run']!='0':
                        grouped[(r['intervals'],r['n2'],r['n'])].append(r)
            for (n1,n2,points),runs in grouped.items():
                assert len(runs)==5
                t=[float(r['elapsed']) for r in runs]
                q=stats.quantiles(t,n=4,method='inclusive')
                summaries.append([method,strategy,n1,n2,points,stats.median(t),q[0],q[2],
                  stats.median(float(r['cpu']) for r in runs),max(float(r['peak_MiB']) for r in runs),
                  stats.median(int(r['calls']) for r in runs),float(runs[0]['payoff_sum'])])
    with open('results/performance.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow('method strategy intervals n2 points median_s q25_s q75_s cpu_s peak_MiB calls payoff_sum'.split())
        w.writerows(summaries)
    with open('results/times.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]))
        w.writeheader()
        w.writerows(records)
if __name__=='__main__':main()
