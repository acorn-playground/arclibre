#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Keep a private, verifiable copy of every upstream repository ArcLibre pins.

  list    print the repositories and pinned revisions (no network)
  fetch   mirror each repository into DIRECTORY/mirrors, one at a time
  verify  git fsck, pinned revisions, pinned file hashes and licence evidence;
          then bundle each repository and write manifests/upstream-archive.json
  restore-test NAME...
          clone the named bundles (or --all) offline and repeat the checks

  python3 tools/archive_upstreams.py fetch DIRECTORY [--pause SECONDS] [--only TEXT]

DIRECTORY must be outside this repository: the archives are private evidence
and are never committed or published. The list comes from the manifests, the
provenance document and the pins in EXTRA below.

Re-running fetch is safe. Nothing is ever pruned: a ref that has gone upstream
stays here, and a ref that has moved keeps its old value under
refs/superseded/<old commit>/ before the new one is taken. Repositories not yet
archived are fetched first, and after three failures in a row fetch stops
rather than keep asking a server that is down; run it again later.
"""
import argparse,collections,concurrent.futures,hashlib,json,os,pathlib,re,shutil,subprocess,sys,tempfile,time
from paths import REPO
# RISC OS Open's GitLab. It was offline when the sources were first pinned, from
# the 4corn mirror of it; the commit hashes are the same in both.
ROOL='https://gitlab.riscosopen.org/RiscOS/'
# Pins recorded in documents or build tools rather than in a manifest.
EXTRA=[
 (ROOL+'Tools/Sources/tokenise','d6ea854482663935562dc4c1bc2cde4bf3b570aa','third_party/README.md'),
 (ROOL+'Sources/Internat/Territory/TerritoryModule','24e19b0ecea527441e5c72a8c945e6a1c6be99d9','licenses/uk-resource-provenance/provenance.json'),
 (ROOL+'Sources/Video/Render/ScrBlank','4e46226be050754707e7ba8a2eacb5228d7ad00c','docs/standard-utilities/RESULTS.md'),
 # ARM3Support's message wording, and two modules the gap matrix cites.
 (ROOL+'Sources/HWSupport/ARM','9c748a12203cefca3df612ac5ed9d912dd0aae6a','docs/system-audit/reports/source-candidates.json'),
 (ROOL+'Sources/Utilities/Patches/IRQUtils2','1984643f955e1c99daee6afc355aa0f5195642d7','docs/system-audit/reports/source-candidates.json'),
 (ROOL+'Sources/Desktop/WimpUtils','717510785f21f01de3d286293c578732ec5aff37','docs/system-audit/reports/source-candidates.json'),
 # Audit candidates that were not imported, and the evidence for hdr/ShareD's two numbers.
 (ROOL+'Sources/HWSupport/Joystick','2575b028f54b9a82946712fd74383a3f72b222a9','docs/system-audit/reports/source-candidates.json'),
 (ROOL+'Sources/Apps/SciCalc','715a2c33121341677ba8256c28752e92e8108d2f','docs/system-audit/reports/source-candidates.json'),
 (ROOL+'Sources/Lib/OSLib','3eeb69d103defa42dc77999d9fcecb4af89d05d6','patches/desktop-startup/README.md'),
 ('https://github.com/riscos-dot-info/gccsdk','212d4567f007e7d30f4af3d6e1919a3d8a115b1c','manifests/toolchain.json'),
]
NOTICE=r'Apache License|Redistribution and use|GNU General Public License'
ENV=dict(os.environ,GIT_TERMINAL_PROMPT='0',GIT_NO_REPLACE_OBJECTS='1',LC_ALL='C')
def norm(url):return re.sub(r'(\.git)?/*$','',url)
def name(url):return norm(url).split('://',1)[1].replace('gitlab.riscosopen.org/RiscOS/','riscosopen/')
def sha(b):return hashlib.sha256(b).hexdigest()
def git(repo,*args,check=True,**kw):
 return subprocess.run(['git','--git-dir',str(repo),*args],env=ENV,capture_output=True,check=check,**kw)
def out(repo,*args):return git(repo,*args).stdout.decode('utf-8','replace').strip()

def upstreams():
 """{url: {'revisions': {rev: [sources]}, 'files': {(rev,path): (sha256, source)}}}"""
 table=collections.defaultdict(lambda:dict(revisions=collections.defaultdict(set),files={}))
 def walk(value,context,source):
  if isinstance(value,list):
   for x in value:walk(x,context,source)
  if not isinstance(value,dict):return
  context=dict(context)
  # An explicit null repository means the entry is ArcLibre's own.
  for key in ('repository','revision','component'):
   if key in value:context[key]=value[key]
  url,rev=context.get('repository'),context.get('revision')
  if url and rev and re.fullmatch('[0-9a-f]{40}',rev):
   entry=table[norm(url)];entry['revisions'][rev].add(source)
   path=value.get('upstream_path') or value.get('path')
   if source.endswith('public-interface-files.json') and path not in (None,'LICENSE'):path='hdr/'+path  # it lists names within hdr/
   digest=value.get('upstream_sha256') or value.get('original_sha256') or value.get('sha256')
   if path and digest and not path.startswith('sources/'):
    prefix='src/%s/'%context.get('component')
    if path.startswith(prefix):path=path[len(prefix):]
    entry['files'].setdefault((rev,path,digest),set()).add(source)
  for x in value.values():walk(x,context,source)
 for f in sorted((REPO/'manifests').glob('*.json')):
  if f.name!='upstream-archive.json':walk(json.loads(f.read_text()),{},'manifests/'+f.name)
 f=REPO/'licenses/uk-resource-provenance/provenance.json';walk(json.loads(f.read_text()),{},str(f.relative_to(REPO)))
 for url,rev,source in EXTRA:table[url]['revisions'][rev].add(source)
 for p in sorted((REPO/'third_party/tokenise').rglob('*')):
  if p.is_file():
   table[EXTRA[0][0]]['files'][(EXTRA[0][1],str(p.relative_to(REPO/'third_party/tokenise')),sha(p.read_bytes()))]={'third_party/tokenise'}
 # Every full commit hash in the provenance document must be covered.
 known={r for e in table.values() for r in e['revisions']}|{json.loads((REPO/'manifests/c-toolchain.json').read_text())['submodule_commit']}
 missing=set(re.findall(r'\b[0-9a-f]{40}\b',(REPO/'LICENSING.md').read_text()))-known
 assert not missing,('revisions in LICENSING.md with no known repository',sorted(missing))
 return dict(sorted(table.items()))

def fetch(url,mirror):
 """Clone, or add to an existing mirror without losing anything."""
 if not mirror.exists():
  mirror.parent.mkdir(parents=True,exist_ok=True)
  partial=mirror.with_name(mirror.name+'.partial')
  if partial.exists():shutil.rmtree(partial)
  p=subprocess.run(['git','clone','--quiet','--mirror',url+'.git',str(partial)],env=ENV,capture_output=True)
  if p.returncode:
   shutil.rmtree(partial,ignore_errors=True);return 'FAILED: '+p.stderr.decode('utf-8','replace').strip()[-400:]
  # A later plain `git fetch` or gc must not discard anything either.
  for k,v in [('remote.origin.fetch','refs/*:refs/*'),('remote.origin.mirror','false'),('remote.origin.prune','false'),('gc.auto','0'),('gc.pruneExpire','never')]:
   git(partial,'config','--replace-all',k,v)
  partial.rename(mirror);return 'cloned'
 p=git(mirror,'ls-remote','--refs','origin',check=False)
 if p.returncode:return 'FAILED (existing mirror untouched): '+p.stderr.decode('utf-8','replace').strip()[-400:]
 remote={r:o for o,r in (l.split('\t') for l in p.stdout.decode().splitlines())}
 local=dict(l.split(' ',1) for l in out(mirror,'for-each-ref','--format=%(refname) %(objectname)').splitlines())
 changed=[r for r in remote if local.get(r)!=remote[r]]
 for r in changed:
  if r in local:git(mirror,'update-ref','refs/superseded/%s/%s'%(local[r],r[len('refs/'):]),local[r])
 if changed:
  p=git(mirror,'fetch','--quiet','--no-prune','--no-tags','--stdin','origin',check=False,input=''.join('+%s:%s\n'%(r,r) for r in changed).encode())
  if p.returncode:return 'FAILED (old refs kept): '+p.stderr.decode('utf-8','replace').strip()[-400:]
 kept=sum(1 for r in local if r not in remote and not r.startswith('refs/superseded/'))
 return '%d refs updated, %d kept that are gone upstream'%(len(changed),kept)

def licence(mirror,rev):
 """Where the licence evidence sits at one pinned revision."""
 paths=git(mirror,'ls-tree','-r','-z','--name-only',rev).stdout.decode('latin1').split('\0')[:-1]
 files=[p for p in paths if re.fullmatch(r'(licen[cs]e|copying)([.,_-].*)?',p.rsplit('/',1)[-1],re.I)]
 p=git(mirror,'grep','-l','-z','-a','-i','-E',NOTICE,rev,check=False)
 noticed=[x.split(':',1)[1] for x in p.stdout.decode('latin1').split('\0')[:-1]]
 noticed=[x for x in noticed if x not in files]
 def introduced(*where):
  if 'LICENSE' not in paths and where==(rev,):return None
  log=out(mirror,'log','--diff-filter=A','--format=%H%x09%cI%x09%s',*where,'--','LICENSE').splitlines()
  return dict(zip(['commit','date','subject'],log[-1].split('\t',2))) if log else None
 return dict(evidence='LICENSE file and per-file notices' if files and noticed else 'LICENSE file only' if files else 'per-file notices only' if noticed else 'neither',
  licence_files=files,files_with_notices=len(noticed),files_total=len(paths),
  licence_introduced=introduced(rev) or None,
  **({} if 'LICENSE' in paths else dict(licence_introduced_elsewhere=introduced('--all'))))

def check(mirror,entry):
 """The checks repeated on mirrors and on restored bundles."""
 result=dict(status='PASS',failures=[],revisions={})
 p=git(mirror,'fsck','--full','--no-dangling','--no-progress',check=False)
 result['fsck']='PASS' if p.returncode==0 else 'FAIL'
 if p.returncode:result['failures'].append('fsck: '+(p.stderr or p.stdout).decode('utf-8','replace').strip()[-400:])
 for rev,sources in sorted(entry['revisions'].items()):
  if git(mirror,'cat-file','-e',rev+'^{commit}',check=False).returncode:
   result['failures'].append('revision missing: '+rev);continue
  date,subject=out(mirror,'log','-1','--format=%cI%x09%s',rev).split('\t',1)
  good=0;wanted=[(p,d,s) for (r,p,d),s in sorted(entry['files'].items()) if r==rev]
  for path,digest,why in wanted:
   blob=git(mirror,'cat-file','blob',rev+':'+path,check=False)
   if blob.returncode:result['failures'].append('%s:%s missing (%s)'%(rev[:12],path,', '.join(sorted(why))))
   elif sha(blob.stdout)!=digest:result['failures'].append('%s:%s differs from %s'%(rev[:12],path,', '.join(sorted(why))))
   else:good+=1
  reachable=bool(out(mirror,'for-each-ref','--count=1','--contains',rev,'--format=%(refname)'))
  if not reachable:result['failures'].append('revision not reachable from any ref: '+rev)
  result['revisions'][rev]=dict(date=date,subject=subject,named_by=sorted(sources),pinned_files=len(wanted),pinned_files_verified=good,**licence(mirror,rev))
 if result['failures']:result['status']='FAIL'
 return result

def verify(root,url,entry):
 mirror=root/'mirrors'/(name(url)+'.git')
 if not mirror.exists():return dict(repository=url+'.git',status='FAIL',failures=['not archived'],revisions={r:dict(named_by=sorted(s)) for r,s in entry['revisions'].items()})
 result=check(mirror,entry)
 bundle=root/'bundles'/(name(url).replace('/','__')+'.bundle');bundle.parent.mkdir(exist_ok=True)
 temporary=bundle.with_name(bundle.name+'.partial')
 git(mirror,'bundle','create','--quiet',str(temporary),'--all')
 git(mirror,'bundle','verify','--quiet',str(temporary));temporary.replace(bundle)
 digest=hashlib.sha256()
 with bundle.open('rb') as f:
  for block in iter(lambda:f.read(1<<20),b''):digest.update(block)
 return dict(repository=url+'.git',refs=len(out(mirror,'for-each-ref','--format=x').splitlines()),bundle=dict(file=bundle.name,bytes=bundle.stat().st_size,sha256=digest.hexdigest()),**result)

def restore(root,url,entry):
 bundle=root/'bundles'/(name(url).replace('/','__')+'.bundle')
 index={r['repository']:r for r in json.loads((REPO/'manifests/upstream-archive.json').read_text())['repositories']}
 assert sha(bundle.read_bytes())==index[url+'.git']['bundle']['sha256'],('bundle hash',bundle.name)
 with tempfile.TemporaryDirectory(dir=root) as d:
  # Only the bundle is used: no transport other than a local file is allowed.
  subprocess.run(['git','-c','protocol.allow=never','-c','protocol.file.allow=always','clone','--quiet','--mirror',str(bundle),d+'/restored.git'],env=ENV,check=True)
  return check(pathlib.Path(d)/'restored.git',entry)

def main():
 a=argparse.ArgumentParser(description=__doc__.split('\n')[0])
 a.add_argument('mode',choices=['list','fetch','verify','restore-test']);a.add_argument('directory',nargs='?',type=pathlib.Path)
 a.add_argument('names',nargs='*');a.add_argument('--all',action='store_true')
 a.add_argument('--pause',type=float,default=5,help='seconds between repositories (default 5)');a.add_argument('--missing',action='store_true',help='fetch only repositories not archived yet');a.add_argument('--only',default='',help='only repositories whose name contains this text')
 o=a.parse_args();table={u:e for u,e in upstreams().items() if o.only in name(u)}
 if o.mode=='list':
  for u,e in table.items():print('%-62s %s  %d files'%(name(u),' '.join(r[:12] for r in e['revisions']),len(e['files'])))
  print(len(table),'repositories,',sum(len(e['revisions']) for e in table.values()),'revisions,',sum(len(e['files']) for e in table.values()),'pinned files');return
 if not o.directory:a.error('a DIRECTORY outside this repository is required')
 root=o.directory.expanduser().resolve()
 if root==REPO or REPO in root.parents or root in REPO.parents:a.error('DIRECTORY must be outside this repository, and not a parent of it')
 root.mkdir(parents=True,exist_ok=True);failed=0
 if o.mode=='fetch':
  run=0;order=sorted(table,key=lambda u:(root/'mirrors'/(name(u)+'.git')).exists())
  if o.missing:order=[u for u in order if not (root/'mirrors'/(name(u)+'.git')).exists()]
  for i,u in enumerate(order):
   if i:time.sleep(o.pause)
   r=fetch(u,root/'mirrors'/(name(u)+'.git'));bad=r.startswith('FAILED');failed+=bad;run=run+1 if bad else 0
   print('[%d/%d] %s: %s'%(i+1,len(order),name(u),r),flush=True)
   if run==3 and i+1<len(order):print('stopped after three failures in a row;',len(order)-i-1,'not tried. Run fetch again later.');sys.exit(1)
  print(len(order)-failed,'of',len(order),'succeeded');sys.exit(bool(failed))
 else:
  if o.mode=='restore-test':
   if not o.all:table={u:e for u,e in table.items() if name(u) in o.names}
   if not table:a.error('name the repositories to restore, or use --all')
  job=verify if o.mode=='verify' else restore
  with concurrent.futures.ThreadPoolExecutor(6) as pool:results=dict(zip(table,pool.map(lambda u:job(root,u,table[u]),table)))
  for u,r in results.items():
   failed+=r['status']!='PASS'
   print(r['status'],name(u),*['\n     '+f for f in r['failures']])
  if o.mode=='verify' and not o.only:
   rows=list(results.values())
   (REPO/'manifests/upstream-archive.json').write_text(json.dumps(dict(
    note='Private archive of the pinned upstream repositories, made by tools/archive_upstreams.py. The mirrors and bundles are evidence kept outside this repository; they are not distributed.',
    status='FAIL' if failed else 'PASS',repository_count=len(rows),revision_count=sum(len(r['revisions']) for r in rows),repositories=rows),indent=2)+'\n')
 print(len(table)-failed,'of',len(table),'succeeded');sys.exit(bool(failed))
if __name__=='__main__':main()
