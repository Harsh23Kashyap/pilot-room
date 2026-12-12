from pathlib import Path
import os,sys,hashlib,json
import numpy as np,torch
ROOT=Path(__file__).resolve().parents[1];os.environ.setdefault('MPLBACKEND','Agg');os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'sources/mplconfig'))
sys.path.insert(0,str(ROOT/'vendor'))
from models import NeWRF
from encoders import PositionalEncoder
from synthesizers import Synthesizer
from ray_gen import RayGenerator
from eval_component import pipeline_eval
from omegaconf import OmegaConf
torch.set_num_threads(1);torch.use_deterministic_algorithms(True)
ENVS=['conference','bedroom','office']
def setup(env):
 cfg=OmegaConf.load(ROOT/'vendor/default.yaml')
 if env=='office':cfg.sampling.n_samples=384;cfg.sampling.n_samples_hierarchical=128;cfg.sampling.far=24
 encoder=PositionalEncoder(3,10,log_space=True);view=PositionalEncoder(3,4,log_space=True);kw={'d_input':encoder.d_output,'n_layers':6,'d_filter':128,'skip':(4,),'d_viewdirs':view.d_output};coarse=NeWRF(**kw);fine=NeWRF(**kw);weights=np.load(ROOT/f'data/{env}-weights.npz',allow_pickle=False)
 for model,group in [(coarse,'coarse_model_state_dict'),(fine,'fine_model_state_dict')]:
  model.load_state_dict({k.split('__',1)[1]:torch.from_numpy(weights[k]) for k in weights.files if k.startswith(group+'__')});model.eval()
 return cfg,coarse,fine,encoder,view,Synthesizer()

def predict(env):
 d=np.load(ROOT/f'data/{env}.npz',allow_pickle=False);cfg,model,fine,encode,view,syn=setup(env);wanted=set(d['pool'].tolist()+d['test'].tolist());rows=[]
 for i,rid in enumerate(d['ids']):
  if rid not in wanted:continue
  seed=int.from_bytes(hashlib.sha256(f'{env}:{int(rid)}:pilot-room-v1'.encode()).digest()[:4],'little')%(2**31);torch.manual_seed(seed);np.random.seed(seed)
  pos=d['positions'][i];pts=d['last_points'][d['offsets'][i]:d['offsets'][i+1]];dirs=pts-pos;dirs=dirs/np.linalg.norm(dirs,axis=1)[:,None].astype(np.float32)
  raygen=RayGenerator(torch.tensor(pos,dtype=torch.float32),cfg,torch.device('cpu'),torch.tensor(dirs,dtype=torch.float32));rays_o,rays_d=raygen.get_rays()
  with torch.no_grad():a,b=pipeline_eval(cfg,torch.tensor(d['frequency'][0],dtype=torch.float32),model,fine,rays_o,rays_d,encode,view,syn)
  target=np.complex64(d['cfr'][i]);assert a.numel()==b.numel()==1 and torch.isfinite(a).all() and torch.isfinite(b).all();rows.append({'id':int(rid),'partition':'pool' if rid in d['pool'] else 'test','position':pos.tolist(),'seed':seed,'coarse':[float(a.real.item()),float(a.imag.item())],'fine':[float(b.real.item()),float(b.imag.item())],'target':[float(target.real),float(target.imag)],'known_directions':dirs.tolist(),'cast_directions':rays_d.tolist()})
  if len(rows)%25==0:print(env,len(rows),'receiver predictions complete',flush=True)
 return {'environment':env,'rows':rows,'source_settings':{'far':float(cfg.sampling.far),'coarse':int(cfg.sampling.n_samples),'fine':int(cfg.sampling.n_samples_hierarchical),'known_doa':True,'doa_noise_degrees':.1,'extra_rays':10,'ground_truth_directions_not_ray_search':True},'pool_order':d['pool'].tolist(),'test_order':d['test'].tolist()}
if __name__=='__main__':
 out=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'results/first-predictions'
 if out.exists():raise SystemExit('Refusing overwrite')
 out.mkdir(parents=True)
 for env in ENVS:
  r=predict(env);(out/f'{env}.json').write_text(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n');print(env,'complete',flush=True)
