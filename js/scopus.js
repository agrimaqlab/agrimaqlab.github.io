
async function loadScopusProfiles(){
 if(location.protocol==='file:')return;
 try { const r=await fetch('./scopus-profiles.json',{cache:'no-cache'});if(!r.ok)return;const data=await r.json();
 document.querySelectorAll('[data-scopus-orcid]').forEach(a=>{const ids=data[a.dataset.scopusOrcid]; if(!Array.isArray(ids)||ids.length!==1||!/^\d{7,15}$/.test(ids[0]))return;
 a.href='https://www.scopus.com/authid/detail.uri?authorId='+ids[0];a.dataset.it='Scopus';a.dataset.en='Scopus';a.textContent='Scopus';});
 } catch(e){}
}loadScopusProfiles();
