import torch
from torch import nn
from utils import sample_and_prepare_batches
from pipelines import pipeline_single_freq_batch

@torch.no_grad()
def pipeline_eval(
    cfg,
    fc: torch.Tensor, 
    model: nn.Module,
    fine_model: nn.Module,
    rays_o: torch.Tensor,
    rays_d: torch.Tensor,
    encode,
    encode_viewdirs,
    synthesizer,
):
    model.eval()
    fine_model.eval()
    n_rays_lst = [rays_d.shape[0]]
    # Sampling configurations
    kwargs_sample_stratified = {
        'n_samples': cfg.sampling.n_samples,
        'perturb': cfg.sampling.perturb,
        'inverse_depth': cfg.sampling.inverse_depth
    }
    
    kwargs_sample_hierarchical = {
        "perturb": cfg.sampling.perturb_hierarchical,
        "n_new_samples": cfg.sampling.n_samples_hierarchical
    }
    
    (
        batches, 
        batches_viewdirs, 
        query_points, 
        z_vals_stratified
    )= sample_and_prepare_batches(rays_o, rays_d, cfg.sampling.near, cfg.sampling.far,
                                sampling_method="Stratified",
                                encoding_fn=encode,
                                viewdirs_encoding_fn=encode_viewdirs,
                                chunksize=cfg.training.chunksize,
                                kwargs=kwargs_sample_stratified)
    # Train coarse model
    syn_cfr, depth, amp, weights_coarse = pipeline_single_freq_batch(model,
                                fc,
                                batches,
                                batches_viewdirs,
                                query_points,
                                z_vals_stratified,
                                synthesizer,
                                n_rays_lst)
    
    # Sampling the rays with hierachical sampling
    kwargs_sample_hierarchical["z_vals"] = z_vals_stratified
    kwargs_sample_hierarchical["weights"] = weights_coarse

    # Create samples based on weights for fine model    
    (
        batches_fine,
        batches_viewdirs_fine,
        query_points_fine,
        z_vals_combined
    ) = sample_and_prepare_batches(rays_o, rays_d, cfg.sampling.near, cfg.sampling.far,
                                sampling_method="Hierarchical",
                                encoding_fn=encode,
                                viewdirs_encoding_fn=encode_viewdirs,
                                chunksize=cfg.training.chunksize,
                                kwargs=kwargs_sample_hierarchical)
    
    # Train coarse model
    syn_cfr_fine, depth_fine, amp_fine, weights_fine = pipeline_single_freq_batch(fine_model,
                                fc,
                                batches_fine,
                                batches_viewdirs_fine,
                                query_points_fine,
                                z_vals_combined,
                                synthesizer,
                                n_rays_lst)
    
    return syn_cfr, syn_cfr_fine

