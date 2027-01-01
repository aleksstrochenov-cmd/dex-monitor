import json
import csv
from collections import Counter,defaultdict
from decimal import Decimal as D
from statistics import median
from .__main__ import dump, write, stamp
from .research import simulate_v2,evaluate,economics
from .model import DAY


def coverage(m,cfg,now):
    grace=cfg['experiment']['grace_minutes']*60
    start=m['start'] or next((x['started_at'] for x in m['attempts']),now)
    first=(start-420)//1800
    last=min(first+671,(now-grace-420)//1800)
    if m['final']:
        last=first+671
    expected=set(range(first,last+1))
    records={x['slot']:x for x in m['attempts']}
    good={k for k,x in records.items() if x['status']=='COLLECTED'}
    missing=sorted(expected-records.keys())
    def pct(n):
        return round(n*100/len(expected),2) if expected else None
    sources=sorted({k for x in records.values() for k in x['source_health']})
    return dict(expected=len(expected),target=605,full_window=672,successful=len(good&expected),
        percent=pct(len(good&expected)),missed=missing,missing_before=sum(k<min(good,default=first) for k in missing),
        trailing=sum(k>max(records,default=first-1) for k in missing),
        last_valid=max(good,default=None),attempts=Counter(x['status'] for x in m['attempts']),
        scheduled_trigger_pct=pct(sum(records[k]['trigger_type']=='schedule' for k in good&expected)),
        per_source_pct={src:pct(sum(x['source_health'].get(src)=='OK' for k,x in records.items()
                                    if k in expected)) for src in sources},
        partial_first=start!=first*1800+420,partial_last=not m['final'],grace_seconds=grace)


def table(out,name,rows):
    with (out/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as file:
        if rows:
            w=csv.DictWriter(file,fieldnames=list(dict.fromkeys(k for row in rows for k in row)))
            w.writeheader()
            for row in rows:
                w.writerow({k:("'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@'))
                             else dump(v) if isinstance(v,(dict,list)) else v) for k,v in row.items()})


def render(out,h,m,cfg,result,now):
    out.mkdir(exist_ok=True,parents=True)
    stats=coverage(m,cfg,now)
    delays=sorted(x['delay_seconds'] for x in m['attempts'])
    stats['delay_p50_s']=median(delays) if delays else None
    stats['delay_p95_s']=delays[int(.95*len(delays))] if delays else None
    stats['market_ready_pct']=stats['percent']
    for name,rows in result.items():
        table(out,name,rows)
    table(out,'runs',m['attempts'])
    table(out,'missed',[dict(slot=k,planned_slot_at=stamp(k*1800+420),status='MISSED') for k in stats['missed']])
    table(out,'share_marks',[dict(at=s['at'],vault=r['address'],block=r['block'],
          underlying=r['underlying'],assets_per_share=r['metrics']['underlying_per_share']['value'])
          for s in h for r in s['market'] if 'underlying_per_share' in r['metrics']])
    latest={r['id']:r for s in h for r in s['market']}
    last=h[-1] if h else {}
    table(out,'unmatched_objects',[r for r in latest.values() if r['classification'] not in
                                   ('SUPPORTED_VAULT','SUPPORTED_DEX_LP')]+last.get('audit',{}).get('excluded',[]))
    with (out/'observations.jsonl').open('w',encoding='utf8') as fp:
        for r in last.get('market',[]):
            fp.write(dump(dict(slot=last['slot'],at=last['at'],**r))+'\n')
    metrics=[dict(id=r['id'],**v) for r in last.get('market',[]) for v in r['metrics'].values()]
    metrics.extend(dict(id=k,**v) for k,v in last.get('price_metrics',{}).items())
    table(out,'freshness',metrics)
    groups=Counter((r['source'],str(r['protocol']),r['kind'],r['classification']) for r in latest.values())
    table(out,'coverage',[dict(source=k[0],protocol=k[1],kind=k[2],classification=k[3],unique=n)
                          for k,n in groups.items()])
    table(out,'unmatched_history',[dict(id=r['id'],address=r['address'],classification=r['classification'],
        reasons=r['quality_flags'],at=s['at']) for s in h for r in s['market']
        if r['classification'] not in ('SUPPORTED_VAULT','SUPPORTED_DEX_LP')])
    current=last.get('market',[])
    rows=[(r,evaluate(r,last,cfg)) for r in current]
    unresolved=sum(r['classification'] not in ('SUPPORTED_VAULT','SUPPORTED_DEX_LP') for r in current)
    counts={}
    for name,cut in cfg['tvl_scenarios'].items():
        tvl=lambda r:r['tvl'] is not None and D(str(r['tvl']))>=cut
        relevant=[(r,v) for r,v in rows if v['pair']]
        measured=[(r,v) for r,v in relevant if r['apr'] is not None]
        high=[(r,v) for r,v in measured if v['rate_gates']]
        threshold=[(r,v) for r,v in high if tvl(r)]
        counts[name]=dict(discovered=len(rows),pairs=len(relevant),rates=len(measured),high=len(high),
            high_tvl=len(threshold),proxy_rotation=sum(not v['proxy_block'] for r,v in threshold),
            strict=sum(not v['strict_block'] for r,v in threshold),
            tvl_gate_only=sum(tvl(r) for r in current),
            indicative_candidates=sum(tvl(r) and not v['proxy_block'] for r,v in measured))
    signals=result['signals']
    episodes=result['episodes']
    lengths=sorted(e['end']-e['first'] for e in episodes if e['end'] and not e['gap'])
    diagnostics=Counter(x for v in signals for x in v['strict_block'])
    sensitivity=[]
    for r,v in rows:
        if v['pair'] and r['rate_kind']=='APR' and r['apr'] is not None:
            seconds=min(cfg['forecast']['horizon_hours']*3600,(r['end'] or m['end'] or now)-last['at'],
                        (m['end'] or now)-last['at'])
            if seconds<=0:
                continue
            for cap in cfg['portfolio_scenarios']['capital_usd']:
                for gas in cfg['execution_model']['gas_stress_usd']:
                    plan=economics(cap,D('.5'),cfg,r['apr'],seconds,gas)
                    sensitivity.append(dict(id=r['id'],capital=cap,gas=gas,seconds=seconds,
                        scenario='INDICATIVE_IF_ELIGIBLE',**plan))
    table(out,'sensitivity',sensitivity)
    filled=[x for x in result['orders'] if x['status']=='FILLED']
    paths=defaultdict(list)
    for event in signals:
        paths[event['id']].append(event)
    table(out,'campaign_paths',[dict(id=k,first=v[0]['at'],last=v[-1]['at'],
          elapsed_hours=(v[-1]['at']-v[0]['at'])/3600,observations=len(v),
          first_apr=v[0]['apr'],latest_apr=v[-1]['apr'],strict=v[-1]['strict_block'],
          proxy=v[-1]['proxy_block']) for k,v in paths.items()])
    summary=dict(health=stats,experiment=m['experiment_id'],config_hash=m['config_hash'],
        slots=len(h),latest_health=last.get('source_health'),latest_classifications=last.get('audit',{}).get('counts'),
        discovered=len(current),resolved_pools=len({r['address'] for r in current if r['classification']=='SUPPORTED_DEX_LP'}),
        vaults=sum(r['classification']=='SUPPORTED_VAULT' for r in current),unresolved=unresolved,
        merkl_campaigns=sum(r['source']=='merkl' for r in current),
        metrics=Counter(x['freshness_status'] for x in metrics),scenarios=counts,
        signals=Counter(x for row in signals for x in row['events']),episodes=len(episodes),
        lifetime_seconds={str(p):lengths[round((len(lengths)-1)*p/100)] if lengths else None for p in (25,50,75)},
        censored=sum(e['end'] is None for e in episodes),strict_reasons=diagnostics,
        indicative_studies=len(result['signal_studies']),indicative_fills=len(filled),
        strict_fills=0,strict_ready_pct=0 if stats['expected'] else None,strict_status='UNSUPPORTED_MODEL',
        market_status='NO_OPPORTUNITIES' if not rows else 'INSUFFICIENT_DATA' if not m['start'] else
            'NO_ELIGIBLE' if not any(n['indicative_candidates'] for n in counts.values()) else
            'NO_ELIGIBLE_FOR_ROTATION' if not any(n['proxy_rotation'] for n in counts.values()) else
            'OBSERVING' if len(h)<cfg['filters']['min_confirmations'] else
            'NO_TRADE_ECONOMIC' if not filled and not result['orders'] else 'OBSERVING')
    write(out/'summary.json',dump(summary))
    lines=['# Base · DEX Monitor 0.2',f"UTC {stamp(m['start'])} — {stamp(m['end'])}",
           '## Сбор и охват','Неполная выборка Base. Доля учитывает завершённые интервалы после допуска на задержку.',
           'Повторы без сбора видны в Actions как NOOP_DUPLICATE. Подробности в runs.csv, coverage.csv и freshness.csv.',
           '~~~json',json.dumps(summary,ensure_ascii=False,indent=2),'~~~',
           '## Кампании и эпизоды','Время первого и последнего наблюдения в signals.csv и episodes.csv. Шаг 30 мин. Половина ставки измеряется от первого пересечения, точный момент между снимками неизвестен.',
           'Пул | APR наград, % | TVL, USD | Отказы','---|---:|---:|---']
    for r,v in sorted(rows,key=lambda x:D(str(x[0]['apr'] or 0)),reverse=True)[:10]:
        lines.append(f"{r['address']} | {r['apr']} | {r['tvl']} | {', '.join(v['strict_block'])}")
    lines+=['## INDICATIVE','Условные сценарии без оценки principal, IL, продажи и права на награды. Не складывать результаты отдельных сигналов. Суммы в USD. Расходы оценочные, налоги не учтены.',
            'signal_studies.csv — независимые сигналы. proxy_rotation.csv — одна позиция на портфель. sensitivity.csv — сценарии газа. orders.csv — отложенные заказы.',
            'Капитал | Вход UTC | Валовой доход | Затраты | Разница','---|---|---:|---:|---:']
    for z in result['signal_studies'][-12:]:
        lines.append(f"{z['capital']} | {stamp(z['entry'])} | {z['gross']} | {z['cost']} | {z['indicative_yield_less_costs']}")
    lines+=['## Ротация INDICATIVE','Портфель | Начисление | Расходы | Разница | Статус','---|---:|---:|---:|---']
    for a in {x['wallet']:x for x in result['proxy_rotation']}.values():
        lines.append(f"{a['wallet']} | {a['gross']} | {a['cost']} | {a['indicative_yield_less_costs']} | {a['status']}")
    lines+=['## STRICT','Нет подтверждённой модели выплат и исполнимой цены выхода. Сделок 0. PASSIVE_LP, TOP_RATE, NET_ROTATION, alpha, IL, просадка стратегии и доходы от наград — N/A. Данных для вывода о прибыльности недостаточно.',
            'HODL · сценарий | NAV USD | Изменение USD | ETH','---|---:|---:|---:']
    for b in {x['portfolio']:x for x in result['strict_benchmark']}.values():
        lines.append(f"{b['portfolio']} | {b['nav']} | {b['pnl']} | {b['eth_equivalent']}")
    lines+=['## Проверить дальше','Проверить семантику временных меток и распределение наград конкретного gauge. Сравнить интервалы через compare-cadence. Интервалы 5/15 мин не восстанавливаются.']
    text='\n'.join(lines).replace('None','N/A')
    write(out/'latest.md',text)
    if m['final']:
        write(out/'final.md',text)


def compare(out,h,cfg,m,minutes):
    if any(n<30 or n%30 for n in minutes):
        raise ValueError('only multiples of 30')
    data={}
    def first(rows):
        result={}
        for s in rows:
            for r in s['market']:
                if r['campaign_id']:
                    result.setdefault(r['id'],s['at'])
        return result
    base=first(h)
    for n in minutes:
        subset=[s for s in h if (s['slot']-h[0]['slot'])*30%n==0]
        seen=first(subset)
        result=simulate_v2(subset,cfg,m['end'],m['final'])
        data[n]=dict(missed=sorted(base.keys()-seen.keys()),delay_seconds={k:t-base[k] for k,t in seen.items()},
            missed_fraction=(len(base)-len(seen))/len(base) if base else None,
            orders=len(result['orders']),episodes=len(result['episodes']),slots=len(subset))
        for k,v in result.items():
            out.mkdir(exist_ok=True,parents=True)
            table(out,str(n)+'-'+k,v)
    write(out/'comparison.json',dump(data))
