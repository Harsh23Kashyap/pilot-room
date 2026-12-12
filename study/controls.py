from pathlib import Path
import sys,json,hashlib
import numpy as np,torch
from calibration import select,estimate
from inference import Synthesizer,ROOT
# Check original vendored module bytes, and exact eval component function body.
source=ROOT/'sources/NeWRF'
for name in ['models.py','encoders.py','samplers.py','synthesizers.py','ray_gen.py','utils.py','pipelines.py','config/default.yaml']:
 target=ROOT/'vendor'/('default.yaml' if name.startswith('config/') else name);assert target.read_bytes()==(source/name).read_bytes(),name
s=(source/'eval.py').read_text();start=s.index('@torch.no_grad()');end=s.index('\n\n\n\n# %%',start);assert s[start:end] in (ROOT/'vendor/eval_component.py').read_text()
rng=np.random.default_rng(17);p=rng.normal(size=20)+1j*rng.normal(size=20);checks=0
for gain in [.5,1,2]:
 for phase in [0,30,90,180]:
  a=gain*np.exp(1j*np.deg2rad(phase));assert abs(estimate(p,a*p,'complex-LS')-a)<1e-12;assert abs(abs(estimate(p,a*p,'phase-only'))-1)<1e-12;checks+=1
rows=[{'id':i,'position':[float(i),0.,0.]} for i in range(20)];order=list(reversed(range(20)))
for k in [1,4,8,16]:
 for method in ['hash','predicted-energy','spatial']:
  ix=select(rows,order,p,k,method);assert len(ix)==len(set(ix))==k;assert ix==select(rows,order,p.copy(),k,method);checks+=1
# Independent numpy evaluation of the source synthesizer's explicit conventions.
raw=rng.normal(size=(3,8,3));z=np.tile(np.linspace(.01,3,8),(3,1));z[:,0]=1e-10;fc=2.412;dt=np.concatenate([np.diff(z,axis=1),np.full((3,1),1e-10)],axis=1);alpha=1-np.exp(-np.maximum(raw[:,:,-1],0)*dt);weights=np.empty_like(alpha);coeff=np.empty(alpha.shape,complex)
for r in range(3):
 for j in range(8):
  weights[r,j]=0 if j==0 else alpha[r,j]*np.prod((1-alpha[r,:j])+1e-10)
  coeff[r,j]=0 if j==0 else alpha[r,j]*np.prod((1-alpha[r,:j])*np.exp(-1j*2*np.pi*fc*1e9/299792458*dt[r,:j])+1e-10)
expected=((np.tanh(raw[:,:,0])+1j*np.tanh(raw[:,:,1]))*(299792458/(z*fc*1e9*4*np.pi))*coeff).sum(1)
actual=Synthesizer().synthesize(torch.tensor(raw),torch.tensor(z),torch.tensor(fc,dtype=torch.float64),[1,2]);np.testing.assert_allclose(actual[0].numpy(),[expected[0],expected[1:].sum()],rtol=1e-10,atol=1e-12);np.testing.assert_allclose(actual[3].numpy(),weights,rtol=1e-10,atol=1e-12);checks+=1
for env in ['conference','bedroom','office']:
 d=np.load(ROOT/f'data/{env}.npz',allow_pickle=False);assert not set(d['pool'])&set(d['test']);assert set(d['pool'])|set(d['test'])==set(d['ids'][-int(len(d['ids'])*.2):]);checks+=1
(ROOT/'results').mkdir(exist_ok=True);(ROOT/'results/preflight-controls.json').write_text(json.dumps({'passed':True,'analytical_checks':checks,'source_bodies_exact':True,'numpy_synthesizer_matches':True,'no_checkpoint_predictions_scored':True},indent=2)+'\n');print('All',checks,'analytical,source and split controls pass')
