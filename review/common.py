"""Experiment helpers. Change defaults only inside the experiment process."""
import csv,time,os,sys,math,resource,statistics
import sympy as sp
import pacegame as pg
from inspect import signature
from pathlib import Path
Path("results").mkdir(exist_ok=True)
from pacegame.solve import engine
from pacegame.analyze import verify
from pacegame.examples.audit_preannouncement import configurations
from pacegame.analyze.statics import derivative
revision='grid' in signature(pg.solve).parameters
class Output:
 def __init__(self,file):self.f=open('results/'+file+'.csv','w');self.w=None
 def put(self,**kwargs):
  if self.w is None:
   self.w=csv.DictWriter(self.f,fieldnames=list(kwargs));self.w.writeheader()
  self.w.writerow(kwargs);self.f.flush()
def solve(g,st,p,**kw):
 return pg.solve(g,next(s for s in g.strategies if s.name==st),g.numeric(p),**kw)
def configure(n1=81,n2=21,passes=3,tol=1e-9):
 if revision:engine.solve.__kwdefaults__["grid"]=n1
 else:engine._max_1d.__defaults__=(n1,)
 engine._max_nd.__defaults__=(n2,passes)
 defs=list(engine.check_point.__defaults__);assert defs[0] is None;defs[1]=tol
 engine.check_point.__defaults__=tuple(defs)
def summary(g,s):
 return dict(e=float(s.point[g.entry]),d=float(s.point[g.signal]) if g.signal in s.point else None,net=s.payoffs[g.focal],rival=s.payoffs[g.rival],rankable=s.rankable,kind=s.kind[g.entry],signal_kind=s.kind.get(g.signal),violations=' | '.join(v.detail for v in s.feasibility.violations()))
