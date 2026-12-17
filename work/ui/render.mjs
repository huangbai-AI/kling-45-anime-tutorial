import {createCanvas,Path2D,GlobalFonts,loadImage} from '@napi-rs/canvas'
import fs from 'node:fs'
import {spawn,execFileSync} from 'node:child_process'
import {once} from 'node:events'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const ping=fs.globSync('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*.asset/AssetData/PingFang.ttc')[0]
if(ping)GlobalFonts.registerFromPath(ping)
const WIDTH=1440,HEIGHT=1920,ss=WIDTH/360,canvas=createCanvas(WIDTH,HEIGHT),c=canvas.getContext('2d')
const [,,name='U3',sec,mode='stills']=process.argv
const times=fs.existsSync('times.json')?JSON.parse(fs.readFileSync('times.json'))[name]:null
const length=Number(sec)||times?.frames/30||({U1:5.3,U2:6.8,U3:4.8,U4:8.2})[name],frames=Math.round(length*30)
const ink='#F9FBFC',gray='#a3a9b0',green='#91fc69',rule='#ffffff21',soft='#ffffff14'
const clamp=v=>Math.max(0,Math.min(1,v)),ease=v=>{v=clamp(v);return v*v*(3-2*v)},ramp=(t,a,b)=>ease((t-a)/(b-a)),lerp=(a,b,k)=>a+(b-a)*k
const layer=(alpha,fn)=>{if(alpha<=0)return;c.save();c.globalAlpha*=clamp(alpha);fn();c.restore()}
function zoom(x,y,s){c.translate(x,y);c.scale(s,s);c.translate(-x,-y)}
function grad(x,y,u,v,...cols){const g=c.createLinearGradient(x,y,u,v);cols.forEach((col,i)=>g.addColorStop(i/(cols.length-1),col));return g}
function rect(x,y,w,h,r,fill,stroke,lw=1){c.beginPath();c.roundRect(x,y,w,h,r);if(fill){c.fillStyle=fill;c.fill()}if(stroke){c.strokeStyle=stroke;c.lineWidth=lw;c.stroke()}}
function line(col,w,...p){c.strokeStyle=col;c.lineWidth=w;c.beginPath();c.moveTo(p[0],p[1]);for(let i=2;i<p.length;i+=2)c.lineTo(p[i],p[i+1]);c.stroke()}
function type(s,x,y,pt=13,col=ink,b=400,align='left'){c.font=b+' '+pt+'px "Helvetica Neue", "PingFang SC", "Hiragino Sans GB"';c.fillStyle=col;c.textAlign=align;c.textBaseline='alphabetic';c.fillText(s,x,y+pt*.345);return c.measureText(s).width}
const symbols=JSON.parse(fs.readFileSync('controls2.json')).slice(0,4).map(([,html])=>Array.from(html.match(/<svg.*?<\/svg>/)[0].matchAll(/ d="([^"]+)"/g),m=>new Path2D(m[1])))
function sym(id,x,y,w){layer(1,()=>{c.translate(x,y);c.scale(w/20,w/20);c.fillStyle=ink;for(const path of symbols[id])c.fill(path,'evenodd')})}
const icons=await Promise.all([0,1,2].map(i=>loadImage('icon'+i+'.png')))
const source=await loadImage('reference.png')
function pill(id,x,y,w,s,open=false,a=1){
 layer(a,()=>{
  rect(x,y,w,32,8,open?'#ffffff1d':null,rule,.9)
  sym(id,x+11,y+8,16)
  type(s,x+32,y+16,12.6)
  const d=open?-1:1
  line(ink,1.4,x+w-20,y+16-1.5*d,x+w-16,y+16+2*d,x+w-12,y+16-1.5*d)
 })
}
const bg=createCanvas(WIDTH,HEIGHT),b=bg.getContext('2d')
b.scale(ss,ss);b.fillStyle='#06080b';b.fillRect(0,0,360,480)
for(const [x,y,r,col] of [[65,165,198,'#125165'],[215,95,194,'#245085'],[297,152,143,'#76484a']]){
 let g=b.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,col);g.addColorStop(1,col+'00');b.fillStyle=g;b.fillRect(0,0,360,480)
}
function panel(x,y,w,h,menu=false){layer(1,()=>{
 c.shadowColor='#00000080';c.shadowBlur=ss*17;c.shadowOffsetY=ss*9
 rect(x,y,w,h,menu?13:21,menu?'#212327':grad(x,y,x+w,y+h,'#1e3038','#262c36','#2e2629'))
 });rect(x,y,w,h,menu?13:21,null,rule,.8)}
function focus(x,y,w,h,r,v){layer(v,()=>{const a=grad(x,y,x+w,y+h,'#50f7a1','#baff5f');c.shadowColor='#75ff9b55';c.shadowBlur=ss*6;rect(x,y,w,h,r,'#89ff730b',a,1.85)})}
function pointer(x,y,t,taps,opacity=1){
 layer(opacity,()=>{
 let scale=1
 for(const tap of taps){let dt=(t-tap)*length
 if(dt>-.08&&dt<.16)scale-=.17*(dt<0?ease((dt+.08)/.08):1-ease(dt/.16))
 if(dt>=0&&dt<.36)layer(1-dt/.36,()=>{let r=5+17*(1-(1-dt/.36)**3);rect(x-r,y-r,r*2,r*2,r,'#8afd7a30',green,1.3)})}
 c.translate(x,y);c.scale(scale,scale);c.rotate(-.14)
 const p=new Path2D('M0 0 L1 22 L6.2 17 L10 26 L15 23.7 L11 15 L18 15 Z')
 c.shadowColor='#000a';c.shadowBlur=10;c.shadowOffsetY=5;c.lineWidth=1.6;c.strokeStyle='#101215';c.stroke(p);c.shadowColor='#0000';c.fillStyle='white';c.fill(p)
 })
}
function pair(x,y,uploaded=false,hover=0){
 for(let i=0;i<2;i++){const j=x+88*i
 rect(j,y,64,64,8,soft)
 if(uploaded&&!i){layer(1,()=>{rect(j,y,64,64,8);c.clip();c.drawImage(source,j,y+14,64,36)});continue}
 if(!i)layer(hover,()=>rect(j,y,64,64,8,'#ffffff14'))
 line(ink,1.6,j+32,y+16,j+32,y+30);line(ink,1.6,j+25,y+23,j+39,y+23)
 type(i?'尾帧':'首帧',j+32,y+44,11.8,ink,500,'center')
 }
 const u=x+76,v=y+32
 line(gray,1.4,u-5,v-2,u+5,v-2,u+2,v-5);line(gray,1.4,u+5,v+2,u-5,v+2,u-2,v+5)
}
function U3(t){
 const k=ramp(t,.12,.43),j=ramp(t,.62,.88)
 zoom(180,192,1+.29*k+.019*j)
 panel(18,135,324,173)
 const fade=1-.56*k
 layer(fade,()=>{
 type('描述画面，也可上传首帧和尾帧图片。',180,247,12.2,gray,400,'center')
 pill(1,47,261,160,'Kling 4.5 Preview')
 pill(2,215,261,98,'关键帧')
 })
 pair(104,160,false,ramp(t,.71,.78))
 const a=ramp(t,.28,.4),f=ramp(t,.64,.78)
 focus(98,154,164-88*f,76,12,a)
 const m=ramp(t,0,.17),n=ramp(t,.21,.47)
 const x=lerp(lerp(lerp(263,241,m),198,n),151,j),y=lerp(lerp(lerp(324,282,m),211,n),187,j)
 pointer(x,y,t,[.92],ramp(t,0,.065))
}
function U1(t){
 const click1=.27,click2=.78
 const show=ramp(t,click1,click1+.05)-ramp(t,click2+.04,click2+.09),up=ramp(t,.14,.35)-ramp(t,.82,.975)
 const chosen=t>=click2
 const target=ramp(t,.41,.58),leave=ramp(t,.8,.93)
 const pull=1+.06*ramp(t,.03,.21)+.085*ramp(t,.48,.72)+.18*leave
 c.translate(-76*leave,-85*up-27*leave)
 zoom(180,255,pull)
 panel(18,105,324,172)
 layer(1-.72*show-.64*leave,()=>{pair(104,126);type('描述画面，也可上传首帧和尾帧图片。',180,211,12.2,gray,400,'center')})
 pill(0,41,231,110,'视频生成',false,1-.67*show-.65*leave)
 pill(1,159,231,160,chosen?'Kling 4.5 Preview':'Kling 4.0',show>.1)
 focus(156,228,166,38,10,ramp(t,.16,.25)*(1-show))
 layer(show,()=>{
  const x=42,y=271
  zoom(242,y,.95+.05*show);panel(x,y,276,187,true)
  const sel=chosen?0:1
  rect(x+7,y+7+sel*58,262,56,10,soft)
  for(let i=0;i<3;i++){
   let cy=y+35+58*i
   const a=1-(i?.58:0)*target
   layer(a,()=>{
    c.drawImage(icons[i],x+17,cy-19,38,38)
    type(['Kling 4.5 Preview','Kling 4.0','Kling 4.0 Flash'][i],x+66,cy-8,15,ink,600)
    type(['超强叙事','专业视听','高性价比'][i],x+66,cy+11,11.6,gray)
    if(sel===i)line(ink,1.8,x+242,cy,x+245,cy+3,x+252,cy-4)
   })
  }
  focus(x+7,y+7,262,56,10,ramp(t,.551,.585))
 })
 const m=ramp(t,0,.22)
 pointer(lerp(lerp(lerp(198,281,m),259,target),291,leave),lerp(lerp(lerp(285,251,m),313,target),274,leave),t,[click1,click2],ramp(t,.01,.07)*(1-ramp(t,.87,.96)))
}
function U2(t){
 const tap1=.19,lo=.365,hi=.832
 const show=ramp(t,tap1,tap1+.045),rise=ramp(t,.095,.26)
 const slide=ramp(t,.645,.81),after=ramp(t,hi,hi+.044),hover=ramp(t,.255,.35),hold=ramp(t,.88,.99)
 const mid=lerp(lerp(251,109,ramp(t,lo,lo+.047)),251,after)
 c.translate(0,-68*rise)
 zoom(180,288,1+.045*ramp(t,.24,.36)+.035*hold)
 panel(18,105,324,172)
 layer(1-.73*show,()=>{pair(104,126);type('描述画面，也可上传首帧和尾帧图片。',180,211,12.2,gray,400,'center')})
 pill(2,23,231,98,'关键帧',false,1-.48*show)
 pill(3,128,231,207,t>=lo&&t<hi?'480p 样片 · 45s · 16:9 · 1':'1080p · 45s · 16:9 · 1',show>.1)
 focus(125,228,213,38,10,ramp(t,.08,.18)*(1-show))
 layer(show,()=>{
  const x=23,y=271
  zoom(242,y,.95+.05*show);panel(x,y,314,177,true)
  type('清晰度',x+16,y+20,12,gray)
  rect(38,y+33,284,40,8,soft)
  rect(mid-71,y+33,142,40,8,'#ffffff26')
  layer(1-.4*(mid-109)/142,()=>{type('480p 样片',109,y+53,15,ink,500,'center')})
  layer(.65+.35*(mid-109)/142,()=>{type('1080p',251,y+53,15,ink,500,'center')})
  const selected=hover*(1-ramp(t,.646,.719))
  focus(38,y+33,142,40,8,selected)
  focus(180,y+33,142,40,8,ramp(t,.73,.806))
  layer(1-hover*.49,()=>{
   type('生成时长',x+16,y+96,12,gray)
   rect(38,y+115,214,6,3,'#ebebec')
   rect(249,y+110,5,16,2.5,ink)
   for(let d of [3,10,20,30,45])type(String(d),38+(d-3)/42*214,y+141,10.5,gray,400,'center')
   rect(266,y+106,56,27,7,null,rule,.85)
   type('45 s',294,y+119,12,ink,500,'center')
  })
 })
 const m=ramp(t,.01,.17),leave=ramp(t,.883,.962)
 const px=lerp(lerp(lerp(207,279,m),154,hover),290,slide),py=lerp(lerp(287,249,m),327,hover)+13*leave+10*Math.sin(slide*Math.PI)
 pointer(px,py,t,[tap1,lo,hi],ramp(t,.01,.06)*(1-.8*leave))
}
const textRows=[
 '图1（左上）开场构图和白钻石',
 '图2（右上）道具和神庙机关',
 '图3（左下）火焰战士的造型',
 '图4（右下）冰晶怪物的造型',
 '27—31秒  火焰战士持矛突进',
 '31—34.5秒  冰怪喷出寒冰吐息',
 '34.5—38.5秒  长矛撞上冰牢',
 '突进时，矛尖拉出高速运动残影。',
 '撞击瞬间，插入一帧黑白冲击帧。']
const markers=['图1','图2','图3','图4','27—31秒','31—34.5秒','34.5—38.5秒','高速运动残影','黑白冲击帧']
const points=[.025,.059,.094,.128,.252,.311,.36,.535,.665,.79]
function U4(t){
 const a=ramp(t,.288,.31),b=ramp(t,.338,.359),d=ramp(t,.502,.53),e=ramp(t,.636,.664)
 const row=29,scroll=(a+b+d+e)*row
 const typing=1-ramp(t,.808,.834)
 panel(16,64,328,305)
 layer(1-.29*a,()=>{pair(104,81,true)})
 const px=44,py=175
 const k=ramp(t,.008,.034)
 layer(1,()=>{
  rect(32,157,296,147,6);c.clip()
  let cursor
  for(let i=0;i<textRows.length;i++){
   const s=textRows[i],mark=markers[i]
   const v=clamp((t-points[i])/(points[i+1]-points[i]-(i>=4&&i<8?.021:.005)))
   if(t<points[i])break
   const y=py+i*row-scroll
   const piece=s.slice(0,Math.round(v*s.length))
   let flag
   if(i<4)flag=ramp(t,points[i],points[i]+.018)*(1-ramp(t,.249,.282))
   else if(i<7)flag=ramp(t,points[i],points[i]+.032)*(1-ramp(t,.526,.58))
   else if(i===7)flag=ramp(t,.582,.602)*(1-ramp(t,.711,.732))
   else flag=ramp(t,.728,.746)
   const start=s.indexOf(mark)
   const fmt=(v,x,col)=>type(v,x,y,15.6,col,500)
   const base=piece.slice(0,start)
   const focusText=piece.slice(start,start+mark.length)
   const rest=piece.slice(start+mark.length)
   let x=px
   const alpha=1-.48*clamp(ramp(t,.515,.58)*(i<7?1:i===7?ramp(t,.72,.772):0))
   layer(alpha,()=>{
    x+=fmt(base,x,'#e5e8ec')
    const wid=c.measureText(focusText).width
    if(focusText)layer(flag,()=>rect(x-3,y-10.5,wid+6,21,4,i<7?'#9bff702c':'#a1ff75'))
    x+=fmt(focusText,x,flag>.3?(i<7?green:'#0a2012'):ink)
    x+=fmt(rest,x,'#e5e8ec')
   })
   cursor=[x,y]
  }
  if(!cursor)cursor=[px,py]
  const [x,y]=cursor
  if(t<.8||Math.sin(t*length*9)>0)layer(k*typing,()=>line(ink,1.25,x+1,y-8,x+1,y+8))
 })
 layer(.75,()=>{pill(1,47,320,160,'Kling 4.5 Preview');pill(2,215,320,98,'关键帧')})
}

// 将现场口播词点按分段线性映射到各场景动作。每一项为 [本段秒数, 动作进度]。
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
function renderAt(t){
 t=pace(t)
 c.save();c.drawImage(bg,0,0);c.scale(ss,ss);c.lineCap='round';c.lineJoin='round';c.imageSmoothingQuality='high'
 layer(1,()=>({U1,U2,U3,U4})[name](t))
 type('示意',337,30,9.7,'#ffffff90',400,'right')
 c.restore()
}
if(mode==='check'){
 const {createHash}=await import('node:crypto')
 const hash=t=>{renderAt(t);return createHash('sha256').update(canvas.data()).digest('hex')}
 const check=[0,.25,.5,.75,1].map(t=>[t,hash(t)])
 for(const [t,value] of check.reverse())if(hash(t)!==value)throw new Error(name+' 渲染不一致 '+t)
 console.log(name,'已核验顺序与逆序抽帧一致')
}else if(mode==='stills'){
 for(let t of [0,.25,.5,.75,1]){renderAt(t);fs.writeFileSync(name+'-'+Math.round(t*100)+'.png',canvas.toBuffer('image/png'))}
}else{
 const path=mode==='test'?name+'-test.mp4':'../../outputs/broll/'+name+'.mp4'
 const proc=spawn('ffmpeg',['-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',WIDTH+'x'+HEIGHT,'-framerate','30','-i','pipe:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','h264_videotoolbox','-b:v','16M','-g','30','-movflags','+faststart','-an',path],{stdio:['pipe','inherit','inherit']})
 for(let i=0;i<frames;i++){renderAt(i/(frames-1));if(!proc.stdin.write(canvas.data()))await once(proc.stdin,'drain')}
 proc.stdin.end();if((await once(proc,'close'))[0]!==0)throw new Error('输出失败')
 console.log(path,frames)
}
