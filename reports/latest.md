# Base · DEX Monitor 0.2
UTC 2027-01-01T17:13:54+00:00 — 2027-01-15T17:13:54+00:00
## Сбор и охват
Неполная выборка Base. Доля учитывает завершённые интервалы после допуска на задержку.
Повторы без сбора видны в Actions как NOOP_DUPLICATE. Подробности в runs.csv, coverage.csv и freshness.csv.
~~~json
{
  "health": {
    "expected": 23,
    "target": 605,
    "full_window": 672,
    "successful": 23,
    "percent": 100.0,
    "missed": [],
    "missing_before": 0,
    "trailing": 0,
    "last_valid": 999369,
    "attempts": {
      "COLLECTED": 24
    },
    "scheduled_trigger_pct": 4.35,
    "per_source_pct": {
      "aero": 82.61,
      "beefy": 100.0,
      "dex": 100.0,
      "discovery": 100.0,
      "llama": 100.0,
      "merkl": 100.0,
      "vault_rpc": 91.3
    },
    "partial_first": true,
    "partial_last": true,
    "grace_seconds": 900,
    "delay_p50_s": 513.0,
    "delay_p95_s": 532,
    "market_ready_pct": 100.0
  },
  "experiment": "base-market-discovery-v02",
  "config_hash": "bd824d91a06b6d22f39d5140fd309360e308caabdb526e82402e903ac46bbd1f",
  "slots": 24,
  "latest_health": {
    "aero": "PARTIAL:ValueError:RPC -32001",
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
    "UNKNOWN": 364,
    "FRESH": 10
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
    "HIGH_REWARD_APR": 6,
    "PROXY_SIGNAL_moderate": 3,
    "PROXY_SIGNAL_opportunistic": 3,
    "APR_INCREASE": 303,
    "TVL_DROP": 495
  },
  "episodes": 6,
  "lifetime_seconds": {
    "25": 1818,
    "50": 3583,
    "75": 3599
  },
  "censored": 3,
  "strict_reasons": {
    "TVL_SOURCES_DIVERGE": 43,
    "METRIC_FRESHNESS_UNKNOWN": 1176,
    "ELIGIBILITY_UNKNOWN": 1176,
    "CLAIMABILITY_UNKNOWN": 1176,
    "NO_EXECUTABLE_EXIT_QUOTE": 1176,
    "UNKNOWN_EMISSION": 1176,
    "REMAINING_TIME": 648,
    "RATE_GATES": 1099,
    "UNSUPPORTED_MODEL": 1176,
    "NO_VERIFIED_DEPLOYMENT": 1176,
    "OUTSIDE_UNIVERSE": 1104,
    "YIELD_ONLY/UNPRICED": 1104,
    "EXIT_LIQUIDITY": 1032,
    "UNSUPPORTED_KIND": 24,
    "REWARD_UNPRICED": 456,
    "NO_PAIR_FOUND": 960,
    "POSSIBLE_DUPLICATE": 24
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
0x887e70f20a40a3ccd802c8d75b51b7fd4eb36982 | 147.47039671795085 | 18803.963130774344 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xc9395f13591968f3f83056c600c755066dd214a6 | 54.50462441715315 | 51345.831414862674 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xacc2874ed22e811afdc47979c7b7985cced53b29 | 40.778882466714336 | 4816.202424975508 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, TVL_SOURCES_DIVERGE, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0x1180524441fef0633894921b417d9cb8c067729c | 23.292840972868138 | 1611.8117436507391 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xc07fcce40b3afd2f795a5cb451a3f80737539983 | 23.155516810804805 | 8481.752069223397 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0x9135f41250e13e2b3f5bd24cd52fcb6d3094422c | 10 | 52190.24146081473 | OUTSIDE_UNIVERSE, REWARD_UNPRICED, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xb05aab0b437a2776f84fae6ead990420be6fe98d | 8.538067901475268 | 7565519.777409422 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xffcf0f4805a61003d9f0f31873f2e353aa0b7b19 | 8.513524339449956 | 766534.3024205209 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, POSSIBLE_DUPLICATE, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0x0e7c44658fb8dcf8f9cbce5dcee9fce924d3d8a3 | 8.483107832886912 | 23151.81611420629 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0x3e212f136244465d8e524fb658e6daa1fb0593bf | 8.145915291646729 | 6156705.117459075 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
## INDICATIVE
Условные сценарии без оценки principal, IL, продажи и права на награды. Не складывать результаты отдельных сигналов. Суммы в USD. Расходы оценочные, налоги не учтены.
signal_studies.csv — независимые сигналы. proxy_rotation.csv — одна позиция на портфель. sensitivity.csv — сценарии газа. orders.csv — отложенные заказы.
Капитал | Вход UTC | Валовой доход | Затраты | Разница
---|---|---:|---:|---:
100 | 2027-01-01T17:45:55+00:00 | 0.003827355466376867193791175798 | 0.4 | -0.3961726445336231328062088242
1000 | 2027-01-01T17:45:55+00:00 | 0.03841920455466673453725264840 | 0.4 | -0.3615807954453332654627473516
100 | 2027-01-01T17:45:55+00:00 | 0.003879795609419351125841735158 | 0.4 | -0.3961202043905806488741582648
1000 | 2027-01-01T17:45:55+00:00 | 0.03894560159307204893339652968 | 0.4 | -0.3610543984069279510666034703
100 | 2027-01-01T17:45:55+00:00 | 0.002844277439269697288665901824 | 0.4 | -0.3971557225607303027113340982
1000 | 2027-01-01T17:45:55+00:00 | 0.02855101328044930809003319635 | 0.4 | -0.3714489867195506919099668036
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
base-market-discovery-v02/100/eth_only/STRICT/HODL | 94.65234683782122108561404841 | -5.34765316217877891438595159 | 0.06160766474411840894236713562
base-market-discovery-v02/100/balanced/STRICT/HODL | 97.33017673096915799814879352 | -2.66982326903084200185120648 | 0.06335062043206882969930697709
base-market-discovery-v02/100/cash/STRICT/HODL | 100.0080066241170949106835386 | 0.0080066241170949106835386 | 0.06509357612001925045624681855
base-market-discovery-v02/1000/eth_only/STRICT/HODL | 946.5234683782122108561404841 | -53.4765316217877891438595159 | 0.6160766474411840894236713562
base-market-discovery-v02/1000/balanced/STRICT/HODL | 973.3017673096915799814879352 | -26.6982326903084200185120648 | 0.6335062043206882969930697709
base-market-discovery-v02/1000/cash/STRICT/HODL | 1000.080066241170949106835386 | 0.080066241170949106835386 | 0.6509357612001925045624681855
## Проверить дальше
Проверить семантику временных меток и распределение наград конкретного gauge. Сравнить интервалы через compare-cadence. Интервалы 5/15 мин не восстанавливаются.