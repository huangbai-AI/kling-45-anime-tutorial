import subprocess as sp,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageStat,ImageChops
timings=json.load(open('times.json'))
report={}
for name,info in timings.items():
 path=Path('../../../outputs/v2/ui')/(name+'.mp4')
 probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']
 assert len(probe)==1
 s=probe[0]
 assert s['codec_name']=='h264' and s['width']==1440 and s['height']==1920 and s['r_frame_rate']=='30/1' and int(s['nb_frames'])==info['frames']
 report[name]={k:s[k] for k in ('width','height','r_frame_rate','duration','nb_frames')}
 tests=sorted(set([0,info['frames']-1]+[round(x*30) for x,y in info['marks']]))
 pic=Image.new("RGB",(216*len(tests),288))
 source=sp.Popen(['ffmpeg','-v','error','-i',str(path),'-vf',"select='"+'+'.join('eq(n,%s)'%x for x in tests)+"',scale=216:288",'-fps_mode','vfr','-f','rawvideo','-pix_fmt','rgb24','pipe:1'],stdout=sp.PIPE)
 for i,n in enumerate(tests):
  im=Image.frombytes("RGB",(216,288),source.stdout.read(216*288*3))
  assert ImageStat.Stat(im.convert('L')).stddev[0]>10
  if i==len(tests)-1:
   orig=Image.open(name+'-end.png').convert('RGB').resize(im.size)
   diff=sum(ImageStat.Stat(ImageChops.difference(im,orig)).mean)/3
   report[name]['lastFrameMeanDelta']=round(diff,3)
   assert diff<6
  pic.paste(im,(216*i,0))
 assert source.wait()==0
 pic.save(name+'-check.png')
json.dump(report,open("验证.json","w"),ensure_ascii=False,indent=2)
print(report)
