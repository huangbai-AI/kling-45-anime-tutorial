import json, numpy as np, soundfile as sf, scipy.signal as sg, pyloudnorm as loud, parselmouth as pm, re
from pathlib import Path
R=48000
m=loud.Meter(R)
dst=Path('clips');dst.mkdir(exist_ok=True)
source=json.load(open('source.json'))
sub=[None]+[x.split('|') for x in Path('split.txt').read_text().splitlines()]
edits=json.load(open('edit.json'))
marks=[]; sections=[]; details=[];clock=0
for k in sorted(edits,key=int):
 i=int(k); file,start,stop,words,cuts,tail=edits[k]
 file='real007.wav' if file=='real' else file+'/raw.wav'
 y,r=sf.read(file); y=sg.resample_poly(y,R,r)
 if stop==0:stop=len(y)/R
 assert stop<=len(y)/R+.005 and len(words)+1==len(sub[i]),str((i,words,sub[i]))
 def pos(t):
  return round((t-start-sum(max(0,min(v,t)-u) for u,v in cuts))*60)
 xs=[]
 for a,b in zip([start]+[v for u,v in cuts],[u for u,v in cuts]+[stop]):
  assert a<b
  x=y[round(a*R):round(b*R)].copy()
  n=min(len(x)//2,round(.005*R));x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n)
  xs.append(x)
 x=np.concatenate(xs)
 frames=int(np.ceil((len(x)+tail*R)/800))
 x=np.pad(x,(0,800*frames-len(x)))
 gain=-19.6-m.integrated_loudness(x)
 x*=10**(gain/20)
 ceiling=10**(-1/20);knee=10**(-2.5/20)
 peak=np.maximum(np.abs(x)-knee,0)
 x=np.sign(x)*(np.minimum(abs(x),knee)+(ceiling-knee)*np.tanh(peak/(ceiling-knee)))
 path=dst/f'{i:02}.wav'
 sf.write(path,x,R,subtype='PCM_24')
 F0=pm.Sound(x,sampling_frequency=R).to_pitch(time_step=.01,pitch_floor=78,pitch_ceiling=320).selected_array['frequency']
 vals=np.round(np.percentile(F0[F0>0],[10,50,90])).astype(int).tolist()
 details.append(dict(id=i,file=str(path),source=file,frames=frames,duration=frames/60,lufs=round(m.integrated_loudness(x),1),peak=round(20*np.log10(np.max(abs(x))),1),hz=vals))
 print(i,frames,round(frames/60,3),details[-1]['lufs'],details[-1]['peak'],vals)
 sections.append(dict(start=clock/60,text=source[i],end=(clock+frames)/60))
 pts=[0]+list(map(pos,words))+[frames]
 for j,text in enumerate(sub[i]):
  assert pts[j+1]>pts[j]
  marks.append(dict(start=(clock+pts[j])/60,text=text,end=(clock+pts[j+1])/60))
 clock+=frames
if len(edits)==19:
 assert len(marks)==60
 norm=lambda s:re.sub('[^a-zA-Z0-9一-龥]','',s)
 assert norm(''.join(source[1:]))==norm(''.join(q['text'] for q in marks))
 for name,group in [('subs',marks),('sections',sections),('levels',details)]:
  json.dump(group,open(name+'.json','w'),ensure_ascii=False,indent=2)
 print('共',clock,'帧',clock/60,'秒')
