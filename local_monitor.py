"""Bounded local observer. Stop by creating local-stop.txt."""
import os,subprocess,sys,time,json
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
os.environ['PAPER_ONLY']='true'
stop=Path('local-stop.txt')
manifest=Path('paper-data/manifest.json')
def run(command):
    subprocess.run([sys.executable,'-m','dexbot',command,'--config','config.yaml'],check=True,timeout=240)
if __name__=='__main__':
    run('init')
    until=time.time()+15*86400
    while not stop.exists() and time.time()<until:
        state=json.loads(manifest.read_bytes())
        if state.get('final'):
            break
        t=int(time.time())
        slot=(t-420)//1800
        if str(slot) not in state['files'] or state['end'] and t>=state['end']:
            try:
                run('run')
            except (subprocess.CalledProcessError,subprocess.TimeoutExpired) as exc:
                print(str(exc),flush=True)
                time.sleep(120)
        else:
            time.sleep(min(60,(slot+1)*1800+420-t))
