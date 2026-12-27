from pathlib import Path
import os,signal,tempfile,sys,subprocess as sp,time

folder,rounds,waves,*keys=sys.argv[1:]
for k in keys:
    path=Path(folder)/k
    path.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir='lab') as home, (path/'stderr.log').open('w') as err:
        env=dict(HOME=str(Path(home).resolve()),PATH=os.environ['PATH'],LANG='C.UTF-8',XDG_RUNTIME_DIR=str(Path(home).resolve()),PLAYWRIGHT_BROWSERS_PATH=str(Path.home()/'.cache/ms-playwright'),INSTABOX_HEADLESS='1')
        cmd=['xvfb-run','-a','-s','-screen 0 1600x1000x24','dbus-run-session','--','node','field/measure.mjs',k,folder,rounds,waves]
        child=sp.Popen(cmd,start_new_session=True,stderr=err,env=env)
        try:child.wait(timeout=36 if rounds=='1' else 145)
        except sp.TimeoutExpired:print(k,'timeout',flush=True)
        finally:
            try:os.killpg(child.pid,signal.SIGTERM)
            except ProcessLookupError:pass
            time.sleep(.25)
            try:os.killpg(child.pid,signal.SIGKILL)
            except ProcessLookupError:pass
            child.wait()
            for f in Path('/proc').glob('[0-9]*/environ'):
                try:
                    if ('HOME='+env['HOME']).encode() in f.read_bytes().split(b'\0'):
                        os.kill(int(f.parent.name),signal.SIGKILL)
                except OSError:pass
