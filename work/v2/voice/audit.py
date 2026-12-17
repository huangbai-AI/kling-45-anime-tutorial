import json,numpy as np,parselmouth as pm, soundfile as sf,pathlib
from pathlib import Path
import re
clips=sorted(Path('clips').glob('*.wav'))
marks=json.load(open('subs.json'))
lines=json.load(open('sections.json'))
times=json.load(open('levels.json'))
assert all(x['end']==y['start'] for x,y in zip(marks,marks[1:]))
assert all(t['start'] in [m['start'] for m in marks] for t in lines)
assert all(sf.info(f).frames==t['frames']*800 for f,t in zip(clips,times))
def measure(x,r):
 pitch=pm.Sound(x,sampling_frequency=r).to_pitch(time_step=.01,pitch_floor=78,pitch_ceiling=320).selected_array['frequency']
 v=pitch[pitch>0]; print(round(len(x)/r,3),np.round(np.percentile(v,[10,50,90])),round((v>200).mean()*100,1)); return v
new=np.concatenate([sf.read(f)[0] for f in clips])
print('新版'); measure(new,48000);print('旧版'); measure(*sf.read('../../../outputs/黄白口播.wav'))
