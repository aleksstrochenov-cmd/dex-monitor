# Base · DEX Monitor 0.2
UTC 2027-01-01T17:13:54+00:00 — 2027-01-15T17:13:54+00:00
## Сбор и охват
Неполная выборка Base. Доля учитывает завершённые интервалы после допуска на задержку.
Повторы без сбора видны в Actions как NOOP_DUPLICATE. Подробности в runs.csv, coverage.csv и freshness.csv.
~~~json
{
  "health": {
    "expected": 22,
    "target": 605,
    "full_window": 672,
    "successful": 22,
    "percent": 100.0,
    "missed": [],
    "missing_before": 0,
    "trailing": 0,
    "last_valid": 999368,
    "attempts": {
      "COLLECTED": 23
    },
    "scheduled_trigger_pct": 4.55,
    "per_source_pct": {
      "aero": 81.82,
      "beefy": 100.0,
      "dex": 100.0,
      "discovery": 100.0,
      "llama": 100.0,
      "merkl": 100.0,
      "vault_rpc": 90.91
    },
    "partial_first": true,
    "partial_last": true,
    "grace_seconds": 900,
    "delay_p50_s": 513,
    "delay_p95_s": 532,
    "market_ready_pct": 100.0
  },
  "experiment": "base-market-discovery-v02",
  "config_hash": "bd824d91a06b6d22f39d5140fd309360e308caabdb526e82402e903ac46bbd1f",
  "slots": 23,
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
      "discovered": 218,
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
      "discovered": 218,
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
    "HIGH_REWARD_APR": 6,
    "PROXY_SIGNAL_moderate": 3,
    "PROXY_SIGNAL_opportunistic": 3,
    "APR_INCREASE": 287,
    "TVL_DROP": 465
  },
  "episodes": 6,
  "lifetime_seconds": {
    "25": 1818,
    "50": 3583,
    "75": 3599
  },
  "censored": 3,
  "strict_reasons": {
    "TVL_SOURCES_DIVERGE": 41,
    "METRIC_FRESHNESS_UNKNOWN": 1127,
    "ELIGIBILITY_UNKNOWN": 1127,
    "CLAIMABILITY_UNKNOWN": 1127,
    "NO_EXECUTABLE_EXIT_QUOTE": 1127,
    "UNKNOWN_EMISSION": 1127,
    "REMAINING_TIME": 621,
    "RATE_GATES": 1053,
    "UNSUPPORTED_MODEL": 1127,
    "NO_VERIFIED_DEPLOYMENT": 1127,
    "OUTSIDE_UNIVERSE": 1058,
    "YIELD_ONLY/UNPRICED": 1058,
    "EXIT_LIQUIDITY": 989,
    "UNSUPPORTED_KIND": 23,
    "REWARD_UNPRICED": 437,
    "NO_PAIR_FOUND": 920,
    "POSSIBLE_DUPLICATE": 23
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
0x887e70f20a40a3ccd802c8d75b51b7fd4eb36982 | 147.65338652569662 | 18851.658270315893 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xc9395f13591968f3f83056c600c755066dd214a6 | 54.056917251313656 | 51528.466966075604 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xacc2874ed22e811afdc47979c7b7985cced53b29 | 40.80193908866298 | 4827.076217846736 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, TVL_SOURCES_DIVERGE, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0x1180524441fef0633894921b417d9cb8c067729c | 23.31157060227246 | 1615.2713005416588 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xc07fcce40b3afd2f795a5cb451a3f80737539983 | 23.226049381490146 | 8479.878199771567 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0x9135f41250e13e2b3f5bd24cd52fcb6d3094422c | 10 | 52190.24146081473 | OUTSIDE_UNIVERSE, REWARD_UNPRICED, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xb05aab0b437a2776f84fae6ead990420be6fe98d | 8.538249248045082 | 7565245.821134549 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0xffcf0f4805a61003d9f0f31873f2e353aa0b7b19 | 8.513397288621052 | 766534.2694326817 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, POSSIBLE_DUPLICATE, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0x0e7c44658fb8dcf8f9cbce5dcee9fce924d3d8a3 | 8.468937529462732 | 23256.054154577156 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
0x3e212f136244465d8e524fb658e6daa1fb0593bf | 8.145915291646729 | 6191125.940923594 | OUTSIDE_UNIVERSE, YIELD_ONLY/UNPRICED, EXIT_LIQUIDITY, NO_PAIR_FOUND, METRIC_FRESHNESS_UNKNOWN, ELIGIBILITY_UNKNOWN, CLAIMABILITY_UNKNOWN, NO_EXECUTABLE_EXIT_QUOTE, UNKNOWN_EMISSION, REMAINING_TIME, RATE_GATES, UNSUPPORTED_MODEL, NO_VERIFIED_DEPLOYMENT
## INDICATIVE
Условные сценарии без оценки principal, IL, продажи и права на награды. Не складывать результаты отдельных сигналов. Суммы в USD. Расходы оценочные, налоги не учтены.
signal_studies.csv — независимые сигналы. proxy_rotation.csv — одна позиция на портфель. sensitivity.csv — сценарии газа. orders.csv — отложенные заказы.
Капитал | Вход UTC | Валовой доход | Затраты | Разница
---|---|---:|---:|---:
100 | 2027-01-01T17:45:55+00:00 | 0.003654693575894673345012431506 | 0.4 | -0.3963453064241053266549875685
1000 | 2027-01-01T17:45:55+00:00 | 0.03668601500707803180152013698 | 0.4 | -0.3633139849929219681984798630
100 | 2027-01-01T17:45:55+00:00 | 0.003707385894261946138373070774 | 0.4 | -0.3962926141057380538616269292
1000 | 2027-01-01T17:45:55+00:00 | 0.03721494339525522254755885845 | 0.4 | -0.3627850566047447774524411416
100 | 2027-01-01T17:45:55+00:00 | 0.002717644103387297971616872144 | 0.4 | -0.3972823558966127020283831279
1000 | 2027-01-01T17:45:55+00:00 | 0.02727986089404416653115625571 | 0.4 | -0.3727201391059558334688437443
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
base-market-discovery-v02/100/eth_only/STRICT/HODL | 94.82424747331475024751916462 | -5.17575252668524975248083538 | 0.06160766474411840894236713562
base-market-discovery-v02/100/balanced/STRICT/HODL | 97.41487378267939352639603060 | -2.58512621732060647360396940 | 0.06329080425112630502091320975
base-market-discovery-v02/100/cash/STRICT/HODL | 100.0055000920440368052728966 | 0.0055000920440368052728966 | 0.06497394375813420109945928389
base-market-discovery-v02/1000/eth_only/STRICT/HODL | 948.2424747331475024751916462 | -51.7575252668524975248083538 | 0.6160766474411840894236713562
base-market-discovery-v02/1000/balanced/STRICT/HODL | 974.1487378267939352639603060 | -25.8512621732060647360396940 | 0.6329080425112630502091320975
base-market-discovery-v02/1000/cash/STRICT/HODL | 1000.055000920440368052728966 | 0.055000920440368052728966 | 0.6497394375813420109945928389
## Проверить дальше
Проверить семантику временных меток и распределение наград конкретного gauge. Сравнить интервалы через compare-cadence. Интервалы 5/15 мин не восстанавливаются.