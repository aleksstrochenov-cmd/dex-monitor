# Base · DEX Monitor 0.2
UTC 2027-01-01T17:13:54+00:00 — 2027-01-15T17:13:54+00:00
## Сбор и охват
Неполная выборка Base. Доля учитывает завершённые интервалы после допуска на задержку.
Повторы без сбора видны в Actions как NOOP_DUPLICATE. Подробности в runs.csv, coverage.csv и freshness.csv.
~~~json
{
  "health": {
    "expected": 2,
    "target": 605,
    "full_window": 672,
    "successful": 2,
    "percent": 100.0,
    "missed": [],
    "missing_before": 0,
    "trailing": 0,
    "last_valid": 999348,
    "attempts": {
      "COLLECTED": 3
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
    "delay_p50_s": 513,
    "delay_p95_s": 523,
    "market_ready_pct": 100.0
  },
  "experiment": "base-market-discovery-v02",
  "config_hash": "bd824d91a06b6d22f39d5140fd309360e308caabdb526e82402e903ac46bbd1f",
  "slots": 3,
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
  "discovered": 217,
  "resolved_pools": 57,
  "vaults": 119,
  "unresolved": 41,
  "merkl_campaigns": 49,
  "metrics": {
    "UNKNOWN": 363,
    "FRESH": 11
  },
  "scenarios": {
    "conservative": {
      "discovered": 217,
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
      "discovered": 217,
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
      "discovered": 217,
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
    "APR_INCREASE": 30,
    "TVL_DROP": 33
  },
  "episodes": 4,
  "lifetime_seconds": {
    "25": null,
    "50": null,
    "75": null
  },
  "censored": 4,
  "strict_reasons": {
    "TVL_SOURCES_DIVERGE": 6,
    "METRIC_FRESHNESS_UNKNOWN": 147,
    "ELIGIBILITY_UNKNOWN": 147,
    "CLAIMABILITY_UNKNOWN": 147,
    "NO_EXECUTABLE_EXIT_QUOTE": 147,
    "UNKNOWN_EMISSION": 147,
    "REMAINING_TIME": 81,
    "RATE_GATES": 136,
    "UNSUPPORTED_MODEL": 147,
    "NO_VERIFIED_DEPLOYMENT": 147,
    "OUTSIDE_UNIVERSE": 138,
    "YIELD_ONLY/UNPRICED": 138,
    "EXIT_LIQUIDITY": 129,
    "UNSUPPORTED_KIND": 3,
    "REWARD_UNPRICED": 57,
    "NO_PAIR_FOUND": 120,
    "POSSIBLE_DUPLICATE": 3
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
0x887e70f20a40a3ccd802c8d75b51b7fd4eb36982 | 150.59482570204128 | 19492.72994832271 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xc9395f13591968f3f83056c600c755066dd214a6 | 52.68296925238062 | 55727.668632252746 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xacc2874ed22e811afdc47979c7b7985cced53b29 | 42.55443939298164 | 4951.055594183702 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, TVL_SOURCES_DIVERGE, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0x04fdb0ab06738a1ed91cc0222400b7022ca18eb9 | 38.26311487503282 | 260.8735447376 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xc07fcce40b3afd2f795a5cb451a3f80737539983 | 24.841854659759647 | 8481.22646636608 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0x1180524441fef0633894921b417d9cb8c067729c | 14.74734551725263 | 1648.3696318873147 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0x9135f41250e13e2b3f5bd24cd52fcb6d3094422c | 10 | 54713.03509996418 | OUTSIDE_UNIVERSE, REWARD_UNPRICED, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0x0e7c44658fb8dcf8f9cbce5dcee9fce924d3d8a3 | 8.670747258087074 | 24298.874011979333 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xb05aab0b437a2776f84fae6ead990420be6fe98d | 8.537105645176919 | 7565636.988919399 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xffcf0f4805a61003d9f0f31873f2e353aa0b7b19 | 8.51302475942278 | 766533.3303676434 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, POSSIBLE_DUPLICATE, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
## INDICATIVE
Условные сценарии без оценки principal, IL, продажи и права на награды. Не складывать результаты отдельных сигналов. Суммы в USD. Расходы оценочные, налоги не учтены.
signal_studies.csv — независимые сигналы. proxy_rotation.csv — одна позиция на портфель. sensitivity.csv — сценарии газа. orders.csv — отложенные заказы.
Капитал | Вход UTC | Валовой доход | Затраты | Разница
---|---|---:|---:|---:
100 | 2027-01-01T17:45:55+00:00 | 0.0001775265062156838753404109589 | 0.4 | -0.3998224734937843161246595890
1000 | 2027-01-01T17:45:55+00:00 | 0.001782020827721071966419178082 | 0.4 | -0.3982179791722789280335808219
100 | 2027-01-01T17:45:55+00:00 | 0.0001838328715880051632404109589 | 0.4 | -0.3998161671284119948367595890
1000 | 2027-01-01T17:45:55+00:00 | 0.001845324469978538086819178082 | 0.4 | -0.3981546755300214619131808219
100 | 2027-01-01T17:45:55+00:00 | 0.0001349001401611105067757990868 | 0.4 | -0.3998650998598388894932242009
1000 | 2027-01-01T17:45:55+00:00 | 0.001354135022166918998248401827 | 0.4 | -0.3986458649778330810017515982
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
base-market-discovery-v02/100/eth_only/STRICT/HODL | 99.45094698754522184973291079 | -0.54905301245477815026708921 | 0.06160766474411840894236713562
base-market-discovery-v02/100/balanced/STRICT/HODL | 99.72553736726761410333921952 | -0.27446263273238589666078048 | 0.06177776741853553543568167022
base-market-discovery-v02/100/cash/STRICT/HODL | 100.0001277469900063569455282 | 0.0001277469900063569455282 | 0.06194787009295266192899620480
base-market-discovery-v02/1000/eth_only/STRICT/HODL | 994.5094698754522184973291079 | -5.4905301245477815026708921 | 0.6160766474411840894236713562
base-market-discovery-v02/1000/balanced/STRICT/HODL | 997.2553736726761410333921952 | -2.7446263273238589666078048 | 0.6177776741853553543568167022
base-market-discovery-v02/1000/cash/STRICT/HODL | 1000.001277469900063569455282 | 0.001277469900063569455282 | 0.6194787009295266192899620480
## Проверить дальше
Проверить семантику временных меток и распределение наград конкретного gauge. Сравнить интервалы через compare-cadence. Интервалы 5/15 мин не восстанавливаются.