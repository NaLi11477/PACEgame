# PACEgame experiments and reproducibility

The baseline is [V0.2.11](https://github.com/NaLi11477/PACEgame/tree/V0.2.11), commit `b43cced1df941676429f974de8e3ee6217912050`. The revised solver is included in 0.3.0. In the article’s comparisons, “release” denotes that baseline and “revision” denotes the multi-peak implementation. The timing samples were collected from the revised development source before version stamping. See [validation](VALIDATION.md) for package checks.

## Using the solver

From the repository root, run this example or the command below.

```python
import pacegame as pg
g = pg.models.logistic_entry()
p = g.numeric(dict(pg.models.LOGISTIC_POINT, kappa_t=0.06410275305857684))
df = next(s for s in g.strategies if s.name == "DF")
for choice in ("first", "optimistic", "pessimistic", "report"):
    s = pg.solve(g, df, p, grid=81, follower_policy=choice, follower_atol=1e-12)
    print(choice, s.rankable, s.tie_encountered, s.follower_responses)
```

```bash
python -m pacegame.cli solve preannounce_entry --repair --grid 81 --follower-policy report --follower-atol 1e-12
```

The scalar search refines sampled local maxima and checks boundaries and flat runs. A fallback contracts around a visible interior peak if golden-section refinement loses it. The same search is used in coordinate refinement. Joint search still starts from a single best product-grid point. Finite scans can miss narrow peaks and discontinuities.

In RF and DF the rival chooses entry. At every evaluated commitment the solver compares detected peaks by absolute follower utility difference. Among the retained candidates first chooses the lowest entry, optimistic maximises focal utility, pessimistic minimises it, and report uses a provisional first choice while blocking ranking if any tie is encountered. An unavailable comparison blocks ranking. Repeated sampled heights can trigger extra searches for focal extrema on a plateau. Each extra point is checked against follower utility. The response tuple describes the selected commitment only. The flag covers the search including off-path evaluations. A response count on a plateau counts representative points. The program does not recover the full continuous response set. Zero tolerance cannot remove arithmetic or search error. This is a numerical selection convention. There is no guarantee of global optimality, equilibrium existence or robust feasibility.

## Reproducing the experiments

Use Linux, Bash and a clean Python 3.12 environment. For the reported runs we used CPython 3.12.16, SymPy 1.14.0, mpmath 1.3.0, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. The two checkouts must be separate. From this checkout, after activating a virtual environment, run

```bash
python -m pip install -r requirements-reproduce-lock.txt scipy==1.17.0
git clone --depth 1 --branch V0.2.11 https://github.com/NaLi11477/PACEgame.git ../PACEgame-base
python review/check_results.py review/data
bash review/reproduce.sh ../PACEgame-base ../PACEgame-run 4
python review/check_results.py ../PACEgame-run/results
```

The first check reads the bundled evidence with the standard library alone. The full run takes considerably longer. The last argument sets the number of grid workers. Use a new output path each time. The runner checks imports, executes both test suites on the revised source, runs comparisons and produces six figures. It stores release-only grids and sensitivity outputs under `baseline/results`, the merged comparison at the output root, and all other tables under `results`. It compares pointwise claim grids before timing. The baseline has no public grid setting. The scripts change defaults only in the benchmark process.

## Matching the article and supplement

Numbering below follows the condensed article and its supplementary methods. All examples use synthetic inputs. The [data directory](data) contains observations from the reported runs. The tag V0.2.11 identifies the baseline. Record the Git commit of the revised checkout to distinguish the two implementations.

| Article or supplement | Implementation and evidence |
| --- | --- |
| Tables 1–2 | Baseline software metadata and links refer to the tagged release and its wheel. |
| Tables 3–4, Fig. 1, Algorithm 1 and Supplement S1 | The model definitions are in `pacegame/core/` and `pacegame/models/`. See `pacegame/solve/engine.py` for scalar search, follower selection and coordinate refinement. Fig. 1 is a schematic. |
| Table 5, Fig. 2 | The validation module generates `release_validation.json`. The bundled file is the validation run on the installed 0.3.0 wheel. Exclude unresolved baseline RF and RL candidates from the payoff comparison. See `scale.csv` for the conversion factor checks. |
| Fig. 3 | `claim_grid.py` produces `grid.csv` and `claims.csv`. P, F, S and E mean pass, fail, skipped and computation error. A failed economic claim need not indicate a software error. |
| Fig. 4 and Table S1 | `critical.py` tests selection near the switch. See the critical rows in `PACEgame_results.csv` and the three `logistic_*.csv` files. Run `python review/PACEgame_logistic_reference.py` independently for the threshold estimates. |
| Fig. 5 and Supplement S2 | `phase.py` records scalar optima in `phase.csv`, thresholds in `boundaries.csv` and 12 full DF checks in `spot.csv`. |
| Fig. 6, Tables S2–S4 | The double, width and budget rows in `PACEgame_results.csv` document full solves and scalar controls. `peak_audit.py` generates `peak_release.csv` and `peak_revision.csv` using the original 21 locations plus 1,000 shared PCG64 draws, seed 20261229. |
| Tables S5–S6 and Supplement S4 | The logistic rows in `PACEgame_results.csv` compare 18 near-threshold cases per version. For the step-size comparison use `refined_steps_release.csv` and `refined_steps.csv`. The runner writes the former as `baseline/results/refined_steps.csv`. |
| Table 6 and Supplement S5 | `performance.py` runs `perf.py` in nine processes. Select one point, 81 intervals and 21 joint grid points per axis in `performance.csv`. The median in seconds converts to milliseconds by multiplying by 1,000. `times.csv` includes warm-up (run 0) and five measured repetitions. Timing and process memory depend on the host. |
| Listing 1 and Supplement S5 | Run `PYTHONPATH=. python review/listing1.py` from the repository root. `supplement.py cases` varies the share rule and records five mixtures in `mixed.csv`. It also checks caps, slopes, settings and coordinate refinement. |
| Table S7 and Supplement S6 | `reproduce.sh` runs the full comparison. `check_results.py` checks the central numerical counts. The commands above use new output directories. |

### Regenerate the six figures from the recorded data

With the comparison dependencies installed, run these commands from the revised repository root in Bash. The temporary directory keeps generated plots separate from the source tree. This shortcut uses the saved outputs and does not rerun the solvers.

```bash
root="$PWD"
out="$(mktemp -d)"
mkdir "$out/results"
cp review/data/{release_validation.json,claims.csv,phase.csv,boundaries.csv,peak_release.csv} "$out/results/"
(cd "$out" && PYTHONPATH="$root" python "$root/review/figures.py")
echo "$out/results"
```


At curvature 10,000 the release found 11/21 peaks with 81 intervals and the revision found 21/21. They used 224 and 364 scalar calls respectively. With 221 intervals the release also found 21/21 in 364 calls. At curvature 1,000,000 the revision found only 170 of the 1,000 fresh targets at 81 intervals. The revised cost varies with the number of visible peaks. Scalar counts exclude the wrapper and diagnostics. Full solve counts use the evaluation coverage report.

### Fields in PACEgame_results.csv

* double runs the full DL solve at 21 centres and six resolutions. width and budget use the scalar kernel only, varying the centre and curvature. A hit means absolute payoff error below 1e-8 relative to 1.1. Evaluations count scalar objective calls, including repeats. SHGO method labels encode the requested n with one simplicial iteration. The sample positions and actual counts differ by solver. These deterministic tests informed development.
* logistic uses the DF reference in benchmark_revision.py. Case is the distance below the estimated cost threshold. A hit means entry error below 1e-6 against the interior reference. The reference uses a 65-decimal working precision, starts near the known peak, checks its second derivative and compares to terminal entry. It is a diagnostic, not a global proof.
* response tests RF with synthetic payoffs. critical tests DF at the estimated threshold plus the signed case offset. Values of first, optimistic, pessimistic and report are recorded separately, including unrankable provisional outcomes. Blank means inapplicable or unrecorded. In a response row inspect signal, entry, both payoffs, tie and rankable together.
