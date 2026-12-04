import re
src=open('/home/claude/work/scripts/add5.py',encoding='utf8').read().split('\n')
exec('\n'.join(src[:49]).replace("/out5'","/out6'"))
N[0]=300
its={i['id']:i for i in C['items']}
for id,after in (('251','201'),('252','190')):
    i=doc.rfind('>ERA-'+after+'-');assert i>0
    re_=doc.find('</w:tr>',i)+7;rs=doc.rfind('<w:tr>',0,i)
    doc=doc[:re_]+mkrow(its[id],'F4F4F4' not in doc[rs:re_])+doc[re_:]
def app(prefix,add):
    global doc
    m=re.search(r'(<w:t[^>]*>\t'+re.escape(prefix)+r'[^<]*)(</w:t>)',doc);assert m,prefix
    print(m.group(1)[-40:]);doc=doc[:m.end(1)]+add+doc[m.end(1):]
app('N° 070',' · 251');app('N° 021',' · 252')
cn={c['id']:c['name'] for c in C['cats']}
for cid in ('14','05'):
    t='>'+esc(cn[cid])+'<';i=doc.find(t);assert i>0,t
    m=re.compile(r'\t(\d+) articles').search(doc,i);assert m and m.start()-i<700
    print(cid,m.group(0));doc=doc[:m.start()]+f'\t{int(m.group(1))+1} articles'+doc[m.end():]
print(doc.count('250 articles'),re.findall(r'>([^<]*250[^<]*)<',doc));doc=doc.replace('250 articles disponibles','252 articles disponibles')
open(f'{dst}/word/document.xml','w',encoding='utf8').write(doc)
open(f'{dst}/word/_rels/document.xml.rels','w',encoding='utf8').write(rels)
