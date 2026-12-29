from dataclasses import replace
import sympy as sp
import pacegame as pg
from pacegame.analyze import verify
from pacegame.examples.audit_preannouncement import configurations

class Mixed(pg.Proportional):
    def shares(self, stocks):
        s = super().shares(stocks)
        return {i: v/2 + sp.Rational(1, 4) for i, v in s.items()}

_, g, p = configurations()[3]
g = replace(g, share_rule=Mixed(g.share_rule.phi))
df = next(s for s in g.strategies if s.name == "DF")
sol = pg.solve(g, df, g.numeric(p))
tests = [verify.Dominates("DF", "DL"), verify.Feasible(("DF", "DL")),
         verify.Competitive("DF")]
out = verify.check(g, tests, over={}, fixed=p)
print(sol.rankable, sol.payoffs, [r.passed for r in out.results])
