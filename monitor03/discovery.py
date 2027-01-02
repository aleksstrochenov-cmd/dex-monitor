"""Cross-check Merkl objects independently of execution eligibility."""
import re
from decimal import Decimal as D
from dexbot.feed import address, ETH, USD
from dexbot.research import pair


def identify(row, opportunity, cfg):
    c = row['campaign']
    params = c.get('params') or {}
    target = address(opportunity.get('identifier'))
    kind = row['kind']
    tokens = {address(x.get('address')) for x in opportunity.get('tokens', [])
              if x.get('chainId') == 8453}
    tokens.discard(None)
    obj = None
    status = 'UNRESOLVED'
    if (target and target == row['address'] and opportunity.get('chainId') == 8453
            and c.get('computeChainId') == 8453 and opportunity.get('action') == 'POOL'
            and opportunity.get('type') == kind and opportunity.get('id') == row['opportunity']):
        if kind == 'ERC20LOGPROCESSOR':
            if address(params.get('targetToken')) == target:
                obj, status = target, 'ERC20_TARGET'
                tokens.discard(target)
        elif kind.startswith('UNISWAP_V4'):
            pool = str(params.get('poolId')).lower()
            manager = address(params.get('poolManager'))
            assets = {address(params.get(k)) for k in ('currency0', 'currency1')}
            if (re.fullmatch('0x[0-9a-f]{64}', pool) and pool.endswith(target[2:])
                    and manager and manager == address(opportunity.get('explorerAddress'))
                    and None not in assets and len(assets) == 2 and assets == tokens):
                obj, status = manager + '/' + pool, 'V4_POOL_ID'
        elif kind != 'ENCOMPASSING' and len(set(row['tokens'])) == 2 and set(row['tokens']) <= tokens:
            obj, status, tokens = target, 'DEX_PAIR', set(row['tokens'])
    return dict(campaign=row['source_id'], kind=kind, classification=status, identifier=obj,
                assets=sorted(tokens), candidate_pair=pair(cfg, sorted(tokens)) if obj else None,
                apr=row['apr'], tvl=row['tvl'], reward=row['reward'], end=row['end'])


def turnover(tokens, eth_weight):
    """Minimum fraction swapped to reach equal USD weights from WETH/USDC."""
    return 1 - min(eth_weight, D('0.5') if ETH in tokens else 0) - min(1-eth_weight, D('0.5') if USD in tokens else 0)
