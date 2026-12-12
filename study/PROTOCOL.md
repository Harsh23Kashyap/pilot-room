# Prospective protocol: Pilot Room

Registered before checkpoint prediction, calibration fitting or test-error inspection. Source:Lu et al., NeWRF, ICML2024,PMLR235:33147–33159, https://proceedings.mlr.press/v235/lu24j.html . Full13page/783line manuscript read including appendices/references. Source pin78feb38471f766f17764a28e8518a05697944107,MIT. Relevant inference modules and ray-search implementation read; no training or hardware experiment is planned.

## Question and claim boundary

Can selecting a small number of calibration pilots by predicted channel energy improve a single-complex-gain calibration of released NeWRF predictions over hash-selected or spatially spread pilots? Keep the original predictor and checkpoints unchanged. This is an engineering calibration study, not a novel calibration estimator or a solution to the paper's phase-unreliable-training problem. Calibration can worsen predictions if model error is not a common complex gain; retain negative results.

Use the repository's three simulated room datasets and named coarse/fine checkpoint pairs. The experiment conditions on provided ground-truth directions of arrival (DoA), corresponding to the paper's known-DoA evaluation, not its ray-searched unknown-DoA result. No claim of survey operation without DoA, new physical measurements, MATLAB simulation rerun, new network training or independent verification of checkpoint training provenance. The released checkpoints do not encode which locations trained them. The code-defined tail split is an evaluation contract here, not proof that these points were unseen during original training.

## Artifact handling and fixed data split

Keep original source, binary checkpoints and pickle files private local sources. Record hashes. Inspect pickle globals first, then use a restricted whitelist converter for pandas/numpy numeric reconstruction; refuse all other globals. Map the legacy pandas Int64Index reference to the current numeric Index only, assert resulting ID type and numeric arrays. No general pickle loader or untrusted torch object loading: checkpoint metadata/state tensors loaded with weights_only=True,map_location=cpu. Publish numeric data/derived outputs with attribution; do not redistribute room CAD/figures/PDF.

For each environment conference,bedroom,office, apply the released loader's dropna and ordered unique receiver IDs. Select the last floor(0.2*N) IDs as the code-defined evaluation tail. Sort those IDs by SHA256(environment:receiverID), with ID tie break. The first floor(tail/2) form the calibration candidate pool, and all remaining IDs form the disjoint test set. No test location is used for pilot selection or scalar fitting. No predicted/true channel values influence this split. Canonicalize finite, exactly integral numeric receiver IDs to int64, reject nonintegral IDs, and hash decimal-integer ID strings (see pre-inference intake amendment). Each receiver must have exactly one transmitter1 entry and a scalar center-frequency channel; otherwise stop and report a protocol amendment before scoring. No input sanitization based on prediction errors.

## Source-model inference

CPU,single thread,PyTorch2.2.2,numpy1.26.4. Preserve source class/function bodies for models/encoders/samplers/ray generation/synthesis/chunk preparation/pipeline and eval.pipeline_eval. Own packaging avoids invoking original CLI and unsafe loaders. Safely load the provided state dicts and initialize matching source models without loading optimizer state. Do not alter source math (including its first-element exclusive-product convention).

Use released config/default.yaml and the eval.py office overrides: officefar24,coarse384,fine128; conferencefar9,coarse128,fine128; bedroomfar9,coarse128,fine128. The paper says bedroomfar15 and different office sampling; use released evaluation code here and disclose this artifact/paper mismatch. Default DoA noise0.1degrees,10extra rays,perturbed stratified/hierarchical sampling remain unchanged. One deterministic sampling realization per receiver, seeded by SHA256(environment:receiverID:pilot-room-v1) mod2^31. No inference resampling/tuning after outcomes. Save coarse/fine complex predictions, exact source target,position,source DoA/ray count and seed for every calibration/test receiver. The fine prediction is the fixed predictor for all calibration comparisons.

## Pilot selectors and estimators

Fixed pilot budgets k=1,4,8,16. Select only from calibration pool:
- hash: first k IDs in frozen hash order.
- predicted-energy: k largest absolute fine predictions, ID tie break; uses model outputs, not target amplitudes.
- spatial: begin with first hash-ordered pool ID, then greedily maximize nearest Euclidean distance to already selected pilot positions, ID tie break. No channel target used.

Use the same k receiver measurements for both estimators:
- phase-only: alpha=exp(j*arg(sum(conj(prediction)*observed_pilot))). If cross sum=0,alpha=1.
- complex-LS: alpha=sum(conj(prediction)*observed_pilot)/sum(abs(prediction)^2). If denominator<=1e-30,stop/report failure rather than tune threshold.
Raw prediction is an uncalibrated zero-pilot reference. Spatial selection and hash selection are substantive equal-pilot controls. No oracle using test labels is a candidate.

## Registered stress settings

Synthetic common gain g in0.5,1,2 and phase in0,30,90,180degrees, full Cartesian. Target channel at any location is g*exp(j*phase)*original simulated channel. These are authored stress transformations, not measured receiver impairments. Include clean pilots and noisy pilots with expected20dB SNR. For each environment/stress/noise-seed0..9, generate independent circular complex Gaussian noise for the entire calibration pool, with per-real-component std=sqrt(mean(abs(transformed_pool_target)^2)/100/2); use deterministic SHA256(environment:gain:phase:seed) RNG. Reuse a location's noise across selectors/budgets/estimators. Test targets remain noiseless transformed simulated values. True channels used to generate stress/noise are not available to pilot selectors. No claim of benefit under spatially varying, time-varying or training-phase errors.

## Endpoints and uncertainty

Primary: noisy20dB,gain1,phase90degrees,k8,complex-LS,predicted-energy minus hash, mean of the three per-room test NMSE values, averaged across the10fixed noise seeds. Negative is better. Report every room separately, fixes/losses in per-receiver squared error, and calibration factor. Primary stratified test-location bootstrap95%CI:2000draws,seed20261214,resample test locations with replacement within each room; retain all10noise-seed outcomes per location; recompute room SSE/targetenergy and then mean three room ratios. Conditional on these three fixed rooms/checkpoints/noise draws; not hardware, new-room or training uncertainty. Do not treat repeated noise draws as independent physical environments.

Secondary: phase-only/complex-LS vs raw,allpilotbudgets/selectors/gain/phase/clean/noisysettings,per-room NMSE/SNR. Report pilot count as cost,not wallclock or financialcost. No multiple-comparison discovery claim. Uniform clean gain1phase0 is the nominal-source control; correction may harm it. Analytical scalar-recovery, phase-only unit-modulus,selector target-independence and disjointness checks must pass before full inference. Freeze data/runner/source/checkpoints before scoring. Preserve first outputs/failures and deviations.

Independent numpy checks recompute estimators,selectors,allmetrics and the primary interval from saved complex predictions/noise. A fresh checkpoint-based inference replay must match saved outputs within declared numerical tolerance1e-6relative/1e-9absolute and preserve receiver identities; exact local equality may be reported only if observed. No full training reproduction. Browser projection must match all published recorded cases.

## Application

Pilot Room will let a reader choose room,pilot budget,selector,stress and estimator, inspect spatial pilot/test placement and complex-plane predictions, compare error and pilot cost, and export an evidence review. Short findings first,details on demand. Known-DoA simulation and checkpoint provenance limits stay visible. No emails or Gmail use.

Packaging clarification before scoring: safe NPZ files contain exact numeric source model state tensors derived with weights_only loading. Inference loads these tensors instead of reopening pickled checkpoint metadata; source network math is unchanged. Source targets are cast to complex64 as DatasetLoader.get_cfr does. The original hashes remain in the manifest. Stress RNG key uses decimal float gain strings0.5/1.0/2.0 and integer phase strings, followed by the fixed noise seed, matching the frozen runner.
