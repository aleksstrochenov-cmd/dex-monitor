from unittest import TestCase
from unittest.mock import patch
import tempfile
from pathlib import Path
import json
import os
from decimal import Decimal as D
from dexbot.feed import ETH,USD
from dexbot.market import base_row,metric,classify
from dexbot.v02 import init,load,run,history,health,slot
from dexbot.research import evaluate,simulate_v2,emission_units,cp_mark,accrual,pair,rates,economics
from dexbot.reporting import coverage
from dexbot.reconcile import reconcile
from dexbot.aero import discover
from dexbot.model import DAY

T=1798734070


def config():
    return json.loads(Path('config.v02.yaml').read_bytes())


def fixture(t=T,apr='400',tvl=150000):
    c=config()
    r=base_row('merkl','example','0x'+'1'*40,'CLMM',[USD,ETH],'test',USD,t)
    r.update(apr=apr,tvl=tvl,start=T-300,end=T+20*DAY,liquidity=100000,rate_kind='APR')
    r['metrics']['reward']=metric(c,'merkl.reward_apr','campaign.apr',apr,'percent','test',t,kind='APR')
    return dict(at=t,slot=slot(t),market=[r],source_health=dict(merkl='OK',dex='OK',llama='OK'),
        raw={'prices':{k:{'confidence':1} for k in (ETH,USD)},'errors':[]},audit={'excluded':[],'counts':{}},
        price_metrics={k:metric(c,'llama.price','price',price,'USD',k,t,t,'value_time')
                       for k,price in ((ETH,2000),(USD,1))})


class MarketTests(TestCase):
    def test_metrics(self):
        for ts,status in [(None,'UNKNOWN'),(T+1,'CLOCK_SKEW'),(T-5401,'STALE'),(T-1,'FRESH')]:
            self.assertEqual(metric(config(),'llama.price','p',1,'USD','x',T,ts,'value_time')['freshness_status'],status)
        self.assertEqual(metric(config(),'merkl.reward_apr','a',2,'%',1,T,bucket=T-8000)['freshness_status'],'UNKNOWN')

    def test_actual_merkl(self):
        samples=json.loads(Path('merkl_samples.json').read_bytes())
        self.assertEqual(len(set(x['apr_record_timestamp'] for x in samples)),1)
        self.assertGreater(len(set(x['campaign_apr'] for x in samples)),1)

    def test_tokens(self):
        c=config()
        for name in c['universe']['allowed_pair_symbols']:
            t=[c['universe']['tokens'][k] for k in name.split('-')]
            self.assertEqual(pair(c,t[::-1]),name)
        self.assertIsNone(pair(c,[ETH,'0x'+'1'*40]))

    def test_classification(self):
        r=fixture()['market'][0]
        self.assertEqual(classify(r,{},[]),'NO_PAIR_FOUND')
        self.assertEqual(classify(r,{'chainId':'ethereum'},[]),'WRONG_CHAIN')
        self.assertEqual(classify(r,{'chainId':'base','pairAddress':USD},[]),'ADDRESS_MISMATCH')

    def test_rates(self):
        r=fixture(apr='22')['market'][0]
        self.assertEqual(rates(r,config()),(22,False))
        r.update(fee_apr=9,fee_kind='APR',compatible=True)
        self.assertEqual(rates(r,config()),(31,True))
        r['compatible']=False
        self.assertEqual(rates(r,config()),(22,False))
        r['apr']=35
        self.assertEqual(rates(r,config()),(35,True))

    def test_separation_and_delay(self):
        h=[fixture(T+i*1800) for i in range(5)]
        c=config()
        v=evaluate(h[0]['market'][0],h[0],c)
        self.assertTrue(v['strict_block'])
        self.assertFalse(v['proxy_block'])
        a=simulate_v2(h,c,T+14*DAY)
        fills=[x for x in a['orders'] if x['status']=='FILLED']
        self.assertEqual(min(x['executed_at'] for x in fills),T+3600)
        self.assertEqual(len(fills),len({x['order_id'] for x in fills}))
        self.assertEqual(len(a['episodes']),1)
        self.assertNotIn('nav',a['proxy_rotation'][-1])
        c['modes']['indicative_proxy']=False
        b=simulate_v2(h,c,T+14*DAY)
        self.assertEqual(a['strict_benchmark'],b['strict_benchmark'])
        self.assertFalse(b['orders'])

    def test_no_future(self):
        h=[fixture(T+i*1800) for i in range(3)]
        a=simulate_v2(h,config(),T+14*DAY)
        b=simulate_v2(h+[fixture(T+5400,'90000')],config(),T+14*DAY)
        self.assertEqual(a['orders'],[o for o in b['orders'] if (o['executed_at'] or o['at'])<=T+3600])

    def test_missing_before_execution(self):
        h=[fixture(T+i*1800) for i in range(3)]
        h[-1]['market']=[]
        a=simulate_v2(h,config(),T+14*DAY)
        self.assertTrue(any(x['status']=='REJECTED' for x in a['orders']))
        self.assertFalse(any(x['status']=='FILLED' for x in a['orders']))
        self.assertTrue(a['episodes'][0]['gap'])

    def test_thresholds(self):
        h=[fixture(T+i*1800,tvl=65000) for i in range(3)]
        a=simulate_v2(h,config(),T+14*DAY)
        self.assertEqual({x['wallet'].split('/')[-1] for x in a['orders']},{'moderate','opportunistic'})

    def test_unpriced(self):
        s=fixture()
        s['price_metrics']={}
        self.assertIn('YIELD_ONLY/UNPRICED',evaluate(s['market'][0],s,config())['proxy_block'])
        self.assertIsNone(accrual(100,20,'UNKNOWN',60,5400))
        self.assertIsNone(accrual(100,20,'APR',5401,5400))

    def test_rates_not_budget(self):
        a=simulate_v2([fixture(),fixture(T+1800,'500',30000)],config(),T+14*DAY)
        events=a['signals'][-1]['events']
        self.assertIn('APR_INCREASE',events)
        self.assertIn('TVL_DROP',events)
        self.assertNotIn('EMISSION_RATE_INCREASE',events)

    def test_finance(self):
        a=cp_mark(D(1),D(500),D(600),D(1),D(25),D(2),D(1))
        self.assertEqual(a['hodl'],1100)
        self.assertAlmostEqual(float(a['inventory']),1095.445115,6)
        self.assertAlmostEqual(float(a['excess']),44.445115,6)
        self.assertEqual(cp_mark(D(1),D(500),D(600),D(1),D(25),D(1),D(1))['nav'],a['nav']-25)
        y=accrual(100,20,'APR',7*DAY,7*DAY)
        self.assertAlmostEqual(float(y),.38356,5)
        self.assertLess(y,D('.5'))
        self.assertEqual(emission_units(D(2),100,900,20),4)
        self.assertFalse(economics(100,D(1),config(),20,7*DAY,1)['qualifies'])

    def test_aero(self):
        from dexbot.aero import share_assets
        self.assertEqual(share_assets(2,0x0df86718042d523d),D(2*0x0df86718042d523d)/10**18)
        with patch('dexbot.aero.rpc',side_effect=['0x2105','0x100',{'timestamp':hex(T)}]),patch(
            'dexbot.aero.view',side_effect=[1,10,5,2,1,1,14,12,0,3,4]):
            rows,status=discover(config(),{})
            self.assertEqual(rows[0]['projected_share_raw'],14)
            self.assertIsNone(rows[0]['apr'])


class StorageTests(TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d=Path(tmp.name)/'data'
        init(self.d,None)

    def observe(self,t,err=False):
        def fetch(cfg):
            s=fixture(t)
            if err:
                s['source_health']['dex']='ERROR'
            return s
        with patch.dict(os.environ,PAPER_ONLY='true'):
            return run(self.d,*load(self.d),fetch,lambda:t)['status']

    def test_anchor(self):
        self.assertEqual([slot(3600+60*i) for i in [30,45,60,75]],[2,3,3,4])

    def test_retry(self):
        self.assertEqual(self.observe(T),'COLLECTED')
        self.assertEqual(self.observe(T+20),'NOOP_DUPLICATE')
        self.assertEqual(self.observe(T+1800,True),'PARTIAL')
        with self.assertRaises(ValueError):
            health(self.d,load(self.d)[1])
        self.assertEqual(self.observe(T+1810),'COLLECTED')
        cfg,m=load(self.d)
        self.assertEqual(len(history(self.d,m)),2)
        self.assertEqual(coverage(m,cfg,T+7200)['trailing'],2)

    def test_collection_crosses_boundary(self):
        with patch.dict(os.environ,PAPER_ONLY='true'):
            r=run(self.d,*load(self.d),lambda _:fixture(T+1900),lambda:T)
        self.assertEqual(r['slot'],slot(T+1900))
        self.assertNotEqual(r['slot'],slot(T))

    def test_final_unpriced(self):
        h=[fixture(T+i*1800) for i in range(4)]
        h[-1]['price_metrics']={}
        r=simulate_v2(h,config(),T+14*DAY,True)
        self.assertTrue(any(x['status']=='UNPRICED_EXIT_PENDING' for x in r['proxy_rotation']))

    def test_after_end(self):
        self.observe(T)
        self.assertEqual(self.observe(T+14*DAY),'AFTER_EXPERIMENT_END')
        self.assertTrue((self.d/'reports/final.md').exists())

    def test_atomic(self):
        self.observe(T)
        before=(self.d/'manifest.json').read_bytes()
        with patch('dexbot.v02.render',side_effect=OSError()),self.assertRaises(OSError):
            self.observe(T+1800)
        self.assertEqual(before,(self.d/'manifest.json').read_bytes())

    def test_guard(self):
        with patch.dict(os.environ,PAPER_ONLY='false'),self.assertRaises(ValueError):
            run(self.d,*load(self.d),fixture)

    def test_workflow(self):
        y=Path('.github/workflows/monitor.yml').read_text()
        self.assertIn('paper-data-v02',y)
        self.assertNotIn('--force',y)
        self.assertNotIn('  push:',y)
        self.assertLess(y.index('git push'),y.index('v02 health'))
