#!/usr/bin/env python3
# Revisión diaria del AIP de ENAIRE (LESA, LEVD, LELN, LEGT) para la web app.
# Uso (desde la raíz del repo): python3 tools/update_aip.py
# Actualiza aip/*.jpg, aip/data.json, aip/render.json y precache.json. No necesita la contraseña:
# el AIP es público y va sin cifrar. Imprime "CAMBIOS: ..." o "SIN CAMBIOS".
import json,os,sys,subprocess,hashlib,time,shutil,io
from PIL import Image
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'));T=os.path.join(R,'tools');W='/tmp/aipwork'
os.makedirs(W+'/pdf',exist_ok=True);os.makedirs(W+'/out/th',exist_ok=True)
def run(*a): subprocess.run([sys.executable,'-I',*a],check=True)
for i in range(6):
    subprocess.run(['curl','-sS','--max-time','60','-o',W+'/aip.html','https://aip.enaire.es/AIP/AIP-es.html'])
    if os.path.getsize(W+'/aip.html')>100000: break
    time.sleep(60)
else: sys.exit('No se pudo descargar el índice del AIP')
run(f'{T}/parse.py',W+'/aip.html',W+'/charts.json')
prev=json.load(open(f'{R}/aip/data.json'))
for i in range(3):
    out=subprocess.run([sys.executable,'-I',f'{T}/retry.py',W+'/charts.json',W+'/pdf',W+'/hashes.json'],capture_output=True,text=True).stdout.strip().splitlines()
    if out and out[-1].strip()=='[]': break
    time.sleep(120)
hs=json.load(open(W+'/hashes.json'))
old={x['pdf']:x['sha'] for x in prev['aip']}
for k,v in list(hs.items()):
    if not v and k in old: hs[k]=old[k]
json.dump(hs,open(W+'/hashes.json','w'))
changed=[k for k,v in hs.items() if old.get(k)!=v]
open(W+'/changed.txt','w').write('\n'.join(changed))
gone=[k for k in old if k not in hs]
if not changed and not gone:
    print('SIN CAMBIOS');sys.exit(0)
if os.path.exists(f'{R}/aip/render.json'): shutil.copy(f'{R}/aip/render.json',W+'/out/render.json')
if changed: run(f'{T}/render.py',W+'/charts.json',W+'/pdf',W+'/out',W+'/changed.txt')
run(f'{T}/efb_data.py',W+'/charts.json',W+'/hashes.json',W+'/aip.html',f'{R}/aip/data.json',W+'/out/render.json',W+'/data.json')
new=json.load(open(W+'/data.json'))
def jpeg(src,path):
    txt='_es_p' in path;im=Image.open(src).convert('L' if txt else 'RGB')
    mw=104 if '/th/' in path else (1100 if txt else 1800)
    if im.width>mw: im=im.resize((mw,int(im.height*mw/im.width)))
    b=io.BytesIO();im.save(b,'JPEG',quality=60 if mw==104 else (48 if txt else 58),optimize=True,progressive=True);return b.getvalue()
os.makedirs(f'{R}/aip/th',exist_ok=True)
for x in new['aip']:
    for p in (x['img'],x['th']):
        src=os.path.join(W,'out',p[4:])  # p = aip/<nombre>.jpg -> out/<nombre>.jpg
        if os.path.exists(src): open(f'{R}/{p}','wb').write(jpeg(src,p))
keep=set()
for x in new['aip']+new.get('removed',[]):
    if os.path.exists(f"{R}/{x['img']}"): keep|={x['img'],x['th']}
for dp,_,fs in os.walk(f'{R}/aip'):
    for f in fs:
        rel=os.path.relpath(os.path.join(dp,f),R)
        if f.endswith('.jpg') and rel not in keep: os.remove(os.path.join(dp,f))
json.dump(new,open(f'{R}/aip/data.json','w'),ensure_ascii=False,separators=(',',':'))
shutil.copy(W+'/out/render.json',f'{R}/aip/render.json')
pc=json.load(open(f'{R}/precache.json'))
files=[f for f in pc['files'] if not f.startswith('aip/')]+sorted(k for k in keep if os.path.exists(f'{R}/{k}'))
v=hashlib.sha256(open(f'{R}/db.bin','rb').read()+open(f'{R}/aip/data.json','rb').read()+open(f'{R}/index.html','rb').read()).hexdigest()[:12]
json.dump(dict(v=v,files=files),open(f'{R}/precache.json','w'))
marked=[f"{x['ap']} · {x['name']} ({x['mark']})" for x in new['aip'] if x.get('mark') and x.get('mark_date')==time.strftime('%Y-%m-%d')]
print('EDICION:',new['meta'].get('aip_actualizado'))
print('CAMBIOS: '+'; '.join(marked) if marked else 'CAMBIOS: (ver aip/data.json)')
