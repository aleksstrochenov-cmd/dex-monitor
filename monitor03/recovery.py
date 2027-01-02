"""Bounded read-only retries for incomplete slots. Never amend a v02 snapshot."""
import time
from importlib.util import module_from_spec, spec_from_file_location
from dexbot import aero
from dexbot.v02 import slot

ENDPOINTS = (aero.RPC, 'https://base-rpc.publicnode.com')


def adapter(url):
    # Isolate RPC endpoint and block selection from the frozen collector.
    spec = spec_from_file_location('dexbot.recovery_adapter', aero.__file__)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    module.RPC = url
    request = module.rpc

    def rpc(method, params):
        result = request(method, params)
        if method == 'eth_blockNumber':
            return hex(int(result, 16) - 5)
        return result

    module.rpc = rpc
    return module


def recover(s, cfg, saved, clock=time.time, sleep=time.sleep):
    current = s['slot']
    attempts = saved.setdefault('attempts', [])
    fixes = saved.setdefault('fixes', {})
    for key in ('aero', 'vault_rpc'):
        if s['source_health'].get(key) in (None, 'OK') or key in fixes:
            continue
        for i, url in enumerate(ENDPOINTS):
            if i:
                sleep(2)
            if slot(int(clock())) != current:
                return
            api = adapter(url)
            if key == 'aero':
                rows, status = api.discover(cfg, s.get('extra_pairs', {}))
            else:
                rows = [r.copy() for r in s['market'] if r['address'] == aero.VAULT]
                for r in rows:
                    r['metrics'] = dict(r['metrics'])
                status = api.check_vault(rows, cfg)
            at = int(clock())
            if slot(at) != current:
                return
            if status == 'OK' and not all(0 <= at-r['block_timestamp'] <= 120 for r in rows):
                status = 'STALE_BLOCK'
            event = dict(source=key, endpoint=url, at=at, status=status)
            attempts.append(event)
            if status == 'OK':
                fixes[key] = dict(**event, rows=rows)
                break
