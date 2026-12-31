from unittest import TestCase
from unittest.mock import patch,MagicMock
from urllib.error import HTTPError
import time
from dexbot.feed import M,get,verified_emission,pages,USD

class Sources(TestCase):
    def test_bad_json(self):
        with patch('dexbot.feed.build_opener') as op:
            op.return_value.open.return_value.__enter__.return_value.read.return_value=b'['
            with self.assertRaises(ValueError):
                get(M,time.monotonic()+10)
            self.assertEqual(op.call_count,1)

    @patch('dexbot.feed.time.sleep')
    def test_retry(self,sleep):
        for code in (429,500,403,None):
            with patch('dexbot.feed.build_opener') as op:
                op.return_value.open.side_effect=HTTPError(M,code,'error',{},None) if code else TimeoutError()
                with self.assertRaises(OSError):
                    get(M,time.monotonic()+15)
                self.assertEqual(op.call_count,1 if code==403 else 3)

    def test_full_pages(self):
        batch=iter([[{'id':i} for i in range(1,101)],[{'id':100},{'id':101}],[]])
        errors=[]
        self.assertEqual(len(list(pages(lambda url:next(batch),'campaigns',errors))),101)
        self.assertFalse(errors)

    def test_fixed(self):
        c=dict(id='c',type='UNISWAP_V2',hasOverrides=False,distributionChainId=8453,
            rewardToken=dict(decimals=6),amount='12000000',distributionType='fixed',params={'lock':False})
        r=dict(campaign=c,pool='p',reward=USD,start=1,end=7,kind=c['type'])
        v=dict(pool='p',campaign='c',reward=USD,reviewed=True,rules='proportional_unlocked',
            eligible_basis='all_pool_tvl',distribution='uniform_fixed_budget',decimals=6,
            amount_raw=c['amount'],distribution_type='fixed',start=1,end=7,reviewed_params={'lock':False})
        cfg={'universe':{'allowed_deployments':[v]}}
        verified_emission(r,dict(tvl=120000),cfg)
        self.assertEqual(r.pop('emission'),2)
        c['params']['lock']=True
        verified_emission(r,dict(tvl=120000),cfg)
        self.assertNotIn('emission',r)
