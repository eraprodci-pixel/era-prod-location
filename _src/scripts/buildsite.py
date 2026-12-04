import json,os,base64
os.chdir('/home/claude/work')
t=open('site/template.html',encoding='utf8').read()
content=json.load(open('content_seed.json'))
supa=json.load(open('supa.json')) if os.path.exists('supa.json') else {'url':'','key':''}
batches=[{'key':'import_2026_12_02','cats':[c for c in content['cats'] if c['id'] in ('26','27')],'items':[i for i in content['items'] if 207<=i['sort']<=257],'combos':[{k:v for k,v in c.items() if k!='id'} for c in content['combos'] if c['id']>74],'prices':[['053',10000],['055',10000],['067',10000]]}]
ph=json.load(open('photos_2026_12_03.json'))
batches[0]['items']=[dict(i,img='') if i['id'] in ph else i for i in batches[0]['items']]
batches[0]['combos']=[c for c in batches[0]['combos'] if c['img']<'combos/c085']
batches.append({'key':'import_2026_12_03','cats':[],'items':[],'combos':[{k:v for k,v in c.items() if k!='id'} for c in content['combos'] if 'combos/c085'<=c['img']<'combos/c089'],'prices':[],'imgs':[[i,'img/'+i+'.jpg'] for i in ph]})
SFIX=[['phone2','+225 07 47 04 32 03','+225 07 06 01 15 53']]
batches.append({'key':'import_2026_12_03b','cats':[],'items':[],'combos':[],'prices':[],'settings':SFIX})
batches.append({'key':'import_2026_12_03c','cats':[],'items':[i for i in content['items'] if 258<=i['sort']<=259],'combos':[],'prices':[]})
bd=json.load(open('batch_d.json'))
batches.append({'key':'import_2026_12_03d','cats':[c for c in content['cats'] if c['id']=='28'],'items':[i for i in content['items'] if i['sort']>=260],'combos':[{k:v for k,v in c.items() if k!='id'} for c in content['combos'] if c['img']>='combos/c089'],'prices':bd['prices'],'patch':bd['patch'],'imgs':[['058','img/058.jpg']]})
BJ=json.dumps(batches,ensure_ascii=False).replace('</','<\\/')
base=(t.replace('__SFIX__',json.dumps(SFIX)).replace('__PH__',json.dumps(ph)).replace('__BATCHES__',BJ).replace('__CONTENT__',json.dumps(content,ensure_ascii=False).replace('</','<\\/'))
       .replace('__SUPA_URL__',supa['url']).replace('__SUPA_KEY__',supa['key']))
open('site/index.html','w',encoding='utf8').write(base.replace('__IMGS__','null').replace('__CBIMG__','null').replace('__HDESK__','cover/hero-d.jpg').replace('__HMOB__','cover/hero-m.jpg'))
imgs={f[:-4]:'data:image/jpeg;base64,'+base64.b64encode(open('site/img/'+f,'rb').read()).decode() for f in sorted(os.listdir('site/img'))}
cbimg={c['img']:'data:image/jpeg;base64,'+base64.b64encode(open('site/'+c['img'],'rb').read()).decode() for c in content['combos']}
hv='data:image/jpeg;base64,'+base64.b64encode(open('site/cover/hero-d.jpg','rb').read()).decode();hp='data:image/jpeg;base64,'+base64.b64encode(open('site/cover/hero-m.jpg','rb').read()).decode()
# l'aperçu Claude ne peut pas joindre la base : il reste sur le catalogue intégré
art=base.replace("const SUPA={url:'"+supa['url']+"',key:'"+supa['key']+"'}","const SUPA={url:'',key:''}")
open('artifact/index.html','w',encoding='utf8').write(art.replace('__IMGS__',json.dumps(imgs)).replace('__CBIMG__',json.dumps(cbimg)).replace('__HDESK__',hv).replace('__HMOB__',hp))
a=open('site/admin_template.html',encoding='utf8').read()
open('site/admin.html','w',encoding='utf8').write(a.replace('__BATCHES__',BJ).replace('__SUPA_URL__',supa['url']).replace('__SUPA_KEY__',supa['key']).replace('__LOGO__',open('scripts/logo.b64').read()))
print('built')
