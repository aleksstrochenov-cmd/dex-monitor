"""Separate, append-only experiment. Manifest replacement commits a complete local batch."""
import argparse
import gzip
import json
import os
import time
from pathlib import Path
from .__main__ import read, write, dump, sha, stamp, check_config
from .feed import address, ETH, USD
from .market import scan
from .research import price, simulate_v2
from .model import DAY
from .reconcile import reconcile
from .reporting import render, compare

VERSION='0.2.0'


def engine():
    return sha(b''.join(p.name.encode()+p.read_bytes().replace(b'\r\n',b'\n')
                        for p in sorted(Path(__file__).parent.glob('*.py'))))


def slot(t):
    return (t-420)//1800


def check(c):
    check_config(c)
    u=c['universe']
    if (c['experiment']['id']!='base-market-discovery-v02' or c['experiment']['slot_anchor_minutes']!=[7,37]
            or not c['modes']['scanner'] or not all(address(x)==x and x for x in u['tokens'].values())
            or len(set(u['tokens'].values()))!=len(u['tokens'])
            or u['tokens']['WETH']!=ETH or u['tokens']['USDC']!=USD
            or not all(x in u['tokens'] for pair in u['allowed_pair_symbols'] for x in pair.split('-'))
            or sorted(c['tvl_scenarios'].values())!=[20000,50000,100000]
            or not all(0<x<=DAY for x in c['freshness_seconds'].values())
            or not 0<=c['experiment']['grace_minutes']<30
            or not all(x>0 for x in c['portfolio_scenarios']['capital_usd'])
            or not 0<c['execution_model']['max_cost_fraction_of_expected_gross']<=1):
        raise ValueError('unsupported research configuration')


def init(d,config):
    raw=Path(config or 'config.v02.yaml').read_bytes().replace(b'\r\n',b'\n')
    cfg=json.loads(raw)
    check(cfg)
    if not (d/'manifest.json').exists():
        if (d/'config_snapshot.yaml').exists() and (d/'config_snapshot.yaml').read_bytes()!=raw:
            raise ValueError('existing history')
        write(d/'config_snapshot.yaml',raw)
        write(d/'manifest.json',dump(dict(schema_version=2,strategy_version=VERSION,engine_hash=engine(),
            experiment_id=cfg['experiment']['id'],config_hash=sha(raw),start=None,end=None,final=False,
            files={},attempts=[],digest=None)))


def load(d,config=None):
    m=read(d/'manifest.json')
    raw=(d/'config_snapshot.yaml').read_bytes()
    if (m['schema_version']!=2 or m['strategy_version']!=VERSION or sha(raw)!=m['config_hash']
            or m['engine_hash']!=engine() or config and config.read_bytes().replace(b'\r\n',b'\n')!=raw):
        raise ValueError('replay requires frozen v02 code and config')
    cfg=json.loads(raw)
    check(cfg)
    return cfg,m


def snapshot(d,m,digest):
    raw=(d/'runs'/(digest+'.json.gz')).read_bytes()
    if sha(raw)!=digest:
        raise ValueError('checksum')
    s=json.loads(gzip.decompress(raw))
    if (s['schema_version']!=2 or s['config_hash']!=m['config_hash'] or
            s['slot']!=slot(s['at']) or s['started_at']>s['at'] or m['end'] and s['at']>=m['end']):
        raise ValueError('snapshot identity')
    return s


def history(d,m):
    h=[]
    for k,digest in sorted(m['files'].items(),key=lambda x:int(x[0])):
        s=snapshot(d,m,digest)
        if str(s['slot'])!=k:
            raise ValueError('slot mismatch')
        # Full API objects remain in the compressed ledger, not in replay memory.
        s['raw']={key:s['raw'][key] for key in ('prices','errors')}
        s.pop('extra_pairs',None)
        if h:
            h[-1]['audit']={}
        h.append(s)
    return h


def readiness(s):
    market=any(r['classification']=='SUPPORTED_DEX_LP' and r['source']=='merkl' for r in s['market'])
    prices=bool(price(s,ETH) and price(s,USD))
    required=all(s['source_health'].get(k)=='OK' for k in ('merkl','dex','llama'))
    return ('COLLECTED' if market and prices and required else 'PARTIAL' if s['market'] else 'SOURCE_ERROR')


def publish(d,m,cfg,now):
    h=history(d,m)
    result=simulate_v2(h,cfg,m['end'],m['final'])
    m['digest']=sha(dump(result).encode())
    if m['attempts'] and not m['final']:
        last=m['attempts'][-1]
        last['decision_count']=sum(r['at']==last['observed_at'] for r in result['signals'])
        last['fill_count']=sum(r['executed_at']==last['observed_at'] and r['status']=='FILLED' for r in result['orders'])
        last['completed_at']=int(time.time())
    render(d/'reports',h,m,cfg,result,now)
    if m['attempts'] and not m['final']:
        m['attempts'][-1]['committed_at']=int(time.time())
    write(d/'manifest.json',dump(m))


def run(d,cfg,m,fetch=scan,clock=time.time):
    if os.getenv('PAPER_ONLY')!='true':
        raise ValueError('PAPER_ONLY=true required')
    start=int(clock())
    rid=os.getenv('GITHUB_RUN_ID',str(start))+'-'+os.getenv('GITHUB_RUN_ATTEMPT','1')
    def complete(status,k):
        receipt=dict(run_id=rid,status=status,slot=k)
        write(d.parent/(d.name+'.receipt.json'),dump(receipt))
        print(dump(receipt))
        return receipt
    if m['end'] and start>=m['end']:
        if not m['final']:
            m['final']=True
            publish(d,m,cfg,start)
        return complete('AFTER_EXPERIMENT_END',slot(start))
    def duplicate(k):
        digest=m['files'].get(str(k))
        if not digest:
            return False
        s=snapshot(d,m,digest)
        if s['slot']!=k:
            raise ValueError('duplicate key mismatch')
        return s['status']=='COLLECTED' and readiness(s)=='COLLECTED'
    if duplicate(slot(start)):
        return complete('NOOP_DUPLICATE',slot(start))
    try:
        s=fetch(cfg)
    except Exception as exc:
        s=dict(at=int(clock()),market=[],price_metrics={},source_health={'collector':type(exc).__name__},
               raw={'prices':{},'errors':[type(exc).__name__]},audit={'excluded':[],'counts':{}})
    t=s['at']
    k=slot(t)
    if m['end'] and t>=m['end']:
        m['final']=True
        publish(d,m,cfg,t)
        return complete('AFTER_EXPERIMENT_END',k)
    if duplicate(k):
        return complete('NOOP_DUPLICATE',k)
    status=readiness(s)
    meta=dict(slot=k,planned_slot_at=k*1800+420,triggered_at=os.getenv('TRIGGERED_AT'),
        trigger_slot=slot(start),started_at=start,observed_at=t,completed_at=None,committed_at=None,
        trigger_type=os.getenv('GITHUB_EVENT_NAME','local'),collector_id=os.getenv('GITHUB_REPOSITORY','local'),
        run_id=rid,delay_seconds=start-slot(start)*1800-420,source_health=s['source_health'],
        snapshot_count=len(s['market']),decision_count=0,fill_count=0,status=status)
    s.update(meta,schema_version=2,config_hash=m['config_hash'],git_sha=os.getenv('GITHUB_SHA'))
    raw=gzip.compress(dump(s).encode(),mtime=0)
    digest=sha(raw)
    write(d/'runs'/(digest+'.json.gz'),raw)
    m['attempts'].append(dict(meta,digest=digest))
    m['files'][str(k)]=digest
    if not m['start'] and status=='COLLECTED':
        m.update(start=t,end=t+cfg['experiment']['duration_days']*DAY)
    publish(d,m,cfg,t)
    return complete(status,k)


def health(d,m):
    receipt=read(d.parent/(d.name+'.receipt.json'))
    k=receipt['slot']
    if os.getenv('GITHUB_RUN_ID') and receipt['run_id']!=os.environ['GITHUB_RUN_ID']+'-'+os.getenv('GITHUB_RUN_ATTEMPT','1'):
        raise ValueError('wrong job')
    if receipt['status']=='AFTER_EXPERIMENT_END':
        if not m['final'] or not (d/'reports/final.md').exists():
            raise ValueError('incomplete finalization')
        return
    s=snapshot(d,m,m['files'][str(k)])
    if (s['slot']!=k or readiness(s)!='COLLECTED' or s['status']!='COLLECTED' or
        receipt['status']!='NOOP_DUPLICATE' and s['run_id']!=receipt['run_id']):
        raise ValueError('current observation not healthy')
    print(dump(receipt))


def cli(argv):
    a=argparse.ArgumentParser()
    a.add_argument('cmd',choices='init run health replay validate report compare-cadence reconcile'.split())
    a.add_argument('--config',type=Path)
    a.add_argument('--data-dir',type=Path,default=Path('paper-data-v02'))
    a.add_argument('--output-dir',type=Path,default=Path('local-report-v02'))
    a.add_argument('--backup',type=Path)
    a.add_argument('--through-slot',type=int)
    a.add_argument('--intervals',default='30,60,120,1440')
    a.add_argument('--offline',action='store_true')
    x=a.parse_args(argv)
    d=x.data_dir
    if x.cmd=='reconcile':
        if not x.backup:
            a.error('--backup required')
        return reconcile(d,x.backup,x.output_dir,x.through_slot)
    if x.cmd=='init':
        init(d,x.config)
    cfg,m=load(d,x.config)
    if x.cmd=='init':
        return
    if x.cmd=='run':
        if x.offline:
            a.error('online only')
        try:
            return run(d,cfg,m)
        except OSError:
            print('STORAGE_ERROR')
            raise
    if x.cmd=='health':
        return health(d,m)
    if x.output_dir.resolve().is_relative_to(d.resolve()):
        a.error('use separate output')
    h=history(d,m)
    if x.cmd=='validate':
        for event in m['attempts']:
            if sha((d/'runs'/(event['digest']+'.json.gz')).read_bytes())!=event['digest']:
                raise ValueError('attempt checksum')
        print('Verified',len(h),'slots')
        return
    if x.cmd=='compare-cadence':
        return compare(x.output_dir,h,cfg,m,list(map(int,x.intervals.split(','))))
    result=simulate_v2(h,cfg,m['end'],m['final'])
    if m['digest'] and m['digest']!=sha(dump(result).encode()):
        raise ValueError('replay mismatch')
    render(x.output_dir,h,m,cfg,result,int(time.time()))
    print('Replay verified',m['digest'])
