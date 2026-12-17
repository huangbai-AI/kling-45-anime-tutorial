from build import *
with tempfile.TemporaryDirectory(dir=BASE) as d:
 root=P(d)
 photo=str(P('outputs/黄白静帧.png').resolve())
 plan=dict(duration=2,photo=photo,chapters=[],clips=[],subs=[])
 for i in range(2):
  plan['chapters'].append(dict(start=i,end=i+1,name='核验'+str(i)))
  plan['clips']+=[dict(path=str(P('outputs/broll/good.mp4').resolve()),start=i,duration=1,volume=.2,offset=.25,take=1.1),dict(path=str(P('work/voice/参考.wav').resolve()),start=i,duration=1,volume=1,offset=i)]
  plan['subs'].append(dict(start=i,end=i+1,y=.835,text='字幕'+str(i)))
 stage=root/'stage'/TITLE
 build(stage,plan)
 fake=root/'test-projects'
 write(fake/'root_meta_info.json',dict(all_draft_store=[dict(draft_name='历史',draft_id='1')],draft_ids=1))
 install(stage,plan,fake)
 try:install(stage,plan,fake)
 except ValueError as e:print('同名保护有效',e)
 else:raise ValueError('同名未拦截')
