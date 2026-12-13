import pathlib, json, shutil, hashlib, urllib.request, re
root=pathlib.Path(__file__).resolve().parent
out=root.parent/'elderwild-dist'
if out.exists(): shutil.rmtree(out)
out.mkdir()
shutil.copy2(root/'index.html',out/'index.html')
pointer=root/'release-pointer.json'
if not pointer.exists():
    print('Website ready; awaiting initial game release')
    raise SystemExit(0)
p=json.loads(pointer.read_text())
version=p['version']
if not re.fullmatch(r'\d+\.\d+(\.\d+)?',version): raise ValueError('Bad version')
tag='elderwild-v'+version
base='https://github.com/Thasul/Thasul.github.io/releases/download/'+tag+'/'
assets=out/'assets'; assets.mkdir()
releases=out/'releases'; releases.mkdir()
def get(name,target,expected=None):
    if not re.fullmatch(r'[A-Za-z0-9_.-]+',name): raise ValueError('Unsafe filename')
    req=urllib.request.Request(base+name,headers={'User-Agent':'Elderwild-release-build'})
    with urllib.request.urlopen(req,timeout=120) as src, target.open('wb') as dst: shutil.copyfileobj(src,dst)
    if expected:
        digest=hashlib.sha256(target.read_bytes()).hexdigest()
        if digest!=expected['sha256'] or target.stat().st_size!=expected['size']: raise ValueError('Installer verification failed: '+name)
for a in ['way-elder-logo.webp','elderwild-poster.webp','elderwild-background.webm','way-village.webp','way-camp.webp','way-portal.webp']:
    get(a,assets/a)
m={'version':version,'title':p.get('title','Elderwild update'),'notes':p.get('notes','Latest Windows release.')}
for kind,prefix in [('direct','Elderwild'),('launcher','Waystone')]:
    name=prefix+'-V'+version+'-Setup.exe'
    info=p[kind]
    get(name,releases/name,info)
    m[kind]={'version':version,'url':'/releases/'+name,'size':info['size'],'sha256':info['sha256']}
    (releases/(kind+'.json')).write_text(json.dumps(m[kind]))
(releases/'site.json').write_text(json.dumps(m))
print('Published and verified Elderwild '+version)
