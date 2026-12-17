import sys
sys.path.insert(0,'work/broll/motion')
from render import *
target=Path('outputs/v2/配画')
ui=c.imread('work/v2/ui/U3-end.png')
assert ui.shape==(H,W,3)
field=c.GaussianBlur(c.resize(ui,(144,192)),(43,43),0)
field=c.resize(field,(W,H));field=c.convertScaleAbs(field,alpha=.53)
def picture(t):
 a=c.addWeighted(ui,1-ease(t/.14),field,ease(t/.14),0)
 im=get('森林*.png');hh,ww=im.shape[:2];merge=ease((t-.46)/.145);landing=ease((t-.686)/.21)
 if landing:a=c.addWeighted(a,1-landing,ui,landing,0)
 if t<.61:
  for j,(dx,dy) in enumerate([(-1,1),(1,1),(1,-1),(-1,-1)]):
   b=im[(dy+1)*hh//4:(dy+3)*hh//4,(dx+1)*ww//4:(dx+3)*ww//4]
   k=pop((t-[.045,.094,.14,.28][j])/.18)
   if k<.003:continue
   x=blend(580,720+dx*blend(354,334,merge),k)
   y=blend(755,862+dy*blend(209,188,merge),k)
   paste(a,b,x,y,max(2,668*k))
 else:
  w=round(blend(1336,320,landing)); h=round(w*hh/ww)
  # 同一比例缩小到缩略图，收起两侧，保持图中人物比例
  if h<320: h=320
  w=round(h*ww/hh)
  img=c.resize(im,(w,h),interpolation=c.INTER_AREA)
  dw=round(blend(w,320,ease((landing-.57)/.43)))
  img=img[:,(w-dw)//2:(w-dw)//2+dw]
  mask=np.zeros((h,dw),np.uint8)
  rad=round(40*landing)
  c.rectangle(mask,(rad,0),(dw-rad-1,h-1),255,-1)
  c.rectangle(mask,(0,rad),(dw-1,h-rad-1),255,-1)
  for x in (rad,dw-rad-1):
   for y in (rad,h-rad-1):c.circle(mask,(x,y),rad,255,-1,c.LINE_AA)
  paste(a,np.dstack([img,mask]),blend(720,580,landing),blend(862,755,landing))
 if .16<t<.675:
  word='设定图' if t<.29 else ('开场分镜' if t<.46 else '首帧参考图')
  paste(a,label(word,64,'#f9fbfc'),720,1420)
 return a
def writeclip(name,n,fn):
 p=sp.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1440x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','h264_videotoolbox','-b:v','20M','-movflags','+faststart',str(target/(name+'.mp4'))],stdin=sp.PIPE)
 snaps=[]
 for i in range(n):
  a=fn(i/(n-1))
  if i in [0,n//4,n//2,round(n*.8),n-1]:snaps.append(c.resize(a,(225,300),interpolation=3))
  p.stdin.write(a.tobytes())
 p.stdin.close();assert p.wait()==0
 c.imwrite('work/v2/'+name+'.jpg',np.hstack(snaps))
writeclip('拼图入框',138,picture)
for j in range(2):
 writeclip('反例'+str(j+1),58,lambda u:movie('slop',j*.5+u*.499,1,None))
