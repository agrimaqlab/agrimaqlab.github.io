"""Retrieve public ORCID works; keep the previous list when retrieval fails."""
import json, os, re, sys, datetime, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
ORCID = '0000-0002-0073-9935'
headers = {'Accept':'application/json','User-Agent':'AgrimAQ-publications/1.0'}
if os.getenv('ORCID_READ_TOKEN'): headers['Authorization']='Bearer '+os.environ['ORCID_READ_TOKEN']
req=urllib.request.Request(f'https://pub.orcid.org/v3.0/{ORCID}/works', headers=headers)
with urllib.request.urlopen(req,timeout=30) as response: data=json.load(response)
works=[]; seen=set()
for g in data.get('group',[]):
    summaries=g.get('work-summary') or []
    if not summaries: continue
    w=summaries[0]
    title=((w.get('title') or {}).get('title') or {}).get('value') or ''
    year=((w.get('publication-date') or {}).get('year') or {}).get('value') or ''
    doi=next((x.get('external-id-value','') for x in (w.get('external-ids') or {}).get('external-id',[]) if x.get('external-id-type')=='doi' and x.get('external-id-relationship')=='self'),'')
    doi=re.sub(r'^https?://(?:dx\.)?doi\.org/','',doi,flags=re.I)
    if not re.match(r'^10\.\d{4,9}/',doi): doi=''
    key=(doi or title).casefold()
    if not title or key in seen: continue
    seen.add(key); works.append({'title':title,'year':year,'doi':doi})
if not works: sys.exit('No public works received; keeping existing list.')
works.sort(key=lambda w:(-(int(w['year']) if w['year'].isdigit() else 0),w['title'].casefold()))
result={'source':'ORCID','orcid':ORCID,'updated':datetime.datetime.now(datetime.timezone.utc).date().isoformat(),'works':works}
path=ROOT/'publications.json'; tmp=path.with_suffix('.tmp'); tmp.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8'); tmp.replace(path)
print(f'Synchronized {len(works)} public ORCID works.')
