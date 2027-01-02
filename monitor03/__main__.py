"""Derived, reproducible reports over the immutable v02 observations."""
import argparse
import os
import time
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
from dexbot.__main__ import read, write, dump, sha, stamp
from dexbot.v02 import load, snapshot, slot
from dexbot.reporting import table
from dexbot.research import economics
from .discovery import identify, turnover
from .recovery import recover
from .strict import candidate, capture, simulate


def derive(source, out, online=False):
    cfg, m = load(source)
    rules = cfg['universe']['allowed_deployments'] + read(Path('monitor03/reviews.json'))
    if online and os.getenv('PAPER_ONLY') != 'true':
        raise ValueError('only paper observations permitted')
    out.mkdir(exist_ok=True, parents=True)
    health, frames, campaigns, costs, recovered = [], [], [], [], []
    counts = Counter()
    latest = None
    for key in sorted(m['files'], key=int):
        digest = m['files'][key]
        s = snapshot(source, m, digest)
        if str(s['slot']) != key:
            raise ValueError('wrong slot')
        path = out/'evidence'/(digest+'.json')
        saved = read(path) if path.exists() else {}
        if online and not m['final'] and slot(int(time.time())) == int(key):
            recover(s, cfg, saved)
            if rules:
                capture(s, rules, saved.setdefault('quotes', {}))
            if saved.get('attempts') or saved.get('quotes'):
                write(path, dump(saved))
                saved = read(path)
        failures = {k:v for k,v in s['source_health'].items() if v != 'OK'}
        fixes = saved.get('fixes', {})
        for name, result in fixes.items():
            if slot(result['at']) != s['slot'] or result['at'] < s['at'] or name not in failures:
                raise ValueError('invalid recovery')
            for row in result['rows']:
                recovered.append(dict(slot=key, source=name, at=result['at'], address=row['address'],
                                      block=row['block'], metrics=row['metrics']))
        missing = sorted(failures.keys()-fixes.keys())
        status = (s['status'] if s['status'] != 'COLLECTED' else
                  'DEGRADED' if missing else 'RECOVERED' if fixes else 'COMPLETE')
        counts[status] += 1
        health.append(dict(slot=key, at=stamp(s['at']), status=status, failed=failures,
                           recovered=sorted(fixes), remaining=missing, digest=digest))
        raw, quotes = s['raw'], {}
        norm = {r['campaign_id']:r for r in s['market'] if r['source']=='merkl'}
        campaigns, costs = [], []
        for r in raw.get('rows', []) + raw.get('unresolved', []):
            op = raw['opportunities'][r['opportunity']]
            item = identify(r, op, cfg)
            cid = item['campaign']
            quote, reasons = candidate(s, r, op, norm.get(cid), cfg, rules, saved.get('quotes', {}))
            quotes[cid] = (quote, reasons)
            campaigns.append(dict(**item, strict_block=reasons, reserve_apr=quote and quote['apr']))
            if not item['candidate_pair'] or item['apr'] is None:
                continue
            seconds = min(cfg['forecast']['horizon_hours']*3600, (r['end'] or s['at'])-s['at'],
                          (m['end'] or s['at'])-s['at'])
            if seconds <= 0:
                continue
            for alloc in cfg['portfolio_scenarios']['initial_allocations']:
                swap = turnover(item['assets'], D(alloc['eth_pct'])/100)
                for cap in cfg['portfolio_scenarios']['capital_usd']:
                    plan = economics(D(cap), D('.5')+swap, cfg, item['apr'], seconds)
                    costs.append(dict(campaign=cid, pair=item['candidate_pair'], allocation=alloc['id'],
                                      capital=cap, swap_fraction=swap, seconds=seconds,
                                      cost=plan['cost'], breakdown=plan['breakdown'], gross=plan['gross'],
                                      stressed_net=plan['net']))
        frames.append((s['slot'], quotes))
        latest = s['at']
    orders, marks = simulate(frames, cfg, m['end'], m['final'])
    ready = sum(any(r and not reasons for r, reasons in frame.values()) for _, frame in frames)
    summary = dict(at=stamp(latest), slots=len(frames), health=counts,
                   latest=health[-1]['status'] if health else 'EMPTY',
                   classifications=Counter(r['classification'] for r in campaigns),
                   strict_reasons=Counter(reason for r in campaigns for reason in r['strict_block']),
                   strict_ready_pct=round(100*ready/len(frames), 2) if frames else None,
                   strict_fills=sum(o['status']=='FILLED' for o in orders),
                   strict_entries=sum(o['status']=='FILLED' and o['action']=='OPEN' for o in orders),
                   strict_reviews=len(rules), reviews_hash=sha(dump(rules).encode()))
    tables = dict(health=health, campaigns=campaigns, indicative_costs=costs,
                  recovered=recovered, strict_orders=orders, strict_marks=marks)
    for name, rows in tables.items():
        table(out, name, rows)
    summary['digest'] = sha(dump(tables).encode())
    write(out/'summary.json', dump(summary))
    lines = ['# DEX Monitor 0.3', '', f"Последний снимок UTC {summary['at']} · {summary['latest']}",
             '', '## Наблюдения', '', f"Всего {len(frames)} · полных {counts['COMPLETE']} · "
             f"восстановленных {counts['RECOVERED']} · с частичными сбоями {counts['DEGRADED']}",
             '', '[Состояние источников](health.csv) · [Восстановленные метрики](recovered.csv)',
             '', '## Merkl', '', 'Тип | Кампаний', '---|---:']
    lines.extend(f'{name} | {n}' for name,n in sorted(summary['classifications'].items()))
    lines += ['', '[Кампании и причины отказов](campaigns.csv) · [Оценка расходов](indicative_costs.csv)',
              '', 'Идентификация объекта не подтверждает право на награду. Расходы оценены для равных долей.',
              '', '## Строгий режим', '', f"Проверенных правил {len(rules)} · входов {summary['strict_entries']} · "
              f"исполненных заявок {summary['strict_fills']}", '',
              '[Заявки](strict_orders.csv) · [Оценка позиций](strict_marks.csv)', '',
              'Модель одного цикла WETH/USDC. Оценка доли по резервам в токенах пула. '
              'Реальные транзакции отсутствуют.']
    if not rules:
        lines += ['', 'Нет одобренных кампаний. До проверки правил выплаты вход заблокирован.']
    write(out/'latest.md', '\n'.join(lines)+'\n')
    print(dump(summary))
    if online and summary['latest'] == 'DEGRADED':
        print('::warning::Incomplete sources, see health.csv')
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, default=Path('paper-data-v02'))
    parser.add_argument('--out', type=Path, default=Path('paper-data-v03'))
    parser.add_argument('--online', action='store_true')
    args = parser.parse_args()
    if args.out.resolve().is_relative_to(args.source.resolve()):
        parser.error('keep v02 immutable')
    derive(args.source, args.out, args.online)
