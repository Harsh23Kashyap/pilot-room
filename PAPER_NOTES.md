# NeWRF reading notes

Haofan Lu, Christopher Vattheuer, Baharan Mirzasoleiman and Omid Abari. *NeWRF: A Deep Learning Framework for Wireless Radiation Field Reconstruction and Channel Prediction*. ICML 2024, PMLR 235:33147–33159.

Read all 13 pages of the proceedings PDF, including references and appendices, from a complete 783-line layout extraction. The author-hosted PDF was byte-identical to the proceedings copy. Source and extraction remain private in `sources/`.

NeWRF represents a wireless radiation field using neural networks, directions and positional encoding, with ray-based sampling and a complex-valued signal synthesis step. Coarse and fine networks support hierarchical sampling. Ground-truth direction evaluation and inferred ray-searching directions are distinct settings. A channel prediction claim must specify which was used.

The public artifact supplies simulated room channels and checkpoints. The evaluation script preserves stochastic direction perturbation and extra rays. The present study fixes a receiver-specific seed and uses CPU inference, retaining the source's exclusive cumulative-product convention, including its first zero entry. An independent NumPy calculation checks the synthesizer without silently substituting a more familiar convention.

Calibration motivates a bounded extension: under a common synthetic gain/phase offset, which supplied locations should become measurement pilots? Predicted magnitude is available before collecting their true calibration measurements, so it can rank candidate locations without accessing their target magnitudes. Hash and spatial spread provide explicit controls. Conventional complex least squares and phase-only fitting distinguish selector choices from estimator choices.

Important boundaries: no training-ID manifest, no unseen-training-point guarantee; no physical collection; no training-phase correction; no rerun of MATLAB or ray searching; no exact recreation of the published cohort/settings. A scalar offset cannot represent location-dependent drift or multipath changes. New rooms, real hardware, uncertain arrival directions and correlated measurement errors are follow-up hypotheses, not results here.

Relevant source read completely: README, license, models, encoders, loaders, synthesizers, evaluation, pipeline, samplers, ray generation, utilities, ray-searching and numeric conversion scripts, and default configuration. This is not a claim to have audited the entire training implementation or executed it. Original unsafe pickle loading was replaced at intake with a restricted conversion; numerical model components were retained under their MIT license.
