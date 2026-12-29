# PACEgame 0.3.0

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25758010.svg)](https://doi.org/10.5281/zenodo.25758010)

PACEgame is a Python toolkit for studying entry dates and signalling in continuous time. It derives payoffs from demand and allocation rules, solves decisions in the stated order, and reports which candidate outcomes can be compared.

## Install

Use Python 3.10 or later. From the extracted repository archive, install the wheel and its two core dependencies offline in a fresh virtual environment.

```bash
python -m pip install --no-index --find-links vendor dist/pacegame-0.3.0-py3-none-any.whl
python -m pacegame.cli --version
python -m pacegame.cli solve preannounce_entry --repair --grid 81 --follower-policy report
```

Run the last two commands outside the checkout to check the installed wheel. A source installation with build dependencies available uses `python -m pip install .`. Plotting and the comparative experiments require additional packages.

## Search and interpretation

The scalar search refines each visible local peak and preserves boundaries. The nested RF search selects a follower response at each trial signal. RF and DF support four selection rules.

| Policy | Action on a detected tie |
| --- | --- |
| `first` | Use the earliest retained entry date. This is the default. |
| `optimistic` | Maximise the focal payoff among retained dates. |
| `pessimistic` | Minimise the focal payoff among retained dates. |
| `report` | Use a provisional response and withhold ranking if the search encounters a tie. |

The default absolute tolerance on the follower payoff is 1e-12. The search can miss narrow peaks between samples. Local diagnostics cannot certify globally optimal decisions or establish an equilibrium. See the [user manual](PACEgame_USER_MANUAL.md) and [model equations](docs/model.md).

## Verification and research materials

From a clean repository root, verify the manifest and numerical records.

```bash
sha256sum -c SHA256SUMS.txt
python review/check_results.py review/data
python -m unittest discover -s review -p "test_*.py"
python -m pacegame.tests
```

The [reproduction guide](review/README.md) links figures and tables to inputs, scripts and numerical results. The [validation record](review/VALIDATION.md) states exactly which checks were performed. [Release notes](RELEASE_NOTES_v0.3.0.md) cover installation and compatibility.

## Versions

For 0.3.0, use tag `V0.3.0` and its manual. Relative links follow the checkout being read. The files named `pacegame-0.2.11*` under `dist/`, the historical engineering records in `evidence/` and the earlier audit notes describe earlier builds. The [V0.2.11 tag](https://github.com/NaLi11477/PACEgame/tree/V0.2.11) and [original DOI](https://doi.org/10.5281/zenodo.23295744) identify the comparison baseline only.

## Citation

If you use PACEgame v0.3.0 in your research, please cite the software using the metadata in [CITATION.cff](CITATION.cff).

Li, N. PACEgame (Version 0.3.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.25758010

- Version-specific DOI: [10.5281/zenodo.25758010](https://doi.org/10.5281/zenodo.25758010)
- All versions: [10.5281/zenodo.23295743](https://doi.org/10.5281/zenodo.23295743)

[MIT license](LICENSE) · [Report an issue](https://github.com/NaLi11477/PACEgame/issues)
