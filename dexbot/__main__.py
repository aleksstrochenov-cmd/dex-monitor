import argparse,csv,gzip,hashlib,json,os,time
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
from .feed import collect
from .model import simulate,valid,DAY
from .analysis import risk,latency

def dump(v):
    return json.dumps(v,sort_keys=True,default=str,allow_nan=False,ensure_ascii=False)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(p.suffix+'.tmp')
    tmp.write_bytes(b if isinstance(b,bytes) else b.encode())
    tmp.replace(p)

def stamp(t):
    return datetime.fromtimestamp(t,timezone.utc).isoformat() if t else 'N/A'

def read(p):
    return json.loads(p.read_bytes())

def check_config(cfg):
    exp=cfg['experiment']
    if (exp['paper_only'] is not True or cfg['universe']['chain_ids']!=[8453]
        or exp['duration_days']!=14 or exp['poll_minutes']!=30 or exp['time_zone']!='UTC'
        or not 0<exp['max_gap_minutes']<=90):
        raise ValueError('unsupported experiment settings')
    model=cfg['execution_model']
    if (model['execution_delay_slots']!=1 or model['max_positions_per_portfolio']!=1
        or model['allow_clmm_proxy_fills'] is not False
        or not 0<model['max_position_fraction']<=1 or not 0<model['gas_reserve_fraction']<1):
        raise ValueError('unsafe execution model')
    if any(not cfg['sources'][k]['enabled'] for k in ('merkl','dexscreener','llama_coins')):
        raise ValueError('baseline requires all three sources')
    for k in ('filters','forecast','execution_model'):
        for field,value in cfg[k].items():
            if type(value) in (float,int) and not 0<=value<float('inf'):
                raise ValueError(field)
    if cfg['filters']['min_confirmations']<2 or cfg['filters']['allow_unknown_campaign_rules'] is not False:
        raise ValueError('unsafe gates')
    for alloc in cfg['portfolio_scenarios']['initial_allocations']:
        if not 0<=alloc['eth_pct']<=100 or alloc['eth_pct']+alloc['usdc_pct']!=100:
            raise ValueError('allocation')

def report(out,h,cfg,end,final=False):
    out.mkdir(exist_ok=True,parents=True)
    result=simulate(h,cfg,end)
    for name,rows in result.items():
        with (out/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as file:
            if rows:
                writer=csv.DictWriter(file,fieldnames=rows[0])
                writer.writeheader()
                for r in rows:
                    writer.writerow({k:("'"+v if isinstance(v,str) and v.startswith(('=','+','-','@')) else v) for k,v in r.items()})
    signals=result['signals']
    marks={m['wallet']:m for m in result['marks']}
    ep=result['episodes']
    lag=sorted(r['lateness_s'] for r in h)
    # Keep the original v1 replay checksum independent of derived stress columns.
    core=dict(result,marks=[{k:v for k,v in m.items() if k!='open_value'} for m in result['marks']])
    summary=dict(runs=len(h),valid=sum(map(valid,h)),expected=672,
        gaps=sum(max(0,b['slot']-a['slot']-1) for a,b in zip(h,h[1:])),
        p50=lag[len(lag)//2] if lag else None,p95=lag[int(len(lag)*.95)] if lag else None,
        runtime_s=sum(r['runtime'] for r in h),errors=Counter(e for s in h for e in s['errors']),
        unresolved=len({r['pool'] for s in h for r in s.get('unresolved',[])}),
        pools=len({r['pool'] for s in h for r in s['rows']}),campaigns=len({r['id'] for r in signals}),
        reasons=Counter(x for r in signals for x in r['reasons']),
        events=Counter(x for r in signals for x in r['events']),
        episodes=len(ep),censored=sum(e['end'] is None for e in ep),episode_gaps=sum(e['gap'] for e in ep),
        fills=sum(o['status']=='FILLED' for o in result['orders']),digest=sha(dump(core).encode()))
    write(out/'summary.json',dump(summary))
    write(out/'observations.jsonl',''.join(dump(dict(at=s['at'],pool=r['pool'],campaign=r['source_id'],
        apr=r['apr'],tvl=r['tvl'],liquidity=r['liquidity'],tokens=r['tokens'],end=r['end']))+'\n'
        for s in h for r in s['rows']))
    lines=['# Base · Paper LP', '',f"UTC {stamp(end-14*DAY if end else None)} — {stamp(end)}",
        'Завершён' if final else 'Сбор данных' if end else 'Ожидание валидного снимка',
        'NO_TRADE' if not summary['fills'] else 'См. orders.csv','',
        '## Покрытие, задержки (с), сигналы и отказы','~~~json',json.dumps(summary,indent=2),'~~~',
        '## Портфели в USD','Сценарий | NAV | HODL | Разница | Расходы | Статус',
        '---|---:|---:|---:|---:|---']
    for k,m in marks.items():
        lines.append(' | '.join([k]+[str(round(m[i],5)) if m[i]!=None else 'N/A' for i in ('nav','hodl','excess','cost')]+[m['status']]))
    lines+=['','## Последний снимок DEX','Пул | APR наград, % | TVL Merkl, USD | Ликвидность Screener, USD',
        '---|---:|---:|---:']
    if h:
        import re
        for r in h[-1]['rows']:
            label=h[-1].get('opportunities',{}).get(r.get('opportunity'),{}).get('name',r['pool'])
            lines.append(' | '.join([re.sub(r'[^a-zA-Z0-9 ._%-]','',label)[:95]]+
                [str(round(float(r[i]),3)) if r[i] is not None else 'N/A' for i in ('apr','tvl','liquidity')]))
    lines+=risk(result)
    lines+=['','INCENTIVE_PROXY — условный сценарий. Нативные награды, CLMM, vault и стоимость инфраструктуры — N/A.',
        'Частоты сравниваются командой compare-cadence. Пропуски не восстановлены. Результат не экстраполируется на год.']
    if not marks:
        lines.append('NAV, IL и результат против HODL — N/A')
    for n in (['latest','final'] if final else ['latest']):
        write(out/(n+'.md'),'\n'.join(lines))
    return summary

def main():
    a=argparse.ArgumentParser()
    a.add_argument('cmd',choices='init run validate replay compare-cadence report'.split())
    a.add_argument('--config',type=Path)
    a.add_argument('--data-dir',type=Path,default=Path('paper-data'))
    a.add_argument('--output-dir',type=Path,default=Path('local-report'))
    a.add_argument('--intervals',default='30,60,120,1440')
    a.add_argument('--offline',action='store_true')
    opt=a.parse_args()
    d=opt.data_dir
    cmd=opt.cmd
    if cmd=='run' and (os.getenv('PAPER_ONLY')!='true' or opt.offline):
        a.error('PAPER_ONLY=true required for online run')
    config=d/'config_snapshot.yaml'
    manifest=d/'manifest.json'
    if cmd=='init' and not manifest.exists():
        raw=(opt.config or Path('config.yaml')).read_bytes()
        cfg=json.loads(raw)
        check_config(cfg)
        write(config,raw)
        write(manifest,dump(dict(schema_version=1,strategy_version='v1',config_hash=sha(raw),files={},end=0)))
    m=read(manifest)
    if sha(config.read_bytes())!=m['config_hash'] or opt.config and opt.config.read_bytes()!=config.read_bytes():
        a.error('config changed')
    cfg=read(config)
    check_config(cfg)
    h=[]
    for slot,digest in sorted(m['files'].items(),key=lambda x:int(x[0])):
        raw=(d/'runs'/(str(int(slot))+'.json.gz')).read_bytes()
        if sha(raw)!=digest:
            a.error('corrupt snapshot '+slot)
        s=json.loads(gzip.decompress(raw))
        if str(s['slot'])!=slot or s['config_hash']!=m['config_hash'] or h and s['at']<=h[-1]['at']:
            a.error('invalid history')
        h.append(s)
    if cmd=='init':
        return
    if cmd=='validate':
        print('Verified',len(h),'slots, gaps',sum(b['slot']-a['slot']-1 for a,b in zip(h,h[1:])))
        return
    if cmd=='run':
        now=int(time.time())
        slot=(now-420)//1800
        if m.get('final'):
            return
        if m['end'] and now>=m['end']:
            m['final']=True
        elif str(slot) not in m['files']:
            s=collect(cfg)
            s.update(slot=slot,lateness_s=now-slot*1800-420,planned_at=stamp(slot*1800+420),
                started_at=stamp(now),completed_at=stamp(s['at']),git_sha=os.getenv('GITHUB_SHA','local'),
                run_id=os.getenv('GITHUB_RUN_ID',str(now)),config_hash=m['config_hash'],schema_version=1)
            raw=gzip.compress(dump(s).encode(),mtime=0)
            s=json.loads(gzip.decompress(raw))
            if not m['end'] and valid(s):
                m['end']=s['at']+cfg['experiment']['duration_days']*DAY
            write(d/'runs'/(str(slot)+'.json.gz'),raw)
            m['files'][str(slot)]=sha(raw)
            h.append(s)
        opt.output_dir=d/'reports'
    elif opt.output_dir.resolve().is_relative_to(d.resolve()):
        a.error('use separate output')
    if cmd=='compare-cadence':
        comparison={}
        reference=next((x for x in h if valid(x)),None)
        window=[s for s in h if reference and s['slot']>=reference['slot']]
        for minutes in map(int,opt.intervals.split(',')):
            if minutes<30 or minutes%30:
                a.error('multiple of 30 required')
            subset=[s for s in window if (s['slot']-reference['slot'])*30%minutes==0]
            comparison[minutes]=report(opt.output_dir/str(minutes),subset,cfg,m['end'])
            comparison[minutes].update(latency(window,subset))
        write(opt.output_dir/'comparison.json',dump(comparison))
        return
    summary=report(opt.output_dir,h,cfg,m['end'],m.get('final'))
    if cmd=='run':
        m['digest']=summary['digest']
        write(manifest,dump(m))
    if cmd=='replay' and m.get('digest',summary['digest'])!=summary['digest']:
        a.error('replay mismatch')
    print(dump(summary))

if __name__=='__main__':
    import sys
    if sys.argv[1:2] in (['v02'],['reconcile']):
        from .v02 import cli
        cli(sys.argv[2:] if sys.argv[1]=='v02' else sys.argv[1:])
    else:
        main()
