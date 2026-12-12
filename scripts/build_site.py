"""Build static AgrimAQ pages from editable JSON; Python standard library only."""
from pathlib import Path
from html import escape
from urllib.parse import urlsplit, quote
import json, re, sys
ROOT=Path(__file__).resolve().parents[1]
def data(name): return json.loads((ROOT/'data'/f'{name}.json').read_text(encoding='utf-8'))
def e(value): return escape(str(value or ''),quote=True)
def get(d,k): return str(d.get(k) or '')
def bi(d,k,tag='p',attrs=''):
    it=get(d,k+'_it').strip(); en=get(d,k+'_en').strip()
    if not(it or en): return ''
    it=it or en; en=en or it
    return f'<{tag} {attrs} data-it="{e(it)}" data-en="{e(en)}">{e(it)}</{tag}>'
def local(path,folder='assets'):
    p=str(path or '').lstrip('/')
    if not p:return ''
    if not p.startswith(folder+'/') or '\\' in p or '..' in Path(p).parts or not (ROOT/p).is_file(): raise ValueError(f'File non valido o mancante: {p}')
    return quote(p,safe='/')
def url(value):
    value=str(value or '').strip()
    if not value:return ''
    p=urlsplit(value)
    if p.scheme!='https' or not p.hostname or p.username or p.password or any(ord(x)<32 for x in value): raise ValueError('URL HTTPS non valido: '+value)
    return value
def img(path,alt,attrs=''):
    src=local(path)
    return f'<img src="{e(src)}" alt="{e(alt)}" {attrs}>' if src else ''
def label(it,en):return {'label_it':it,'label_en':en}
def anchor(href,it,en,cls='textlink'):
    if not href:return ''
    return bi(label(it,en),'label','a',f'class="{cls}" href="{e(href)}" target="_blank" rel="noopener noreferrer"')
def person(d):
    name=get(d,'name'); oid=get(d,'orcid'); sc=get(d,'scopus_id'); rg=url(d.get('researchgate')); phd=d.get('group')=='phd'
    if oid and not re.fullmatch(r'\d{4}-\d{4}-\d{4}-\d{3}[\dX]',oid): raise ValueError('ORCID non valido: '+oid)
    if sc and not re.fullmatch(r'\d{7,15}',sc):raise ValueError('Scopus non valido: '+sc)
    photo=img(d.get('photo'),name,'class="member-photo" loading="lazy" decoding="async"')
    if not photo:photo=f'<div class="initials" aria-hidden="true">{e("".join(w[0] for w in name.split()[:2]))}</div>'
    links=anchor('https://orcid.org/'+oid,'ORCID','ORCID','pill') if oid else ''
    if sc: links+=anchor('https://www.scopus.com/authid/detail.uri?authorId='+sc,'Scopus','Scopus','pill')
    elif oid:
        links+=f'<a class="pill" data-en="Scopus · search by ORCID" data-it="Scopus · cerca per ORCID" data-scopus-orcid="{e(oid)}" href="https://www.scopus.com/search/form.uri?display=authorLookup" rel="noopener noreferrer" target="_blank" title="ORCID: {e(oid)}">Scopus · cerca per ORCID</a>'
    links+=anchor(rg,'ResearchGate','ResearchGate','pill')
    if oid:links+=f'<small class="orcid-number">ORCID: {e(oid)}</small>'
    return f'<article class="panel person{" student" if phd else ""}">{photo}<div><h3>{e(name)}</h3>{bi(d,"role",attrs="class=role")}{bi(d,"bio")}<div class="profile-links">{links}</div></div></article>'
def project(d):
    name=get(d,'name'); logo=img(d.get('logo'),'Logo '+name); top=f'<div class="project-logo">{logo}</div>' if logo else ''
    links=anchor(url(d.get('link')),get(d,'link_label_it') or 'Approfondisci ↗',get(d,'link_label_en') or 'Learn more ↗')
    links+=anchor(local(d.get('document'),'documents'),'Documento PDF ↗','PDF document ↗')
    details=bi(d,'partners')+bi(d,'outcomes'); details=f'<details>{bi(label("Partenariato e risultati","Partners and outcomes"),"label","summary")}{details}</details>' if details else ''
    return f'<article class="panel project"><div class="project-top">{top}<div><span class="kicker">{e(get(d,"funding_label"))}</span><h3>{e(name)}</h3>{bi(d,"title",attrs="class=project-title")}</div></div>{bi(d,"abstract")}<div class="project-meta">{bi(d,"funding")}</div>{details}{bi(d,"notice",attrs="class=notice")}{links}</article>'
def research(d):return f'<article class="card"><span class="num">{e(get(d,"tag"))}</span>{bi(d,"title","h3")}{bi(d,"description")}</article>'
def equipment(d):
    src=local(d.get('photo'))
    if not src:return ''
    return f'<figure><a class="photo-link" href="{e(src)}" target="_blank" rel="noopener">{img(d.get("photo"),get(d,"caption_it"),"loading=lazy")}</a>{bi(d,"caption","figcaption")}</figure>'
def news(d):
    return f'<article class="panel news-card">{img(d.get("photo"),get(d,"title_it"),"loading=lazy")}<time class="news-date" datetime="{e(get(d,"date"))}">{e(get(d,"date"))}</time>{bi(d,"title","h3")}{bi(d,"description")}{anchor(url(d.get("link")),"Approfondisci ↗","Learn more ↗")}{anchor(local(d.get("document"),"documents"),"Documento PDF ↗","PDF document ↗")}</article>'
def main():
    m=data('team')['members']; p=data('projects')['projects']; r=data('research')['topics']; f=data('facilities'); c=data('contacts'); h=data('home'); sp=data('spinoff'); ed=data('education'); n=data('news')['items']
    emails=[]
    for addr in c.get('emails',[]):
        if not re.fullmatch(r'[^\s<>@]+@[^\s<>@]+\.[^\s<>@]+',addr):raise ValueError('Email non valida: '+addr)
        emails.append(f'<p><a class="textlink" href="mailto:{e(addr)}">{e(addr)}</a></p>')
    socials=[]
    if c.get('facebook'):socials.append(f'<article class="panel social"><div class="social-icon">f</div><div><h3>Facebook</h3>{bi(label("Notizie, eventi e attività del laboratorio.","Lab news, events and activities."),"label")}{anchor(url(c["facebook"]),"Segui su Facebook ↗","Follow on Facebook ↗")}</div></article>')
    if c.get('instagram'):socials.append(f'<article class="panel social"><div class="social-icon ig">◎</div><div><h3>Instagram</h3><p>{e(c.get("instagram_handle"))}</p>{anchor(url(c["instagram"]),"Segui su Instagram ↗","Follow on Instagram ↗")}</div></article>')
    logo=img(sp.get('logo'),'Logo ufficiale Agroqualis S.r.l.')
    if not logo and sp.get('logo_url'):logo=f'<img src="{e(url(sp["logo_url"]))}" alt="Logo ufficiale Agroqualis S.r.l." loading="lazy" referrerpolicy="no-referrer" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><strong hidden>Agroqualis S.r.l.</strong>'
    logo=logo or '<strong>Agroqualis S.r.l.</strong>'
    replacements={'LEADERS':''.join(person(x) for x in m if x.get('group')!='phd'),'STUDENTS':''.join(person(x) for x in m if x.get('group')=='phd'),'PROJECTS':''.join(project(x) for x in p),'RESEARCH':''.join(research(x) for x in r),'BENCH':f'<figure class="widephoto">{img(f.get("bench_photo"),get(f,"bench_caption_it"),"loading=lazy")}{bi(f,"bench_caption","figcaption")}</figure>' if f.get('bench_photo') else '', 'PANEL':f'<div class="gallery-panel">{img(f.get("panel_photo"),"Pannello della strumentazione AgrimAQ", "loading=lazy")}{bi(f,"panel_notice",attrs="class=notice")}</div>' if f.get('panel_photo') else '', 'EQUIPMENT':''.join(equipment(x) for x in (f.get('equipment') or [])), 'EMAILS':''.join(emails),'AFFILIATION':bi(c,'affiliation'),'UNIVERSITY':anchor(url(c.get('university_url')),'Sito di Ateneo ↗','University website ↗','btn secondary'),'SOCIAL':'<div class="split">'+''.join(socials)+'</div>','NEWS':'<div class="split news-grid">'+''.join(news(x) for x in sorted(n,key=lambda x:get(x,'date'),reverse=True))+'</div>' if n else '', 'HOME_TAGLINE':bi(h,'tagline',attrs='class=hero-tagline'),'HOME_DESCRIPTION':bi(h,'description'),'HOME_PHOTO':img(h.get('photo'),'Laboratorio AgrimAQ','class="hero-lab"'),'SPIN_DESCRIPTION':bi(sp,'description'),'SPIN_CARD':f'<div class="spin-card"><small>Spin-off</small><div class="agro-logo">{logo}</div>{bi(sp,"tagline")}{anchor(url(sp.get("url")),"Visita agroqualis.it ↗","Visit agroqualis.it ↗","btn")}</div>','EDUCATION':f'<article class="panel" style="margin-top:18px">{bi(ed,"title","h3")}{bi(ed,"description")}{bi(label("Contatti →","Contact →"),"label","a", "class=textlink href=#contact")}</article>'}
    html=(ROOT/'templates/site.html').read_text(encoding='utf-8')
    html=re.sub(r'@@([A-Z_]+)@@',lambda match:replacements[match.group(1)],html)
    (ROOT/'index.html').write_text(html,encoding='utf-8'); print('Built AgrimAQ site')
if __name__=='__main__':main()
