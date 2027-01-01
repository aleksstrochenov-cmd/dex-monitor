"""Aero Metadex Base Slipstream. Allowlisted public views only, pinned to one block."""
import json
import time
from urllib.request import build_opener,Request
from .feed import ETH,USD,address,NoRedirect,number

RPC='https://mainnet.base.org'
FACTORY='0x9cb220581b91b0c83223012fe69688b92ad07a76'
VOTER='0x382409fad8503fbcdbb27a4211551fa03e884078'
LINK='https://github.com/Dromos-Labs/metadex-slipstream-public/blob/main/deployment-addresses/cl-base.json'
VIEWS={'want':'1f1fcd51','ppfs':'77c7b8fc','factory':'c45a0155','decimals':'313ce567',
       'token0':'0dfe1681','token1':'d21220a7','receipt':'3416919b','handler':'b0716468',
       'getPool':'28af8d0b','gauge':'a6f19c84','liquidity':'1a686502','staked':'3ab04b20',
       'fee':'ddca3f43','active':'c9faa7c5','projected':'768cb01a','settled':'b98c447b','pool':'16f0115b'}


def rpc(method,params):
    if method not in ('eth_chainId','eth_blockNumber','eth_getBlockByNumber','eth_call'):
        raise ValueError('read methods only')
    data=json.dumps(dict(id=1,jsonrpc='2.0',method=method,params=params)).encode()
    req=Request(RPC,data=data,headers={'Content-Type':'application/json','User-Agent':'dex-monitor/0.2'})
    with build_opener(NoRedirect).open(req,timeout=5) as response:
        res=json.load(response)
    if 'error' in res:
        raise ValueError('RPC '+str(res['error'].get('code')))
    return res['result']


def view(target,name,block,*args):
    data='0x'+VIEWS[name]+''.join(format(x,'064x') for x in args)
    value=rpc('eth_call',[{'to':target,'data':data},block])
    if len(value)!=66:
        raise ValueError('unexpected '+name+' ABI')
    return int(value,16)


def discover(cfg,supplements):
    from .market import base_row,metric
    rows=[]
    try:
        if int(rpc('eth_chainId',[]),16)!=8453:
            return [],'WRONG_CHAIN'
        block=rpc('eth_blockNumber',[])
        ts=int(rpc('eth_getBlockByNumber',[block,False])['timestamp'],16)
        for step in (100,10):
            a=view(FACTORY,'getPool',block,int(ETH,16),int(USD,16),step)
            if not a:
                continue
            pool=f'0x{a:040x}'
            r=base_row('aero','metadex-base','0x'+format(a,'040x'),'SLIPSTREAM_CLMM',
                       [ETH,USD],None,None,int(time.time()))
            rows.append(r)
            r.update(block=block,block_timestamp=ts,tick_spacing=step,factory=FACTORY,official=LINK,
                     liquidity=number((supplements.get(pool,{}).get('liquidity') or {}).get('usd')))
            r['quality_flags'].append('NO_POSITION_REWARD_FORMULA')
            r['active_liquidity']=view(pool,'liquidity',block)
            r['staked_liquidity']=view(pool,'staked',block)
            gauge=view(pool,'gauge',block)
            if not gauge:
                r['quality_flags'].append('NO_GAUGE')
                continue
            g=f'0x{gauge:040x}'
            if view(g,'pool',block)!=a:
                return rows,'GAUGE_POOL_MISMATCH'
            r.update(gauge=g,voter=VOTER,gauge_active=bool(view(VOTER,'active',block,gauge)))
            r['projected_share_raw']=view(VOTER,'projected',block,gauge)
            r['settled_share_raw']=view(g,'settled',block)
            r['observed_at']=int(time.time())
            r['metrics']['projected']=metric(cfg,'aero.emission','projectedCumulativeRewardShare',
                r['projected_share_raw'],'raw cumulative share',g,r['observed_at'],ts,'value_time')
        if rows:
            receipt=view(VOTER,'receipt',block)
            handler=view(VOTER,'handler',block)
            for r in rows:
                r.update(receipt_token=f'0x{receipt:040x}',emissions_handler=f'0x{handler:040x}',
                         confidence='VERIFIED_POOL_ONLY')
        return rows,'OK' if rows else 'NO_VERIFIED_POOLS'
    except Exception as e:
        return rows,'PARTIAL:'+type(e).__name__+':'+str(e)[:85]


VAULT='0xafb15b555bc1bf3015e5409b80b78fa7cf34c054'
LP='0x800eb395b577b234c5065c8e0ccb0f3a1401b2c2'
LP_FACTORY='0x8e6a9fcd1d638cc760ffba397605fe3355de76d2'


def share_assets(shares,ppfs):
    """Only for the pinned 18-decimal vault and LP, no additional APY."""
    from decimal import Decimal
    if shares<0 or ppfs<=0:
        raise ValueError('invalid shares')
    return Decimal(shares)*ppfs/10**18


def check_vault(rows,cfg):
    from .market import metric
    r=next((x for x in rows if x['source']=='beefy' and x['address']==VAULT),None)
    if not r or r['underlying']!=LP:
        return 'VAULT_MISSING'
    try:
        if int(rpc('eth_chainId',[]),16)!=8453:
            return 'WRONG_CHAIN'
        block=rpc('eth_blockNumber',[])
        ts=int(rpc('eth_getBlockByNumber',[block,False])['timestamp'],16)
        checks=[(VAULT,'want',int(LP,16)),(VAULT,'decimals',18),(LP,'decimals',18),
                (LP,'factory',int(LP_FACTORY,16)),(LP,'token0',int(ETH,16)),(LP,'token1',int(USD,16))]
        for target,method,expected in checks:
            if view(target,method,block)!=expected:
                return 'MISMATCH_'+method
        assets=share_assets(1,view(VAULT,'ppfs',block))
        r.update(tokens=[ETH,USD],block=block,block_timestamp=ts,factory=LP_FACTORY,
                 observed_at=int(time.time()),quality_flags=['EXIT_AND_REDEMPTION_UNVERIFIED'])
        r['metrics']['underlying_per_share']=metric(cfg,'beefy.share','getPricePerFullShare',
            assets,'LP/share',VAULT,r['observed_at'],ts,'value_time')
        return 'OK'
    except Exception as e:
        return 'PARTIAL:'+type(e).__name__
