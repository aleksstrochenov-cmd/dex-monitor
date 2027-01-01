"""Forward-only v0.2 signals. Indicative amounts exclude changes in principal."""
from decimal import Decimal as D
from collections import Counter
from .feed import address, number, ETH, USD
from .model import DAY, period, amounts


def pair(cfg, tokens):
    table=cfg['universe']['tokens']
    for label in cfg['universe']['allowed_pair_symbols']:
        if len(tokens)==2 and all(address(x) for x in tokens) and set(tokens)=={table[t] for t in label.split('-')}:
            return label


def rates(r,cfg):
    apr=number(r['apr']) if r['rate_kind']=='APR' else None
    fees=number(r['fee_apr']) if r['compatible'] and r.get('fee_kind')=='APR' else None
    total=apr+(fees or 0) if apr is not None else None
    f=cfg['filters']
    passed=(apr is not None and apr>=f['min_reward_apr_pct'] and total>=f['min_compatible_total_apr_pct'])
    return total,passed


def price(s,token):
    p=s['price_metrics'].get(token,{})
    raw=s['raw']['prices'].get(token,{})
    ts=p.get('source_updated_at')
    if (p.get('freshness_status')=='FRESH' and ts and p.get('available_at') is not None
            and p['available_at']<=s['at'] and 0<=s['at']-ts<=p['threshold_seconds']
            and (number(raw.get('confidence')) or 0)>=D('.9')):
        return number(p['value'])


def evaluate(r,s,cfg):
    f=cfg['filters']
    ex=cfg['execution_model']
    t=s['at']
    pair_id=pair(cfg,r['tokens'])
    flags=list(r['quality_flags'])
    block=[]
    if r['chain']!=8453 or not pair_id or not address(r['address']) or r['classification']!='SUPPORTED_DEX_LP':
        block.append('OUTSIDE_UNIVERSE')
    if not r['observed_at'] or not 0<=t-r['observed_at']<=60*f['max_snapshot_age_minutes']:
        block.append('OBSERVATION_TIME')
    if r.get('end') and t>=r['end'] or r.get('start') and t<r['start']:
        block.append('INACTIVE')
    if r['rate_kind'] not in ('APR','APY') or number(r['apr']) is None:
        block.append('UNKNOWN_RATE')
    if not r['reward'] or not price(s,r['reward']):
        block.append('REWARD_UNPRICED')
    if not all(price(s,k) for k in r['tokens']):
        block.append('YIELD_ONLY/UNPRICED')
    for symbol in cfg['universe']['stablecoins']:
        token=cfg['universe']['tokens'][symbol]
        if token in r['tokens'] and price(s,token) and abs(price(s,token)-1)*100>D(str(f['stablecoin_max_deviation_pct'])):
            block.append('DEPEG')
    if (number(r['liquidity']) or 0)<ex['min_exit_liquidity_usd']:
        block.append('EXIT_LIQUIDITY')
    if 'POSSIBLE_DUPLICATE' in flags:
        block.append('POSSIBLE_DUPLICATE')
    freshness=r['metrics'].get('reward',{}).get('freshness_status','UNKNOWN')
    available=r['metrics'].get('reward',{}).get('available_at')
    if available is None or available>t:
        block.append('RATE_UNAVAILABLE')
    if freshness!='FRESH':
        flags.append('METRIC_FRESHNESS_'+freshness)
        if freshness!='UNKNOWN' or not ex['proxy_assumes_unknown_freshness']:
            block.append('RATE_TIME')
    if not r['end']:
        flags.append('END_UNKNOWN')
    flags.extend(['ELIGIBILITY_UNKNOWN','CLAIMABILITY_UNKNOWN','NO_EXECUTABLE_EXIT_QUOTE'])
    strict=list(dict.fromkeys(block+flags))
    if not r['eligible'] or not r['emission']:
        strict.append('UNKNOWN_EMISSION')
    if not r['end'] or r['end']-t<DAY*f['min_remaining_campaign_days']:
        strict.append('REMAINING_TIME')
    total,passed=rates(r,cfg)
    if not passed:
        strict.append('RATE_GATES')
    if r['kind']!='UNISWAP_V2':
        strict.append('UNSUPPORTED_MODEL')
    # No approved deployment currently supplies all position, eligibility and exit evidence.
    strict.append('NO_VERIFIED_DEPLOYMENT')
    return dict(pair=pair_id,compatible_total_floor=total,rate_gates=passed,
                uncertainty=flags,proxy_block=block,strict_block=strict)


def accrual(cap,rate,kind,dt,max_gap):
    if dt<=0 or dt>max_gap or number(rate) is None:
        return None
    frac=period(number(rate),dt,kind)
    return cap*frac if frac is not None else None


def emission_units(units_per_second,capital,eligible,seconds):
    if eligible<=0 or capital<=0 or seconds<0:
        raise ValueError('invalid share')
    return units_per_second*seconds*capital/(capital+eligible)


def cp_mark(x,y,p,q,units,reward_price,cost):
    a,b=amounts(x,y,p/q)
    hodl=x*p+y*q
    lp=a*p+b*q
    nav=lp+units*reward_price-cost
    return dict(hodl=hodl,inventory=lp,il=lp-hodl,nav=nav,excess=nav-hodl)


def fees(c,ex,weight,gas=None):
    g=D(str(ex['base_gas_usd_per_action_assumption'] if gas is None else gas))
    bps=D(ex['swap_fee_bps_assumption']+ex['slippage_bps_assumption'])/10000
    return {side+'_'+action:g+(c*abs(weight-D('.5'))*bps if action=='swap' else 0)
            for side in ('entry','exit') for action in ex[side+'_actions']
            if action!='swap' or weight!=D('.5')}


def economics(cap,weight,cfg,apr,seconds,gas=None):
    ex,fc=cfg['execution_model'],cfg['forecast']
    reserve=cap*D(str(ex['gas_reserve_fraction']))
    estimate=sum(fees(cap,ex,weight,gas).values())
    c=max(D(0),(cap-reserve-estimate)*D(str(ex['max_position_fraction'])))
    parts=fees(c,ex,weight,gas)
    cost=sum(parts.values())
    gross=accrual(c,apr,'APR',seconds,fc['horizon_hours']*3600) or D(0)
    stressed=gross*(100-fc['reward_price_haircut_pct'])/(100+fc['eligible_tvl_growth_pct'])
    margin=max(D(str(fc['min_extra_profit_usd'])),cap*D(str(fc['min_extra_profit_pct_of_capital']))/100)
    return dict(principal=c,cost=cost,breakdown=parts,gross=gross,net=stressed-cost,
                qualifies=bool(c and cost<=stressed*D(str(ex['max_cost_fraction_of_expected_gross']))
                and stressed-cost>=margin and reserve>=sum(v for k,v in parts.items() if k.startswith('exit_'))))


def simulate_v2(history,cfg,end,final=False):
    exp=cfg['experiment']
    fc=cfg['forecast']
    ex=cfg['execution_model']
    sc=cfg['portfolio_scenarios']
    gap=exp['max_gap_minutes']*60
    delay=ex['execution_delay_slots']
    confirmations=cfg['filters']['min_confirmations']
    scenarios=cfg['tvl_scenarios']
    signals,episodes,orders,accounts,bench,studies=[],[],[],[],[],[]
    last,live,streak,books,initial,pending_study={},{},{},{},{},{}
    changed={}
    prev=None
    previous=set()
    eligible_before=set()
    for s in history:
        t,slot=s['at'],s['slot']
        by_id={}
        for r in s['market']:
            k=r['id']
            old=last.get(k)
            for key,m in r['metrics'].items():
                if old and key in old['metrics'] and old['metrics'][key]['value']!=m['value']:
                    changed[k,key]=m['observed_at']
                m['last_value_changed_at']=changed.get((k,key))
            verdict=evaluate(r,s,cfg)
            by_id[k]=(r,verdict)
            rate=number(r['apr'])
            events=[]
            if not old and r['campaign_id'] and r['source']!='beefy':
                events.append('NEW_CAMPAIGN')
            if old:
                for name,label in [('apr','APR_INCREASE'),('emission','EMISSION_RATE_INCREASE'),('tvl','TVL_DROP')]:
                    x,y=number(old[name]),number(r[name])
                    if x is not None and y is not None and ((name=='tvl' and y<x) or (name!='tvl' and y>x)):
                        events.append(label)
            active=not r['end'] or r['end']>t
            if k in live and (not active or rate is not None and not verdict['rate_gates']):
                live.pop(k).update(end=t,status='ENDED' if not active else 'BELOW_GATE')
            if active and verdict['rate_gates']:
                if k not in live:
                    events.append('HIGH_REWARD_APR')
                    live[k]=dict(id=k,first=t,last=t,first_rate=rate,end=None,status='RIGHT_CENSORED',gap=False)
                    episodes.append(live[k])
                live[k]['last']=t
            if old and rate is not None:
                for e in reversed(episodes):
                    if e['id']==k:
                        if rate<=e['first_rate']/2 and 'half_at' not in e:
                            e['half_at']=t
                        break
            if k in live and rate is None:
                live[k]['gap']=True
            for name,threshold in scenarios.items():
                tvl=number(r['tvl'])
                ok=tvl is not None and tvl>=threshold
                ident=(k,name)
                proxy=ok and not verdict['proxy_block'] and cfg['modes']['indicative_proxy']
                streak[ident]=(streak.get(ident,0) if prev and t-prev<=gap and k in previous else 0)+1 if proxy else 0
                if proxy and streak[ident]==confirmations:
                    events.append('PROXY_SIGNAL_'+name)
            if r['campaign_id'] and r['source']!='beefy':
                signals.append(dict(id=k,at=t,address=r['address'],protocol=r['protocol'],apr=rate,
                    tvl=r['tvl'],events=events,start=r['start'],end=r['end'],**verdict))
            last[k]=r
        for k,e in live.items():
            if k not in by_id or prev and t-prev>gap:
                e['gap']=True
        p,q=price(s,ETH),price(s,USD)
        for key,z in list(pending_study.items()):
            k,cap=key
            row,v=by_id.get(k,(None,None))
            if not row or v['proxy_block'] or t-z['last']>gap or t>=end and not z['entry']:
                z['status']='MISSING_OR_BLOCKED'
                del pending_study[key]
            elif z['entry'] is None:
                if slot>=z['slot']+delay:
                    plan=economics(cap,D('.5'),cfg,row['apr'],min(fc['horizon_hours']*3600,end-t))
                    z.update(entry=t,last=t,principal=plan['principal'],cost=plan['cost'],rate=row['apr'],
                             kind=row['rate_kind'],status='OBSERVING',gross=D(0),limit=min(end,row['end'] or end,t+fc['horizon_hours']*3600))
            else:
                dt=min(t,z['limit'])-z['last']
                y=accrual(z['principal'],z['rate'],z['kind'],dt,gap)
                if y is not None:
                    z['gross']+=y
                    z['indicative_yield_less_costs']=z['gross']-z['cost']
                z.update(last=t,rate=row['apr'],kind=row['rate_kind'])
                if t>=z['limit']:
                    z['status']='COMPLETE'
                    del pending_study[key]
        for k,(r,v) in by_id.items():
            if (v['proxy_block'] or not cfg['modes']['indicative_proxy'] or not end or t>=end
                    or t<end-exp['duration_days']*DAY):
                continue
            for cap in sc['capital_usd']:
                if (k,cap) not in pending_study and (k not in eligible_before or
                       'HIGH_REWARD_APR' in next((x['events'] for x in reversed(signals)
                         if x['at']==t and x['id']==k),[])):
                    z=dict(id=k,capital=cap,signal=t,slot=slot,entry=None,last=t,status='PENDING',
                        model_kind='INDICATIVE',assumes_eligible=True,assumes_in_range=True,confidence='LOW',
                        uncertainty=v['uncertainty'],gross=None,cost=None,indicative_yield_less_costs=None)
                    pending_study[k,cap]=z
                    studies.append(z)
        eligible_before={k for k,(r,v) in by_id.items() if not v['proxy_block']}
        if not end or t<end-exp['duration_days']*DAY:
            eligible_before=set()
            prev,previous=t,set(by_id)
            continue
        for cap in sc['capital_usd']:
            for alloc in sc['initial_allocations']:
                weight=D(alloc['eth_pct'])/100
                root=f"{exp['id']}/{cap}/{alloc['id']}"
                if p and q and root not in initial:
                    initial[root]=(cap*weight/p,cap*(1-weight)/q)
                if root not in initial:
                    continue
                x,y=initial[root]
                nav=x*p+y*q if p and q else None
                bench.append(dict(at=t,portfolio=root+'/STRICT/HODL',eth_units=x,usdc_units=y,
                    nav=nav,eth_equivalent=nav/p if nav else None,pnl=nav-cap if nav else None))
                for name in scenarios:
                    wallet=root+'/INDICATIVE/NET_ROTATION/'+name
                    w=books.setdefault(wallet,dict(pos=None,pending=None,gross=D(0),cost=D(0),uncertain=False))
                    choices={}
                    for k,(r,v) in by_id.items():
                        if (not p or not q or streak.get((k,name),0)<confirmations or not v['rate_gates']
                            or t>=end or not r['end'] or r['end']-t<cfg['filters']['min_remaining_campaign_days']*DAY):
                            continue
                        seconds=min(fc['horizon_hours']*3600,r['end']-t,end-t)
                        plan=economics(max(D(0),cap-w['cost']),weight,cfg,r['apr'],seconds)
                        if plan['qualifies']:
                            choices[k]=plan
                    pos=w['pos']
                    if pos:
                        r,v=by_id.get(pos['id'],(None,None))
                        dt=min(t,pos['end'],end)-pos['at']
                        gain=accrual(pos['principal'],pos['rate'],'APR',dt,gap)
                        if gain is not None and r and not v['proxy_block'] and t-pos['at']<=gap and pos['good']:
                            w['gross']+=gain
                        else:
                            w['uncertain']=True
                        pos.update(at=t,good=bool(r and not v['proxy_block']),rate=r['apr'] if r else None)
                    pending=w['pending']
                    if pending and slot>=pending['slot']+delay:
                        k=pending['id']
                        state='REJECTED'
                        filled={}
                        if t-pending['at']>gap or t>=end:
                            state='EXPIRED'
                        elif pending['action']=='OPEN' and k in choices and not pos:
                            plan=choices[k]
                            r=by_id[k][0]
                            filled={a:b for a,b in plan['breakdown'].items() if a.startswith('entry_')}
                            pos=w['pos']=dict(id=k,at=t,opened=t,principal=plan['principal'],rate=r['apr'],
                                end=r['end'],good=True,exit={a:b for a,b in plan['breakdown'].items() if a.startswith('exit_')})
                            state='FILLED'
                        elif pending['action']=='CLOSE' and pos:
                            if p and q and k in by_id and not by_id[k][1]['proxy_block']:
                                filled=pos['exit']
                                pos=w['pos']=None
                                state='FILLED'
                            else:
                                state='UNPRICED_EXIT_PENDING'
                        orders.append(dict(**pending,executed_at=t,status=state,costs=filled))
                        w['cost']+=sum(filled.values())
                        w['pending']=None
                    best=max(sorted(choices),key=lambda k:choices[k]['net'],default=None)
                    action=None
                    if pos and not pending:
                        k=pos['id']
                        if not pos['good'] or pos['end']-t<=1800 or end-t<=1800:
                            action='CLOSE'
                        elif (best and best!=k and t-pos['opened']>=ex['min_hold_hours']*3600
                              and by_id[best][1]['pair']==by_id[k][1]['pair']):
                            h=min(end,pos['end'],by_id[best][0]['end'],t+fc['horizon_hours']*3600)-t
                            hold=economics(cap,weight,cfg,pos['rate'],h)
                            switch=economics(cap,weight,cfg,by_id[best][0]['apr'],h)
                            extra=switch['net']-(hold['net']+hold['cost'])
                            if switch['qualifies'] and extra>=max(D(str(fc['min_extra_profit_usd'])),cap*D(str(fc['min_extra_profit_pct_of_capital']))/100):
                                action='CLOSE'
                    elif not pos and not pending and best:
                        k,action=best,'OPEN'
                    if action and t<end and (action!='OPEN' or t+1800<end):
                        w['pending']=dict(order_id=wallet+'/'+str(slot),wallet=wallet,slot=slot,id=k,at=t,action=action)
                        orders.append(dict(**w['pending'],executed_at=None,status='PENDING',costs={}))
                    accounts.append(dict(at=t,wallet=wallet,model_kind='INDICATIVE',assumes_eligible=True,
                        assumes_in_range=True,confidence='LOW',position=pos['id'] if pos else None,
                        gross=w['gross'],cost=w['cost'],indicative_yield_less_costs=w['gross']-w['cost'],
                        status='UNPRICED_EXIT_PENDING' if pos and final and s is history[-1] else
                        'GAP' if w['uncertain'] else 'OPEN' if pos else 'IDLE'))
        prev,previous=t,set(by_id)
    if final:
        for w in books.values():
            if w['pending']:
                orders.append(dict(**w['pending'],executed_at=None,status='EXPIRED',costs={}))
        for z in pending_study.values():
            z['status']='RIGHT_CENSORED' if z['entry'] else 'EXPIRED'
    return dict(signals=signals,episodes=episodes,orders=orders,proxy_rotation=accounts,
                signal_studies=studies,strict_benchmark=bench)
