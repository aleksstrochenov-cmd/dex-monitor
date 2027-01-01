"""v0.2 discovery. No adapter grants economic eligibility by itself."""
import time
import json
from collections import Counter
from decimal import Decimal as D
from urllib.request import build_opener, Request
from .feed import address, collect, number, epoch, ETH, USD, NoRedirect
from .aero import discover,check_vault

BE = 'https://api.beefy.finance/vaults'
DX = 'https://api.dexscreener.com/token-pairs/v1/base/'


def metric(cfg, key, field, value, unit, obj, fetched, updated=None, semantics='unknown',
           kind='UNKNOWN', bucket=None):
    ttl = cfg['freshness_seconds'][key]
    age = fetched-updated if updated is not None and fetched is not None else None
    status = ('CLOCK_SKEW' if age is not None and age<0 else
              'UNKNOWN' if age is None or value is None or semantics!='value_time' else
              'STALE' if age>ttl else 'FRESH')
    source, name = key.split('.')
    return dict(value=value,unit=unit,metric_kind=name,source=source,source_field=field,
                source_object_id=obj,rate_kind=kind,fetched_at=fetched,observed_at=fetched,
                available_at=fetched,last_checked_at=fetched,last_value_changed_at=None,
                source_updated_at=updated,source_timestamp_semantics=semantics,
                bucket_start_at=bucket,bucket_end_at=None,age_seconds=age,threshold_seconds=ttl,
                freshness_status=status,reason='missing value' if value is None else
                'unconfirmed timestamp' if status=='UNKNOWN' else status)


def base_row(source, protocol, addr, kind, tokens, cid, reward, at):
    pool=f'8453:{protocol}:{addr}:{kind}'
    return dict(id=f'{pool}:{source}:{cid}:{reward}',pool=pool,address=addr,chain=8453,
        source=source,protocol=protocol,kind=kind,tokens=tokens,campaign_id=cid,reward=reward,
        observed_at=at,classification='SUPPORTED_DEX_LP',quality_flags=[],metrics={},
        rate_kind='UNKNOWN',apr=None,fee_apr=None,supply_apy=None,compatible=False,
        tvl=None,eligible=None,active_liquidity=None,liquidity=None,exit_quote=None,
        emission=None,start=None,end=None,tick_spacing=None,fee_tier=None)


def screens(p):
    return [address((p.get(k) or {}).get('address')) for k in ('baseToken','quoteToken')]


def classify(r,p,errors):
    if r['kind']=='ENCOMPASSING':
        return 'UNSUPPORTED_KIND'
    if not p:
        return 'SOURCE_ERROR' if any('dexscreener' in x for x in errors) else 'NO_PAIR_FOUND'
    if p.get('chainId')!='base':
        return 'WRONG_CHAIN'
    if address(p.get('pairAddress'))!=r['address']:
        return 'ADDRESS_MISMATCH'
    if not all(screens(p)) or set(screens(p))!=set(r['tokens']):
        return 'TOKEN_MISMATCH'
    return None


def normalize(s,audit,cfg):
    rows=[]
    for r in s['rows']+s['unresolved']:
        o=s['opportunities'][r['opportunity']]
        p=s['pools'].get(r['address'])
        t=audit['received'].get('campaigns:'+str(r['source_id']))
        ot=audit['received'].get('opportunities:'+str(o['id']))
        v=base_row('merkl',(o.get('protocol') or {}).get('id'),r['address'],r['kind'],
                   r['tokens'],r['source_id'],r['reward'],t)
        for k in ('apr','start','end','tvl','liquidity','eligible','emission'):
            v[k]=r[k]
        v['rate_kind']='APR' if v['apr'] is not None else 'UNKNOWN'
        v['metrics']['reward']=metric(cfg,'merkl.reward_apr','campaign.apr',v['apr'],'percent',
                                      r['source_id'],t,kind=v['rate_kind'])
        v['metrics']['opportunity']=metric(cfg,'merkl.opportunity_apr','opportunity.apr',
            number(o.get('apr')),'percent',o['id'],ot,kind='APR')
        v['apr_record_timestamp']=epoch((o.get('aprRecord') or {}).get('timestamp'))
        v['metrics']['total']=metric(cfg,'merkl.total_tvl_usd','opportunity.tvl',r['tvl'],'USD',o['id'],ot)
        v['metrics']['exit']=metric(cfg,'dex.liquidity','liquidity.usd',r['liquidity'],'USD',r['address'],
            audit['received'].get('dex:'+r['address']))
        reason=classify(r,p,s['errors'])
        if not reason:
            underlying={address(x.get('address')) for x in (o.get('tokens') or []) if x.get('chainId')==8453}
            if not set(r['tokens']).issubset(underlying):
                reason='TOKEN_MISMATCH'
        if number(r['liquidity']) and number(r['tvl']) and abs(number(r['liquidity'])/number(r['tvl'])-1)>D('.3'):
            v['quality_flags'].append('TVL_SOURCES_DIVERGE')
        if reason:
            v['classification']=reason if reason in ('UNSUPPORTED_KIND','WRONG_CHAIN') else 'UNRESOLVED_POOL'
            v['quality_flags'].append(reason)
        elif p:
            v['volume_24h']=(p.get('volume') or {}).get('h24')
            v['dex_price']=p.get('priceUsd')
        rows.append(v)
    return rows


def extra(url):
    if not (url==BE or url.startswith(DX) and address(url[len(DX):])):
        raise ValueError('unsupported endpoint')
    with build_opener(NoRedirect).open(Request(url,headers={'User-Agent':'dex-monitor/0.2'}),timeout=7) as r:
        v=json.loads(r.read(24000000),parse_float=str,parse_constant=str)
        if not isinstance(v,list):
            raise ValueError('schema')
        return v


def scan(cfg):
    audit=dict(received={},counts=Counter(),excluded=[])
    try:
        s=collect(cfg,audit)
    except (ValueError,TypeError,KeyError,AttributeError,ArithmeticError) as e:
        s=dict(errors=['merkl:schema:'+type(e).__name__],requests=[],prices={},rows=[],
               unresolved=[],opportunities={},pools={})
    health={k:'OK' for k in ['merkl','dex','llama']}
    for err in s['errors']:
        health['dex' if 'dexscreener' in err else 'llama' if 'llama' in err else 'merkl']='ERROR'
    if not s['pools']:
        health['dex']='ERROR'
    if not s['prices']:
        health['llama']='ERROR'
    rows=normalize(s,audit,cfg)
    price_time=next((t for url,t in reversed(s['requests']) if 'llama' in url),None)
    prices={k:metric(cfg,'llama.price','coins.price',number(v.get('price')),'USD',k,price_time,
              epoch(v.get('timestamp')),'value_time') for k,v in s['prices'].items()}
    supplements={}
    if cfg['sources']['dex_discovery']['enabled']:
        health['discovery']='OK'
        received={}
        for token in cfg['universe']['tokens'].values():
            try:
                for p in extra(DX+token):
                    if p.get('chainId')!='base' or p.get('dexId') not in ('aerodrome','uniswap'):
                        continue
                    a=p.get('pairAddress')
                    if not address(a):
                        audit['excluded'].append(dict(identifier=a,classification='UNSUPPORTED_KIND',
                                                        reason='NON_ADDRESS_POOL_ID'))
                        continue
                    supplements[address(a)]=p
                    received[address(a)]=int(time.time())
            except Exception as e:
                health['discovery']=type(e).__name__
            time.sleep(2)
        for a,p in supplements.items():
            r=base_row('dex',p['dexId'],a,'DEX_PAIR',screens(p),None,None,received[a])
            r.update(liquidity=number((p.get('liquidity') or {}).get('usd')),
                     volume_24h=(p.get('volume') or {}).get('h24'),dex_price=p.get('priceUsd'))
            r['quality_flags'].append('UNVERIFIED_DEPLOYMENT')
            r['metrics']['exit']=metric(cfg,'dex.liquidity','liquidity.usd',r['liquidity'],'USD',a,r['observed_at'])
            rows.append(r)
    if cfg['sources']['beefy']['enabled']:
        try:
            s['vaults']=[v for v in extra(BE) if v.get('chain')=='base' and v.get('status')=='active']
            for v in s['vaults']:
                if len(v.get('assets') or [])!=2:
                    audit['counts']['OUTSIDE_VAULT_PAIR']+=1
                    continue
                a=address(v.get('earnContractAddress'))
                r=base_row('beefy',v.get('platformId'),a,'VAULT',[],v['id'],None,int(time.time()))
                r.update(classification='SUPPORTED_VAULT' if a else 'UNRESOLVED_POOL',
                         underlying=address(v.get('tokenAddress')),assets=v.get('assets'),
                         decimals=v.get('tokenDecimals'),strategy=v.get('strategyTypeId'))
                r['quality_flags'].append('SHARE_UNITS_UNVERIFIED' if a else 'ADDRESS_MISMATCH')
                r['metrics']['share']=metric(cfg,'beefy.share','pricePerFullShare',
                    number(v.get('pricePerFullShare')),'raw',v['id'],r['observed_at'])
                rows.append(r)
            health['beefy']='OK' if s['vaults'] else 'EMPTY'
        except Exception as e:
            health['beefy']=type(e).__name__
    if cfg['sources']['aero']['enabled'] and cfg['sources']['base_rpc']['enabled']:
        native,health['aero']=discover(cfg,supplements)
        rows.extend(native)
    if cfg['sources']['beefy']['enabled'] and cfg['sources']['base_rpc']['enabled']:
        health['vault_rpc']=check_vault(rows,cfg)
    seen=set()
    unique={}
    for r in rows:
        key=(r['address'],r['reward'])
        if r['id'] in unique:
            continue
        if r['reward'] and key in seen:
            r['quality_flags'].append('POSSIBLE_DUPLICATE')
        seen.add(key)
        unique.setdefault(r['id'],r)
    return dict(at=int(time.time()),market=list(unique.values()),raw=s,audit=audit,extra_pairs=supplements,
                price_metrics=prices,source_health=health)
