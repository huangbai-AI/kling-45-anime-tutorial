from pathlib import Path as P
import json,html
o=P('outputs/v2'); v=P('work/v2');r='../../work/v2/'
sec=json.load(open(v/'voice/sections.json'))
head="""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>可灵动漫教程 · 分段审看</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#0c0f12;color:#f9fbfc;font:16px/1.6 "PingFang SC",sans-serif}main{max-width:1120px;margin:auto;padding:36px 4% 72px}h1,h2{letter-spacing:-.03em;line-height:1.3}header{display:flex;align-items:center;justify-content:space-between;gap:1em}small{color:#a5eabd}p{color:#aab5bc}img{width:100%;display:block;border-radius:12px}section{padding-top:18px}.clips{display:grid;grid-template-columns:repeat(auto-fit,minmax(205px,1fr));gap:14px}figure{margin:0}video{display:block;width:100%;aspect-ratio:3/4;background:#22272b;border-radius:12px}figcaption{padding:.6em 0 1.3em}audio{width:100%;height:38px}article{display:grid;grid-template-columns:1fr min(39%,320px);gap:22px;align-items:center;padding:14px 0;border-top:1px solid #31373d}details{margin:24px 0}summary{cursor:pointer;color:#a5eabd;padding-bottom:12px}b{color:#a5eabd;font:500 13px monospace;padding-right:10px}a{color:#b3c2cc} @media(max-width:670px){article{grid-template-columns:1fr;gap:8px}.clips{grid-template-columns:1fr 1fr}h1{font-size:25px}header{display:block}}
</style>
<main><header><h1>可灵动漫教程 · 分段审看</h1><small>竖屏 3∶4　/　五章</small></header>
<section><h2>先听讲解</h2><p>前两段是同一句「样片模式」。第三段取自你以前的真人录音，用来对照音色。</p>"""
def audio(f,s):return f'<article><span>{s}</span><audio controls preload="none" src="{r}voice/{f}"></audio></article>'
page=head+audio('clips/13.wav','新版 · 样片模式')+audio('旧版第13句.wav','旧版 · 样片模式')+audio('real007.wav','真人 · 我是黄白')+'</section>'
page+='<section><h2>官网取景</h2><p>上方是官网原图，下方是竖屏中的等比局部。四个操作片段可单独播放。</p><img src="'+r+'ui/官网与竖屏对照.png"><br><div class="clips">'
for i,title in enumerate(['选模型','换画质','指向首帧','写提示词'],1):
 page+=f'<figure><video controls playsinline preload="metadata" poster="{r}ui/U{i}-end.png" src="ui/U{i}.mp4"></video><figcaption>{title}</figcaption></figure>'
page+='</div></section><section><h2>分句口播</h2>'
for name,a,b in [('开场与自我介绍',1,5),('1.定风格',6,8),('2.选模型',9,13),('3.参考图',14,16),('结尾',17,19)]:
 page+='<details><summary>'+name+'</summary>'
 for j in range(a,b+1):
  page+=audio('clips/%02d.wav'%j,'<b>%02d</b>'%j+html.escape(sec[j-1]['text']))
 page+='</details>'
page+='''</section><a href="黄白教程-分章修订.srt">下载字幕</a></main><script>
document.addEventListener("play",e=>document.querySelectorAll("audio,video").forEach(n=>{if(n!==e.target)n.pause()}),true)
</script></html>'''
import re
for s in re.findall('(?:src|href|poster)="(.*?)"',page):assert (o/s).is_file(),s
(o/'分段审看.html').write_text(page)
