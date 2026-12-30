#!/usr/bin/env python3
"""Regression checks for the published Dec/Jan household collection calendar."""
import datetime as dt
import json
from pathlib import Path
p=Path(__file__).resolve().parent.parent/'data/2026-2027/waste.json'
data=json.loads(p.read_text())
assert len(data['districts'])==21
expected = {'A-1','A-2','B-3','D-6','G-10','G-11','T-13','K-15','S-17','S-18'}
groups={}
for d in data['districts']:
    code=d['name'].split()[0]
    assert code not in groups
    groups[code]=d['collections']
    records=[(dt.date.fromisoformat(c['date']),c['type']) for c in d['collections']]
    assert records==sorted(set(records))
    assert all(dt.date(2026,12,1)<=date<=dt.date(2027,1,31) for date,_ in records)
    assert all(not(dt.date(2026,12,31)<=date<=dt.date(2027,1,3)) for date,_ in records)
    burn=[date for date,kind in records if kind=='燃えるごみ']
    assert max(date for date in burn if date.year==2026)==dt.date(2026,12,30 if code in expected else 29)
    assert min(date for date in burn if date.year==2027)==dt.date(2027,1,4 if code in expected else 5)
    assert d['source']['url'].startswith('https://www.city.shibata.lg.jp/')
    assert len(d['source']['sha256'])==64
# Specific independently visually checked PDF entries.
for code,date,kind in [
    ('A-1','2027-01-05','空き缶類等'),
    ('T-13','2027-01-07','古布'),
    ('K-15','2027-01-16','発泡スチロール'),
    ('S-17','2027-01-28','空きびん・発泡スチロール・新聞'),
    ('S-18','2027-01-14','段ボール・空きびん・発泡スチロール'),
    ('S-18','2027-01-28','新聞'),
]:
    assert {'date':date,'type':kind} in groups[code]
assert sum(map(len,groups.values()))==829
print('Waste calendar: 21 districts, 829 dates; holidays, first/last collection, and sampled PDF values passed.')
