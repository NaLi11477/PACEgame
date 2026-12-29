"""Each invocation runs a single strategy in a fresh interpreter."""
import sys,os,time,statistics,resource,re,csv,platform
import sympy as sp
from pathlib import Path
Path("results").mkdir(exist_ok=True)
mode,name=sys.argv[1:3]
def conventional(name):
 from scipy.optimize import minimize,minimize_scalar
 d,e,sig,phi=sp.symbols('d e sigma phi')
 g=sp.Rational(3,10)
 # area under new arrivals after entry; stock accrues until entry
 area=sig*((g-e)**2/2+(g-e)*(1-g))
 h=sig*(e-e**2/2)
 qP=sig*e+(d*e if name=='RF' else 0)
 qF=d*e if name=='RL' else 0
 shareP=(1+phi*qP)/(2+phi*(qP+qF))
 pv=(h+shareP*area)/4-(d*d/40 if name=='RF' else 0)
 fv=(qF*(1-e)+(1-shareP)*area)/4-(d*d/40 if name=='RL' else 0)
 f=sp.lambdify((d,e,sig,phi),fv,'math')
 p=sp.lambdify((d,e,sig,phi),pv,'math')
 def one(a,b):
  counts=[0,0]
  def F(x,y):
   counts[1]+=1
   return f(x,y,a,b)
  def P(x,y):
   counts[0]+=1
   return p(x,y,a,b)
  def opt(fun,upper):
   r=minimize_scalar(lambda x:-fun(x),bounds=(0,upper),method='bounded',options={'xatol':1e-11})
   assert r.success
   return max([(fun(0.),0.),(fun(upper),upper),(-r.fun,r.x)],key=lambda z:z[0])
  if name=='DL':
   x=0.;v,y=opt(lambda t:F(x,t),.3)
  elif name=='RF':
   def response(t):return opt(lambda u:F(t,u),.3)[1]
   v,x=opt(lambda t:P(t,response(t)),a);y=response(x)
  else:
   choices=[]
   for seed in [(0,0),(0,.3),(a,0),(a,.3),(a/2,.15)]:
    choices.append((F(*seed),*seed))
    r=minimize(lambda z:-F(*z),seed,bounds=((0,a),(0,.3)),method='L-BFGS-B',options={'ftol':1e-14,'gtol':1e-9})
    assert r.success,r
    choices.append((-r.fun,*r.x))
   v,x,y=max(choices)
  return v,x,y,sum(counts),True
 return one
def package(name):
 from common import configurations,solve,configure
 _,g,pt=configurations()[2]
 def one(a,b):
  s=solve(g,name,dict(pt,sigma=a,phi=b))
  cnt=sum(int(re.search(r'(?:of |evaluated )(\d+) (?:points|time)',f.detail).group(1)) for f in s.feasibility.findings if f.check=='evaluation coverage')
  return s.payoffs[g.focal],float(s.point.get(g.signal,0)),float(s.point[g.entry]),cnt,s.rankable
 return one,configure
if mode=='pg': import pacegame
else: import scipy.optimize
def rss():return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
def mark():return time.perf_counter(),time.process_time()
with open('results/speed_'+mode+'_'+name+'.csv','w') as fd:
 w=csv.writer(fd);w.writerow('method strategy run intervals n2 axis n elapsed cpu peak_MiB calls payoff_sum d_last e_last valid'.split())
 start,cpu=mark()
 if mode=='pg':one,conf=package(name)
 else:one=conventional(name)
 def cycle(rep,n1,n2,axis,start,cpu):
  points=[(.1,.85)] if axis==1 else [(.05+.35*i/(axis-1),.3+.65*j/(axis-1)) for i in range(axis) for j in range(axis)]
  raw=[one(*pt) for pt in points]
  end,c=mark()
  w.writerow([mode,name,rep,n1,n2,axis,len(raw),end-start,c-cpu,rss(),sum(r[3] for r in raw),sum(r[0] for r in raw),raw[-1][1],raw[-1][2],sum(int(r[4]) for r in raw)]);fd.flush()
 cycle(0,81,21,1,start,cpu)
 setups=[(81,21,1)]
 if mode=='pg':
  setups+=([(40,21,1),(160,21,1)] if name!='RL' else [(81,11,1),(81,41,1)])
 if name=='DL':setups+=[(81,21,n) for n in (3,5,9)]
 for rep in range(1,6):
  for n1,n2,axis in setups if rep%2 else setups[::-1]:
   if mode=='pg':conf(n1,n2)
   cycle(rep,n1,n2,axis,*mark())
