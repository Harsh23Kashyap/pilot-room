from pathlib import Path
import json,gzip
import numpy as np
ROOT=Path(__file__).resolve().parents[1];records=json.loads(gzip.decompress((ROOT/'results/first-calibration.json.gz').read_bytes()))['records'];primary=[];rooms=[];arrays=[]
for env in ['conference','bedroom','office']:
 pred=json.loads((ROOT/f'results/first-predictions/{env}.json').read_text());test=[r for r in pred['rows'] if r['partition']=='test'];truth=np.array([complex(*r['target']) for r in test]);energy=abs(truth)**2
 def select(name):return sorted([r for r in records if r['environment']==env and r['gain']==1 and r['phase']==90 and r['noisy'] and r['k']==8 and r['selector']==name and r['estimator']=='complex-LS'],key=lambda r:r['noise_seed'])
 a=select('predicted-energy');b=select('hash');z=select('spatial');assert len(a)==len(b)==len(z)==10;ae=np.array([r['error2'] for r in a]);be=np.array([r['error2'] for r in b]);ze=np.array([r['error2'] for r in z]);mean_a=ae.mean(0);mean_b=be.mean(0);arrays.append((mean_a,mean_b,energy));rooms.append({'environment':env,'test_locations':len(test),'guided_mean_nmse':float(ae.sum(1).mean()/energy.sum()),'hash_mean_nmse':float(be.sum(1).mean()/energy.sum()),'spatial_mean_nmse':float(ze.sum(1).mean()/energy.sum()),'guided_minus_hash_nmse':float((mean_a-mean_b).sum()/energy.sum()),'location_noise_error_lower':int((ae<be).sum()),'location_noise_error_higher':int((ae>be).sum()),'location_noise_error_tied':int((ae==be).sum()),'mean_location_error_lower':int((mean_a<mean_b).sum()),'mean_location_error_higher':int((mean_a>mean_b).sum())})
rng=np.random.default_rng(20261214);boot=np.zeros(2000)
for a,b,energy in arrays:
 ix=rng.integers(0,len(a),(2000,len(a)));boot+=(a-b)[ix].sum(1)/energy[ix].sum(1)/3
result={'primary':{'setting':'gain1,phase90degrees,noisy20dB,k8,complex-LS,predicted-energy-minus-hash','macro_nmse_difference':float(np.mean([r['guided_minus_hash_nmse'] for r in rooms])),'stratified_test_location_bootstrap_95pct':np.quantile(boot,[.025,.975]).tolist(),'rooms':rooms,'uncertainty':'Conditional on three released simulated rooms, fixed checkpoints and10fixed noise draws; no new-room/hardware/training uncertainty'},'secondary':[]}
groups={}
for r in records:
 key=tuple(r[k] for k in ['environment','gain','phase','noisy','selector','k','estimator']);groups.setdefault(key,[]).append(r['nmse'])
for key,values in groups.items():
 mean=float(np.mean(values));row=dict(zip(['environment','gain','phase','noisy','selector','k','estimator'],key));row.update(mean_nmse=mean,snr_of_mean_nmse_db=float(-10*np.log10(mean)),noise_draws=len(values));result['secondary'].append(row)
(ROOT/'results/summary.json').write_text(json.dumps(result,indent=2)+'\n');print('Primary and',len(groups),'secondary summaries saved')
