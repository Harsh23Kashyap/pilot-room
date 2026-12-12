# Pilot Room: choosing calibration measurements

Can a released wireless channel model help choose where to collect a few calibration measurements?

This study adds pilot selection and scalar calibration to the released NeWRF model. It uses actual CPU checkpoint inference on released simulated channels, not new physical measurements. The application will let a reader compare measurement locations, inspect complex channel errors and export a source-bound review.

## Registered result

The primary condition was eight pilots, unit gain, a synthetic 90-degree common phase offset, 20 dB pilot noise, complex least-squares calibration and ten fixed noise draws. Lower normalized mean squared error (NMSE) is better.

| Released room | Test locations | Predicted-energy selection | Hash selection | Spatial selection |
|---|---:|---:|---:|---:|
| Conference | 43 | 0.008550 | 0.009587 | 0.008791 |
| Bedroom | 98 | 0.077090 | 0.191652 | 0.134219 |
| Office | 191 | 0.367176 | 0.423623 | 0.367269 |

The equal-room mean difference, predicted-energy minus hash selection, was **−0.057349 NMSE**, with a stratified test-location bootstrap 95% interval of **[−0.076415, −0.040519]**. The interval conditions on these three rooms, supplied checkpoints and ten fixed noise draws. It does not establish performance in a new room or on hardware.

Predicted-energy selection lowered the mean error at 224 of 332 test locations and increased it at 108. There were no exact ties. Across location/noise combinations it lowered 2,168 errors and increased 1,152. All three room-level means improved against hash selection, but the office result nearly tied spatial selection. The primary comparison is against hash, not a claim that this selector dominates every measurement strategy.

## What ran

- Full paper read: 13 pages, including references and appendices.
- Pinned source: `LuHaofan/NeWRF`, commit `78feb38471f766f17764a28e8518a05697944107`.
- Registered protocol and implementation before inference; immutable source/data/code hash inventory in `RUN_FREEZE.json`.
- Supplied coarse/fine checkpoint inference for 662 receiver locations: 330 pilot candidates and 332 disjoint test locations across three simulated rooms.
- Original model, encoder, sampler, ray generator and synthesizer math retained. Known ground-truth directions, original 0.1-degree direction noise and ten extra rays were used.
- 18,000 calibration records over three gains, four phases, two noise conditions, ten noise seeds, four pilot budgets, three selectors and two estimators, plus the raw reference.
- All 1,992,000 test squared errors, selection decisions and fitted coefficients independently reconstructed without importing the calibration implementation.
- Primary and all 1,800 secondary aggregates independently checked, including all 2,000 bootstrap draws.
- Fresh CPU inference from checkpoints reproduced all three prediction files byte for byte. This verifies inference, not retraining.

## What the result does not establish

The supplied checkpoints do not identify their training receiver IDs. The disjoint pilot/test split is new for calibration, but cannot prove the test locations were unseen during original model training. Evaluation uses provided ground-truth arrival directions rather than NeWRF's ray-searching procedure. A common synthetic gain/phase mismatch is different from unreliable per-measurement training phases. The scalar least-squares estimator is conventional; the bounded extension is a controlled comparison of measurement selection and a practical calibration review application.

The released defaults differ from parts of the paper: bedroom far distance remains 9 rather than the appendix's 15; office uses 384 coarse and 128 fine samples rather than doubling both 128-sample stages. The conference release contains 433 valid records rather than the paper's 443. These are released-checkpoint evaluations, not exact reproductions of the paper's reported benchmark.

## Preserved intake failure

The first restricted conversion rejected office receiver IDs because their stored dtype was floating point. Inspection confirmed all 1,907 IDs were finite, unique and exactly integral. Before inference, the amendment canonicalized those IDs to integers for splitting and hashing without altering rows or channels. The first converter and partial outputs remain private in `sources/intake-first-partial/`; `study/INTAKE_AMENDMENT.md` records the change. First predictions, calibration outputs and analysis are sealed separately and unchanged.

## Evidence

- `study/PROTOCOL.md`: prospective design and scope.
- `results/preflight-controls.json`: 28 analytical, source and split controls.
- `FIRST_RESULTS.json`: first prediction and calibration hashes.
- `results/verification.json`: independent record checks.
- `results/summary.json`: registered primary and complete secondary grid.
- `results/summary-verification.json`: independent aggregate/interval verification.
- `results/fresh-inference-verification.json`: exact fresh inference comparison.

Source: [NeWRF paper](https://proceedings.mlr.press/v235/lu24j.html), [original implementation](https://github.com/LuHaofan/NeWRF). Original implementation is MIT licensed, Haofan Lu, 2024. Paper PDFs and original pickle/checkpoint/CAD artifacts remain private; publication should retain source attribution and the source license.
