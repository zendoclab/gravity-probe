# Gravity Probe

**Probe amplification and energy balance in cylindrical vacuum waves and spherical scalar collapse**

zendoc · 1 January 2027 · Exploratory preprint v1.0

[Interactive figures in English](https://gravity-probe.pages.dev/?lang=en) · [한국어 시각화](https://gravity-probe.pages.dev/?lang=ko) · [Paper](GravityProbe.pdf) · [Zenodo record](https://doi.org/10.5281/zenodo.25869731) · [한국어 실험 방법](METHODS_KO.md)

How much of a sharp local curvature peak shows up at a distance? Can a weak probe leave a nonlinear interaction carrying more energy than it brought in? This repository contains two distinct numerical models, their controls and the tables behind the preprint.

## Reading the results

For single-field spherical collapse, increasing the initial amplitude from 0.2695 to 0.2700 raises the peak central Ricci magnitude 11.32-fold. Peak scalar luminosity falls by 44.69%. Total radiation through Bondi time 6.7 rises by 0.329%, close to the 0.328% increase in initial mass.

With a second channel present, subtract the matched background run and normalize by the added input. The last column measures the change in energy left inside the observation region.

| Model and cut | Probe | Background change | Total outflow change | Remainder change |
| --- | ---: | ---: | ---: | ---: |
| Cylindrical vacuum, R = 40, T = 64, d = 1.5, L = 96 | 4.474753 | −3.475129 | 0.999625 | +0.000376 |
| Two scalar fields, Bondi time 7.5, p = 0.27, ε = 0.001, a = 1.9, N = 2,400 | 9.324967 | −8.324935 | 1.000032 | −0.000069 |

The first denominator is the initial cross-channel C-energy inside the cylinder. The second is the increase in initial Bondi mass. The two numerical ratios do not measure the same physical quantity. Both ledgers close to one input unit within numerical error.

Only the cylinder carries gravitational waves. The spherical radiation is scalar. No singularity, harvesting device or net energy gain is demonstrated. All calculations use model units, a fixed choice of channels and finite observation times. The parameter search was exploratory.

## Verify the archive

Open `index.html` locally to use the bilingual explorer. Run the following from a clean working copy with Python 3.11 and NumPy. The checks read the archived outputs without rerunning the PDEs.

```sh
python -m pip install -r requirements.txt
python check.py
```

### Reproduce the simulation

The scripts compile with g++ in C++17 mode. Run sequentially from a separate copy, since generated data replace the archived CSVs in place. The scripts use concurrent local processes. The original run used g++ 15.2.0 on x86-64 Windows. Floating-point differences are expected across machines.

```sh
python run_vacuum.py
python extra.py
python shape.py
python run_scalar.py
python run_dual.py
python run_delay.py
python match.py
python refine.py
python analyze.py
python check.py
```

### Rebuild the paper and site

```sh
python paper.py
python build_site.py
python report.py
```

The plotting script refreshes the JSON series in the existing `index.html`. The lab notes and paper include narrative and rounded numbers for the published parameter sets. Review those manually when modifying parameters. The Pages deployment contains only `index.html`, `GravityProbe.html` and `GravityProbe.pdf`.

## Data guide

| Files | Contents |
| --- | --- |
| `cylinder.cpp`, `vacuum.csv`, `additional.csv`, `vacuum_summary.csv` | 130 evolutions, each recorded at three radii. Net flux, interior energy, background subtraction and residuals. |
| `trace_*.csv`, `wave_*.csv`, `shape_metrics.csv` | Illustrative histories and 12 additional signed-wave runs. The waveform projection uses the outgoing component only. |
| `scalar.cpp`, `sphere.csv`, `spherical_*.csv`, `scalar_summary.csv` | 39 one-field runs including stops. Use only completed records that span the requested time. |
| `dual.cpp`, `dual.csv`, `delay.csv` | 43 exploratory two-field runs and controls. End times are central proper times. |
| `match_*.csv`, `matched_summary.csv`, `refine.csv` | 11 matched and 4 refinement runs. Different retarded times are compared by interpolation to a common Bondi time. |

The 239 evolutions include repeats and controls. The lab notes describe all field definitions and solver conventions. `match.py` adds high-precision output to the two-field solver. `refine.py` reuses that compiled program.

## Citation and disclosure

zendoc (2027). *Probe amplification and energy balance in cylindrical vacuum waves and spherical scalar collapse*. Zenodo. [doi:10.5281/zenodo.25869731](https://doi.org/10.5281/zenodo.25869731).

The author proposed the physical question and directed the investigation. OpenAI ChatGPT with Codex assisted with model selection, programming, execution, numerical analysis, writing and visualization. The work has not been peer reviewed or independently replicated. The preprint is distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
