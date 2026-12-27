import subprocess as sp, hashlib, json, pathlib, concurrent.futures as cf, sys
P=pathlib.Path
def get(job):
    key,meta=job
    name=meta['url'].split('/')[-1]
    path=P('lab/downloads')/name
    folder=(P('lab')/key).resolve()
    folder.mkdir(exist_ok=True)
    try:
        if not path.exists():
            sp.run(['curl','-fsSL','--retry','2','--max-time','180',meta['url'],'-o',path],check=True)
        with path.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=meta['sha256']:raise ValueError('checksum mismatch')
        if name.endswith('.deb'):sp.run(['dpkg-deb','-x',path,folder],check=True)
        elif name.endswith('.zip'):sp.run(['unzip','-q','-o',path,'-d',folder],check=True)
        elif name.endswith('.AppImage'):
            path.chmod(0o755)
            sp.run([path.resolve(),'--appimage-extract'],cwd=folder,check=True,stdout=sp.DEVNULL)
        elif key=='plasmate':
            path.chmod(0o755)
        else:sp.run(['tar','xf',path,'-C',folder],check=True)
        print('ready',key,flush=True)
    except Exception as e:
        print('failed',key,e,flush=True)
        raise
P('lab/downloads').mkdir(parents=True,exist_ok=True)
config=json.loads(P('field/releases.json').read_text())
with cf.ThreadPoolExecutor(max_workers=4) as pool:
    list(pool.map(get,((k,v) for k,v in config.items() if len(sys.argv)==1 or k in sys.argv[1:])))
