from unittest import TestCase
from unittest.mock import patch, Mock
from decimal import Decimal as D
from test_v02 import config, fixture, T
from dexbot.feed import ETH, USD
from dexbot.model import DAY
from .strict import simulate, candidate
from .discovery import identify, turnover
from .recovery import recover, adapter


class Discovery(TestCase):
    def setUp(self):
        self.row = dict(source_id='c', kind='ERC20LOGPROCESSOR', opportunity='o', address=ETH,
                        campaign=dict(computeChainId=8453, params=dict(targetToken=ETH)),
                        tvl=100, apr=1, reward=USD, end=T)
        self.op = dict(id='o', identifier=ETH, type=self.row['kind'], action='POOL', chainId=8453,
                       tokens=[dict(chainId=8453, address=a) for a in (ETH, USD)])

    def test_share_is_not_lp(self):
        item = identify(self.row, self.op, config())
        self.assertEqual(item['classification'], 'ERC20_TARGET')
        self.assertIsNone(item['candidate_pair'])
        self.row['campaign']['params']['targetToken'] = USD
        self.assertIsNone(identify(self.row, self.op, config())['identifier'])

    def test_v4_uses_full_pool_id(self):
        self.row['kind'] = self.op['type'] = 'UNISWAP_V4_SUBSCRIPTION'
        self.op['explorerAddress'] = USD
        params = dict(poolId='0x'+'1'*24+ETH[2:], poolManager=USD, currency0=ETH, currency1=USD)
        self.row['campaign']['params'] = params
        self.assertTrue(identify(self.row, self.op, config())['identifier'].endswith(params['poolId']))
        params['currency1'] = ETH
        self.assertIsNone(identify(self.row, self.op, config())['identifier'])

    def test_conversion(self):
        self.assertEqual(turnover([ETH, USD], D('.5')), 0)
        self.assertEqual(turnover([ETH, 'other'], D('.5')), D('.5'))
        self.assertEqual(turnover([ETH, 'other'], D(0)), 1)


class Recovery(TestCase):
    def test_retry_only_missing(self):
        s, saved = fixture(), {}
        s['source_health'].update(aero='ERROR', vault_rpc='OK')
        api = Mock()
        api.discover.side_effect = [([], 'ERROR'), ([dict(block_timestamp=T-5)], 'OK')]
        with patch('monitor03.recovery.adapter', return_value=api):
            for _ in range(2):
                recover(s, config(), saved, lambda:T, lambda _:None)
        self.assertEqual(api.discover.call_count, 2)
        api.check_vault.assert_not_called()
        self.assertIn('aero', saved['fixes'])
        self.assertEqual(s['source_health']['aero'], 'ERROR')

    def test_boundary(self):
        s, saved = fixture(), {}
        s['source_health']['aero'] = 'ERROR'
        recover(s, config(), saved, lambda:T+1800)
        self.assertFalse(saved['attempts'])

    def test_read_only(self):
        with self.assertRaises(ValueError):
            adapter('https://mainnet.base.org').rpc('eth_sendTransaction', [])


class Strict(TestCase):
    def test_checked_campaign(self):
        s = fixture()
        s['status'] = 'COLLECTED'
        n = s['market'][0]
        c = dict(id='test', type='UNISWAP_V2', distributionChainId=8453, hasOverrides=False,
                 computeChainId=8453, amount='100000000000', rewardToken=dict(decimals=6, address=USD),
                 params={}, distributionType='fixed')
        r = dict(kind=c['type'], pool='pool', address=n['address'], tokens=n['tokens'], reward=USD,
                 campaign=c, start=n['start'], end=n['end'], source_id='test')
        rule = dict(reviewed=True, rules='proportional_unlocked', eligible_basis='all_pool_tvl',
                    distribution='uniform_fixed_budget', campaign='test', reward=USD, decimals=6,
                    amount_raw=c['amount'], distribution_type='fixed', reviewed_params={}, pool='pool',
                    start=r['start'], end=r['end'], claimable_usdc=True, factory=ETH,
                    pool_address=r['address'], review_url='https://example.org')
        obs = dict(at=T, timestamp=T-10, x=50, y=100000, supply=500, factory=ETH, pool=r['address'])
        def check(rules):
            op = dict(tvl=200000, chainId=8453, identifier=r['address'])
            return candidate(s, r, op, n, config(), rules, dict(test=obs))
        self.assertIsNone(check([])[0])
        self.assertEqual(check([rule])[1], [])
        obs['timestamp'] -= 500
        self.assertIsNone(check([rule])[0])
        obs['timestamp'] = T
        c['hasOverrides'] = True
        self.assertIsNone(check([rule])[0])

    def frames(self):
        for i in range(5):
            r = dict(at=T+1800*i, end=T+20*DAY, emission=D(1), tvl=D(200000), apr=D(500),
                     p=D(2000), q=D(1), x=D(50), y=D(100000), supply=D(500))
            yield i, {'c': (r, ['RATE_GATES'] if i >= 3 else [])}

    def test_delay_and_close(self):
        orders, marks = simulate(list(self.frames()), config(), T+14*DAY, False)
        fills = {(o['slot'], o['action']) for o in orders if o['status']=='FILLED'}
        self.assertEqual(fills, {(2,'OPEN'), (4,'CLOSE')})
        self.assertGreater(marks[-1]['reward_usdc'], 0)
        self.assertEqual(marks[-1]['status'], 'CLOSED')

    def test_gap_expires_pending(self):
        frames = list(self.frames())
        orders, _ = simulate(frames[:2]+frames[3:], config(), T+14*DAY, False)
        self.assertFalse(any(o['status']=='FILLED' for o in orders))

    def test_no_assumed_exit(self):
        frames = list(self.frames())
        _, marks = simulate(frames[:3]+[(3,{})], config(), T+14*DAY, False)
        self.assertIsNone(marks[-1]['nav'])
