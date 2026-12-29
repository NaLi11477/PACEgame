"""Independent reference calculation for the silent follower in PACEgame V0.2.11.

Run with Python 3.10+ (standard library only)
    python PACEgame_logistic_reference.py

Source specification
https://github.com/NaLi11477/PACEgame/blob/V0.2.11/pacegame/models/extra.py
https://github.com/NaLi11477/PACEgame/blob/V0.2.11/pacegame/core/lifecycle.py
https://github.com/NaLi11477/PACEgame/blob/V0.2.11/pacegame/core/share.py
https://github.com/NaLi11477/PACEgame/blob/V0.2.11/pacegame/core/game.py

This script neither imports nor executes PACEgame. It compares an elementary
antiderivative with independent composite Simpson integration at selected points.
It brackets all observed local peaks and keeps both endpoints. Results are
numerical references for a synthetic example, not certified global optima.
"""
from math import exp, log1p, fsum

RHO, TAU, SIZE, BETA = 8.0, 0.5, 1.0, 1.2
# Horizon 1, follower entry e in [0,1], no signal, initial follower stock 0.
def adopted(t):
    return SIZE / (1 + exp(-RHO * (t - TAU)))

def primitive(t):
    return SIZE * log1p(exp(RHO * (t - TAU))) / RHO

def follower_share(e, beta):
    return 1 / (1 + exp(beta * (adopted(e) - adopted(0))))

def gross(e, beta):
    flow = primitive(1) - primitive(e) - (1 - e) * adopted(e)
    return follower_share(e, beta) * flow / 4

def integrated(e, beta, n=2048):
    assert n > 0 and n % 2 == 0
    h = (1 - e) / n
    flow = fsum((1 if j in (0,n) else 4 if j%2 else 2)
                * (adopted(e + j*h) - adopted(e)) for j in range(n+1)) * h/3
    return follower_share(e, beta) * flow / 4

def refine(fun, left, right):
    for _ in range(70):
        a, b = (2*left + right)/3, (left + 2*right)/3
        if fun(a) < fun(b):
            left = a
        else:
            right = b
    return (left + right)/2

def peaks(fun, n):
    ys = [fun(j/n) for j in range(n+1)]
    xs = [0.0, 1.0]
    for j in range(1,n):
        if ys[j-1] <= ys[j] >= ys[j+1] and ys[j] > min(ys[j-1],ys[j+1]):
            xs.append(refine(fun, (j-1)/n, (j+1)/n))
    return sorted([(fun(x), x) for x in xs], reverse=True)

def run(beta):
    def rate(e):
        return gross(e,beta)/(1-e) if e < 1 else 0.0
    kcrit, at = peaks(rate, 20000)[0]
    print(f"beta={beta:g}   estimated critical cost={kcrit:.9f}   interior entry={at:.7f}")
    print("cost       entry       net payoff     terminal gap    |integral error|")
    for k in (0, .03, .05, .06, .061, .062, .065, .07):
        def net(e):
            return gross(e,beta) - k*(1-e)
        val, e = peaks(net, 20000)[0]
        v2, e2 = peaks(net, 2000)[0]
        err = abs(gross(e,beta)-integrated(e,beta))
        assert abs(val-v2)<1e-10 and abs(e-e2)<1e-6 and err<1e-11
        print(f"{k:5.3f}   {e:10.7f}   {val:12.9f}   {val-net(1):12.9f}   {err:.3g}")
    print("At the estimated threshold the best interior and terminal choices tie.")
    print("A terminal choice has zero operating time. It is an admissible endpoint.")
if __name__ == "__main__":
    for b in (BETA, 0.6, 2.4):
        run(b)
