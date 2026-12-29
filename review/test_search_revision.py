"""Exercise the PACEgame 0.3.0 search and follower policies."""
import unittest
import math
import sympy as sp
import pacegame as pg
from pacegame.analyze import rank_strategies, verify, derivative, sweep
from pacegame.solve.engine import _max_1d

base = pg.models.preannounce_entry()
d, e = base.signal, base.entry
params = dict(sigma=80, phi=.85, hatvarsigma=1)
def get(name):
    return next(s for s in base.strategies if s.name == name)


class Toy(pg.Game):
    """Synthetic objectives only. The accounting envelope does not bind."""
    def bounds(self, strategy):
        return {d:self.domain, e:(0,1)} if strategy.signals else {e:(0,1)}
    def payoffs(self, strategy):
        return {'x':self.X, 'y':self.Y}
    def gross_payoffs(self, strategy):
        return {'x':sp.Integer(2), 'y':sp.Integer(2)}


def problem(x, y, domain=(.5,.5)):
    g = Toy(base.lifecycle, base.share_rule, e, d)
    g.X, g.Y, g.domain = sp.sympify(x), sp.sympify(y), domain
    return g


def trial(g, policy='first', label='RF', **opts):
    return pg.solve(g, get(label), g.numeric(params), follower_policy=policy, **opts)


class RevisionTests(unittest.TestCase):
    def test_all_peak_positions(self):
        for j in range(21):
            a = sp.Rational(701 + 3*j, 1000)
            w = 1-4*(e-sp.Rational(1,4))**2
            h = sp.Rational(11,10)-10000*(e-a)**2
            result = trial(problem(sp.Piecewise((w,w>=h),(h,True)),0),label='DL')
            self.assertTrue(result.rankable)
            self.assertAlmostEqual(result.payoffs['x'],1.1,places=8)

    def test_preserve_visible_spike(self):
        x, value = _max_1d(lambda z:max(1-4*(z-.25)**2,
                                        1.1-1.e6*(z-.654)**2),0,1)
        self.assertAlmostEqual(value,1.1,places=8)

    def test_invisible_spike_is_still_missable(self):
        x, value = _max_1d(lambda z:max(1-4*(z-.25)**2,
                                        1.1-1.e10*(z-.731)**2),0,1)
        self.assertAlmostEqual(value,1.,places=8)

    def test_disjoint_responses(self):
        g = problem(e+d,-((e-sp.Rational(1,4))*(e-sp.Rational(3,4)))**2)
        for policy, target in [('first',.25),('optimistic',.75),('pessimistic',.25),
                               ('report',.25)]:
            s = trial(g,policy)
            self.assertTrue(s.tie_encountered)
            self.assertEqual(len(s.follower_responses),2)
            self.assertAlmostEqual(float(s.point[e]),target,places=6)
            self.assertEqual(s.rankable, policy!='report')

    def test_secondary_interior_of_flat_response(self):
        g = problem(1-(e-sp.Rational(37,100))**2,0)
        self.assertAlmostEqual(float(trial(g,'optimistic').point[e]),.37,places=6)
        self.assertEqual(float(trial(g,'pessimistic').point[e]),1.)

    def test_selection_during_backward_induction(self):
        # Follower best at both endpoints. max_d max(e) and max_d min(e)
        # yield different decisions, even with the same domain and payoffs.
        g = problem(1-(d-e)**2, -e*(1-e), (0,.8))
        for policy, ds, v in [('optimistic',0.,1.),('pessimistic',.5,.75)]:
            s=trial(g,policy)
            self.assertAlmostEqual(float(s.point[d]),ds,places=6)
            self.assertAlmostEqual(s.payoffs['x'],v,places=6)
            self.assertTrue(s.rankable)
        self.assertFalse(trial(g,'report').rankable)

    def test_switch(self):
        for fixed, x in [(.49999,0.),(.50001,1.)]:
            g=problem(d-e,(d-sp.Rational(1,2))*e,(fixed,fixed))
            for pol in ('optimistic','pessimistic','report'):
                s=trial(g,pol)
                self.assertFalse(s.tie_encountered)
                self.assertEqual(float(s.point[e]),x)

    def test_tolerance_only_applies_to_candidate_peaks(self):
        g=problem(e, -e*(1-e)-sp.Rational(1,10**10)*e)
        self.assertEqual(float(trial(g,'optimistic',follower_atol=1e-12).point[e]),0.)
        self.assertEqual(float(trial(g,'optimistic',follower_atol=1e-9).point[e]),1.)

    def test_analysis_propagates(self):
        g=problem(e*base.share_rule.phi,-e*(1-e))
        p={'follower_policy':'optimistic','grid':20}
        o=rank_strategies(g,params,[get('DF')],**p)
        self.assertAlmostEqual(o.payoffs['DF'],.85)
        self.assertEqual(o.solutions['DF'].grid_intervals,20)
        self.assertAlmostEqual(derivative(g,'DF','phi',params,**p).slope,1.)
        self.assertEqual(sweep(g,'phi',[.5],params,[get('DF')],
                               follower_policy='report')[0].rankable,[])
        r=verify.check(g,[verify.Feasible(('DF',))],{},fixed=params,
                       follower_policy='report')
        self.assertEqual(r.results[0].skipped,1)

    def test_invalid_options(self):
        g=problem(e,e)
        for opts in ({'grid':1},{'grid':True},{'grid':2.5},
                     {'follower_atol':math.nan},{'follower_atol':-1.}):
            with self.assertRaises(ValueError):
                trial(g,**opts)
        with self.assertRaises(ValueError):
            trial(g,'arbitrary')

    def test_fixed_and_holes(self):
        self.assertEqual(_max_1d(lambda z:1.,.5,.5),(.5,1.))
        self.assertEqual(_max_1d(lambda z:None,0.,1.),(0.,None))
        x,v=_max_1d(lambda z:None if .2<z<.6 else z,0.,1.)
        self.assertEqual(x,1.)


if __name__ == '__main__':
    unittest.main(verbosity=2)
