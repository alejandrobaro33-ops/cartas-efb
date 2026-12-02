# uso: efb_data.py charts.json hashes.json aip.html prev_data.json|- render.json out_data.json
import json,sys,re,datetime
ch=json.load(open(sys.argv[1])); hs=json.load(open(sys.argv[2]))
h=open(sys.argv[3],encoding='utf-8',errors='ignore').read()
prev=json.load(open(sys.argv[4])) if sys.argv[4]!='-' else None
rd=json.load(open(sys.argv[5]))
m=re.search(r'automaticamente WEF !-->\s*(.*?)<!--',h,re.S); act=m.group(1).strip() if m else ''
today=datetime.date.today(); T=today.isoformat(); KEEP=28
def cat(i):
    for k,c in (('SID','Salida'),('STAR','Llegada'),('IAC','Aproximación'),('PATC','Aproximación'),('VAC','Otras')):
        if f' {k} ' in i+' ': return c
    return 'Aeródromo'
old={}
if prev:
    for e in prev['aip']+prev.get('removed',[]): old.setdefault(e['pdf'],e)
out=[];changes=[];seen=set()
for ad,v in ch.items():
    for r in v['rows']:
        if not r['pdf']: continue
        fn=r['pdf'].split('/')[-1]; sha=hs[fn]['sha']; seen.add(fn)
        p=old.get(fn); mark=None; md=None
        if prev is not None:
            if p is None: mark='NUEVA'; md=T; changes.append(f"{ad} {r['id']} ({r['desc']}): NUEVA")
            elif p['sha']!=sha: mark='ACTUALIZADA'; md=T; changes.append(f"{ad} {r['id']} ({r['desc']}): ACTUALIZADA")
            elif p.get('mark') and p.get('mark')!='RETIRADA' and (today-datetime.date.fromisoformat(p['mark_date'])).days<KEEP: mark=p['mark']; md=p['mark_date']
        pgs=rd[fn]
        for k,pg in enumerate(pgs):
            nm=r['desc'] if r['id'].strip()!=f'AD 2 {ad}' else f"AD 2 · Datos del aeródromo · pág. {k+1}"
            if r['id'].strip()!=f'AD 2 {ad}': nm=r['desc'].replace(' - ',' · ')
            out.append(dict(ap=ad,src='AIP ENAIRE',id=r['id'],name=nm,cat=cat(r['id']),img='aip/'+pg['img']+'.jpg',th='aip/th/'+pg['img']+'.jpg',w=pg['w'],h=pg['h'],pdf=fn,url='https://aip.enaire.es/AIP/'+r['pdf'],sha=sha,mark=mark,mark_date=md))
removed=[]
if prev:
    for fn,p in old.items():
        if fn in seen: continue
        if p.get('mark')=='RETIRADA':
            if (today-datetime.date.fromisoformat(p['mark_date'])).days<KEEP: removed.append(p)
        else:
            removed.append(dict(p,mark='RETIRADA',mark_date=T)); changes.append(f"{p['ap']} {p['id']}: RETIRADA")
hist=(prev or {}).get('history',[])
if changes: hist=[dict(date=T,aip=act,changes=sorted(set(changes)))]+hist
json.dump(dict(meta=dict(aip_actualizado=act,last_check=datetime.datetime.now().strftime('%d-%m-%Y %H:%M'),mine_loaded='01-12-2026'),aip=out,removed=removed,history=hist[:60]),open(sys.argv[6],'w'),ensure_ascii=False,indent=0)
print('CAMBIOS:',sorted(set(changes)) or 'ninguno','| AIP:',act)
