import re,os,shutil,json
from PIL import Image
W='/home/claude/work';dst=f'{W}/out5'
C=json.load(open(f'{W}/content_seed.json'))
new=[i for i in C['items'] if i['sort']>=207]
AFTER={'06':'192','14':'193','17':'105','19':'134','21':'155','24':'185','22':'196','23':'199','20':'146','10':'055'}
esc=lambda s:s.replace('&','&amp;').replace('<','&lt;')
orig=open(f'{W}/x/word/document.xml',encoding='utf8').read()
rows=re.findall(r'<w:tr>.*?</w:tr>',orig,flags=re.S)
tpl=[r for r in rows if 'ERA-007-01' in r][0]
gray=[r for r in rows if 'ERA-006-01' in r][0]
gcells=[i for i,c in enumerate(re.findall(r'<w:tc>.*?</w:tc>',gray,flags=re.S)) if 'F4F4F4' in c]
SHD='<w:shd w:fill="F4F4F4" w:color="auto" w:val="clear"/>'
doc=open(f'{dst}/word/document.xml',encoding='utf8').read()
rels=open(f'{dst}/word/_rels/document.xml.rels',encoding='utf8').read()
hdr=[r for r in re.findall(r'<w:tr>.*?</w:tr>',doc,flags=re.S) if 'ÉLÉMENT' in r][0];print([re.sub(r'<[^>]+>','',c) for c in re.findall(r'<w:tc>.*?</w:tc>',hdr,flags=re.S)])
MAXW,MAXH=int(2.4*360000),int(2.0*360000);N=[100]
def photo(pc,id):
    global rels
    N[0]+=1;n=N[0];f=f'{W}/site/img/{id}.jpg';name=f'era_{id}.jpg';rid=f'rIdEraN{n}'
    shutil.copy(f,f'{dst}/word/media/{name}')
    rels=rels.replace('</Relationships>',f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{name}"/></Relationships>')
    w,h=Image.open(f).size;s=min(MAXW/w,MAXH/h);cx,cy=int(w*s),int(h*s)
    dr=(f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
        f'<wp:docPr id="{6000+n}" name="Photo {id}" descr="Photo {id}"/><wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        f'<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="{6000+n}" name="{name}"/><pic:cNvPicPr/></pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>')
    npc=re.sub(r'<w:r>(?:(?!</w:r>).)*<w:t[^>]*>PHOTO</w:t></w:r>',lambda _:dr,pc,flags=re.S)
    return npc.replace('<w:shd w:fill="EFEFEF"','<w:shd w:fill="FFFFFF"')
def settext(cell,txt):
    k=[0]
    def f(m):
        k[0]+=1
        return f'<w:t xml:space="preserve">{esc(txt)}</w:t>' if k[0]==1 else '<w:t></w:t>'
    return re.sub(r'<w:t[^>]*>[^<]*</w:t>',f,cell)
def mkrow(it,makegray):
    cells=re.findall(r'<w:tc>.*?</w:tc>',tpl,flags=re.S);nc=list(cells);id=it['id'];u=it['units']
    nc[0]=settext(cells[0],id);nc[1]=settext(cells[1],it['name']);nc[2]=settext(cells[2],it['descr'])
    if it['img']:nc[3]=photo(cells[3],id)
    c4=cells[4].replace('ERA-007-01',f'ERA-{id}-01'+(f' → {u:02d}' if u>1 else ''))
    if u>1:assert '1 unité' in c4;c4=c4.replace('1 unité',f'{u} unités')
    nc[4]=c4
    if makegray:
        for g in gcells: nc[g]=nc[g].replace('</w:tcBorders>','</w:tcBorders>'+SHD,1)
    row=tpl
    for a,b in zip(cells,nc): row=row.replace(a,b,1)
    return row
state={}
for it in new:
    if it['cat'] not in AFTER:continue
    after=AFTER[it['cat']];anchor=state.get(after,f'ERA-{after}-01')
    i=doc.rfind('>'+anchor.rsplit('-',1)[0]+'-');assert i>0,anchor
    re_=doc.find('</w:tr>',i)+7;rs=doc.rfind('<w:tr>',0,i)
    doc=doc[:re_]+mkrow(it,'F4F4F4' not in doc[rs:re_])+doc[re_:]
    state[after]=f"ERA-{it['id']}-01"
# nouvelles sections 26 et 27, après les packs
k=doc.rfind('>ALIMENTATION<');hs=doc.rfind('<w:p><w:pPr><w:pStyle w:val="Heading1"/>',0,k);he=doc.find('</w:p>',k)+6
head=doc[hs:he];ts=doc.find('<w:tbl>',he);te=doc.find('</w:tr>',ts)+7;thead=doc[ts:te]
assert '>24  <' in head and '\t6 articles' in head
secs=''
for cid,title in (('26','CAGES, POIGNÉES &amp; RIGS'),('27','FILTRES')):
    its=[i for i in new if i['cat']==cid]
    h=head.replace('>24  <',f'>{cid}  <').replace('>ALIMENTATION<',f'>{title}<').replace('\t6 articles',f'\t{len(its)} articles')
    secs+=h+thead+''.join(mkrow(it,n%2==1) for n,it in enumerate(its))+'</w:tbl>'
p=doc.find('>PACKS TOURNAGE<',he);e=doc.find('</w:tbl>',p)+8
doc=doc[:e]+secs+doc[e:]
# sommaire
def app(prefix,add):
    global doc
    m=re.search(r'(<w:t[^>]*>\t'+re.escape(prefix)+r'[^<]*)(</w:t>)',doc);assert m,prefix
    doc=doc[:m.end(1)]+add+doc[m.end(1):]
for pre,add in [('N° 032',' · 200'),('N° 070',' · 201'),('N° 096',' · 202'),('N° 119',' · 203'),('N° 147',' · 204 · 243'),('N° 180',' · 205 – 213 · 230'),('N° 156',' · 228 · 241'),('N° 169',' · 229 · 244 – 246'),('N° 135',' · 242'),('N° 052',' · 247 – 250')]:app(pre,add)
i=doc.find('N° 180 – 185');ps=doc.rfind('<w:p>',0,i);ps2=doc.rfind('<w:p ',0,i);ps=max(ps,ps2);pe=doc.find('</w:p>',i)+6;sp=doc[ps:pe]
assert '>Alimentation<' in sp,re.sub(r'<[^>]+>','|',sp)
j=doc.find('>Packs tournage<');je=doc.find('</w:p>',j)+6
add=''
for cid,t,r in (('26','Cages, poignées &amp; rigs','N° 214 – 227'),('27','Filtres','N° 231 – 240')):
    x=sp.replace('>Alimentation<',f'>{t}<');x=re.sub(r'>24(\s*)<',lambda m:f'>{cid}{m.group(1)}<',x,count=1);x=re.sub(r'>\tN° 180[^<]*<',f'>\t{r}<',x);add+=x
doc=doc[:je]+add+doc[je:]
# compteurs
cn={c['id']:c['name'] for c in C['cats']}
import collections
cnt=collections.Counter(i['cat'] for i in new if i['cat'] in AFTER)
for cid,n in cnt.items():
    t='>'+esc(cn[cid])+'<';i=doc.find(t);assert i>0,t
    m=re.compile(r'\t(\d+) articles').search(doc,i);assert m and m.start()-i<700,(t,)
    doc=doc[:m.start()]+f'\t{int(m.group(1))+n} articles'+doc[m.end():]
assert doc.count('199 articles disponibles')==1;doc=doc.replace('199 articles disponibles','250 articles disponibles')
print([m for m in re.findall(r'>([^<]*25 catégories[^<]*)<',doc)][:3], re.findall(r'>([^<]*catégories[^<]*)<',doc)[:5])
open(f'{dst}/word/document.xml','w',encoding='utf8').write(doc)
open(f'{dst}/word/_rels/document.xml.rels','w',encoding='utf8').write(rels)
print('ok',len(new))
