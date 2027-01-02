# Base · DEX Monitor 0.2
UTC 2027-01-01T17:13:54+00:00 — 2027-01-15T17:13:54+00:00
## Сбор и охват
Неполная выборка Base. Доля учитывает завершённые интервалы после допуска на задержку.
Повторы без сбора видны в Actions как NOOP_DUPLICATE. Подробности в runs.csv, coverage.csv и freshness.csv.
~~~json
{
  "health": {
    "expected": 44,
    "target": 605,
    "full_window": 672,
    "successful": 44,
    "percent": 100.0,
    "missed": [],
    "missing_before": 0,
    "trailing": 0,
    "last_valid": 999390,
    "attempts": {
      "COLLECTED": 45
    },
    "scheduled_trigger_pct": 4.55,
    "per_source_pct": {
      "aero": 84.09,
      "beefy": 100.0,
      "dex": 100.0,
      "discovery": 100.0,
      "llama": 100.0,
      "merkl": 100.0,
      "vault_rpc": 95.45
    },
    "partial_first": true,
    "partial_last": true,
    "grace_seconds": 900,
    "delay_p50_s": 513,
    "delay_p95_s": 534,
    "market_ready_pct": 100.0
  },
  "experiment": "base-market-discovery-v02",
  "config_hash": "bd824d91a06b6d22f39d5140fd309360e308caabdb526e82402e903ac46bbd1f",
  "slots": 45,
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
  "discovered": 219,
  "resolved_pools": 59,
  "vaults": 119,
  "unresolved": 41,
  "merkl_campaigns": 49,
  "metrics": {
    "UNKNOWN": 365,
    "FRESH": 11
  },
  "scenarios": {
    "conservative": {
      "discovered": 219,
      "pairs": 30,
      "rates": 3,
      "high": 0,
      "high_tvl": 0,
      "proxy_rotation": 0,
      "strict": 0,
      "tvl_gate_only": 20,
      "indicative_candidates": 0
    },
    "moderate": {
      "discovered": 219,
      "pairs": 30,
      "rates": 3,
      "high": 0,
      "high_tvl": 0,
      "proxy_rotation": 0,
      "strict": 0,
      "tvl_gate_only": 30,
      "indicative_candidates": 3
    },
    "opportunistic": {
      "discovered": 219,
      "pairs": 30,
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
    "HIGH_REWARD_APR": 9,
    "PROXY_SIGNAL_moderate": 3,
    "PROXY_SIGNAL_opportunistic": 3,
    "APR_INCREASE": 608,
    "TVL_DROP": 895
  },
  "episodes": 9,
  "lifetime_seconds": {
    "25": 1818,
    "50": 3573,
    "75": 3583
  },
  "censored": 4,
  "strict_reasons": {
    "TVL_SOURCES_DIVERGE": 84,
    "METRIC_FRESHNESS_UNKNOWN": 2205,
    "ELIGIBILITY_UNKNOWN": 2205,
    "CLAIMABILITY_UNKNOWN": 2205,
    "NO_EXECUTABLE_EXIT_QUOTE": 2205,
    "UNKNOWN_EMISSION": 2205,
    "REMAINING_TIME": 1215,
    "RATE_GATES": 2056,
    "UNSUPPORTED_MODEL": 2205,
    "NO_VERIFIED_DEPLOYMENT": 2205,
    "OUTSIDE_UNIVERSE": 2070,
    "YIELD_ONLY/UNPRICED": 2070,
    "EXIT_LIQUIDITY": 1935,
    "UNSUPPORTED_KIND": 45,
    "REWARD_UNPRICED": 855,
    "NO_PAIR_FOUND": 1800,
    "POSSIBLE_DUPLICATE": 45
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
0x887e70f20a40a3ccd802c8d75b51b7fd4eb36982 | 144.74242195494634 | 18669.371133568857 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0x04fdb0ab06738a1ed91cc0222400b7022ca18eb9 | 63.98747286793022 | 252.3761692348922 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xc9395f13591968f3f83056c600c755066dd214a6 | 53.98028107661657 | 50095.66329592199 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xacc2874ed22e811afdc47979c7b7985cced53b29 | 40.57738099788308 | 4789.438353693372 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, TVL_SOURCES_DIVERGE, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0x1180524441fef0633894921b417d9cb8c067729c | 23.31576221429904 | 1592.157950634776 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xc07fcce40b3afd2f795a5cb451a3f80737539983 | 22.906052992215898 | 8484.345378478469 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0x9135f41250e13e2b3f5bd24cd52fcb6d3094422c | 10 | 50988.618709576556 | OUTSIDE_UNIVERSE, REWARD_UNPRICED, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0x3e212f136244465d8e524fb658e6daa1fb0593bf | 9.49400088328677 | 6051899.676383141 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xffcf0f4805a61003d9f0f31873f2e353aa0b7b19 | 8.737274085818449 | 746885.9686375599 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, POSSIBLE_DUPLICATE, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xb05aab0b437a2776f84fae6ead990420be6fe98d | 8.538737992872427 | 7564368.141091987 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
## INDICATIVE
Условные сценарии без оценки principal, IL, продажи и права на награды. Не складывать результаты отдельных сигналов. Суммы в USD. Расходы оценочные, налоги не учтены.
signal_studies.csv — независимые сигналы. proxy_rotation.csv — одна позиция на портфель. sensitivity.csv — сценарии газа. orders.csv — отложенные заказы.
Капитал | Вход UTC | Валовой доход | Затраты | Разница
---|---|---:|---:|---:
100 | 2027-01-01T17:45:55+00:00 | 0.007484747991153560572049075342 | 0.4 | -0.3925152520088464394279509247
1000 | 2027-01-01T17:45:55+00:00 | 0.07513231175897908159849684931 | 0.4 | -0.3248676882410209184015031507
100 | 2027-01-01T17:45:55+00:00 | 0.007512530439013656648189269404 | 0.4 | -0.3924874695609863433518107306
1000 | 2027-01-01T17:45:55+00:00 | 0.07541119349775230817252146119 | 0.4 | -0.3245888065022476918274785388
100 | 2027-01-01T17:45:55+00:00 | 0.005475577683002232473715742007 | 0.4 | -0.3945244223169977675262842580
1000 | 2027-01-01T17:45:55+00:00 | 0.05496414976510486212516351597 | 0.4 | -0.3450358502348951378748364840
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
base-market-discovery-v02/100/eth_only/STRICT/HODL | 93.08197452803178778082960780 | -6.91802547196821221917039220 | 0.06160766474411840894236713562
base-market-discovery-v02/100/balanced/STRICT/HODL | 96.54200027804265602524111322 | -3.45799972195734397475888678 | 0.06389773333681346083293173584
base-market-discovery-v02/100/cash/STRICT/HODL | 100.0020260280535242696526186 | 0.0020260280535242696526186 | 0.06618780192950851272349633603
base-market-discovery-v02/1000/eth_only/STRICT/HODL | 930.8197452803178778082960780 | -69.1802547196821221917039220 | 0.6160766474411840894236713562
base-market-discovery-v02/1000/balanced/STRICT/HODL | 965.4200027804265602524111322 | -34.5799972195734397475888678 | 0.6389773333681346083293173584
base-market-discovery-v02/1000/cash/STRICT/HODL | 1000.020260280535242696526186 | 0.020260280535242696526186 | 0.6618780192950851272349633603
## Проверить дальше
Проверить семантику временных меток и распределение наград конкретного gauge. Сравнить интервалы через compare-cadence. Интервалы 5/15 мин не восстанавливаются.