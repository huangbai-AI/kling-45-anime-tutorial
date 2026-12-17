from PIL import Image
from pathlib import Path
import sys
for id in sys.argv[1:]:
 a=Image.new('RGB',(810,1080))
 for i,k in enumerate([0,15,28,40,53,65,75,85,"end"]):
  b=Image.open(f"{id}-{k}.png")
  a.paste(b.resize((270,360)),(i%3*270,i//3*360))
 a.save(f"{id}samples.png")
