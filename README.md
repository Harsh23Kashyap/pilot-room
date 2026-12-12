# Pilot Room

[Open the calibration desk](https://harsh23kashyap.github.io/pilot-room/).

A bounded extension of NeWRF: compare pilot locations before fitting a conventional complex calibration coefficient. The interactive room map, complex-plane channel plot and comparison chart use saved outputs from actual supplied-checkpoint inference. Review notes stay in the browser; JSON exports include exact coefficients, test errors, controls and limitations.

The registered eight-pilot comparison favored predicted-energy selection against hash selection in three released simulated rooms. The equal-room mean NMSE difference was −0.057349, with conditional 95% interval [−0.076415, −0.040519]. Spatial spread was a stronger control and nearly tied energy selection in the office. See [FINDINGS.md](FINDINGS.md) for complete results and boundaries.

These are simulated channels, known ground-truth arrival directions and checkpoints whose original training receiver IDs are unknown. This is not physical measurement, new model training, a novel estimator or an exact paper benchmark reproduction.

## Check recorded evidence

Python 3.11, NumPy 1.26.4 and Node 22 are sufficient for the recorded-output and website checks:

```sh
python study/check_seals.py
python study/check_results.py
python study/check_summary.py
python study/check_site.py
node study/check_site.mjs
python -m http.server 8000 --directory website
```

The independent checker reconstructs all 18,000 calibrations and 1,992,000 test squared errors. The summary checker independently verifies all 1,800 groups and the primary bootstrap interval. The browser engine checker covers all recorded comparisons, every test-location vector and 18,000 complete exports.

## Fresh inference

Install the pinned `requirements.txt` in an isolated environment. The safe numeric data and converted model state are included; no unrestricted pickle load is needed.

```sh
python study/inference.py /tmp/pilot-room-fresh-predictions
```

The output directory must not exist. Local fresh CPU inference reproduced the original prediction JSONs exactly. Cross-platform bitwise identity and retraining have not been established. First calibration and inference outputs refuse overwrite; preserve all seals. `study/calibration.py` creates the first result, so do not rerun it over the sealed file.

`study/PROTOCOL.md`, `RUN_FREEZE.json`, `FIRST_RESULTS.json` and `ANALYSIS_SEAL.json` document prospective scope and preserved outputs. The first office conversion failed on floating-point receiver IDs; the exact-integral correction preceded inference and is documented in `study/INTAKE_AMENDMENT.md`. Private input PDFs, original pickle/checkpoint files and CAD are excluded.

## Sources and rights

[NeWRF](https://proceedings.mlr.press/v235/lu24j.html), Haofan Lu, Christopher Vattheuer, Baharan Mirzasoleiman and Omid Abari, ICML 2024. [Original code and released simulation artifacts](https://github.com/LuHaofan/NeWRF), pinned at `78feb38471f766f17764a28e8518a05697944107`. The original repository is MIT licensed, © Haofan Lu 2024. Original source components and license are retained in `vendor/`. Numeric inputs and weights are converted from that pinned release. Public Sans is SIL OFL licensed; its notice and source are in `website/fonts/public-sans/`. Paper PDFs and figures are not redistributed.
