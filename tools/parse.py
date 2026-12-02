import re,json,sys
h=open(sys.argv[1],encoding='utf-8',errors='ignore').read()
out={}
for ad in ['LESA','LEVD','LELN','LEGT']:
    s=h.find(f'<a id="{ad}" class="anclaSeccion')
    e=h.find('</table>',s)
    blk=h[s:e]
    name=re.search(r'conDescripcion">([^<]*)',blk).group(1)
    rows=[]
    for tr in re.findall(r'<tr.*?</tr>',blk,re.S):
        idm=re.search(r'<td class="id"[^>]*>([^<]*)</td>',tr)
        cm=re.search(r'<td class="CM">(.*?)</td>',tr,re.S)
        de=re.search(r'<td class="desc"[^>]*>([^<]*)</td>',tr)
        pdf=re.search(r'href="([^"]+\.pdf)"',tr)
        rows.append(dict(id=idm.group(1).strip(),cm=re.sub('<[^>]+>','',cm.group(1)).strip() if cm else '',cmraw=cm.group(1).strip() if cm else '',desc=de.group(1).strip(),pdf=pdf.group(1) if pdf else None))
    out[ad]=dict(name=name,rows=rows)
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False,indent=1)
for ad,v in out.items():
    print(ad,v['name'],len(v['rows']))
    for r in v['rows']: print('  ',r['id'],'|',r['desc'],'|CM:',r['cmraw'][:60])
