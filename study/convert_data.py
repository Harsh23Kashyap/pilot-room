"""One-time restricted conversion of pinned numeric pandas artifacts to nonobject NPZ."""
from pathlib import Path
import pickle,importlib,hashlib,json
import numpy as np,pandas as pd,torch
ROOT=Path(__file__).resolve().parents[1]
ALLOWED={('pandas.core.frame','DataFrame'),('pandas.core.internals.managers','BlockManager'),('pandas._libs.internals','_unpickle_block'),('numpy.core.numeric','_frombuffer'),('numpy','dtype'),('builtins','slice'),('numpy.core.multiarray','_reconstruct'),('numpy','ndarray'),('pandas.core.indexes.base','_new_Index'),('pandas.core.indexes.base','Index'),('pandas.core.indexes.numeric','Int64Index')}
class NumericArtifactReader(pickle.Unpickler):
 def find_class(self,module,name):
  if(module,name)not in ALLOWED:raise pickle.UnpicklingError(f'Unapproved global {module}.{name}')
  if(module,name)==('pandas.core.indexes.numeric','Int64Index'):return pd.Index
  return getattr(importlib.import_module(module),name)
if __name__=='__main__':
 if (ROOT/'data/manifest.json').exists():raise SystemExit('Refusing overwrite')
 metadata={}
 for env in ['conference','bedroom','office']:
  source=ROOT/f'sources/NeWRF/data/dataset_{env}_ch1_rt_image_fc.pkl'
  with source.open('rb') as f:df=NumericArtifactReader(f).load()
  df=df.dropna();assert set(df['TxID'])=={1};ids=df['RxID'].to_numpy();assert np.isfinite(ids).all() and np.equal(ids,np.floor(ids)).all() and len(ids)==len(set(ids.tolist()));ids=ids.astype(np.int64)
  pos=np.stack(df['RxPos']);freq=np.unique(df['Frequency'].to_numpy());assert len(freq)==1
  values=[np.asarray(a).ravel() for a in df['CSI']];assert all(len(v)==1 for v in values);cfr=np.array([v[0] for v in values],dtype=np.complex128)
  last=[np.asarray(a).T for a in df['LastXPts']];assert all(a.ndim==2 and a.shape[1]==3 and len(a)>0 for a in last)
  offsets=np.cumsum([0]+[len(a) for a in last]);pts=np.concatenate(last);assert np.isfinite(pos).all() and np.isfinite(cfr).all() and np.isfinite(pts).all()
  tail=ids[-int(len(ids)*.2):];ordered=sorted(tail.tolist(),key=lambda i:(hashlib.sha256(f'{env}:{i}'.encode()).hexdigest(),i));pool=np.array(ordered[:len(ordered)//2]);test=np.array(ordered[len(ordered)//2:]);assert len(pool)>=16 and not set(pool)&set(test)
  target=ROOT/f'data/{env}.npz';np.savez_compressed(target,ids=ids,positions=pos,cfr=cfr,last_points=pts,offsets=offsets,frequency=freq,pool=pool,test=test)
  cp=ROOT/f'sources/NeWRF/ckpt/{env}_ckpt.pt';ckpt=torch.load(cp,map_location='cpu',weights_only=True);assert {'coarse_model_state_dict','fine_model_state_dict'}<=set(ckpt)
  np.savez_compressed(ROOT/f'data/{env}-weights.npz',**{group+'__'+key:value.detach().cpu().numpy() for group in ['coarse_model_state_dict','fine_model_state_dict'] for key,value in ckpt[group].items()})
  metadata[env]={'rows':len(ids),'pool':len(pool),'test':len(test),'tail':len(tail),'frequency':float(freq[0]),'original_pickle_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'checkpoint_sha256':hashlib.sha256(cp.read_bytes()).hexdigest(),'safe_numeric_npz_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'checkpoint_keys':list(ckpt),'source_index_compatibility':'LegacyInt64Index mapped to numeric pandasIndex'}
  print(env,{k:v for k,v in metadata[env].items() if 'sha256'not in k},flush=True)
 (ROOT/'data/manifest.json').write_text(json.dumps(metadata,indent=2)+'\n')
