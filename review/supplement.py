"""Robustness, costs, mixed shares and the logistic validation panel."""
from common import *
from dataclasses import dataclass,replace
from pacegame.core.share import ShareRule
@dataclass
class Mixed(ShareRule):
 phi:sp.Symbol
 alpha:sp.Rational
 def __post_init__(self):
  self.params=(self.phi,)
  if not 0<=self.alpha<=1:raise ValueError('alpha')
 def shares(self,stocks):
  q=pg.Proportional(self.phi).shares(stocks)
  return self._check({i:(1-self.alpha)*s+self.alpha/len(q) for i,s in q.items()})
def extension():
 out=Output('mixed')
 _,g,pt=configurations()[3]
 ref=solve(g,'DF',pt)
 for a in [0,.25,.5,.75,1]:
  rule=Mixed(g.share_rule.phi,sp.Rational(str(a)))
  h=replace(g,share_rule=rule)
  s=solve(h,'DF',pt)
  st=next(st for st in h.strategies if st.name=='DF')
  t=float(h.shares(st)[h.focal].subs(h.numeric(pt)).subs(s.point))
  if a==0: assert abs(s.payoffs['x']-ref.payoffs['x'])<1e-12
  if a==1: assert abs(t-.5)<1e-12
  report=verify.check(h,[verify.Dominates('DF','DL'),verify.Feasible(('DF','DL')),verify.Competitive('DF')],over={},fixed=pt)
  out.put(alpha=a,share=t,claims=''.join('P' if r.passed else 'F' if r.failed else 'E' if r.errors else 'S' for r in report.results),**summary(h,s))
def caps():
 out=Output('budgets')
 for lab,g,p in configurations()[:2]:
  for st in ('RL','RF'):
   for cap in [1,2,4,16,256,4096,1e6]:
    s=solve(g,st,p,signal_cap=cap)
    out.put(case=lab,strategy=st,cap=cap,**summary(g,s))
def config():
 out=Output('settings')
 for i in [1,2,3]:
  lab,g,p=configurations()[i]
  for n1,n2,r,tol in [(81,21,3,1e-9),(40,21,3,1e-9),(160,21,3,1e-9),(81,11,3,1e-9),(81,41,3,1e-9),(81,21,1,1e-9),(81,21,5,1e-9),(81,21,3,1e-7),(81,21,3,1e-11)]:
   configure(n1,n2,r,tol)
   for st in ('RL','RF'):
    s=solve(g,st,p)
    out.put(case=lab,strategy=st,n1=n1,n2=n2,passes=r,tol=tol,**summary(g,s))
 configure()
from common import *
from PACEgame_logistic_reference import gross,peaks
def logistic(beta):
 out=Output('logistic_'+str(beta))
 g=pg.models.logistic_entry()
 for beta in (beta,):
  crit,at=peaks(lambda e:gross(e,beta)/(1-e) if e<1 else 0,20000)[0]
  for k in [0,.03,.05,.06,.061,.062,.065,.07,crit-1e-5,crit,crit+1e-5]:
   p=dict(pg.models.LOGISTIC_POINT,beta=beta,kappa_t=k)
   ref,er=peaks(lambda e:gross(e,beta)-k*(1-e),20000)[0]
   for name in ['DL','DF']:
    sol=solve(g,name,p)
    v=sol.payoffs[g.focal if name=='DL' else g.rival];e=float(sol.point[g.entry])
    dist=abs(e-er) if k!=crit else min(abs(e-at),abs(e-1))
    out.put(beta=beta,k=k,critical=crit,interior_tie=at,strategy=name,ref_e=er,ref_v=ref,owner_payoff=v,decision_distance=dist,abs_error=abs(v-ref),**summary(g,sol))
def conversion():
 # For conversion c, multiply original objective by 4*c after substituting k_d/(4*c).
 # This exact equivalence avoids overriding the diagnostic definitions.
 out=Output('scale')
 for lab,g,pt in configurations()[1:3]:
  for c in [.125,.25,.5]:
   for st in ['DF','DL','RF','RL']:
    p=dict(pt,kappa_d=.05/(4*c))
    s=solve(g,st,p)
    out.put(model=lab,c=c,strategy=st,internal_k=p['kappa_d'],rescaled_net=s.payoffs['x']*4*c,**summary(g,s))
def differences():
 g=pg.models.logistic_entry()
 out=Output('refined_steps')
 for step in [1e-5,1e-6,1e-7,1e-8]:
  for n in [81,640]:
   configure(n1=n)
   calc=[];ref=[]
   for k in [.0641-step,.0641+step]:
    v,er=peaks(lambda e:gross(e,1.2)-k*(1-e),20000)[0]
    sol=solve(g,'DL',dict(pg.models.LOGISTIC_POINT,kappa_t=k))
    calc.append(float(sol.point[g.entry]));ref.append(er)
    assert sol.rankable
   out.put(step=step,intervals=n,e_left=calc[0],e_right=calc[1],slope=(calc[1]-calc[0])/(2*step),ref_left=ref[0],ref_right=ref[1])
 configure()
from common import *
from scipy.optimize import minimize_scalar
base=pg.models.preannounce_entry()
e,d=base.entry,base.signal
params=dict(sigma=80,phi=.85,hatvarsigma=1)
class Fixture(pg.Game):
 def payoffs(self,strategy):return {'x':self.X,'y':self.Y}
 def bounds(self,strategy):
  return {e:(0,1)} if not strategy.signals else {d:self.D,e:(0,1)}
 def gross_payoffs(self,strategy):return {'x':sp.Integer(2),'y':sp.Integer(2)}
g=Fixture(base.lifecycle,base.share_rule,e,d)
g.Y=sp.Integer(0);g.D=(0,1)

from scipy.optimize import minimize
import re
def coverage(s):
 return sum(int(re.search(r'(?:of |evaluated )(\d+) (?:points|time)',f.detail).group(1)) for f in s.feasibility.findings if f.check=='evaluation coverage')
def more():
 out=Output('analytic')
 for a in [-.2,.4,1.2]:
  g.X=1-(e-sp.Rational(str(a)))**2
  s=solve(g,'DL',params)
  out.put(target=a,reference=max(0,min(a,1)),**summary(g,s))
 out=Output('joint_extra')
 g.D=(0,1)
 g.X=1-(d-e)**2-sp.Rational(1,50)*(d-sp.Rational(373,1000))**2-sp.Rational(1,50)*(e-sp.Rational(373,1000))**2
 for passes in [3,30,100,200,250]:
  configure(passes=passes)
  s=solve(g,'RL',params)
  out.put(passes=passes,calls=coverage(s),loss=1-s.payoffs['x'],**summary(g,s))
 fn=sp.lambdify((d,e),g.X,'math')
 r=minimize(lambda x:-fn(*x),[.5,.5],method="L-BFGS-B",bounds=[(0,1)]*2,options={'ftol':1e-14,'gtol':1e-10})
 print('SciPy joint',r)
 configure()
 out=Output('peak_compare')
 for j in range(21):
  a=sp.Rational(701+3*j,1000)
  w=1-4*(e-sp.Rational(1,4))**2
  h=sp.Rational(11,10)-10000*(e-a)**2
  g.X=sp.Piecewise((w,w>=h),(h,True));fn=sp.lambdify(e,g.X,'math')
  s=solve(g,'DL',params)
  budget=coverage(s)
  for mode in ['single','same_grid','dense_grid']:
   visited=[]
   def loss(x):visited.append((fn(x),x));return -visited[-1][0]
   n={'single':1,'same_grid':81,'dense_grid':budget-36}[mode]
   for i in range(n+1):loss(i/n)
   x=max(visited)[1];lo=max(0,x-1/n);hi=min(1,x+1/n)
   res=minimize_scalar(loss,bounds=(lo,hi),method='bounded',options=dict(xatol=1e-11,maxiter=budget-len(visited)))
   v,x=max(visited)
   out.put(a=float(a),method=mode,intervals=n,calls=len(visited),success=res.success,e=x,v=v,hit=abs(v-1.1)<1e-8,pg_budget=budget,pg_hit=abs(s.payoffs['x']-1.1)<1e-8)

def smooth():
    out=Output('smooth')
    _,game,p=configurations()[1]
    for h in (1e-2,1e-3,1e-4,1e-5,1e-6):
        r=derivative(game,'RL','kappa_d',p,quantity='payoff',step=h)
        out.put(h=h,slope=r.slope)
if __name__=='__main__':
    print(pg.__file__,flush=True)
    if sys.argv[1]=='logistic':
        logistic(float(sys.argv[2]))
    elif sys.argv[1]=='steps':
        differences()
    elif sys.argv[1]=='cases':
        for fn in (extension,caps,config,conversion,smooth,more):
            fn()
            print(fn.__name__,flush=True)
    else:
        raise SystemExit('Use logistic BETA, steps, or cases')
