import json,hashlib,subprocess,sys,os,time
ch=json.load(open(sys.argv[1])); outdir=sys.argv[2]; hp=sys.argv[3]
base='https://aip.enaire.es/AIP/'
for attempt in range(6):
    bad=[]
    for ad,v in ch.items():
        for r in v['rows']:
            if not r['pdf']: continue
            p=os.path.join(outdir,os.path.basename(r['pdf']))
            if not os.path.exists(p) or open(p,'rb').read(4)!=b'%PDF': bad.append(r['pdf'])
    print('attempt',attempt,'bad',len(bad),flush=True)
    if not bad: break
    for u in bad:
        time.sleep(4+attempt*3)
        p=os.path.join(outdir,os.path.basename(u))
        subprocess.run(['curl','-sS','--max-time','90','-o',p,base+u])
    time.sleep(20)
res={}
for f in sorted(os.listdir(outdir)):
    d=open(os.path.join(outdir,f),'rb').read()
    res[f]=dict(sha=hashlib.sha256(d).hexdigest(),size=len(d),ok=d[:4]==b'%PDF')
json.dump(res,open(hp,'w'),indent=1)
print([f for f,v in res.items() if not v['ok']])
