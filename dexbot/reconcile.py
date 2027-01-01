"""Immutable v1 inputs. Imported data are never forward observations."""
import gzip
import json
from pathlib import Path
from .__main__ import dump, read, write, sha, report, stamp
from .model import valid, DAY
from .feed import epoch
import time


def history(root):
    m = read(root/'manifest.json')
    cfg = root/'config_snapshot.yaml'
    if (m['schema_version'],m['strategy_version']) != (1,'v1') or sha(cfg.read_bytes()) != m['config_hash']:
        raise ValueError('incompatible config/schema')
    rows = {}
    for key, digest in sorted(m['files'].items(),key=lambda x:int(x[0])):
        slot = int(key)
        raw = (root/'runs'/f'{slot}.json.gz').read_bytes()
        if sha(raw) != digest:
            raise ValueError('checksum '+key)
        s = json.loads(gzip.decompress(raw))
        if (s['slot'] != slot or s['schema_version'] != 1 or s['config_hash'] != m['config_hash']
                or (epoch(s['started_at'])-420)//1800 != slot or s['at'] < epoch(s['started_at'])
                or (valid(s) and not m['end']-14*DAY <= s['at'] <= m['end'])):
            raise ValueError('invalid slot '+key)
        rows[slot] = s
    return m,read(cfg),rows


def reconcile(github, backup, out, through=None):
    if any(out.resolve().is_relative_to(p.resolve()) or p.resolve().is_relative_to(out.resolve())
           for p in (github,backup)):
        raise ValueError('separate output required')
    gm,cfg,g = history(github)
    bm,_,b = history(backup)
    for k in ('end','config_hash','strategy_version','schema_version'):
        if gm[k] != bm[k]:
            raise ValueError('incompatible '+k)
    slots = sorted(s for s in g.keys()|b.keys() if through is None or s<=through)
    key = sha(dump([gm,bm,slots]).encode())
    path = out/'reconciliation.json'
    if path.exists():
        previous = read(path)
        if previous['dataset'] != key:
            raise ValueError('select new output for changed sources')
        imported = previous['imported_at']
    else:
        imported = stamp(int(time.time()))
    records, merged = [], []
    for slot in slots:
        chosen = next((name for name,src in [('github',g),('backup',b)]
                       if slot in src and valid(src[slot])),None)
        for name,src in [('github',g),('backup',b)]:
            if slot not in src:
                continue
            s = src[slot]
            # Archive originals by content hash, never combine fields across observations.
            p = (github if name=='github' else backup)/'runs'/f'{slot}.json.gz'
            raw = p.read_bytes()
            if sha(raw) != (gm if name=='github' else bm)['files'][str(slot)]:
                raise ValueError('input changed')
            write(out/'originals'/name/p.name,raw)
            if chosen == name:
                merged.append(s)
            for r in s['rows']+s.get('unresolved',[]):
                records.append(dict(identity=[cfg['experiment']['id'],slot,'merkl',r['pool'],r['source_id']],
                    collector_id=name,observed_at=stamp(s['at']),imported_at=imported,original_run_id=s['run_id'],
                    record_hash=sha(dump(r).encode()),snapshot_hash=sha(raw),selected=chosen==name,
                    reconciliation_reason=('INVALID' if not valid(s) else 'ALTERNATE' if chosen!=name
                        else 'GITHUB_VALID' if name=='github' else 'BACKUP_GAP')))
    if any(a['at']>=b['at'] for a,b in zip(merged,merged[1:])):
        raise ValueError('non-monotonic observations')
    write(out/'provenance.jsonl',''.join(dump(x)+'\n' for x in records))
    result=dict(dataset=key, imported_at=imported,mode='RETROSPECTIVE_AT_OBSERVATION_ONLY',
        missing=[s for s in range(min(slots),max(slots)+1) if s not in {x['slot'] for x in merged}])
    for name,h in [('forward',[g[s] for s in slots if s in g]),('reconstructed',merged)]:
        result[name]=report(out/name,h,cfg,gm['end'])
    write(path,dump(result))
    print(dump({k:result[k]['runs'] for k in ['forward','reconstructed']}),result['missing'])
    return result
