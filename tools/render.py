# uso: render.py charts.json pdfdir outdir [solo_archivos.txt]
# Renderiza cada PDF del AIP a JPG (máx 2000 px) + miniatura. Cartas: páginas con contenido apiladas.
# Documentos AD 2 (texto): una imagen por página.
import json,sys,os,subprocess,tempfile,glob
from PIL import Image
ch=json.load(open(sys.argv[1])); pdfdir=sys.argv[2]; out=sys.argv[3]
only=set(open(sys.argv[4]).read().split()) if len(sys.argv)>4 else None
os.makedirs(out,exist_ok=True); os.makedirs(out+'/th',exist_ok=True)
res={}
def words(pdf,p):
    r=subprocess.run(['pdftotext','-f',str(p),'-l',str(p),pdf,'-'],capture_output=True,text=True); return len(r.stdout.split())
def pages(pdf):
    r=subprocess.run(['pdfinfo',pdf],capture_output=True,text=True)
    return int([l for l in r.stdout.splitlines() if l.startswith('Pages')][0].split()[1])
def rend(pdf,p,scale=2000):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['pdftoppm','-f',str(p),'-l',str(p),'-scale-to',str(scale),'-jpeg','-jpegopt','quality=80',pdf,d+'/x'],check=True)
        f=glob.glob(d+'/x*')[0]; return Image.open(f).convert('RGB')
def save(im,base):
    im.save(f'{out}/{base}.jpg',quality=80,optimize=True)
    t=im.copy(); t.thumbnail((104,132)); t.save(f'{out}/th/{base}.jpg',quality=70)
    return im.size
for ad,v in ch.items():
    for r in v['rows']:
        if not r['pdf']: continue
        fn=os.path.basename(r['pdf']); base=fn[:-4]; pdf=os.path.join(pdfdir,fn)
        if only is not None and fn not in only: continue
        n=pages(pdf)
        if r['id'].strip()==f'AD 2 {ad}':  # documento de texto
            outs=[]
            for p in range(1,n+1):
                b=f'{base}_p{p}'; w,h=save(rend(pdf,p,1700),b); outs.append(dict(img=b,w=w,h=h))
            res[fn]=outs
        else:
            ims=[rend(pdf,1)]+[rend(pdf,p) for p in range(2,n+1) if words(pdf,p)>40]
            W=max(i.width for i in ims); H=sum(i.height for i in ims)+30*(len(ims)-1)
            S=Image.new('RGB',(W,H),(200,200,200)); y=0
            for i in ims: S.paste(i,(0,y)); y+=i.height+30
            w,h=save(S,base); res[fn]=[dict(img=base,w=w,h=h)]
        print(fn,len(res[fn]),flush=True)
prev=json.load(open(out+'/render.json')) if os.path.exists(out+'/render.json') else {}
prev.update(res); json.dump(prev,open(out+'/render.json','w'),indent=0)
