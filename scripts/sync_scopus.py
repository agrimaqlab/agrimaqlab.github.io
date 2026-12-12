"""Read public Scopus person identifiers linked to each supplied ORCID record."""
import os, json, re, urllib.request
from pathlib import Path
root=Path(__file__).resolve().parents[1]
path=root/'scopus-profiles.json'
profiles=json.loads(path.read_text())
members=json.loads((root/'data/team.json').read_text())['members']
ORCIDS=sorted({m['orcid'] for m in members if re.fullmatch(r'\d{4}-\d{4}-\d{4}-\d{3}[\dX]',m.get('orcid') or '') and not m.get('scopus_id')})
headers={'Accept':'application/vnd.orcid+json','User-Agent':'AgrimAQ-profiles/1.0'}
if os.getenv('ORCID_READ_TOKEN'): headers['Authorization']='Bearer '+os.environ['ORCID_READ_TOKEN']
for oid in ORCIDS:
    try:
        req=urllib.request.Request(f'https://pub.orcid.org/v3.0/{oid}/external-identifiers',headers=headers)
        with urllib.request.urlopen(req,timeout=12) as res: data=json.load(res)
        ids=[]
        for entry in data.get('external-identifier') or []:
            if 'scopus' not in str(entry.get('external-id-type','')).casefold(): continue
            val=str(entry.get('external-id-value') or '').strip()
            if re.fullmatch(r'\d{7,15}',val): ids.append(val)
        ids=sorted(set(ids))
        # Do not silently select among multiple linked author profiles.
        if ids: profiles[oid]=ids
        print(f'{oid}: {len(ids)} linked Scopus identifier(s)')
    except Exception as exc:
        print(f'::warning::{oid}: public identifier lookup unavailable ({type(exc).__name__})')
path.write_text(json.dumps(profiles,indent=2)+'\n')
