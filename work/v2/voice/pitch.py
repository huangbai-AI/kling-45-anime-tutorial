import numpy as np,parselmouth as pm,sys
for f in sys.argv[1:]:
 y=pm.Sound(f)
 if '口播.wav' in f and 'outputs' not in f: y=y.extract_part(40,84)
 p=y.to_pitch(time_step=.01,pitch_floor=78,pitch_ceiling=320)
 freq=p.selected_array['frequency']; x=freq[freq>0]
 print(f,y.duration,np.round(np.percentile(x,[10,25,50,75,90])),np.round((x>200).mean(),3))
