# PACEgame 0.3.0 validation record

The local checks used the built 0.3.0 wheel installed with the bundled SymPy and mpmath dependencies, outside the source checkout. The host supplied plotting and scientific libraries. The [machine-readable record](data/validation_030.json) gives the wheel digest, environment, test identifiers and audit groups. These measurements cover Linux CPython 3.12.16. Hosted CI results for other environments must be checked on the corresponding commit.

| Check | Observed result | Scope |
| --- | --- | --- |
| Installed package | 493 of 493 regression tests passed, no skips | The test suite was partitioned into eight disjoint groups. |
| Search and selection | 11 of 11 additional tests passed | Includes missed peaks, follower policies and invalid inputs. |
| Acceptance exporters | 41 groups accepted across 11 exporters | See Section 8.2 of the manual for commands. |
| Numerical validation | Maximum discrepancy 2.6e-17 over 18 model–strategy pairs and both players | Independent quadrature at selected decisions. |
| Peak benchmark | All 3,021 revised records reproduced, including 21 of 21 original targets | Fresh locations gave 1,000, 506 and 170 hits per 1,000 at increasing curvature. |
| Figures and examples | All six article images matched the recorded-data plots. Listing 1 passed its three checks. | Plots use saved data. |

## Provenance of the comparisons

The experiments used V0.2.11 as the original solver and the revised search implementation now distributed as 0.3.0. The source files for the revised search and analyses are identical to those used for the comparison. Package version, version checks, metadata and documentation were updated for distribution. The numerical contents of the [installed-wheel validation](data/release_validation.json) match the earlier revised run. Its software version field now identifies the tested wheel.

The full parameter grid and machine timings are retained from the study. They were checked against the stored results, not freshly timed for this distribution. See the [reproduction guide](README.md) for rerunning both source trees. Historical logs under the repository's evidence directory refer to earlier versions.

The solver uses a finite search. Neither the tests nor the quadrature check certifies global optimality or empirical accuracy.
