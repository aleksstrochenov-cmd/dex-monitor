# Base · DEX Monitor 0.2
UTC 2027-01-01T17:13:54+00:00 — 2027-01-15T17:13:54+00:00
## Сбор и охват
Неполная выборка Base. Доля учитывает завершённые интервалы после допуска на задержку.
Повторы без сбора видны в Actions как NOOP_DUPLICATE. Подробности в runs.csv, coverage.csv и freshness.csv.
~~~json
{
  "health": {
    "expected": 1,
    "target": 605,
    "full_window": 672,
    "successful": 1,
    "percent": 100.0,
    "missed": [],
    "missing_before": 0,
    "trailing": 0,
    "last_valid": 999347,
    "attempts": {
      "COLLECTED": 2
    },
    "scheduled_trigger_pct": 0.0,
    "per_source_pct": {
      "aero": 100.0,
      "beefy": 100.0,
      "dex": 100.0,
      "discovery": 100.0,
      "llama": 100.0,
      "merkl": 100.0,
      "vault_rpc": 100.0
    },
    "partial_first": true,
    "partial_last": true,
    "grace_seconds": 900,
    "delay_p50_s": 455.0,
    "delay_p95_s": 513,
    "market_ready_pct": 100.0
  },
  "experiment": "base-market-discovery-v02",
  "config_hash": "bd824d91a06b6d22f39d5140fd309360e308caabdb526e82402e903ac46bbd1f",
  "slots": 2,
  "latest_health": {
    "aero": "OK",
    "beefy": "OK",
    "dex": "OK",
    "discovery": "OK",
    "llama": "OK",
    "merkl": "OK",
    "vault_rpc": "OK"
  },
  "latest_classifications": {
    "NO_LINKED_LP": 137,
    "OUTSIDE_VAULT_PAIR": 18,
    "POOL": 46,
    "UNSUPPORTED_KIND": 127
  },
  "discovered": 218,
  "resolved_pools": 58,
  "vaults": 119,
  "unresolved": 41,
  "merkl_campaigns": 49,
  "metrics": {
    "UNKNOWN": 364,
    "FRESH": 11
  },
  "scenarios": {
    "conservative": {
      "discovered": 218,
      "pairs": 29,
      "rates": 3,
      "high": 0,
      "high_tvl": 0,
      "proxy_rotation": 0,
      "strict": 0,
      "tvl_gate_only": 20,
      "indicative_candidates": 0
    },
    "moderate": {
      "discovered": 218,
      "pairs": 29,
      "rates": 3,
      "high": 0,
      "high_tvl": 0,
      "proxy_rotation": 0,
      "strict": 0,
      "tvl_gate_only": 30,
      "indicative_candidates": 3
    },
    "opportunistic": {
      "discovered": 218,
      "pairs": 29,
      "rates": 3,
      "high": 0,
      "high_tvl": 0,
      "proxy_rotation": 0,
      "strict": 0,
      "tvl_gate_only": 34,
      "indicative_candidates": 3
    }
  },
  "signals": {
    "NEW_CAMPAIGN": 49,
    "HIGH_REWARD_APR": 4,
    "PROXY_SIGNAL_moderate": 3,
    "PROXY_SIGNAL_opportunistic": 3,
    "APR_INCREASE": 21,
    "TVL_DROP": 12
  },
  "episodes": 4,
  "lifetime_seconds": {
    "25": null,
    "50": null,
    "75": null
  },
  "censored": 4,
  "strict_reasons": {
    "TVL_SOURCES_DIVERGE": 4,
    "METRIC_FRESHNESS_UNKNOWN": 98,
    "ELIGIBILITY_UNKNOWN": 98,
    "CLAIMABILITY_UNKNOWN": 98,
    "NO_EXECUTABLE_EXIT_QUOTE": 98,
    "UNKNOWN_EMISSION": 98,
    "REMAINING_TIME": 54,
    "RATE_GATES": 91,
    "UNSUPPORTED_MODEL": 98,
    "NO_VERIFIED_DEPLOYMENT": 98,
    "OUTSIDE_UNIVERSE": 92,
    "YIELD_ONLY/UNPRICED": 92,
    "EXIT_LIQUIDITY": 86,
    "UNSUPPORTED_KIND": 2,
    "REWARD_UNPRICED": 38,
    "NO_PAIR_FOUND": 80,
    "POSSIBLE_DUPLICATE": 2
  },
  "indicative_studies": 6,
  "indicative_fills": 0,
  "strict_fills": 0,
  "strict_ready_pct": 0,
  "strict_status": "UNSUPPORTED_MODEL",
  "market_status": "NO_ELIGIBLE_FOR_ROTATION"
}
~~~
## Кампании и эпизоды
Время первого и последнего наблюдения в signals.csv и episodes.csv. Шаг 30 мин. Половина ставки измеряется от первого пересечения, точный момент между снимками неизвестен.
Пул | APR наград, % | TVL, USD | Отказы
---|---:|---:|---
0x887e70f20a40a3ccd802c8d75b51b7fd4eb36982 | 150.24746196869899 | 19542.869723957992 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xc9395f13591968f3f83056c600c755066dd214a6 | 54.04297185190533 | 54427.805527211465 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xacc2874ed22e811afdc47979c7b7985cced53b29 | 42.64115187611535 | 4952.85376800869 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, TVL_SOURCES_DIVERGE, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0x04fdb0ab06738a1ed91cc0222400b7022ca18eb9 | 32.24885933617156 | 260.84075586076256 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xc07fcce40b3afd2f795a5cb451a3f80737539983 | 24.902758239591584 | 8480.803118671422 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0x1180524441fef0633894921b417d9cb8c067729c | 14.782840452925091 | 1648.296036227468 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0x9135f41250e13e2b3f5bd24cd52fcb6d3094422c | 10 | 54713.03509996418 | OUTSIDE_UNIVERSE, REWARD_UNPRICED, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0x0e7c44658fb8dcf8f9cbce5dcee9fce924d3d8a3 | 8.683215372874571 | 24322.25629247898 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xb05aab0b437a2776f84fae6ead990420be6fe98d | 8.537080356353512 | 7565693.047443062 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xffcf0f4805a61003d9f0f31873f2e353aa0b7b19 | 8.513163539005328 | 766533.2849460448 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, POSSIBLE_DUPLICATE, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
## INDICATIVE
Условные сценарии без оценки principal, IL, продажи и права на награды. Не складывать результаты отдельных сигналов. Суммы в USD. Расходы оценочные, налоги не учтены.
signal_studies.csv — независимые сигналы. proxy_rotation.csv — одна позиция на портфель. sensitivity.csv — сценарии газа. orders.csv — отложенные заказы.
Капитал | Вход UTC | Валовой доход | Затраты | Разница
---|---|---:|---:|---:
100 | 2027-01-01T17:45:55+00:00 | 0 | 0.4 | N/A
1000 | 2027-01-01T17:45:55+00:00 | 0 | 0.4 | N/A
100 | 2027-01-01T17:45:55+00:00 | 0 | 0.4 | N/A
1000 | 2027-01-01T17:45:55+00:00 | 0 | 0.4 | N/A
100 | 2027-01-01T17:45:55+00:00 | 0 | 0.4 | N/A
1000 | 2027-01-01T17:45:55+00:00 | 0 | 0.4 | N/A
## Ротация INDICATIVE
Портфель | Начисление | Расходы | Разница | Статус
---|---:|---:|---:|---
base-market-discovery-v02/100/eth_only/INDICATIVE/NET_ROTATION/conservative | 0 | 0 | 0 | IDLE
base-market-discovery-v02/100/eth_only/INDICATIVE/NET_ROTATION/moderate | 0 | 0 | 0 | IDLE
base-market-discovery-v02/100/eth_only/INDICATIVE/NET_ROTATION/opportunistic | 0 | 0 | 0 | IDLE
base-market-discovery-v02/100/balanced/INDICATIVE/NET_ROTATION/conservative | 0 | 0 | 0 | IDLE
base-market-discovery-v02/100/balanced/INDICATIVE/NET_ROTATION/moderate | 0 | 0 | 0 | IDLE
base-market-discovery-v02/100/balanced/INDICATIVE/NET_ROTATION/opportunistic | 0 | 0 | 0 | IDLE
base-market-discovery-v02/100/cash/INDICATIVE/NET_ROTATION/conservative | 0 | 0 | 0 | IDLE
base-market-discovery-v02/100/cash/INDICATIVE/NET_ROTATION/moderate | 0 | 0 | 0 | IDLE
base-market-discovery-v02/100/cash/INDICATIVE/NET_ROTATION/opportunistic | 0 | 0 | 0 | IDLE
base-market-discovery-v02/1000/eth_only/INDICATIVE/NET_ROTATION/conservative | 0 | 0 | 0 | IDLE
base-market-discovery-v02/1000/eth_only/INDICATIVE/NET_ROTATION/moderate | 0 | 0 | 0 | IDLE
base-market-discovery-v02/1000/eth_only/INDICATIVE/NET_ROTATION/opportunistic | 0 | 0 | 0 | IDLE
base-market-discovery-v02/1000/balanced/INDICATIVE/NET_ROTATION/conservative | 0 | 0 | 0 | IDLE
base-market-discovery-v02/1000/balanced/INDICATIVE/NET_ROTATION/moderate | 0 | 0 | 0 | IDLE
base-market-discovery-v02/1000/balanced/INDICATIVE/NET_ROTATION/opportunistic | 0 | 0 | 0 | IDLE
base-market-discovery-v02/1000/cash/INDICATIVE/NET_ROTATION/conservative | 0 | 0 | 0 | IDLE
base-market-discovery-v02/1000/cash/INDICATIVE/NET_ROTATION/moderate | 0 | 0 | 0 | IDLE
base-market-discovery-v02/1000/cash/INDICATIVE/NET_ROTATION/opportunistic | 0 | 0 | 0 | IDLE
## STRICT
Нет подтверждённой модели выплат и исполнимой цены выхода. Сделок 0. PASSIVE_LP, TOP_RATE, NET_ROTATION, alpha, IL, просадка стратегии и доходы от наград — N/A. Данных для вывода о прибыльности недостаточно.
HODL · сценарий | NAV USD | Изменение USD | ETH
---|---:|---:|---:
base-market-discovery-v02/100/eth_only/STRICT/HODL | 99.89340034071014078945574968 | -0.10659965928985921054425032 | 0.06160766474411840894236713562
base-market-discovery-v02/100/balanced/STRICT/HODL | 99.94676404385007357320063896 | -0.05323595614992642679936104 | 0.06164057595868650306320246658
base-market-discovery-v02/100/cash/STRICT/HODL | 100.0001277469900063569455282 | 0.0001277469900063569455282 | 0.06167348717325459718403779752
base-market-discovery-v02/1000/eth_only/STRICT/HODL | 998.9340034071014078945574968 | -1.0659965928985921054425032 | 0.6160766474411840894236713562
base-market-discovery-v02/1000/balanced/STRICT/HODL | 999.4676404385007357320063896 | -0.5323595614992642679936104 | 0.6164057595868650306320246658
base-market-discovery-v02/1000/cash/STRICT/HODL | 1000.001277469900063569455282 | 0.001277469900063569455282 | 0.6167348717325459718403779752
## Проверить дальше
Проверить семантику временных меток и распределение наград конкретного gauge. Сравнить интервалы через compare-cadence. Интервалы 5/15 мин не восстанавливаются.