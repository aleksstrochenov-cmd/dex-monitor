from decimal import Decimal as D
from .feed import ETH,USD,number

DAY=86400
YEAR=365*DAY
STRATEGIES=('HODL','CASH_USDC','PASSIVE_LP','TOP_RATE','NET_ROTATION','INCENTIVE_PROXY')

def period(pct,seconds,kind):
    rate=D(pct)/100
    dt=D(seconds)/YEAR
    if kind=='APR':
        return rate*dt
    if kind=='APY':
        return (1+rate)**dt-1

def amounts(x,y,ratio):
    a=(x*y/ratio).sqrt()
    return a,a*ratio

def range_amounts(liquidity,price,lo,hi):
    if not 0<lo<hi or price<=0:
        raise ValueError('range')
    p=D(min(hi,max(lo,price))).sqrt()
    return liquidity*(1/p-1/D(hi).sqrt()),liquidity*(p-D(lo).sqrt())

def quote(s,key):
    v=s['prices'].get(key,{})
    ts=number(v.get('timestamp'))
    if ts and 0<=s['at']-ts<=5400 and (number(v.get('confidence')) or 0)>=D('.9'):
        return number(v.get('price'))

def valid(s):
    return bool(s['rows'] and not s['errors'] and quote(s,ETH) and quote(s,USD))

def gates(r,s,cfg):
    t=s['at']
    f=cfg['filters']
    why=[]
    if s['errors'] or not r.get('updated') or not 0<=t-r['updated']<=60*f['max_snapshot_age_minutes']:
        why.append('STALE_SOURCE')
    if set(r['tokens'])!={ETH,USD}:
        why.append('PAIR')
    if not quote(s,r['reward']):
        why.append('REWARD_PRICE')
    if not quote(s,ETH) or not quote(s,USD):
        why.append('PRICE')
    elif abs(quote(s,USD)-1)*100>f['stablecoin_max_deviation_pct']:
        why.append('DEPEG_ALERT')
    if min(number(r[k]) or 0 for k in ('tvl','liquidity'))<f['min_tvl_usd']:
        why.append('LOW_LIQUIDITY')
    if not r['start'] or r['start']>t or not r['end'] or r['end']-t<DAY*f['min_remaining_campaign_days']:
        why.append('DATES')
    if (number(r['apr']) or 0)<max(f['min_total_apr_pct'],f['min_reward_apr_pct']):
        why.append('RATE')
    verified=next((v for v in cfg['universe']['allowed_deployments']
        if v['pool']==r['pool'] and v['campaign']==r['source_id'] and v['reward']==r['reward']
        and v['type']==r['kind']=='UNISWAP_V2' and v['rules']=='proportional_unlocked'
        and v['verified_until']>=t and v['reviewed'] is True),None)
    if not verified or not {ETH,USD,r['reward']}<=set(cfg['universe']['allowed_tokens']):
        why.append('UNKNOWN_RULES')
    if not number(r.get('eligible')) or not number(r.get('emission')):
        why.append('UNKNOWN_EMISSION')
    return why

def simulate(history,cfg,end):
    signals,marks,orders=[],[],[]
    last,streak,active,wallets={},{},{},{}
    episodes=[]
    f=cfg['filters']
    ex=cfg['execution_model']
    fc=cfg['forecast']
    gas=D(str(ex['base_gas_usd_per_action_assumption']))
    swap=D(ex['swap_fee_bps_assumption']+ex['slippage_bps_assumption'])/10000
    gap=cfg['experiment']['max_gap_minutes']*60
    prev=None
    for s in history:
        t=s['at']
        rows={r['id']:r for r in s['rows']}
        safe={}
        for k,ep in active.items():
            if k not in rows or s['errors'] or t-prev>gap:
                ep['gap']=True
        for k in set(streak)-rows.keys():
            streak[k]=0
        for k,r in rows.items():
            why=gates(r,s,cfg)
            safe[k]=why
            streak[k]=0 if why else 1+(streak.get(k,0) if prev and t-prev<=gap else 0)
            apr=number(r['apr'])
            events=[]
            if k not in last:
                events.append('NEW_CAMPAIGN')
            elif apr is not None and number(last[k]['apr']) is not None and apr>number(last[k]['apr']):
                events.append('REWARD_INCREASE')
            if r['end'] and r['end']-t<=2*DAY:
                events.append('CAMPAIGN_ENDED' if t>=r['end'] else 'CAMPAIGN_ENDING')
            if apr is None or 'STALE_SOURCE' in why:
                if k in active:
                    active[k]['gap']=True
            elif apr>=max(f['min_reward_apr_pct'],f['min_total_apr_pct']) and (not r['end'] or t<r['end']):
                if k not in active:
                    events.append('HIGH_REWARD_APR')
                    active[k]=dict(id=k,start=t,last=t,end=None,gap=False)
                    episodes.append(active[k])
                active[k]['last']=t
            elif k in active:
                active.pop(k)['end']=t
            signals.append(dict(at=t,id=k,events=events,reasons=why,apr=apr,
                decision='ENTER_CANDIDATE' if streak[k]>=f['min_confirmations'] else 'NO_TRADE'))
            last[k]=r
        prev=t
        p,q=quote(s,ETH),quote(s,USD)
        if not p or not q:
            continue
        if not wallets and valid(s):
            sc=cfg['portfolio_scenarios']
            for cap in sc['capital_usd']:
                for alloc in sc['initial_allocations']:
                    for name in STRATEGIES:
                        weight=D(alloc['eth_pct'])/100 if name!='CASH_USDC' else D(0)
                        x,y=cap*weight/p,cap*(1-weight)/q
                        wallets[cap,alloc['id'],name]=dict(x=x,y=y,x0=x,y0=y,w=weight,
                            pos=None,pending=None,cost=D(0),earned=D(0),used=False)
        for (cap,alloc,name),w in wallets.items():
            key=f'{cap}/{alloc}/{name}'
            proxy=name=='INCENTIVE_PROXY'
            candidates={}
            free=w['x']*p+w['y']*q
            for k,r in rows.items():
                if name in ('HODL','CASH_USDC') or streak[k]<f['min_confirmations']:
                    continue
                h=min(fc['horizon_hours']*3600,end-t,r['end']-t)
                c=(D(cap) if w['pos'] else free)*D(str(ex['max_position_fraction']))
                costs=gas*6+swap*c*(1+abs(w['w']-D('.5')))
                if h<=0 or c<=costs:
                    continue
                daily=number(r['emission'])*quote(s,r['reward'])*DAY
                tvl=number(r['eligible'])
                gross=daily*c/(tvl*D('1.5')+c)*h/DAY*D('.8')
                stress=daily*c/(tvl*D('2.5')+c)*h/DAY*D('.5')
                if costs<=gross/D(4) and gross-costs>=max(D('.5'),cap*D('.005')) and stress-costs>=cap*D('.0025'):
                    candidates[k]=number(r['apr']) if name=='TOP_RATE' else gross-costs
            best=max(sorted(candidates),key=candidates.get,default=None)
            pos=w['pos']
            val=matched=D(0)
            priced=True
            if pos:
                k=pos['id']
                a,b=amounts(pos['x'],pos['y'],p/q)
                val=a*p+b*q
                matched=pos['x']*p+pos['y']*q
                dt=min(t,end,pos['end'])-pos['at']
                rp=quote(s,pos['reward'])
                priced=bool(rp and k in rows and not s['errors'])
                if priced and 0<dt<=gap and pos['good']:
                    pos['units']+=pos['rate']*dt
                pos['good']=priced and not safe.get(k,True)
                if pos['good']:
                    r=rows[k]
                    pos['rate']=number(r['emission'])*val/(number(r['eligible'])+val)
                    if proxy:
                        pos['rate']=val*number(r['apr'])/100/YEAR/rp
                pos['at']=t
                if rp:
                    val+=pos['units']*rp
            pending=w['pending']
            if pending:
                k,action,when=pending
                status='REJECTED'
                if t-when>gap or t>=end:
                    status='EXPIRED'
                elif action=='OPEN' and k in candidates and not pos:
                    r=rows[k]
                    reserve=free*D(str(ex['gas_reserve_fraction']))
                    cost=3*gas+free*swap*abs(w['w']-D('.5'))
                    c=(free-reserve-cost)*D(str(ex['max_position_fraction']))
                    if c>0 and reserve>=gas*3:
                        rate=number(r['emission'])*c/(number(r['eligible'])+c)
                        if proxy:
                            rate=c*number(r['apr'])/100/YEAR/quote(s,r['reward'])
                        pos=w['pos']=dict(id=k,x=c/2/p,y=c/2/q,opened=t,at=t,end=r['end'],
                            reward=r['reward'],rate=rate,units=D(0),good=True)
                        w['x']=reserve/p
                        w['y']=(free-cost-c-reserve)/q
                        w['cost']+=cost
                        val=matched=c
                        status='FILLED'
                        w['used']=True
                elif action=='CLOSE' and priced and pos:
                    cost=3*gas+swap*(abs(a*p-w['w']*val)+pos['units']*rp)
                    net=free+val-cost
                    if net>=0:
                        w['earned']+=pos['units']*rp
                        w['cost']+=cost
                        w['x'],w['y']=net*w['w']/p,net*(1-w['w'])/q
                        pos=w['pos']=None
                        val=matched=D(0)
                        status='FILLED'
                orders.append(dict(at=t,wallet=key,id=k,action=action,status=status))
                w['pending']=None
            if t<end and not pending:
                if not pos and best and not (name=='PASSIVE_LP' and w['used']):
                    w['pending']=(best,'OPEN',t)
                if pos and priced:
                    k=pos['id']
                    rotate=name!='PASSIVE_LP' and best and best!=k and t-pos['opened']>=ex['min_hold_hours']*3600
                    if rotate or t>=pos['end']-1800 or set(safe[k])-{'DATES','RATE'}:
                        w['pending']=(k,'CLOSE',t)
                if w['pending']:
                    k,action,_=w['pending']
                    orders.append(dict(at=t,wallet=key,id=k,action=action,status='PENDING'))
            nav=w['x']*p+w['y']*q+val
            hodl=w['x0']*p+w['y0']*q
            marks.append(dict(at=t,wallet=key,nav=nav if priced else None,hodl=hodl,
                excess=nav-hodl if priced else None,eth=nav/p if priced else None,
                matched=matched,open_value=val,cost=w['cost'],converted=w['earned'],mode='indicative' if proxy else 'strict',
                status=('open' if priced else 'open/unpriced') if pos else 'idle'))
    return dict(signals=signals,orders=orders,marks=marks,episodes=episodes)
