#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""The list of shipped components in LICENSING.md, made from the images.

  record  read every module and file in the recorded release's images and write
          manifests/shipped-components.json, then the table. Run it after
          tools/record_desktop_release.py.
  table   rewrite the table in LICENSING.md from that manifest
  check   (default) fail if the table or the manifest is stale, a shipped
          component has no provenance record, a relative link in the provenance
          documents is broken, or a manifest they name doesn't exist

The images are taken from build/, or from dist/arclibre-VERSION/, and must have
the hashes in manifests/arclibre-desktop-release.json. Component origins come
from the import manifests; what those can't say is in the tables below.
"""
import hashlib,json,re,struct,sys
from paths import REPO
sys.path.insert(0,str(REPO/'tests'))
from verify_filer_disc import read_directory
RECORD=REPO/'manifests/shipped-components.json';DOC=REPO/'LICENSING.md'
START='<!-- component table: tools/component_table.py -->';END='<!-- end of component table -->'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads((REPO/p).read_text())
RELEASE=read('manifests/arclibre-desktop-release.json')
def images():
 v=RELEASE['version'];d=f'dist/arclibre-{v}/';m=d+f'machines/arclibre-{v}-'
 return [('2 MB ROM','rom',RELEASE['rom_sha256'],['build/arclibre/arclibre.rom',d+f'arclibre-{v}-2mb.rom']),
  ('4 MB ROM','rom',RELEASE['rom_4m_sha256'],['build/arclibre-4m/arclibre.rom',d+f'arclibre-{v}-4mb.rom']),
  ('Extras floppy','disc',RELEASE['extras_disc_sha256'],['build/extras-disc/arclibre-extras.adf',d+f'arclibre-{v}-2mb-extras.adf']),
  *[(f'{app} demo hard disc','disc',None,[m+file,f'build/app-workflows/{app.lower()}-cold-1/test.hdf']) for app,file in [('Edit','demo.hdf'),('Draw','draw-demo.hdf'),('Paint','paint-demo.hdf')]]]

# Module title -> directory under src/, where the release's module list (which
# names the 2 MB ROM's) doesn't give it: discs, the 4 MB ROM, and build names.
SOURCE={'Kernel':'Kernel','!Alarm':'Alarm','PDriver':'PDriver','PDriverDP':'PDModules','PDriverPS':'PDModules','PDumperSupport':'PDumperSpt',
 'PDumperDM':'PDumpers','PDumperLJ':'PDumpers','DOSFS':'DOSFS'}
RENAME={'SharedCLib':'RISC_OSLib','Edit':'EditApp','BASICTrans':'BASIC'}
# Everything on a disc that isn't a module, by its first directory or file name.
# (row title, source directory, file holding the version, pattern)
FILES={'!Alarm':('!Alarm','Alarm','src/Alarm/Resources/UK/Messages',r'AlarmID:(.*)'),
 '!Printers':('!Printers','PrinterManager','src/PrinterManager/UK/Messages',r'VSN:(.*)'),
 'PrintDefs':('Printer definitions','PrintDefs',None,None),
 '!System':('!System','ArcLibre/system/System',None,None),'!Scrap':('!Scrap','ArcLibre/system/Scrap',None,None),
 'ReadMe':('Disc ReadMe','ArcLibre',None,None),
 **{n:('Demonstration documents','ArcLibre',None,None) for n in ['Document','DrawDoc','PaintSrc','PaintDoc']}}
ACORN='Recovered Acorn source';NEW='New ArcLibre code'
ORIGIN={'FPEmulator':"Other third-party source: ARM's emulator core, with its RISC OS wrapper",
 'Squash':'Recovered Acorn source and Jon Thackray\'s codec',
 'DOSFS':'Recovered Acorn source; module header, boot sector and relocation code are new ArcLibre code',
 'ArcConfigure':'New ArcLibre code; nine icons are recovered Acorn artwork',
 'ArcCalc':NEW,'ArcPalette':NEW,'ARM3Support':NEW,'ArcLibre/system/System':NEW,'ArcLibre/system/Scrap':NEW,'ArcLibre':'New ArcLibre text or test documents'}
INDEPENDENT='docs/provenance/independent-components.md'
LICENCE={'cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30':'Apache-2.0',
}
# Components whose terms are not just the Apache text in their LICENSE file.
TERMS={'FPEmulator':'BSD-3-Clause and Apache-2.0','Squash':'BSD-3-Clause and Apache-2.0','SprExtend':'Apache-2.0, with other notices in its LICENSE',
 'UK':'Apache-2.0 (file notices; no LICENSE file)'}
ASSESSMENT={'FPEmulator':'licenses/FPEmulator-assessment.md','UK':'licenses/UK-assessment.md'}
for c in ['Wimp','FontManager','ROMFonts','Colours','DrawMod','Super','Hourglass']:ASSESSMENT[c]='licenses/desktop/ASSESSMENT.md'

def rom_modules(b):
 """(title, help, bytes, data) of the kernel and each module in its chain."""
 def word(o):return struct.unpack_from('<I',b,o)[0]
 def text(o):return b[o:b.index(0,o)].decode('latin1')
 first=RELEASE['modules'][0];at=first['base']-0x3800000-4
 assert word(at)==first['length']+4,'module chain not where the release record puts it'
 kernel=b[:at];i=kernel.index(b'MOS Utilities\t');rows=[('Kernel',text(i),len(kernel),kernel)]
 while word(at):
  data=b[at+4:at+word(at)];rows.append((text(at+4+word(at+20)),text(at+4+word(at+24)),len(data),data));at+=word(at)
 assert not any(b[at:]),'data after the module chain'
 return rows

def disc_files(b,address=4,prefix=''):
 for name,e in read_directory(b,address).items():
  if e['attributes']&8:yield from disc_files(b,e['address'],prefix+name+'.')
  else:yield prefix+name,(e['load']>>8)&0xfff,b[e['address']*256:e['address']*256+e['length']]

def version(help_text):
 m=re.search(r'(\d+\.\d+)[^(]*\(([^)]*)\)',help_text);assert m,help_text
 return f'{m[1]} ({m[2]})'

def inventory():
 titles={m['title']:RENAME.get(m['component'],m['component']) for m in RELEASE['modules']}|SOURCE;result=[]
 for name,kind,digest,candidates in images():
  found=[(p,(REPO/p).read_bytes()) for p in candidates if (REPO/p).exists()]
  found=[(p,b) for p,b in found if digest in (None,sha(b))]
  assert found,(name,'no image with the recorded hash',digest,candidates)
  b=found[0][1];rows=[]
  def module(title,help_text,data,path=None):
   assert title in titles,(name,title,'unknown component: add it to tools/component_table.py')
   rows.append(dict(title=title,source=titles[title],version=version(help_text),kind='module',bytes=len(data),sha256=sha(data),**({'path':path} if path else {})))
  if kind=='rom':
   for title,help_text,size,data in rom_modules(b):module(title,help_text,data)
   if name=='2 MB ROM':assert [(r['title'],r['sha256']) for r in rows[1:]]==[(m['title'],m['sha256']) for m in RELEASE['modules']],'module list differs from the release record'
  else:
   groups={}
   for path,filetype,data in disc_files(b):
    if filetype==0xffa:
     t,h=struct.unpack_from('<2I',data,16);text=lambda o:data[o:data.index(0,o)].decode('latin1');module(text(t),text(h),data,path)
    else:groups.setdefault(path.split('.')[0],[]).append((path,data))
   merged={}
   for top,files in groups.items():
    assert top in FILES,(name,top,'unknown file: add it to tools/component_table.py')
    merged.setdefault(FILES[top],[]).extend(files)
   for (title,source,where,pattern),files in merged.items():
    v=re.search(pattern,(REPO/where).read_text('latin1'))[1].strip() if where else '–'
    rows.append(dict(title=title,source=source,version=v,kind='files',files=len(files),bytes=sum(len(d) for _,d in files),sha256=sha(b''.join(sha(d).encode() for _,d in sorted(files)))))
  assert len({(r['title'],r['kind']) for r in rows})==len(rows),(name,'a component appears twice')
  result.append(dict(name=name,sha256=sha(b),bytes=len(b),components=rows))
 return dict(note='Generated from the release images by tools/component_table.py.',version=RELEASE['version'],images=result)

def manifest_index():
 """{component: manifest with the most of its files at a pinned revision}"""
 counts={}
 for p in sorted((REPO/'manifests').glob('*.json')):
  d=json.loads(p.read_text());rows=d.get('files',[]) if isinstance(d,dict) else d
  if p.name=='fpemulator.json':counts.setdefault('FPEmulator',{})[p.name]=len(rows)
  for r in rows if isinstance(rows,list) else []:
   if isinstance(r,dict) and r.get('component') and r.get('path') and (r.get('revision') or r.get('origin') or r.get('upstream_sha256')):
    c=counts.setdefault(r['component'],{});c[p.name]=c.get(p.name,0)+1
 return {c:max(sorted(v),key=v.get) for c,v in counts.items()}

def provenance(source,index,pins):
 """(origin, licence, [evidence files]); fails rather than guess."""
 new=source.startswith('Arc') or source=='ARM3Support'
 evidence=['manifests/'+index[source]] if source in index else []
 # This manifest has the file hashes only; the revisions are in the cohort's.
 if evidence==['manifests/desktop-inputs.json']:evidence.append('manifests/desktop-cohort.json')
 if source=='Podule':evidence.append(INDEPENDENT)
 if source=='ArcPalette':evidence=['manifests/components.json']
 if new:evidence.append(INDEPENDENT) if source!='ArcLibre' else evidence.append('manifests/shipped-components.json')
 if source in ASSESSMENT:evidence.append(ASSESSMENT[source])
 if source=='SprExtend':evidence.append('src/SprExtend/LICENSE')
 if source=='DOSFS':evidence+=[INDEPENDENT,'docs/provenance/drlink-relocation.md']
 assert evidence,(source,'no provenance record')
 if not new:assert source in pins,(source,'no pinned upstream revision')
 licence=REPO/'src'/source/'LICENSE'
 if source in TERMS:terms=TERMS[source]
 elif new:terms='Apache-2.0'
 else:
  assert licence.exists() and LICENCE.get(sha(licence.read_bytes())),(source,'licence not recognised')
  terms='Apache-2.0'
 for e in evidence:assert (REPO/e).exists(),(source,e,'missing')
 return ORIGIN.get(source,ACORN),terms,evidence

def table():
 record=read('manifests/shipped-components.json');index=manifest_index();pins=set()
 for p in (REPO/'manifests').glob('*.json'):
  d=json.loads(p.read_text())
  if p.name=='fpemulator.json':pins.add('FPEmulator')
  for r in (d.get('files',[]) if isinstance(d,dict) else d):
   if isinstance(r,dict) and re.fullmatch('[0-9a-f]{40}',str(r.get('revision'))):pins.add(r.get('component'))
 rows={}
 for image in record['images']:
  for c in image['components']:rows.setdefault((c['title'],c['version'],c['source'],c['kind']),[]).append(image['name'])
 names={(t,v,s,k):t+(' (application files)' if k=='files' and any(x[0]==t and x[3]=='module' for x in rows) else '') for t,v,s,k in rows}
 out=['| Component | Version | Shipped in | Origin | Licence | Evidence |','|---|---|---|---|---|---|']
 for key,where in sorted(rows.items(),key=lambda x:(x[0][0]!='Kernel',x[0][0].lstrip('!').lower(),x[0][3],x[0][1])):
  origin,terms,evidence=provenance(key[2],index,pins)
  links=', '.join('[%s](%s)'%({'shipped-components':'contents','LICENSE':'licence','ASSESSMENT':'assessment'}.get(e.rsplit('/',1)[1].rsplit('.',1)[0],e.rsplit('/',1)[1].rsplit('.',1)[0]),e) for e in evidence)
  shown='3.60 source; reports '+key[1] if key[0]=='Kernel' else key[1]
  out.append('| '+' | '.join([names[key],shown,', '.join(where),origin,terms,links])+' |')
 counts=', '.join('%s %d'%(i['name'],len(i['components'])) for i in record['images'])
 return f"ArcLibre {record['version']}. Components in each image: {counts}.\n\n"+'\n'.join(out)

def document(text):
 s=DOC.read_text();assert s.count(START)==s.count(END)==1,'table markers'
 return s[:s.index(START)+len(START)]+'\n\n'+text+'\n\n'+s[s.index(END):]

def links():
 bad=[]
 slug=lambda h:re.sub(r'[^\w\- ]','',re.sub(r'[`*]|\]\([^)]*\)|\[','',h).lower()).strip().replace(' ','-')
 for doc in [DOC,REPO/'README.md',*sorted((REPO/'docs/provenance').glob('*.md'))]:
  s=doc.read_text()
  for target in re.findall(r'\]\(([^)\s]+)\)',s):
   if re.match(r'[a-z]+:',target):continue
   path,_,anchor=target.partition('#');p=(doc.parent/path).resolve() if path else doc
   if not p.exists():bad.append((doc.name,target))
   elif anchor and anchor not in {slug(h) for h in re.findall(r'^#+ (.*)$',p.read_text(),re.M)}:bad.append((doc.name,target,'no such heading'))
  for n in set(re.findall(r'manifests/([\w.-]+\.json)',s))|set(re.findall(r'`([\w-]+-inputs\.json)`',s)):
   if not (REPO/'manifests'/n).exists():bad.append((doc.name,'manifests/'+n))
 return bad

def check():
 record=read('manifests/shipped-components.json');want={n:d for n,_,d,_ in images() if d}
 assert record['version']==RELEASE['version'] and all(i['sha256']==want.get(i['name'],i['sha256']) for i in record['images']) and {i['name'] for i in record['images']}=={x[0] for x in images()},'manifests/shipped-components.json is not for the recorded release: run tools/component_table.py record'
 try:current=inventory()
 except AssertionError as e:
  if 'no image with the recorded hash' not in str(e):raise
  print('release images not here; checked against the recorded inventory only')
 else:assert current==record,'manifests/shipped-components.json differs from the images: run tools/component_table.py record'
 assert document(table())==DOC.read_text(),'the table in LICENSING.md is stale: run tools/component_table.py table'
 assert not links(),('broken links',links())
 print('component table and provenance links: PASS')

if __name__=='__main__':
 mode=sys.argv[1] if len(sys.argv)>1 else 'check';assert mode in ('record','table','check'),__doc__
 if mode=='record':RECORD.write_text(json.dumps(inventory(),indent=1,ensure_ascii=False)+'\n')
 if mode!='check':DOC.write_text(document(table()))
 check()
