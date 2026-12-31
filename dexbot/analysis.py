from collections import defaultdict
from statistics import median

def risk(result):
    series=defaultdict(list)
    for m in result['marks']:
        if m['nav'] is not None:
            series[m['wallet']].append(m)
    lines=['','## Просадка и чувствительность в USD',
           'Последняя доступная оценка. Потери моделируются только для открытой позиции. Вероятности не назначаются.']
    for mode in ('strict','indicative'):
        lines+=['','### '+mode.upper(),'Портфель | Просадка % | PnL при двойных затратах | NAV при потере 10% | 50% | 100%',
                '---|---:|---:|---:|---:|---:']
        for key,seq in series.items():
            m=seq[-1]
            if m['mode']!=mode:
                continue
            peak=dd=0
            for v in seq:
                peak=max(peak,v['nav'])
                if peak:
                    dd=max(dd,100*(peak-v['nav'])/peak)
            stress=[str(round(m['nav']-m['open_value']*i/100,4)) if m['status']=='open' else 'N/A' for i in (10,50,100)]
            lines.append(' | '.join([key,str(round(dd,4)),str(round(m['nav']-int(key.split('/')[0])-m['cost'],4))]+stress))
    lengths=[(e['end']-e['start'])/3600 for e in result['episodes'] if e['end'] and not e['gap']]
    lines+=['','Медиана длительности завершённых эпизодов без пропусков, ч — '+(str(median(lengths)) if lengths else 'N/A')]
    if not any(o['status']=='FILLED' for o in result['orders']):
        lines.append('Нет исполнений. Сравнить прибыльность LP и HODL пока нельзя. Рейтинг входов и чувствительность к цене награды — N/A.')
    return lines

def latency(history,subset):
    def first(rows):
        out={}
        for s in rows:
            for r in s['rows']:
                out.setdefault(r['id'],s['at'])
        return out
    base=first(history)
    seen=first(subset)
    return dict(missed=sorted(set(base)-set(seen)),delay_seconds={k:t-base[k] for k,t in seen.items()})
