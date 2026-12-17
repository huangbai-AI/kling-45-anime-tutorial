import numpy as np,sherpa_onnx,soundfile as sf,scipy.signal as sig,sys,json
from pathlib import Path
model=sherpa_onnx.OfflineRecognizer.from_sense_voice(model="model.int8.onnx",tokens="tokens.txt",use_itn=False,num_threads=3,language='zh')
for f in sys.argv[1:]:
 y,r=sf.read(f); y=y if y.ndim==1 else y.mean(axis=1)
 x=sig.resample_poly(y,16000,r)
 s=model.create_stream()
 s.accept_waveform(16000,x.astype('float32'))
 model.decode_stream(s)
 print(f,len(y)/r,s.result.text)
 pairs=[(round(t,3),token) for t,token in zip(s.result.timestamps,s.result.tokens)]
 print(' '.join(f'{t:.2f}{w}' for t,w in pairs))
 json.dump(pairs,open(f+'.json','w'),ensure_ascii=False)
 z=10*np.log10(1e-12+(x[:len(x)//80*80].reshape(-1,80)**2).mean(1))
 thr=np.percentile(z,85)-29
 v=np.flatnonzero(z<=thr)
 print('RMS%, peak, rms',np.round(np.percentile(z,[10,30,50,85,99])), round(20*np.log10(abs(y).max()),1), round(10*np.log10((y*y).mean()),1))
 print('Gaps:',' '.join('%.3f-%.3f'%(g[0]/200,(g[-1]+1)/200) for g in np.split(v,np.flatnonzero(np.diff(v)>1)+1) if len(g)>13))
