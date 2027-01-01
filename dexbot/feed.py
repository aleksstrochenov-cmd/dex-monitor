"""Public GET endpoints only. No redirects."""
import json, random, re, time
from urllib.request import build_opener, HTTPRedirectHandler, Request
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from decimal import Decimal as D
from datetime import datetime

ETH = '0x4200000000000000000000000000000000000006'
USD = '0x833589fcd6edb6e08f4c7c32d4f71b54bda02913'
M = 'https://api.merkl.xyz/v4/'
S = 'https://api.dexscreener.com/latest/dex/pairs/base/'
L = 'https://coins.llama.fi/prices/current/'

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None

def number(x):
    try:
        n = D(str(x))
        return n if n.is_finite() and n >= 0 else None
    except ArithmeticError:
        return None

def address(x):
    a = str(x).lower()
    return a if re.fullmatch('0x[a-f0-9]{40}', a) else None

def epoch(x):
    try:
        if number(x) is not None:
            return int(x) // (1000 if int(x)>10**12 else 1)
        return int(datetime.fromisoformat(x.replace('Z','+00:00')).timestamp())
    except (ValueError,TypeError,AttributeError,OverflowError):
        return None

def get(url, deadline):
    if not url.startswith((M,S,L)):
        raise ValueError('host')
    for i in range(3):
        left = deadline-time.monotonic()
        if left <= 0:
            raise TimeoutError
        try:
            request=Request(url,headers={'User-Agent':'dex-monitor/1.0 (+https://github.com/aleksstrochenov-cmd/dex-monitor)','Accept':'application/json'})
            with build_opener(NoRedirect).open(request, timeout=min(7,left)) as r:
                return json.loads(r.read(12000000),parse_float=str,parse_constant=str)
        except (URLError,OSError) as exc:
            if i==2 or isinstance(exc,HTTPError) and exc.code != 429 and exc.code < 500:
                raise
            delay = getattr(exc,'headers',{}).get('Retry-After','')
            pause = int(delay) if delay.isdigit() else 2**i+random.random()
            if pause >= deadline-time.monotonic():
                raise TimeoutError
            time.sleep(pause)

def pages(fetch, path, errors):
    seen = set()
    for page in range(100):
        batch = fetch(M+path+'?'+urlencode(dict(chainId=8453,items=100,page=page,status='LIVE')))
        if not isinstance(batch,list):
            errors.append(path+':schema')
            break
        if not batch:
            break
        before=len(seen)
        for obj in batch:
            if not isinstance(obj,dict) or not obj.get('id'):
                errors.append(path+':row')
                continue
            if obj['id'] not in seen:
                seen.add(obj['id'])
                yield obj
        if len(seen)==before:
            errors.append(path+':repeat')
            break
    else:
        errors.append(path+':limit')

def verified_emission(r,o,cfg):
    """Only deployments explicitly reviewed as distributing a fixed budget uniformly."""
    c=r['campaign']
    for v in cfg['universe']['allowed_deployments']:
        if (v.get('pool')!=r['pool'] or v.get('campaign')!=c['id']
            or v.get('reward')!=r['reward'] or v.get('reviewed') is not True
            or v.get('rules')!='proportional_unlocked' or v.get('eligible_basis')!='all_pool_tvl'
            or v.get('distribution')!='uniform_fixed_budget' or r['kind']!='UNISWAP_V2'
            or c.get('type')!=r['kind'] or c.get('hasOverrides') is not False
            or c.get('distributionChainId')!=8453 or c.get('childCampaignIds')
            or not r['start'] or not r['end'] or r['end']<=r['start']):
            continue
        token=c.get('rewardToken') or {}
        decimals=token.get('decimals')
        amount=number(c.get('amount'))
        if (not amount or not isinstance(decimals,int) or not 0<=decimals<=36
            or decimals!=v.get('decimals') or str(c['amount'])!=v.get('amount_raw')
            or c.get('distributionType')!=v.get('distribution_type') or not v.get('distribution_type')
            or r['start']!=v.get('start') or r['end']!=v.get('end')
            or c.get('params')!=v.get('reviewed_params') or 'reviewed_params' not in v):
            continue
        r['eligible']=number(o.get('tvl'))
        r['emission']=amount/(D(10)**decimals)/(r['end']-r['start'])

def collect(cfg, audit=None):
    start=time.monotonic()
    errors, requests, pools, prices, rows = [],[],{}, {},[]
    def fetch(url):
        try:
            v=get(url,start+78)
            requests.append([url.split('?')[0][:65],int(time.time())])
            if audit is not None and url.startswith(M) and isinstance(v,list):
                for item in v:
                    if isinstance(item,dict) and item.get('id'):
                        audit['received'][url.split('?')[0].split('/')[-1]+':'+str(item['id'])]=requests[-1][1]
            return v
        except Exception as e:
            errors.append(url.split('/')[2]+':'+type(e).__name__+str(getattr(e,'code','')))
    ops={}
    for o in pages(fetch,'opportunities',errors):
        a=address(o.get('identifier'))
        if audit is not None:
            category=('WRONG_CHAIN' if str(o.get('chainId'))!='8453' else
                      'UNSUPPORTED_KIND' if o.get('action')!='POOL' else
                      'UNRESOLVED_POOL' if not a else 'POOL')
            audit['counts'][category]+=1
            if category!='POOL':
                audit['excluded'].append(dict(id=o['id'],action=o.get('action'),kind=o.get('type'),
                    identifier=o.get('identifier'),classification=category))
        if str(o.get('chainId'))=='8453' and a and o.get('action')=='POOL':
            ops[o['id']]=o
    tokens={ETH,USD}
    if audit is not None:
        tokens.update(cfg['universe']['tokens'].values())
    for c in pages(fetch,'campaigns',errors):
        oid=c.get('opportunityId') or (c.get('opportunity') or {}).get('id')
        o=ops.get(oid)
        if not o or c.get('computeChainId')!=8453:
            if audit is not None:
                audit['counts']['WRONG_CHAIN' if c.get('computeChainId')!=8453 else 'NO_LINKED_LP']+=1
            continue
        a=address(o['identifier'])
        reward=address((c.get('rewardToken') or {}).get('address'))
        if reward:
            tokens.add(reward)
        kind=str(o.get('type','UNKNOWN'))
        pool='8453:'+str((o.get('protocol') or {}).get('id'))+':'+a+':'+kind
        rows.append(dict(id=pool+':'+str(c['id']),pool=pool,address=a,kind=kind,
            campaign=c,opportunity=oid,reward=reward,start=epoch(c.get('startTimestamp')),
            end=epoch(c.get('endTimestamp')),apr=number(c.get('apr')),tvl=number(o.get('tvl')),
            updated=epoch((o.get('aprRecord') or {}).get('timestamp')),source_id=c['id'],
            rate_kind='APR',unit='percent',eligible=None,emission=None))
    if cfg['sources']['llama_coins']['enabled']:
        keys=sorted(tokens)
        for i in range(0,len(keys),25):
            data=fetch(L+','.join('base:'+k for k in keys[i:i+25]))
            for k,v in (data or {}).get('coins',{}).items():
                prices[k.split(':')[-1].lower()]=v
    addresses=sorted({r['address'] for r in rows})
    limit=cfg['universe']['max_pools']
    if len(addresses)>limit:
        errors.append('pool_limit')
    for i in range(0,min(limit,len(addresses)),20):
        if i:
            time.sleep(2)
        data=fetch(S+','.join(addresses[:limit][i:i+20]))
        for p in (data or {}).get('pairs') or []:
            if p.get('chainId')=='base':
                if audit is not None:
                    audit['received']['dex:'+str(address(p.get('pairAddress')))]=requests[-1][1]
                pools[address(p.get('pairAddress')) or 'unknown']=p
    for r in rows:
        p=pools.get(r['address'],{})
        verified_emission(r,ops[r['opportunity']],cfg)
        r['tokens']=[address(p.get(k,{}).get('address')) for k in ('baseToken','quoteToken')]
        r['liquidity']=number((p.get('liquidity') or {}).get('usd'))
    unresolved=[r for r in rows if not all(r['tokens']) or r['kind']=='ENCOMPASSING']
    rows=[r for r in rows if all(r['tokens']) and r['kind']!='ENCOMPASSING']
    if not ops or not rows:
        errors.append('no_linked_campaigns')
    return dict(at=int(time.time()),rows=rows,unresolved=unresolved,prices=prices,pools=pools,opportunities=ops,
                errors=errors,requests=requests,runtime=round(time.monotonic()-start,3))
