import unittest,json,tempfile,os
from pathlib import Path
from unittest.mock import patch
from decimal import Decimal as D
from dexbot.feed import ETH,USD,pages,number,get
from dexbot.model import period,amounts,range_amounts,simulate,DAY
from dexbot.__main__ import main,check_config
from dexbot.analysis import latency

def sample(t):
    return dict(at=t,errors=[],runtime=1,prices={k:dict(timestamp=t,price=v,confidence=1)
        for k,v in [(ETH,2000),(USD,1)]},rows=[dict(id='campaign',pool='pool',kind='UNISWAP_V2',
            tokens=[ETH,USD],reward=USD,source_id='test',start=1,end=t+20*DAY,apr=500,
            updated=t,tvl=200000,liquidity=200000,eligible=200000,emission='0.03')])

class Tests(unittest.TestCase):
    def setUp(self):
        self.cfg=json.loads(Path('config.yaml').read_bytes())
        self.h=[sample(1000+i*1800) for i in range(5)]

    def allow(self):
        self.cfg['universe'].update(allowed_tokens=[ETH,USD],allowed_deployments=[
            dict(pool='pool',campaign='test',reward=USD,type='UNISWAP_V2',rules='proportional_unlocked',
                 reviewed=True,verified_until=20*DAY)])

    def sim(self):
        return simulate(self.h,self.cfg,14*DAY)

    def test_pagination(self):
        errors=[]
        self.assertEqual(len(list(pages(lambda url:[{'id':1}],'test',errors))),1)
        self.assertEqual(errors,['test:repeat'])

    def test_rates(self):
        self.assertAlmostEqual(float(100*period(200,1800,'APR')),0.0114,4)
        self.assertAlmostEqual(float(100*period(200,1800,'APY')),0.00627,5)
        self.assertIsNone(period(200,1800,'unknown'))
        for x in ('NaN','Infinity',-1,None):
            self.assertIsNone(number(x))

    def test_inventory(self):
        self.assertEqual(amounts(D(1),D(100),D(400)),(D('.5'),D(200)))
        self.assertEqual(range_amounts(D(1),1,2,4)[1],0)
        self.assertEqual(range_amounts(D(1),5,2,4)[0],0)

    def test_watch(self):
        result=self.sim()
        self.assertFalse(result['orders'])
        self.assertEqual(len(result['episodes']),1)
        self.assertEqual(len(result['marks']),180)
        self.assertEqual(result,self.sim())

    def test_delayed(self):
        self.allow()
        orders=self.sim()['orders']
        self.assertEqual(min(o['at'] for o in orders if o['status']=='FILLED'),4600)
        self.assertTrue(all(o['wallet'].split('/')[-1]!='HODL' for o in orders))

    def test_depeg(self):
        self.allow()
        self.h[2]['prices'][USD]['price']='0.95'
        result=self.sim()
        self.assertIn('DEPEG_ALERT',result['signals'][2]['reasons'])
        self.assertFalse(any(o['at']==4600 and o['status']=='FILLED' for o in result['orders']))
        self.assertEqual(next(m['nav'] for m in result['marks'] if m['wallet']=='100/cash/HODL' and m['at']==4600),95)

    def test_missing(self):
        self.h[2]['rows']=[]
        self.assertTrue(self.sim()['episodes'][0]['gap'])
        self.assertEqual(len(self.sim()['episodes']),1)

    def test_host(self):
        with self.assertRaises(ValueError):
            get('https://invalid.example/',0)

    def test_bad_config(self):
        check_config(self.cfg)
        self.cfg['execution_model']['max_position_fraction']=1.5
        with self.assertRaises(ValueError):
            check_config(self.cfg)

    def test_latency(self):
        self.h[1]['rows'].append(dict(self.h[1]['rows'][0],id='short'))
        self.assertEqual(latency(self.h,self.h[2:])['missed'],['short'])
        self.assertEqual(latency(self.h,self.h[2:])['delay_seconds']['campaign'],3600)

    def test_future(self):
        self.allow()
        for s in self.h:
            s['rows'][0]['updated']=s['at']+1
        self.assertFalse(self.sim()['orders'])

    def test_gap(self):
        self.allow()
        self.h[1]['errors']=['timeout']
        self.h[2]['rows']=[]
        self.assertFalse(any(o['status']=='FILLED' for o in self.sim()['orders']))

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)/'data'
            def call(cmd):
                with patch('sys.argv',['dexbot',cmd,'--data-dir',str(d),'--output-dir',tmp]):
                    main()
            call('init')
            with patch.dict(os.environ,PAPER_ONLY='false'),self.assertRaises(SystemExit):
                call('run')
            with patch.dict(os.environ,PAPER_ONLY='true'),patch('dexbot.__main__.collect',return_value=sample(1000)) as fetch,patch('time.time',return_value=1000):
                call('run')
                call('run')
                fetch.assert_called_once()
            call('replay')
            with patch('time.time',return_value=16*DAY),patch.dict(os.environ,PAPER_ONLY='true'):
                call('run')
            self.assertTrue((d/'reports/final.md').exists())
            next((d/'runs').glob('*gz')).write_bytes(b'bad')
            with self.assertRaises(SystemExit):
                call('validate')
