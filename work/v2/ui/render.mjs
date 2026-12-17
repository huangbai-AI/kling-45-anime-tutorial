import {createCanvas,Path2D,GlobalFonts,loadImage} from '../../ui/node_modules/@napi-rs/canvas/index.js'
import fs from 'node:fs'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const ping=fs.globSync('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*.asset/AssetData/PingFang.ttc')[0]
if(ping)GlobalFonts.registerFromPath(ping)
const WIDTH=1440,HEIGHT=1920,canvas=createCanvas(WIDTH,HEIGHT),c=canvas.getContext('2d')
const [,,name='U3',sec,mode='stills']=process.argv
const times=JSON.parse(fs.readFileSync('times.json'))[name]
const length=Number(sec)||times.frames/30,frames=Math.round(length*30),ss=4
const clamp=v=>Math.max(0,Math.min(1,v)),ease=v=>{v=clamp(v);return v*v*(3-2*v)},ramp=(t,a,b)=>ease((t-a)/(b-a)),lerp=(a,b,k)=>a+(b-a)*k
const layer=(a,fn)=>{if(a<=0)return;c.save();c.globalAlpha*=clamp(a);fn();c.restore()}
function rect(x,y,w,h,r,fill,stroke,lw=1){c.beginPath();c.roundRect(x,y,w,h,r);if(fill){c.fillStyle=fill;c.fill()}if(stroke){c.strokeStyle=stroke;c.lineWidth=lw;c.stroke()}}
const green='#93ff99'
function pointer(x,y,t,taps,opacity=1){
 layer(opacity,()=>{
 let scale=1
 for(const tap of taps){let dt=(t-tap)*length
 if(dt>-.08&&dt<.16)scale-=.17*(dt<0?ease((dt+.08)/.08):1-ease(dt/.16))
 if(dt>=0&&dt<.36)layer(1-dt/.36,()=>{let r=5+17*(1-(1-dt/.36)**3);rect(x-r,y-r,r*2,r*2,r,'#8afd7a30',green,1.3)})}
 c.translate(x,y);c.scale(scale*.85,scale*.85);c.rotate(-.14)
 const p=new Path2D('M0 0 L1 22 L6.2 17 L10 26 L15 23.7 L11 15 L18 15 Z')
 c.shadowColor='#000a';c.shadowBlur=10;c.shadowOffsetY=5;c.lineWidth=1.6;c.strokeStyle='#101215';c.stroke(p);c.shadowColor='#0000';c.fillStyle='white';c.fill(p)
 })
}
function pace(t){
 if(!times?.marks?.length)return t
 let a=0,b=0
 for(const [seconds,q] of [...times.marks,[times.frames/30,1]]){
  const v=seconds*30/times.frames
  if(t<=v)return lerp(b,q,(t-a)/(v-a))
  a=v;b=q
 }
 return 1
}
const pool={},srcs={U1:['home40','menu40','highlight45','home45sec'],U2:['resClosed','res1080','res480'],U3:['home45sec','first'],U4:['type1','type2','type3','type4','type5','type6','type7','type8','type9','reference']}
for(const f of srcs[name])pool[f]=await loadImage(f+'.png')
const states=JSON.parse(fs.readFileSync('states.json'))
// All official imagery is in one desktop CSS coordinate system. Never resize individual UI elements.
let camera
function view(x,y,s){
 camera={x,y,s}
 c.translate(720,960);c.scale(s,s);c.translate(-x,-y)
}
function page(id,opacity=1){
 layer(opacity,()=>{
 const [x,y]=id.startsWith('res')?[730,110]:id.startsWith('type')?[400,110]:[320,80]
 const im=pool[id]
 const {x:cx,y:cy,s}=camera,r=720/s,h=960/s
 if(cx-r<x||cy-h<y||cx+r>x+im.width/5.5||cy+h>y+im.height/5.5)throw Error(JSON.stringify([id,camera]))
 c.drawImage(im,(cx-r-x)*5.5,(cy-h-y)*5.5,11*r,11*h,cx-r,cy-h,2*r,2*h)
 })
}
function mask(x,y,w,h,r,a){
 layer(a,()=>{
 c.beginPath();c.rect(0,0,1920,940);c.roundRect(x,y,w,h,r);c.fillStyle='#02040665';c.fill('evenodd')
 rect(x,y,w,h,r,null,'#acffb5c8',1.1)
 })
}
function U3(t){
 const k=ramp(t,.08,.425),j=ramp(t,.562,.828),z=ramp(t,.64,.92)
 view(lerp(lerp(678,595,k),571,j),lerp(lerp(365,342,k),338,j),4.39+.29*k+.32*z)
 page('home45sec')
 layer(ramp(t,.743,.8),()=>{rect(510.5,264.5,65,65,8);c.clip();page('first')})
 mask(507,261,160-88*j,72,11,ramp(t,.30,.42)*(1-ramp(t,.925,.993)))
 const x=lerp(lerp(757,650,k),560,j),y=lerp(lerp(409,314,k),309,j)
 pointer(x,y,t,[.92],ramp(t,0,.05)*(1-ramp(t,.94,.99)))
}
function U1(t){
 const m=ramp(t,.005,.24),n=ramp(t,.30,.52),h=ramp(t,.42,.58),o=ramp(t,.793,.955),p=ramp(t,.84,.982)
 view(650+31*m+88*n-62*o,369+13*m+76*n-80*o,4.58+.47*m-.98*n+1.24*o)
 const a=ramp(t,.27,.304),b=t>=.798?1:0
 page('home40');page('menu40',a);page('highlight45',ramp(t,.479,.525));page('home45sec',b)
 mask(623,381,119.55,40,11,ramp(t,.095,.19)*(1-a))
 mask(618,432,305,64,14,ramp(t,.492,.60)*(1-b))
 mask(623,381,166,40,11,ramp(t,.817,.9))
 pointer(lerp(lerp(lerp(555,722,m),754,h),791,p),lerp(lerp(lerp(337,401,m),470,h),428,p),t,[.27,.78],ramp(t,0,.055)*(1-ramp(t,.91,.998)))
}
function U2(t){
 const m=ramp(t,.0,.17),n=ramp(t,.193,.33),k=ramp(t,.599,.8),g=ramp(t,.22,.35),j=ramp(t,.865,.985)
 view(965+23*m+25*n+154*k,394+10*m+61*n+9*k,4.6-.42*n+.66*k)
 page('resClosed');page('res1080',ramp(t,.19,.224));page('res480',t>=.369?1:0);page('res1080',t>=.836?1:0)
 mask(891,381,193,40,10,ramp(t,.085,.17)*(1-ramp(t,.19,.221)))
 mask(894,458,192,44,10,ramp(t,.281,.357)*(1-ramp(t,.584,.65)))
 mask(1084,458,192,44,10,ramp(t,.777,.838))
 pointer(lerp(lerp(lerp(lerp(866,1059,m),1041,g),1208,k),1245,j),lerp(lerp(lerp(340,401,m),488,g),511,j),t,[.19,.365,.832],ramp(t,0,.052)*(1-j))
}
const starts=[.007,.048,.088,.129,.252,.315,.375,.524,.657,.796]
const labels=['图1','图2','图3','图4','27—31秒','31—34.5秒','34.5—38.5秒','高速运动残影','黑白冲击帧']
function U4(t){
 const a=ramp(t,.023,.188),b=ramp(t,.232,.456),z=ramp(t,.52,.818)
 view(601+12*a+7*b+2*z,350+21*a+42*b+5*z,4.51+.16*a+.23*b+.17*z)
 let idx=starts.findLastIndex(q=>q<=t);idx=Math.max(0,Math.min(8,idx))
 const {g,pos}=states[idx],id='type'+(idx+1),r=pool[id]
 page(id)
 layer(1,()=>{
  rect(511,265,64,64,8);c.clip()
  const pic=pool.reference,h=pic.height
  c.drawImage(pic,(pic.width-h)/2,0,h,h,511,265,64,64)
 })
 const n=Math.round(pos.length*clamp((t-starts[idx])/(starts[idx+1]-starts[idx]-(idx<4?.003:idx<7?.015:.009))))
 let right=n?pos[n-1][3]:511,y=pos[0][2]
 if(n<pos.length){
  const w=pos.at(-1)[3]-right+2,x=right-.15
  c.drawImage(r,(x-400)*5.5,(y-110-1)*5.5,w*5.5,2,x,y-1,w,22)
 }
 if(t<.79||Math.cos(t*length*9)>0)rect(right+1,y+1,1,18,0,'#fafcffde')
 for(let i=Math.max(0,idx-6);i<=idx;i++){
  const letters=states[i].pos
  const k=letters.map(l=>l[0]).join('').indexOf(labels[i]),j=k+labels[i].length
  if(i===idx&&n<j)continue
  const x=letters[k][1],w=letters[j-1][3]-x,py=y-24*(idx-i)
  const a=i<4?(1-ramp(t,.235,.285)):i<7?(1-ramp(t,.526,.578)):1
  layer(a,()=>{rect(x-1.7,py-.55,w+3.4,21,4,'#78ff9534');rect(x,py+20,w,1.1,.5,'#9affa5c8')})
 }
}
function renderAt(t){
 t=pace(t)
 c.save();c.imageSmoothingQuality='medium';c.lineCap='round';c.lineJoin='round'
 ;({U1,U2,U3,U4})[name](t)
 c.restore()
 c.save();c.shadowBlur=5;c.shadowColor='#000a';c.font='400 36px "PingFang SC"';c.textAlign='right';c.fillStyle='#ffffffaf';c.fillText('示意',1360,124);c.restore()
}
if(mode==='stills'){
 for(let i of [0,.15,.28,.4,.53,.647,.75,.85,1]){renderAt(i);fs.writeFileSync(name+'-'+(i===1?'end':Math.round(i*100))+'.png',canvas.toBuffer('image/png'))}
}else{
 const path='../../../outputs/v2/ui/'+name+'.mp4'
 const proc=spawn('ffmpeg',['-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',WIDTH+'x'+HEIGHT,'-framerate','30','-i','pipe:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','h264_videotoolbox','-b:v','20M','-g','30','-movflags','+faststart','-an',path],{stdio:['pipe','inherit','inherit']})
 for(let i=0;i<frames;i++){renderAt(i/(frames-1));if(!proc.stdin.write(canvas.data()))await once(proc.stdin,'drain')}
 proc.stdin.end();if((await once(proc,'close'))[0]!==0)throw new Error('输出失败')
 console.log(path,frames)
}
