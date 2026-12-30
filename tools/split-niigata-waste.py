#!/usr/bin/env python3
"""Split the verified full Niigata dataset into ward chunks for static hosting."""
import json,sys
from pathlib import Path
from collections import defaultdict
source,out=Path(sys.argv[1]),Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
d=json.loads(source.read_text()); wards=defaultdict(list)
for r in d.pop('districts'):wards[r['name'].split()[0]].append(r)
files=[]
for i,rows in enumerate(wards.values()):
 for j in range(0,len(rows),16):
  name=f'waste-{i}-{j//16}.json';files.append(name)
  (out/name).write_text(json.dumps(rows[j:j+16],ensure_ascii=False,separators=(',',':'))+'\n')
d['districtFiles']=files
(out/'waste.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
