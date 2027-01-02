"""One balanced WETH/USDC constant-product paper position per independent book."""
from decimal import Decimal as D
import time
from dexbot.feed import ETH, USD, address, number, verified_emission
from dexbot.model import DAY
from dexbot.research import price, economics, emission_units
from dexbot.v02 import slot
from .recovery import adapter, ENDPOINTS


def review(row, op, rules):
    if (row['kind'] != 'UNISWAP_V2' or set(row['tokens']) != {ETH, USD}
            or op.get('chainId') != 8453 or address(op.get('identifier')) != row['address']
            or row['campaign'].get('computeChainId') != 8453
            or row['campaign']['id'] != row['source_id']
            or address(row['campaign']['rewardToken'].get('address')) != USD
            or row['reward'] != USD or not address(row['address'])):
        return
    for rule in rules:
        if (rule.get('claimable_usdc') is not True or not address(rule.get('factory'))
                or rule.get('decimals') != 6
                or not rule.get('review_url') or rule.get('pool_address') != row['address']):
            continue
        checked = dict(row, eligible=None, emission=None)
        verified_emission(checked, op, {'universe': {'allowed_deployments': [rule]}})
        if checked['eligible'] and checked['emission']:
            return rule, checked['emission']


def reserves(api, pool, factory):
    if int(api.rpc('eth_chainId', []), 16) != 8453:
        raise ValueError('chain')
    block = api.rpc('eth_blockNumber', [])
    ts = int(api.rpc('eth_getBlockByNumber', [block, False])['timestamp'], 16)
    for method, expected in [('factory', factory), ('token0', ETH), ('token1', USD)]:
        if api.view(pool, method, block) != int(expected, 16):
            raise ValueError(method)
    raw = api.rpc('eth_call', [{'to': pool, 'data': '0x0902f1ac'}, block])
    if len(raw) != 194:
        raise ValueError('reserves')
    x, y = (int(raw[i:i+64], 16) for i in (2, 66))
    supply = api.rpc('eth_call', [{'to': pool, 'data': '0x18160ddd'}, block])
    if not x or not y or len(supply) != 66 or not int(supply, 16):
        raise ValueError('empty pool')
    return dict(block=block, timestamp=ts, x=D(x)/10**18, y=D(y)/10**6,
                supply=int(supply, 16), factory=factory, pool=pool)


def capture(s, rules, saved):
    for row in s['raw'].get('rows', []):
        match = review(row, s['raw']['opportunities'][row['opportunity']], rules)
        if not match or row['source_id'] in saved:
            continue
        for url in ENDPOINTS:
            if slot(int(time.time())) != s['slot']:
                return
            try:
                obs = reserves(adapter(url), row['address'], match[0]['factory'])
                now = int(time.time())
                if slot(now) == s['slot'] and 0 <= now-obs['timestamp'] <= 120:
                    saved[row['source_id']] = dict(**obs, at=now, endpoint=url)
                    break
            except (OSError, ValueError, TypeError, KeyError):
                continue


def candidate(s, row, op, normalized, cfg, rules, observations):
    match = review(row, op, rules)
    if not match or not cfg['modes']['strict_paper']:
        return None, ['NO_REVIEWED_V2_USDC_REWARD']
    rule, emission = match
    obs = observations.get(row['source_id'])
    if not obs or obs['factory'] != rule['factory'] or obs['pool'] != row['address']:
        return None, ['NO_RESERVE_QUOTE']
    t = obs['at']
    if (slot(t) != s['slot'] or t < s['at'] or not 0 <= t-obs['timestamp'] <= 120
            or not normalized or normalized['address'] != row['address']
            or not normalized['observed_at']
            or not 0 <= t-normalized['observed_at'] <= cfg['filters']['max_snapshot_age_minutes']*60
            or s['status'] != 'COLLECTED'
            or normalized['classification'] != 'SUPPORTED_DEX_LP' or normalized['quality_flags']):
        return None, ['DATA_QUALITY']
    mark = dict(s, at=t)
    p, q = price(mark, ETH), price(mark, USD)
    f = cfg['filters']
    if not p or not q or abs(q-1)*100 > D(str(f['stablecoin_max_deviation_pct'])):
        return None, ['PRICE']
    x, y = number(obs['x']), number(obs['y'])
    if not x or not y or not number(obs['supply']) or abs(x*p/(y*q)-1) > D('.01'):
        return None, ['RESERVE_MISMATCH']
    tvl = x*p+y*q
    if tvl < cfg['execution_model']['min_exit_liquidity_usd']:
        return None, ['EXIT_LIQUIDITY']
    annual = emission*q*365*DAY*100/tvl
    blocks = []
    if not row['start'] <= t <= row['end']-DAY*f['min_remaining_campaign_days']:
        blocks.append('CAMPAIGN_WINDOW')
    if annual < max(f['min_reward_apr_pct'], f['min_compatible_total_apr_pct']):
        blocks.append('RATE_GATES')
    return dict(at=t, end=row['end'], emission=emission, tvl=tvl, apr=annual,
                p=p, q=q, x=x, y=y, supply=D(obs['supply'])), blocks


def simulate(frames, cfg, end, final):
    orders, marks = [], []
    ex, filters = cfg['execution_model'], cfg['filters']
    if not cfg['modes']['strict_paper']:
        return orders, marks
    gas = D(str(ex['base_gas_usd_per_action_assumption']))
    for capital in cfg['portfolio_scenarios']['capital_usd']:
        for name, threshold in cfg['tvl_scenarios'].items():
            wallet = f'balanced/{capital}/{name}'
            pos = pending = previous = None
            streak = {}
            for k, quotes in frames:
                if previous != k-1:
                    streak = {}
                previous = k
                plans, counts = {}, {}
                for cid, (r, reasons) in quotes.items():
                    if (not r or reasons or r['tvl'] < threshold or not end or r['at']+3600 >= end
                            or r['at'] < end-cfg['experiment']['duration_days']*DAY):
                        continue
                    counts[cid] = streak.get(cid, 0)+1
                    if counts[cid] < filters['min_confirmations']:
                        continue
                    horizon = min(end-r['at'], r['end']-r['at'], cfg['forecast']['horizon_hours']*3600)
                    diluted = r['apr']*r['tvl']/(r['tvl']+capital)
                    plan = economics(D(capital), D('.5'), cfg, diluted, horizon)
                    if plan['qualifies']:
                        plans[cid] = plan
                streak = counts
                if pos:
                    cid = pos['id']
                    r, reasons = quotes.get(cid, (None, []))
                    old = pos['last']
                    if not r or k != pos['slot']+1 or not 0 < r['at']-old['at'] <= cfg['experiment']['max_gap_minutes']*60:
                        marks.append(dict(wallet=wallet, slot=k, id=cid, status='GAP_UNPRICED', nav=None))
                        break
                    dt = max(0, min(r['at'], old['end'], end)-old['at'])
                    pos['units'] += emission_units(old['emission'], pos['shares'], old['supply'], dt)
                    pos.update(last=r, slot=k)
                    value = r['tvl']*pos['shares']/r['supply']
                    benchmark = pos['x']*r['p']+pos['y']*r['q']
                    close = pending is not None
                    costs = pos['cost'] if close else gas
                    nav = value+pos['units']*r['q']-costs
                    marks.append(dict(wallet=wallet, slot=k, id=cid, status='CLOSED' if close else 'OPEN',
                                      nav=nav, hodl=benchmark, excess=nav-benchmark, reward_usdc=pos['units'],
                                      principal=pos['principal'], costs=costs))
                    if close:
                        orders.append(dict(wallet=wallet, slot=k, id=cid, action='CLOSE', status='FILLED'))
                        break  # independent first round trip, no reuse of unconverted proceeds
                    if reasons or r['tvl'] < threshold or min(end, r['end'])-r['at'] <= 3600:
                        pending = cid
                        orders.append(dict(wallet=wallet, slot=k, id=cid, action='CLOSE', status='PENDING'))
                elif pending:
                    cid, pending = pending, None
                    fill = cid in plans
                    orders.append(dict(wallet=wallet, slot=k, id=cid, action='OPEN',
                                       status='FILLED' if fill else 'EXPIRED'))
                    if fill:
                        r = quotes[cid][0]
                        plan = plans[cid]
                        fraction = plan['principal']/r['tvl']
                        pos = dict(id=cid, last=r, slot=k, units=D(0), shares=fraction*r['supply'],
                                   x=r['x']*fraction, y=r['y']*fraction, principal=plan['principal'],
                                   cost=plan['cost'])
                elif plans:
                    pending = max(sorted(plans), key=lambda c: plans[c]['net'])
                    orders.append(dict(wallet=wallet, slot=k, id=pending, action='OPEN', status='PENDING'))
            else:
                if final and pending:
                    orders.append(dict(wallet=wallet, slot=previous, id=pending,
                                       action='CLOSE' if pos else 'OPEN', status='EXPIRED'))
                if final and pos:
                    marks.append(dict(wallet=wallet, slot=previous, id=pos['id'], status='UNCLOSED', nav=None))
    return orders, marks
