from pathlib import Path
import json,sys,os
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root/'work/v2/draft'))
from build import build,TITLE
plan=json.load(open('work/v2/timeline.json',encoding='utf8'))
for row in plan['clips']:
 row['path']=str((root/row['path']).resolve(strict=True))
plan['photo']=str((root/plan['photo']).resolve(strict=True))
build(root/'重建结果'/TITLE,plan)
