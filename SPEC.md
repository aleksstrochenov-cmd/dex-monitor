# Техническое задание: DEX Liquidity Incentives Paper Bot

**Версия:** 1.0 · **Язык проекта:** Python · **Среда:** GitHub Actions + локальный CLI  
**Режим:** только сбор данных, исследование и виртуальная торговля (paper trading)  
**Длительность первого эксперимента:** 14 календарных дней  
**Начальные виртуальные капиталы:** $100 и $1 000, раздельные портфели  
**Стартовая сеть:** Base (EVM chain ID `8453`)

> Это задание на реализацию исследовательского бота, а не готовый торговый бот. Никаких реальных денег, приватных ключей, подключений кошелька, отправки транзакций или внешних торговых сигналов. Слово «вход» везде ниже означает исключительно запись в виртуальном портфеле. Пороговые значения — гипотезы для тестирования, а не рекомендации инвестировать реальные деньги.

## 1. Цель и вопросы эксперимента

Построить автономный сканер DEX-пулов и программ дополнительных вознаграждений (Liquidity Incentives). Бот каждые 30 минут получает публичные данные, сохраняет все наблюдения, выявляет потенциальные возможности и ведёт виртуальную историю входов и выходов. Через 14 дней владелец должен открыть отчёт локально и понять:

1. Сколько **уникальных** интересных возможностей обнаружено, как часто они появлялись и сколько времени держались.
2. Сколько из них соответствовали заданным ограничениям по активам, протоколам, ликвидности, срокам и стоимости участия.
3. Какие возможности были пропущены при задержке обнаружения в 30 минут, 1 час, 2 часа или сутки (в пределах наблюдаемой истории).
4. Какая была бы валовая доходность от комиссий и дополнительных наград и какой мог бы быть чистый итоговый PnL после изменения стоимости активов, расходов и Impermanent Loss (IL).
5. Превышает ли виртуальная стратегия простое хранение уже имеющегося ETH/USDC; отдельно — хранение только ETH, если это первоначальный состав портфеля.
6. Имеет ли активная ротация смысл для $100 и $1 000, учитывая абсолютные расходы, и какие правила следует пересмотреть.
7. Какие данные отсутствуют для достоверной оценки и сколько сигналов осталось только на бумаге из-за невозможности точно смоделировать LP-позицию.

**Критический принцип:** не считать стакан обнаруженных высоких APR прибылью. Прибыль появляется только у определённой виртуальной позиции, которую можно было открыть, удерживать и закрыть при доступных на тот момент данных. Ни один результат не должен использовать будущие значения при принятии решения.

## 2. Scope: что входит и не входит в MVP

### Входит (P0)

- Base, только DEX LP, прежде всего WETH/USDC, USDC/USDT, WETH/cbETH, WETH/wstETH; остальные пары только после явного внесения адресов в конфигурацию.
- Обнаружение кампаний Merkl, фиксация reward tokens, срока программы и её правил; дополнительно данные по пулам DEX Screener, цены токенов, опциональная интеграция DeFiLlama.
- Постоянное хранилище snapshots и событий, включая отклонённые кандидаты, причины, данные о сбоях и пропущенных интервалах.
- 2 независимых размера капитала, фиксированные заранее сравнимые стратегии, детерминированная симуляция, ежедневная оценка NAV и локальный анализ.
- Запуск по расписанию и вручную через GitHub Actions. Отдельная ветка данных и возможность клонировать её локально.
- Автоматический Markdown-отчёт, CSV/JSONL, локальный HTML-отчёт по желанию; отсутствие Telegram, Discord, email, SMS или других внешних сигналов.

### Входит при наличии корректных данных (P1)

- Нативные награды Aero/Aerodrome, включая gauges/emissions, **только** после верификации официального источника и правил конкретной версии контракта; нельзя считать Merkl полным покрытием этих программ.
- Индексация ончейн-состояния Base через read-only RPC, данные ticks/active liquidity, реалистичная симуляция CLMM с фиксированным диапазоном.
- Vault-стратегии (например, Beefy) с историей цены доли/количества underlying; считать их отдельным типом инструмента, не добавлять повторно доход underlying-пула.
- Дополнительная сеть Arbitrum после первого эксперимента; Solana — отдельный адаптер, отдельная модель позиций и затрат. Не использовать EVM-формулы вслепую для DLMM.

### Не входит

Реальная торговля, подключение кошелька, операции approve/deposit/stake/claim/swap/bridge, приватные ключи, API с правом записи, автоподписание; платные сервисы по умолчанию, leverage, short, хеджирование, арбитраж/MEV, создание UI/SaaS, уведомления. Даже параметра `LIVE_TRADING=true` и заглушек, которые могут отправлять транзакции, в репозитории быть не должно.

## 3. Расписание и инфраструктура

### 3.1. GitHub Actions

Рекомендуемый график: `7,37 * * * *` (00:07, 00:37 и далее каждый час в UTC). Минимальный интервал GitHub Actions — 5 минут (`*/5 * * * *`). Не запускаться ровно в начале часа, когда нагрузка выше. Расписание GitHub может задерживаться или пропускать задания; это не realtime-сервис. Workflow должен находиться в default branch, работать на её последнем коммите. Добавить `workflow_dispatch` для ручного запуска.

| Интервал | Запусков в сутки | За 14 дней | За 30 дней |
|---|---:|---:|---:|
| 30 минут | 48 | 672 | 1 440 |
| 15 минут | 96 | 1 344 | 2 880 |
| 5 минут | 288 | 4 032 | 8 640 |

Начать с 30 минут. Перейти на 15/5 минут только если новые данные действительно обновляются чаще и эксперимент показывает упущенные доходные возможности. График источника может быть медленнее самого опроса.

Репозиторий рекомендовано сделать приватным: там будут выборки, пороги и выводы исследования. GitHub Free для приватных репозиториев включает ограниченный бюджет compute (на момент подготовки документа актуальная документация описывает $12/месяц, эквивалент ~2 000 минут стандартного Linux 2-core при $0,006/мин, до учёта других задач). Проверить свой тариф и лимиты; включённые стандартные runner-минуты публичных репозиториев бесплатны согласно условиям GitHub, но раскрывают результаты исследования. Не покупать тариф и не допускать платного перерасхода автоматически. Цель P0: обычный Ubuntu runner, не более 60–90 секунд на успешный цикл, hard timeout 5 минут; измерять фактическое потребление. Даже 30-минутный режим может исчерпать квоту при длинных задачах.

### 3.2. Постоянное хранилище (без сервера)

Runner эфемерен. Хранить состояние **не** в Actions Cache и не только в краткоживущих artifacts. В репозитории:

- `main` (или другой default branch) — код, конфигурация, тесты, workflow;
- `paper-data` — отдельная ветка, содержащая только данные эксперимента и отчёты. Создать её один раз по инструкции в README. Не хранить в ней исходный код.

Каждый запуск получает последний commit `paper-data`, выполняет обработку в отдельной рабочей копии (`git worktree` или второй checkout), пишет состояния атомарно во временный файл, валидирует и затем делает один commit и push. Временная база SQLite может применяться локально как индекс, но первичные данные — неизменяемые JSONL/CSV; SQLite должна быть восстанавливаема из них. Не переписывать историю (no force-push), не обновлять `main` из workflow.

`GITHUB_TOKEN` с `permissions: contents: write` только для job сохранения (или одного изолированного scheduled job MVP); проверить настройки репозитория и rulesets для записи именно в `paper-data`. Использовать `concurrency` с постоянной группой и `cancel-in-progress: false`; ручной запуск не должен конкурировать с cron. Учесть, что concurrency не является гарантией очереди всех запусков. При конфликте push — повторно загрузить состояние и пересчитать незакоммиченный batch по его неизменяемым наблюдениям или завершить с ошибкой. Не выполнять слепой rebase изменённого состояния.

Если выбранный API запрещает долговременное сохранение/распространение сырых ответов, соблюдать условия: сохранять разрешённые нормализованные поля, хеш и метаданные; не копировать защищённые данные. Плановый объём: JSONL по дням, сжатые raw при разрешении; не более 100–300 отслеживаемых пулов на старте, без бинарной базы в каждом commit. Размеры файлов/репозитория измерять; архивировать разрешённые исторические наборы по окончании эксперимента. Не удалять данные до экспорта.

### 3.3. Пример workflow (каркас для реализации)

```yaml
name: DEX paper monitor
on:
  schedule:
    - cron: '7,37 * * * *'
  workflow_dispatch:
permissions:
  contents: write
concurrency:
  group: dex-paper-data
  cancel-in-progress: false
jobs:
  observe:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - run: pip install -r requirements.txt
      - name: Load persistent experiment state
        run: bash scripts/load_data_branch.sh
      - name: Collect and paper-trade (read-only)
        env:
          PAPER_ONLY: 'true'
          LLAMA_API_KEY: ${{ secrets.LLAMA_API_KEY }}
          BASE_RPC_URL: ${{ secrets.BASE_RPC_URL }}
        run: python -m dexbot run --config config.yaml --data-dir .paper-data
      - name: Publish only validated data branch changes
        run: bash scripts/save_data_branch.sh
```

Это не готовый YAML-файл для копирования без реализации скриптов. Скрипты, CLI, зависимости, начальная ветка и реальные GitHub permissions должны быть реализованы вместе с проектом. Перед публикацией закрепить проверенные версии сторонних actions по полному commit SHA и задокументировать обновление; `@v4`/`@v5` показаны только для читаемости каркаса. API-ключи необязательны; отсутствие ключа не является критической ошибкой всего цикла. Не выводить секреты, заголовки авторизации или URL с ключами в logs/данные.

## 4. Источники данных и их ответственность

| Источник | Обязательность | Назначение | Документация |
|---|---|---|---|
| Merkl REST API | P0 | Поиск opportunities/campaigns, eligibility, rewards, APR/TVL, сроки | [Developer portal](https://app.merkl.fr/developers), [API reference](https://api.merkl.xyz/docs) |
| DEX Screener | P0 | Проверка конкретного пула, цены, торговые объёмы, ликвидность | [API reference](https://docs.dexscreener.com/api/reference) |
| DeFiLlama Coins | P0 (при доступности) | Независимые цены underlying и reward tokens | [API docs](https://api-docs.defillama.com/) |
| DeFiLlama Yields | Опционально | Сравнение заявленной доходности, разделение base/reward, пулы вне Merkl | [API docs](https://api-docs.defillama.com/) |
| Официальные API/контракты DEX | P1 | Нативные incentives, комиссии, конкретные LP-правила и активная ликвидность | [Aero](https://aero.xyz/), [Aerodrome](https://aerodrome.finance/) |
| Base RPC / explorer | P1 | Подтверждение адресов и состояния, точные CLMM-данные | [Base docs](https://docs.base.org/), [BaseScan](https://basescan.org/) |
| Beefy / vault API | P1 | Данные о долях, underlying, комиссии и auto-compounding | [Beefy docs](https://docs.beefy.finance/) |

### 4.1. Merkl (основной бесплатный источник)

- `GET https://api.merkl.xyz/v4/opportunities` — пагинация и фильтр сети Base.
- `GET https://api.merkl.xyz/v4/opportunities/{id}` — подробности кампаний кандидата.
- `GET https://api.merkl.xyz/v4/campaigns` — отдельные программы наград.
- `GET /v4/chains`, `/v4/protocols`, `/v4/tokens` — справочники.

В актуальном developer portal указано, что read endpoints `/v4` не требуют API key. Перед реализацией проверить OpenAPI, параметры фильтров/пагинации, максимальные размеры страницы, реальные поля APR, TVL, statuses, даты start/end и token addresses. Документация различных версий может расходиться в индексации страниц: протестировать с фактическим ответом, не предполагать 0/1 вслепую, контролировать дубли и отсутствие пропущенных страниц. Нельзя считать, что все opportunities являются DEX LP; явно фильтровать тип продукта, и исключать lending, borrowing, points и несвязанные программы. Если истёкшая кампания исчезла из списка, сохранить её последнюю запись; статус подтверждать отдельно, не считать `missing` автоматически `ended`.

Обрабатывать по campaign ID: один opportunity может содержать несколько кампаний; их eligibility и награды могут отличаться. Никаких пользовательских адресов/балансов. Проверить документы specific campaign rules (учитывается ли in-range liquidity, объём, доля токенов, fees, multiplier, требования к stake или whitelist). Правила не удалось понять — статус `WATCH_ONLY`.

### 4.2. DEX Screener

`GET https://api.dexscreener.com/latest/dex/pairs/base/{pairId}` — запросы по адресу пула; `GET https://api.dexscreener.com/tokens/v1/base/{tokenAddresses}` — токены (группы до 30 согласно документации). Поля: `pairAddress`, `dexId`, base/quote token addresses, `priceUsd`, `priceNative`, `liquidity.usd`, `volume.h24`, короткие интервалы цены/volume, `pairCreatedAt`, если доступны. Документированный лимит для этих запросов — 300 rpm; внутренний лимит MVP ниже, например 30 rpm и не более 3 одновременных запросов. Не считать общий USD liquidity активной/eligible liquidity. Не выводить fee APR как установленный факт из volume, если не подтверждён размер комиссии и её распределение. DEX Screener не источник расписания reward campaign.

### 4.3. DeFiLlama

Документация (проверена при подготовке ТЗ) сообщает о deprecated бесплатных `/pools` и `/chart/{pool}`; поэтому MVP не должен от них зависеть. При наличии доступной квоты разрешить адаптер legacy `https://yields.llama.fi/pools` только после успешной проверки доступности, а при наличии добровольно предоставленного ключа — документированный `https://pro-api.llama.fi/yields/v1/pools` и исторический endpoint `/yields/v1/chart/{pool}`. Не скрейпить платные графики, не пытаться обходить авторизацию. Включение платного режима только явным действием владельца.

Цена: использовать документированный Coins API (уточнить текущий публичный base URL и доступность на момент реализации). Ключ токена — сеть + contract address; не тикер. Если цены нет, не подставлять $1 для неточного stablecoin или неизвестного reward token. Для ETH и WETH учитывать нормальную конверсию 1:1 и проверять chain/wrapped token identity. Проверять свежесть цены и расхождение независимых источников. Исторический датасет при необходимости сохранять отдельно от forward-test; never overwrite решения, принятые раньше.

### 4.4. Coverage и сбои

Список источников не равен всему рынку. Merkl не покрывает все gauge/emission системы; при отсутствии adapter нативных rewards бот не вправе объявлять «на Base не осталось выгодных пулов». Отчёт обязан показывать coverage по сетям, протоколам, типам AMM, доступным и неполным источникам. Если обязательный источник недоступен — сохранять `source_error` и цикл наблюдения, не открывать новые позиции по устаревшим значениям. Опциональный сбой не должен обрушать остальные адаптеры.

## 5. Модель данных и хранение

Единая идентичность пула: `(chain_id, protocol_slug, pool_address, pool_kind)`; для vault — отдельный `vault_address`. Не объединять разные fee tiers, tick spacing, сети или адреса по названию пары. Множество кампаний привязывать к пулу проверенной связью; неподтверждённое сопоставление → `WATCH_ONLY`.

Все timestamps в UTC ISO-8601, значения USD/количества — Decimal либо целочисленная минимальная единица; округлять только в отчёте. Хранить `schema_version`, `run_id`, `config_hash`, `strategy_version` и исходный `source_id`. Нормализация должна быть воспроизводимой. Для EVM адресов — каноническое сравнение, хранение checksum при выводе.

### Обязательные типы записей

| Таблица / файл | Основные поля |
|---|---|
| `runs` | experiment_id, run_id, slot_id, planned_at, started_at, completed_at, lateness_s, source_status, git_sha, config_hash, counts |
| `pool_snapshots` | observed_at, source_updated_at, pool_id, chain_id, tokens, pool_kind, fee_tier, tick_spacing, total_tvl_usd, eligible_tvl_usd/null, liquidity, volume_24h, price, price_source, base_rate, reward_rate, rate_kind, quality_flags |
| `campaign_snapshots` | observed_at, campaign_id, opportunity_id, pool_id, start/end, reward_token_address, tokens_per_second/null, reward_usd_per_day/null, remaining_budget/null, eligible_tvl/null, rule_type, eligibility_verified, status, source_event_id |
| `price_snapshots` | observed_at, source_at, token_id, price_usd, source, confidence |
| `signals` | signal_id, observed_at, pool_id, campaign_ids, signal_type, feature_values, decision, reject_reasons, candidate_rank, predicted_gross, predicted_cost, predicted_net, forecast_horizon, data_quality, config_hash |
| `opportunity_episodes` | episode_id, pool/campaign, first_seen, last_seen, last_valid, reason_start/end, time_above_threshold, gaps, censored flags |
| `paper_orders` | portfolio_id, order_id, signal_id, submitted_at, earliest_fill_at, type, status, amount, reject_reason, model_kind, slippage/fees/gas assumptions |
| `paper_trades` | trade_id, order_id, fill_time, virtual token inputs/outputs, USD value, modeled costs, price snapshot IDs, confidence, position_id |
| `positions` | portfolio_id, position_id, pool_id, state, entry time, entry token amounts, range/liq if CLMM, accrued rewards token units, claimability, last_mark time, NAV, cost basis for experiment |
| `portfolio_marks` | ts, portfolio_id, wallet balances, position values, claimable/unclaimable rewards, costs, simulated_equity, benchmark_equity, pnl_usd, alpha_usd, data_quality |
| `errors` | run_id, source, endpoint_name, http_status, retry_count, sanitized_message |

Дополнительно: хранить `raw/` исходные ответы (только если дозволено), или разрешённое нормализованное представление с sha256, `data_quality` и временем получения. Ни один snapshot не должен быть сочинён или подставлен задним числом при пропуске запуска. Поля unknown → `null`, не `0`.

### Структура ветки данных

```text
paper-data/
  manifest.json                 # schema version, start/end, experiment ID, config hash
  config_snapshot.yaml           # immutable experiment params (без secrets)
  runs/2026-12-30.jsonl          # потребители используют даты UTC, пример
  snapshots/pools/YYYY-MM-DD.jsonl
  snapshots/campaigns/YYYY-MM-DD.jsonl
  snapshots/prices/YYYY-MM-DD.jsonl
  signals/YYYY-MM-DD.jsonl
  episodes/YYYY-MM-DD.jsonl
  paper/orders/YYYY-MM-DD.jsonl
  paper/trades/YYYY-MM-DD.jsonl
  paper/marks/YYYY-MM-DD.jsonl
  paper/state.json               # atomically derived next-run state
  errors/YYYY-MM-DD.jsonl
  reports/latest.md
  reports/summary.json
  reports/equity.csv
  reports/opportunities.csv
```

Дедупликация: scheduled `slot_id` — UTC временной слот; manual run имеет отдельный run ID, но не может повторно исполнить решение для одного и того же торгового слота. Использовать фактический `observed_at` и владельца `slot_id` для delayed runs; не backdate. Одно событие исполнения ≤ один раз на `(portfolio_id, order_id)`; signal_id детерминирован от `(experiment_id, pool_id, campaign_id, signal_type, slot/episode, strategy_version)`. Не считать повторяющийся `HIGH_APR` новым событием каждые 30 минут; хранить snapshot в любом случае, сигнал — при пересечении условия или новой кампании.

## 6. Конфигурация эксперимента

Значения ниже — дефолты для исследований, а не утверждение, что пул безопасен или выгоден. Конфиг фиксируется при старте эксперимента. Любая правка влияет только на новый `strategy_version` или новый experiment; replay старой версии пользуется исходным конфигом. Пары и протоколы подтверждать **по адресам и конкретным deployment**, а не по ticker или названию.

```yaml
experiment:
  id: base-incentives-14d-v1
  duration_days: 14
  poll_minutes: 30
  time_zone: UTC
  paper_only: true
  max_gap_minutes: 90
  after_end: freeze_and_report
universe:
  chain_ids: [8453]
  allowed_pair_symbols: [WETH-USDC, USDC-USDT, WETH-cbETH, WETH-wstETH]
  # Список approve deployments/адресов заполняется после проверок источников.
  allowed_tokens: []
  allowed_deployments: []
  max_pools: 200
  enable_discovery_outside_allowlist: true  # WATCH_ONLY; не допускать virtual fill
sources:
  merkl: {enabled: true}
  dexscreener: {enabled: true}
  llama_coins: {enabled: true}
  llama_yields: {enabled: false}
  native_dex_rewards: {enabled: false}
  base_rpc: {enabled: false}
filters:
  min_tvl_usd: 100000
  watch_tvl_usd: 20000
  min_reward_apr_pct: 20
  min_total_apr_pct: 30
  min_remaining_campaign_days: 7
  min_confirmations: 2
  max_snapshot_age_minutes: 90
  stablecoin_max_deviation_pct: 0.5
  allow_unknown_campaign_rules: false
  require_validated_contracts_for_fill: true
forecast:
  horizon_hours: 168
  reward_price_haircut_pct: 20
  eligible_tvl_growth_pct: 50
  fee_rate_haircut_pct: 30
  min_extra_profit_usd: 0.50
  min_extra_profit_pct_of_capital: 0.5
  min_net_margin_pct_of_capital: 0.25
execution_model:
  execution_delay_slots: 1
  min_hold_hours: 24
  max_position_fraction: 0.90
  max_positions_per_portfolio: 1
  gas_reserve_fraction: 0.05
  max_cost_fraction_of_expected_gross: 0.25
  base_gas_usd_per_action_assumption: 0.10
  swap_fee_bps_assumption: 5
  slippage_bps_assumption: 10
  reward_conversion_interval_hours: 24
  allow_clmm_proxy_fills: false
  allow_paper_only_proxy_portfolio: true
portfolio_scenarios:
  capital_usd: [100, 1000]
  initial_allocations:
    - {id: eth_only, eth_pct: 100, usdc_pct: 0}
    - {id: balanced, eth_pct: 50, usdc_pct: 50}
    - {id: cash, eth_pct: 0, usdc_pct: 100}
```

Пустой allowlist — намеренно fail-closed. Реализация должна содержать проверенный список адресов токенов/разрешённых протоколов **или** понятный шаг его заполнения владельцем (адреса из официальной документации и on-chain проверки). До этого сканер всё равно наблюдает и сохраняет предварительные сигналы; строгий портфель не открывает позиции. Не использовать случайно найденный адрес. `max_position_fraction` применить после выделения резерва/всех обязательных расходов; нельзя виртуально тратить ETH, необходимый для газа. В сценарии `cash` конвертация небольшой части USDC в ETH учитывается как операция. Размеры и стартовые доли можно менять, но использовать одинаковые начальные активы для стратегии и её HODL-бенчмарка. Номинальный $100/$1 000 пересчитывать в token units один раз по ценам первого валидного snapshot, а не пересоздавать баланс каждый цикл.

## 7. Алгоритм принятия решения (без реального исполнения)

### 7.1. Один scheduled цикл

1. Загрузить config, manifest, последнее валидное состояние, проверить `PAPER_ONLY=true`; эксперимент завершён → сохранять финальный отчёт без новых виртуальных действий.
2. Получить актуальный список Merkl opportunities и campaigns в Base, затем данные пула и prices. Сохранить время каждого source response и признаки полноты. Для ранее замеченных кандидатов продолжать tracking, даже если они ниже порога.
3. Сохранить первичные наблюдения и нормализованные snapshots; связать campaigns с pools; изменить статусы `ACTIVE`, `ENDING`, `ENDED`, `MISSING`, `UNKNOWN` только по подтверждённым данным.
4. Обновить открытые виртуальные позиции за фактически наблюдавшийся интервал (см. раздел 9), mark-to-market, исполнить только заказы, созданные в предыдущих циклах и прошедшие повторную валидацию.
5. Для каждого кандидата рассчитать eligibility, прогноз, риски, оценку пригодности; записать как принятые, так и отклонённые сигналы. Отсутствие свежих данных запрещает новое решение.
6. Применить независимые правила стратегий к каждому портфелю. При необходимости создать `PENDING_OPEN`, `PENDING_CLOSE`, `PENDING_SWITCH`; никогда не исполнить их по той же цене/снимку, по которому найден сигнал.
7. Пересчитать portfolio marks и отчёты, сохранить diff данных, commit+push. Если commit не состоялся, цикл не считается зафиксированным; при следующем запуске продолжить с последнего валидного состояния и записать gap.

### 7.2. Обязательные фильтры (до ранжирования)

| Проверка | Решение при непрохождении |
|---|---|
| Разрешённая сеть, известные адреса underlying, однозначный pool ID | Watch-only / reject |
| Проверенный deployment/тип AMM, отсутствие известного критического инцидента | Reject; неизвестность не означает безопасность |
| Обе цены пригодны для mark-to-market; у reward token есть рынок и проверяемая котировка | Reject fill |
| TVL ≥ $100k для strict, ≥ $20k только наблюдение | Watch-only для меньшего размера |
| Известны условия eligibility, staking, lockup, minimum deposit, claim cycle и expiry | Watch-only при неизвестных правилах |
| Награды ещё активны и достаточно времени для окупаемости | Reject fill |
| Можно оценить размер фактически eligible позиции, диапазоны и стоимость выхода | Watch-only; отдельный proxy-эксперимент |
| Нет аномалии/депега/несогласованности источников; данные свежие | Block new fills; exit signal при опасной информации |

TVL, audit, возраст протокола — фильтры, а не гарантия безопасности. Не выдавать автоматический score за вероятность потерь. Суммы reward tokens и liquidity exit проверять на реальную возможность обмена, даже если в симуляции нет транзакций. Для stablecoins не использовать пулы непроверенных обёрток с одинаковым тикером. Если пулы не проходят фильтры — `NO_TRADE` является корректным результатом.

### 7.3. Сигналы, которые только записываются

- `NEW_CAMPAIGN`: новая ранее невиданная campaign identity; отдельно начало и анонс, не путать.
- `REWARD_INCREASE`: абсолютный рост reward rate/budget или APR выше настроенного порога; сохранять причину наблюдаемой динамики, а не уверенно приписывать её бюджетам без данных.
- `HIGH_REWARD_APR`: reward APR пересёк 20% (или другое значение конфигурации), общий APR ≥30% при совместимости источников дохода.
- `TVL_DROP` / `TVL_INFLOW`: изменение eligible TVL (если доступно) либо total TVL с явной пометкой; например ±30% за 24 часа после проверки качества.
- `REWARD_PRICE_CHANGE`: изменение цены награды; `STALE_SOURCE`, `UNKNOWN_RULES`, `LOW_LIQUIDITY`.
- `CAMPAIGN_ENDING` за 48 часов, `CAMPAIGN_ENDED` по наблюдаемому статусу/расписанию.
- `ENTER_CANDIDATE`, `EXIT_CANDIDATE`, `ROTATE_CANDIDATE`, `NO_TRADE` с объяснением.
- `OUT_OF_RANGE`, `DEPEG_ALERT`, `RISK_GATE_FAILED` — только локальные записи, не push-сигналы.

Для `NEW_CAMPAIGN` сохранять точное `first_seen_at`. Для непрерывного высокого APR вести один episode связанный с campaign/pool; закрывать при пересечении порога вниз или окончании кампании, при сбое отметить неизвестный интервал. Не считать исчезнувший/незавершённый episode закончившимся без данных (right-censored); среднюю длительность не искажать.

### 7.4. Прогноз чистой выгоды и рейтинг

Для каждого кандидата сравнивать **одинаковый** горизонт `H = min(7 суток, известный оставшийся срок кампании, конец эксперимента)` со стоимостью сохранения текущей позиции/бенчмарка. Не переносить текущий APR на год. Прогноз можно сделать простыми заданными поправками вместо ML.

Если reward budget распределяется пропорционально eligible liquidity, при известном бюджете `B` в USD/сутки, капитале `C` и ликвидности конкурентов `T`:

```text
reward_daily_usd = B * C / (T + C)
```

Учёт собственного капитала обязателен. На этапе прогноза применять сценарии роста `T` (например +50%) и снижения цены reward token (-20%); реальная формула для кампаний с weighted liquidity/fees или multipliers может быть нелинейной — использовать только подтверждённые правила. Для CLMM `T` не является всем TVL, нужно активное/eligible liquidity соответствующего диапазона. Если известен только отображаемый агрегатором APR — это proxy, не доказанная награда. Не применять разбавление к уже учтённому фактическому reward rate повторно.

```text
expected_gross_usd = forecast_rewards_usd + compatible_fee_income_usd
expected_cost_usd = entry_cost + exit_cost + claim_and_sell_cost + estimated_rebalances
expected_excess_usd = expected_net_candidate - expected_net_stay_or_benchmark
```

В `expected_net_candidate` учитывать **относительно соответствующего бенчмарка** предполагаемые IL/изменения inventory и расходы; не вычитать IL второй раз, если конечная стоимость inventory уже смоделирована. Использовать low/base/high scenarios для экономических факторов (например снижение reward price 0/20/50%, рост eligible TVL 0/50/150%, диапазон цены). Не присваивать выдуманное математическое ожидание риска взлома. Риск взлома, зависимость от ключей/bridge, неизвестные контракты — отдельные флаги, hard gates, stress loss сценарии.

Правило входа strict baseline: минимум 2 последовательных пригодных snapshots, требуемые reward/total rate и срок, сумма затрат ≤25% прогнозируемого gross, прогноз excess ≥ max($0.50, 0.5% капитала), после conservative stress остаётся заданный дополнительный запас; если недостаточно данных — отказ. Эту проверку выполнять для **каждого капитала отдельно**. Ранжировать по `expected_excess_usd / H_hours` и показать абсолютную сумму; единый горизонт и одинаковый бенчмарк необходимы. Tie-break: качество данных, более известный риск-профиль (заранее заданные tiers), больший подтверждённый net, затем pool_id лексикографически.

Правило выхода: достоверное окончание наград; нарушение hard gate; подтверждённая деградация чистого ожидаемого дохода 2 раза подряд; позиция вне диапазона (для CLMM только если задано правило); или конец эксперимента. При опасной информации min hold не мешает виртуальному выходу. При недоступной цене не рисовать идеальное закрытие, записать `UNPRICED_EXIT_PENDING` и попытаться оценить при следующей свежей котировке. Ротация только если дополнительная прибыль за равный горизонт покрывает весь switching cost и margin; min hold 24 часа; не переключать за каждый всплеск APR. Для CLMM-rebalance это отдельная операция, с новым диапазоном, расходами и состоянием, а не бесплатное обновление позиции.

## 8. Виртуальные стратегии и бенчмарки

Каждый сценарий капитала и initial allocation имеет независимый виртуальный wallet. Нельзя распределять одни и те же $100 между несколькими стратегиями как один реальный капитал. Сравнение — одинаковые начальные средства, цены, временной период и правила расходов. Начальный момент — первый валидный snapshot, который содержит все цены **до** выбора кандидата.

| ID | Назначение | Правило |
|---|---|---|
| `HODL` | Базовый benchmark | Хранить исходные token units (ETH, USDC) неизменно. Если пользователь уже владеет ETH, цена первоначальной реальной покупки не входит в текущий экономический тест. |
| `HODL_MATCHED_LP` | Диагностика конкретной позиции | Для каждого виртуального входа держать те же количества underlying, которые фактически внесены в LP, и сравнить стоимость на выходе. Не является заменой портфельному benchmark. |
| `CASH_USDC` | Сравнение с долларом | Отдельный стартовый cash-сценарий; не считать USDC абсолютно безрисковым. Если нужно сравнение с ETH-only, отметить разную экспозицию, не называть cash alpha. |
| `PASSIVE_LP` | Контроль против ротации | На первом пригодном сигнале выбрать 1 пул по тем же hard gates, вести до естественного выхода/конца эксперимента; возвращаться в исходные активы по указанным правилам. |
| `TOP_RATE` | Наивная контрольная стратегия | Среди пригодных кандидатов выбирать максимальный совместимый APR; тот же delay, минимальный hold, расходы и реальные ограничения. Не выбирает непригодные пулы. |
| `NET_ROTATION` | Основной строгий paper-test | Фильтры и forward net model из раздела 7, реальные token units, подтверждённая модель позиции. |
| `INCENTIVE_PROXY` | Отдельная исследовательская верхняя/условная оценка | Может моделировать earnings по pool-level APR при отсутствии точной модели активного диапазона; вывод только `indicative`, не включать в strict PnL и не смешивать с фактическим результатом. |

Для стартового ETH-only сценария любое получение USDC для пары ETH/USDC — отдельный виртуальный swap с действующей котировкой, fee/slippage. При выходе можно возвращать все доступные средства в исходный ETH либо сохранять полученный inventory — выбрать одно правило до начала (по умолчанию возвращать целевую первоначальную структуру с затратами). Нельзя бесплатно менять ETH на USDC и обратно. Для сравнения итогов в ETH использовать `NAV_usd / текущую цену ETH`, а не добавлять рост ETH к доходу от наград.

Статусы ордера: `PENDING`, `FILLED`, `REJECTED`, `EXPIRED`, `CANCELLED`. Сигнал в момент t → самое раннее исполнение на первом свежем snapshot начиная со следующего scheduled slot; используется котировка этого момента, а не цена сигнала. Никакого знания будущих ставок/volumes. Если следующий доступный снимок слишком поздний, `EXPIRED` и новый сигнал; не подменять исполнения сигналами. Порядок при ротации: закрыть старую позицию, учесть фактический доступный виртуальный inventory и расходы, затем сформировать новый вход только при повторной проверке. После исполнения position_id и все затраты неизменны; изменения — новыми событиями.

## 9. Математика paper PnL (важнейшая часть)

### 9.1. APR ≠ APY и доходность позиции ≠ доходность всего пула

Хранить исходное значение, `unit=percent`, `rate_kind=APR|APY|UNKNOWN`, период оценки (24h/7d/...); нормализовать долю (`pct / 100`). Не складывать автоматически fee rate и reward rate. Некоторые DEX платят стейкнутым LP награды вместо сборов, остальным — комиссии; некоторые vault уже включают реинвестирование и торговую доходность. При неизвестной совместимости консервативный режим использует только подтверждённый компонент; если невозможно установить его применимость к позиции — WATCH_ONLY. Непередаваемые points/airdrop и заблокированные rewards в базовом cash PnL = 0 до подтверждения ликвидности и права получения; хранить отдельно.

Для временного интервала `dt_seconds` и нормализованных ставок:

```text
apr_period = apr_fraction * dt_seconds / (365 * 86400)
apy_period = (1 + apy_fraction) ** (dt_seconds/(365*86400)) - 1
```

Пример: $100, APR 200%, 30 минут — валовой доход около $0.0114, а не $2. APY 200% при равномерном эквивалентном начислении даёт около $0.00627 за 30 минут. Оба расчёта — только условный rate proxy, а не полученная on-chain награда. APY предполагает капитализацию: нельзя дополнительно капитализировать начисление, если underlying share price уже отражает его. Если ставка `UNKNOWN`, не начислять её в strict; вести несколько явно подписанных sensitivity вариантов, но не угадывать вид ставки.

Фактические начисления предпочтительно считать в единицах reward token из подтверждённой rate/eligible share: `reward_units = reward_tokens_per_second * position_eligible_share * dt`; затем оценивать по фактической цене `price_at_mark`, а виртуальную продажу — по следующей доступной котировке с расходами. Применять интервал начальным rate, известным **в момент начала**; данные, появившиеся позже, использовать только для mark/validation, либо при наличии точного event timestamp для ретроспективного начисления с provenance. Не экстраполировать stale snapshot на несколько пропущенных часов. За потерянные интервалы выставлять data gap и консервативно 0 **подтверждённых** rewards в strict до восстановления on-chain фактов; возможный диапазон указать отдельно. Не начислять rewards после known campaign end (обрезать границы интервала) или при невалидной eligibility.

### 9.2. Классический constant-product LP (strict при достоверных входных данных)

Для full-range 50/50 x*y=k, без учёта комиссий в резерве, при изменении относительной цены `r = P_exit / P_entry`:

```text
LP_value = initial_position_value * sqrt(r) * (quote_usd_exit/quote_usd_entry)
HODL_matched_value = initial_position_value * (1+r)/2 * (quote_usd_exit/quote_usd_entry)
IL_pct_relative_to_HODL = 2*sqrt(r)/(1+r) - 1
```

Формула применима только к сбалансированному full-range constant-product пулу; не применять к stableswap, CLMM, DLMM и vault. Предпочтительнее отслеживать реальные доли reserves и LP share, если они доступны. Если fee growth уже входит в LP value через reserves, **не добавлять fee доход ещё раз**. Для stable AMM требуется собственная модель или quote/share price; стейблкоины не считаются автоматически равными $1, особенно при депеге.

### 9.3. CLMM — отдельный класс риска и точности

Без position-level информации средний APY пула нельзя считать реальным доходом нашей позиции, поскольку диапазоны и active liquidity отличаются. P0 должен сохранять такие сигналы, прогнозировать **proxy yield отдельно**, но строгий виртуальный fill только при наличии корректной модели:

- Вход: определить token0/token1, price `P` в единицах token1/token0, fee, tick spacing; диапазон `P_low/P_high` выбирается заранее из стратегии (например ±10% от `P_entry`, округление к валидным ticks) и не подгоняется по будущим графикам. Рассчитать нужный состав и `L` из виртуальных входных количеств, включая конвертации. Хранить фактический диапазон и `L`.
- В фиксированной позиции, после приведения token decimals и цены к одной системе, при `P_low < P < P_high`: `x = L*(1/sqrt(P) - 1/sqrt(P_high))`, `y = L*(sqrt(P) - sqrt(P_low))`. Ниже диапазона `x = L*(1/sqrt(P_low) - 1/sqrt(P_high)), y=0`; выше диапазона `x=0, y=L*(sqrt(P_high)-sqrt(P_low))`. Рыночная стоимость — `x*price0 + y*price1`. Проверить ориентацию пары, decimals и совпадение с эталонной математикой протокола.
- Point-in-time price каждые 30 минут не доказывает, что цена весь промежуток была внутри диапазона. Нужны swap/tick/feeGrowth observations либо явно консервативные границы: если внутри не подтверждено, начисляемые комиссии/rewards не считать точной величиной. CLMM strict нельзя строить на одном total TVL. При неизвестном fee-growth/eligible active liquidity расходовать `WATCH_ONLY` или `PROXY`; не объявлять pool-wide APR точным.
- Закрепить политику: первая CLMM стратегия не ребалансирует диапазон автоматически, вне диапазона начисление только по подтверждённым правилам; выход/ребаланс моделировать как отдельные операции. Сторонняя программа может платить вне диапазона или по trading fees — не предполагать без правил кампании.
- Vault-стратегии: когда известен price/share в underlying, `shares * share_value` учитывает auto-compounding; не суммировать рекламный APY поверх share price. Зафиксировать, каким underlying измеряется доля, и её USD mark. Если history только агрегированный APY, оставить proxy.

### 9.4. Расходы

Каждый fill имеет breakdown: virtual swap fee/bps, slippage/bps, gas units и цена ETH (либо конфигурируемый фиксированный USD cost), deposit/stake/withdraw/unstake/claim/reward sale, возможное изменение диапазона. Если на реальном протоколе нет некоторого шага, плата за него отсутствует; если требуется, считать его явно. Bridge запрещён в MVP. Не складывать цену газа в состав LP. Вывод/получение награды с блокировкой учитывается по фактическим известным ограничениям; недоступные к продаже награды не считать реализованными.

Параметры $0.10 gas/action, 5 bps swap и 10 bps slippage — **допущения**, не измеренные комиссии. Если доступен read-only quote/estimateGas без подписи, сохранять его timestamp, диапазон и источник; ограничения ненадёжного RPC учитывать. Проводить sensitivity на $0.05/$0.25/$1.00 за действие и неблагоприятное проскальзывание. Минимальный размер позиции должен покрывать резерв и будущий выход; никакого отрицательного wallet balance. Если стоимость claim+sell > reward amount, deferred до следующего разрешённого срока или моделировать невозможность продажи. Отдельно показывать realized/simulated realizable и unrealized rewards.

### 9.5. Итоговый портфель и правильный бенчмарк

```text
portfolio_NAV(t) = sum(wallet_token_units * token_prices)
                 + sum(position_underlying_units * token_prices)
                 + value(realizable unclaimed rewards not already in position)

net_PnL(t)   = portfolio_NAV(t) - starting_NAV
HODL_NAV(t)  = sum(initial_token_units * token_prices(t))
excess_PnL(t)= portfolio_NAV(t) - HODL_NAV(t)
return_pct   = net_PnL / starting_NAV * 100
alpha_pct    = excess_PnL / starting_NAV * 100
eth_equiv    = portfolio_NAV / ETH_price(t)
```

Расходы уже списываются в token balances; не вычитать их второй раз из NAV. Rewards, попавшие в wallet или реинвестированные в shares, больше не числятся unclaimed. Cost basis — стартовая рыночная стоимость эксперимента и виртуальные сделки, не реальная историческая цена покупки ETH владельцем. Если конечный ETH вырос/упал, это видно и в HODL. `LP vs matched HODL` измеряет IL конкретной позиции; `portfolio vs initial HODL` дополнительно отражает изменение экспозиции после swap и ротации. LVR не суммировать с IL как независимые фактические потери без отдельной, согласованной методологии сравнения. Все расчёты до налогов; при отсутствии цены NAV становится `unpriced/partial`, а не нулём. Опционально показывать NAV в ETH.

Проверочные примеры для unit tests:

- C=$1 000 50/50, ETH +20%, USDC=$1: matched HODL=$1 100; LP до дохода=$1 095.445115; IL в USD=$4.554885; при наградах $50 и расходах $1: strategy NAV=$1 144.445115, excess=$44.445115.
- C=$100, APR 20%, 7 дней: gross≈$0.38356; стоимость входа+выхода $0.50 → экономически невыгодно даже без IL.
- Капитал $100 входит в пропорциональную программу конкурентов с eligible TVL $9 900 и бюджетом $50/сутки: доля 1%, $0.50/сутки до изменения цены/участников. $1 000 в том же пуле имеет долю 1 000/10 900, не ровно 10× дохода.

## 10. Независимость симуляции и контроль biases

- **No look-ahead:** selection использует только snapshots с `observed_at ≤ decision_at`, `available_at` и `source_updated_at`; исполнение на отдельном более позднем событии. Нельзя использовать итоговый 14-дневный mean APY для выбора в день 1.
- **No survivorship bias:** сохранять все обнаруженные пулы и завершённые/пропавшие кампании, отказы, stale records, неуспешные виртуальные исполнения. Лишь действующие сегодня пулы не являются всей историей.
- **No hindsight tuning:** baseline и пороги freeze; дополнительные пороги после исследования — новые версии/периоды. Не оптимизировать на одних 14 днях и не объявлять найденные лучшие параметры доказанными. Для сравнения 30/60/120/1440 мин replay по подмножествам наблюдений с единым правилом start/end, а 5/15 мин невозможно достоверно восстановить из 30-минутных данных: такие интервалы потребуют нового сбора.
- **No phantom data/returns:** пропуски времени, неизвестные поля, coverage и диапазоны неопределённости отражать в отчёте. Не создавать «прибыльных виртуальных входов» по недействующим наградам или неизвестным контрактам. `PROXY` и `STRICT` разделены физически/логически; в equity кривой `STRICT` нельзя использовать proxy fills.
- **Reproducibility:** replay по журналу снимков без сети создает те же сигналы, trades, NAV и отчёт при неизменном config/code. Все новые гипотезы маркируются как retrospective research, а исходный forward PnL не меняется. Стратегия заранее не знает, сколько кампаний поступит за 14 дней.

## 11. Отчёт и локальный анализ

По окончании каждого успешного цикла обновлять `reports/latest.md`, `summary.json` и CSV; публикация — только в собственный репозиторий. По окончании 14 дней сформировать итоговый `reports/final.md` и архив нормализованных данных. Начало 14-дневного окна — первый успешный валидный snapshot, а не дата генерации файла. Последний интервал обрезать по `end_at`; после окончания не открывать новые позиции. При попытке виртуального закрытия на финальном времени использовать первую допустимую свежую котировку по правилам delay, если отсутствует — пометить `open/unpriced`, не рисовать фиктивный realized profit. Отчёт может содержать незакрытые позиции по последнему валидному mark + предполагаемые выходные расходы (отдельно).

### 11.1. Обязательный Executive Summary

- Фактический период, 672 ожидаемых запуска при полной продолжительности, сколько реально завершилось, lateness p50/p95, gaps, runtime и расходы на инфраструктуру.
- Coverage: источники онлайн/оффлайн, количество tracked pools, уникальных campaigns, resolved и unresolved contracts, сколько пулов с нативными rewards покрыто, сколько в WATCH_ONLY.
- Количество уникальных сигналов NEW/HIGH/EXIT, количество валидных кандидатов и отказов, топ причин отказа. Отдельно — случаи отсутствия данных. Не превращать 672 повторных snapshots одного пула в 672 возможности.
- Длительность episodes: median/p25/p75, количество законченных, цензурированных и с gaps; первый и последний observed timestamps; изменение reward rate/eligible TVL за 1/6/24/72 часа, opportunity half-life как время до половины reward rate при наличии данных.
- Для каждой стратегии и каждого размера/начальной структуры: initial NAV, final NAV, PnL USD и ETH-equivalent, HODL NAV, excess USD/%, gross fees, accrued rewards, unrealized rewards, realized virtual sales, расход breakdown, max drawdown, turnover, #fills/rejected/expired, доля времени invested, data quality, % unknown/stale marks.
- STRICT и INDICATIVE PROXY — раздельные блоки; результаты обоих не суммировать. Сравнить 30, 60, 120 и 1440 минут по доступным данным без фабрикации 5/15-минутных значений.
- Таблица всех виртуальных сделок: время сигнала и исполнения, пул/contract address, вход/выход, capital, цена, прогноз net, итог net, причина выхода и risk flags. Топ-10 возможностей по ex-ante прогнозу и отдельно топ по реализованному виртуальному результату.
- Stress tests: альтернативные затраты, reward token -50%, сценарии потери 10/50/100% одной позиции (не вероятность), положение ETH относительно HODL.
- Вывод: какие стратегии требуют следующего периода наблюдения, какие были очевидно невыгодны из-за затрат, какие не могли быть достоверно протестированы. Двухнедельный результат не доказывает безопасность или годовую прибыльность.

Пример структуры CSV `equity.csv`:

```csv
timestamp,portfolio_id,mode,starting_nav,nav_usd,hodl_usd,net_pnl_usd,excess_pnl_usd,nav_eth,fees_usd,rewards_usd,costs_usd,quality
```

Локальный отчёт должен читаться обычным текстовым редактором, CSV — Excel/LibreOffice, HTML (если реализован) — через браузер локально без сторонних сервисов. Использовать графики NAV vs HODL, rolling APR/TVL, breakdown rewards/fees/costs, список решений с ссылками на pools. Не требовать подключения к онлайн dashboard для доступа к отчёту.

### 11.2. Критерии оценки двухнедельного эксперимента

Целевые критерии исследовательского качества: ≥90% запланированных слотов успешно обработано с основной data coverage; 100% fills связаны с сигналами, валидными snapshots и cost model; 0 дубликатов fills; 0 использованных будущих данных; PnL каждого portfolio воспроизводится offline. При меньшем coverage или неопределённом NAV отчёт должен прямо сказать «недостаточно данных», а не объявлять стратегию убыточной/прибыльной без оснований.

Практическая оценка: положительный `excess_PnL` после моделируемых расходов, достаточное число независимых, валидных возможностей (не задавать минимальное число «ради результата»), положительные/отрицательные кейсы и влияние размера капитала. Если `0 trades` — выяснить, сколько было действительно неподходящих возможностей, а сколько блокировано отсутствием adapter/истории. Проверить ещё несколько недель на новых данных прежде чем делать вывод о масштабировании. Не делать реальных инвестиций автоматически ни при каких результатах.

## 12. Структура репозитория и CLI

```text
dex-paper-bot/
  README.md
  SPEC.md
  config.yaml
  config.example.yaml
  requirements.txt          # зафиксированные зависимости
  pyproject.toml
  .gitignore
  .github/workflows/monitor.yml
  .github/workflows/tests.yml
  scripts/load_data_branch.sh
  scripts/save_data_branch.sh
  dexbot/
    __main__.py              # CLI
    config.py
    models.py
    clock.py
    storage.py
    sources/
      merkl.py
      dexscreener.py
      prices.py
      llama_optional.py
      native_optional.py
    normalize.py
    quality.py
    discovery.py
    signals.py
    scoring.py
    simulation/
      portfolio.py
      order_engine.py
      positions.py
      full_range.py
      clmm.py                # only supported strict model, optional adapter
      costs.py
      benchmarks.py
      replay.py
    reporting.py
  tests/
    fixtures/                # разрешённые реальные/синтетические responses с метками
    test_sources.py
    test_scheduler.py
    test_signals.py
    test_simulation.py
    test_storage.py
    test_replay.py
    test_no_live_trading.py
```

Предлагаемый стек: Python 3.12, `httpx` (timeouts, retry/backoff), Pydantic, PyYAML, stdlib `Decimal`, `datetime`, `json`, `csv`, `sqlite3` (опциональный локальный индекс), pytest. Не использовать тяжёлую базу, Redis, Docker или платный VPS в MVP. Не добавлять пакет для отправки транзакций; для чтения RPC достаточно HTTP JSON-RPC whitelist read methods. Конфиги валидировать перед стартом, экспериментальные threshold overrides только с новым hash.

CLI должен иметь следующие команды (интерфейсы реализовать, примеры не являются существующим кодом):

```bash
# Инициализировать пустую историю эксперимента локально
python -m dexbot init --config config.yaml --data-dir ./paper-data

# Единственный ручной read-only сбор + paper cycle
PAPER_ONLY=true python -m dexbot run --config config.yaml --data-dir ./paper-data

# Проверка структуры, схем, целостности и пробелов
python -m dexbot validate --data-dir ./paper-data

# Воспроизвести результаты без сети по зафиксированным наблюдениям
python -m dexbot replay --config ./paper-data/config_snapshot.yaml \
  --data-dir ./paper-data --output-dir ./local-replay --offline

# Переиграть те же данные на грубых интервалах, не меняя оригинальный эксперимент
python -m dexbot compare-cadence --data-dir ./paper-data \
  --intervals 30,60,120,1440 --output-dir ./cadence-report --offline

# Построить локальный отчёт
python -m dexbot report --data-dir ./paper-data --output-dir ./local-report
```

## 13. Надёжность и безопасность

- Только HTTP GET/HEAD к публичным аналитическим API и read-only JSON-RPC методы из allowlist (`eth_call`, `eth_getLogs`, `eth_blockNumber` и другие документированные read methods). Запрет `eth_sendTransaction`, `eth_sendRawTransaction`, walletconnect, RPC с подписью. Read-only JSON-RPC может использовать POST как transport; POST не должен запускать действия на-chain. Egress только необходимым endpoint hosts, не переходить по произвольным URL из API responses.
- Таймауты запросов (например 5–10 с), максимум 2 повторные попытки (429 с Retry-After, transient 5xx/connection), jitter и общий run deadline. Permanent 4xx/schema error — записать ошибку и не повторять бессмысленно. Схемы API могут измениться; не допускать silently dropped rows.
- Partial failure: snapshot включает источник/полноту, допускает сохранение успехов независимых источников. Не использовать старые данные для новых входов. При crash нельзя записать половину виртуального перевода; storage commit соответствует одному завершённому batch. State checksum сверять с manifest; восстановление через replay.
- Тесты GitHub Actions для pull requests — отдельный read-only workflow, без secrets и записи в data branch. Не выполнять код из PR в scheduled write job. Секреты только read API при необходимости; ни одного приватного кошелька/seed. В логах маскировать headers и параметры ключей.
- Бот не отправляет сигналы. GitHub может самостоятельно отправлять нативные уведомления о сбоях Actions согласно настройкам аккаунта; если они нежелательны, владелец меняет настройки notifications. Не реализовывать внешние каналы/вебхуки.
- Зафиксировать source schema sample и rate-limit проверки, указать в README откуда данные и разрешена ли их публикация. При исчерпании лимитов или бюджета прекратить платные вызовы/задачи и записать gap; никакой автоматической покупки подписок.
- Возможность остановить эксперимент: отключить `monitor.yml` во вкладке Actions, либо установить `experiment.enabled: false` (реализовать с no-op и без новой торговли); затем локально скачать текущую ветку. Никакой реальный капитал не блокируется.

## 14. Тесты и приёмка

Минимальные тесты (unit + integration, offline fixtures):

1. Merkl pagination complete, повтор страницы не вызывает бесконечный цикл, неизвестное campaign type отклоняется; source rateKind неизвестен → null, а не 0; разные chain/address не объединяются.
2. Собственный капитал уменьшает ожидаемую reward share; 0/negative TVL, NaN, бесконечные ставки, timestamps из будущего — validation error/watch-only.
3. Обнаружение кампании один раз, episode продолжается при высоком APR, сигнал при изменении условий; missing не превращается в «нулевой APR» или ложный END.
4. Rate conversion APR/APY, 365-day year; обрезка dt по start/end, пропуск 90+ мин не генерирует фиктивную прибыль.
5. Полная финансовая сверка по примерам §9; ETH-only swap меняет inventory, HODL хранит исходный ETH, matched HODL отличается от portfolio HODL; не двойной учёт fees или rewards; USDC depeg изменяет NAV.
6. Для CLMM: известный P_low/P_high, обе стороны диапазона, decimals, выход из range; неизвестные eligibility/active liquidity→strict fill запрещён; proxy портфель физически/логически изолирован. Vault: share value уже содержит compound yield.
7. Заказ, созданный в t, не может исполниться в t; delayed/missing data → wait/expire, fill only next valid snapshot. Stop threshold не использует будущее, стратегии независимы, wallet balance не уходит в минус.
8. Rebalance/exit/swap списывают затраты ровно один раз; если не хватает reserve — reject. Цена reward token при продаже отличается от цены в момент начисления, а claim не фиксирует уже учтённый доход повторно.
9. Повторный запуск с тем же slot/run state не удваивает сделки, падение до commit не оставляет неконсистентный portfolio state; конфликт branch push не ведёт к force-push.
10. Simulate API 429, 500, timeout, malformed JSON, partial source availability; отчёт фиксирует gap, остальные источники продолжают работать, unsafe fills запрещены.
11. Offline replay на зафиксированных данных даёт идентичные signals/trades/NAV (допустимы лишь технические метаданные времени генерации). Любое изменение rules/config версии отражается в hash.
12. Security test: в проекте нет методов отправки blockchain транзакций, кошельков, секретов подписи или внешних notification endpoints; CLI при `PAPER_ONLY != true` прекращает работу с ошибкой.
13. End-of-experiment: после end_at нет новых позиций; существующие либо корректно отмечены/закрыты согласно правилам, либо labelled unpriced. Итоговый отчёт не выдаёт 14-дневный доход за доказанный годовой APR.

**Definition of Done MVP:** workflow прошёл `workflow_dispatch`, совершил минимум два корректных scheduled runs подряд (фактические времена зафиксированы), сохраняет данные между ephemeral runners, локальный offline replay читает их, тесты проходят, первый отчёт показывает все разделы §11 или честные N/A. Никаких реальных финансовых операций. Отдельно критерий эксперимента — 14 дней наблюдений, а не просто работа кода.

## 15. План реализации для разработчика / Codex

1. **Foundation:** создать Python project, config, schemas, README, immutable experiment manifest, локальные fixture-based tests. Реализовать данные и проверяемый offline CLI.
2. **Collector:** Merkl + DEX Screener + price adapters, пагинация, нормализация, source health, storage и source-error fixtures. Доказать, что реальные Base LP opportunities приходят и привязаны к адресам. Добавить проверенный allowlist и документировать его обновление. По возможности включить native rewards как отдельный проверенный адаптер.
3. **Signals:** hard gates, reasons, episodes, forecast sensitivity, scoring. Ни один вызов API не совершает обмена. Создать deterministic snapshots test data и проверить сигналы.
4. **Paper engine:** wallets, benchmarks, transaction model, pending orders, state machine, full-range/vault/CLMM eligibility. В первую очередь собрать strict model где данные доступны; proxy допустим для остального, но не как доказанный PnL. Проверить расчёты §9 и replay without network.
5. **Automation:** GitHub Actions cron, отдельная data branch, atomic commits, concurrency, diagnostics, budget guard. Проверить повторный ручной запуск и отсутствие дубликатов. Вынести PR/test pipeline в отдельный read-only workflow.
6. **Reporting:** markdown/CSV, equity vs HODL, episodes, signal latency, coverage, cost sensitivity, daily/final reports. Запустить 14-дневный forward-test, не менять frozen правила во время теста.
7. **Post-test:** локально проанализировать результаты, определить причины отказов и нарушения coverage. Если основная часть интересных кампаний — CLMM, а точных данных нет, приоритет №1 — улучшить модель и адаптеры, а не считать proxy заработком. Повторить на новом периоде с новой версией параметров.

## 16. Инструкция владельцу после реализации

1. Создать приватный GitHub-репозиторий, загрузить реализованный проект. Данное ТЗ добавить как `SPEC.md` (или передать Codex/другому разработчику как задание).
2. Заполнить `config.yaml`: сеть Base, проверенные токены/контракты, $100/$1 000 виртуально, 14 дней; перечень сценариев и источников. Платные API оставить отключёнными, если не нужны.
3. Создать ветку `paper-data` по README, проверить права scheduled workflow на commit именно туда. Включить GitHub Actions и контролировать настройки бюджета.
4. В Actions → DEX paper monitor → Run workflow выполнить первый тестовый запуск вручную; проверить успешный run и наличие реальных snapshot, rejected/accepted reasons и portfolio marks в ветке данных. Если `NO_TRADE`, это не ошибка при корректных фильтрах.
5. Cron продолжит запускаться автоматически. Через сутки проверить coverage/количество записей и фактическую стоимость GitHub Actions. Никаких поступлений денег и сообщений от бота.
6. Через 14 дней открыть `paper-data` → `reports/final.md` на GitHub. Для локального анализа:

```bash
git clone https://github.com/<OWNER>/<REPO>.git
cd <REPO>
git worktree add ../dex-paper-data origin/paper-data
python -m venv .venv
# Активировать venv для своей ОС, затем:
pip install -r requirements.txt
python -m dexbot validate --data-dir ../dex-paper-data
python -m dexbot report --data-dir ../dex-paper-data --output-dir ./local-report
python -m dexbot replay --config ../dex-paper-data/config_snapshot.yaml \
  --data-dir ../dex-paper-data --output-dir ./local-replay --offline
```

Команды предполагают, что проект уже разработан, ветка создана и исходный код соответствует версии эксперимента. При необходимости checkout точного `git_sha` из manifest; исходная история не редактируется локальным отчётом. Никакие API keys не требуются для offline replay.

## 17. Официальные источники по техническим ограничениям

Ссылки проверены при подготовке ТЗ 30.12.2026. Реализация обязана повторно проверить актуальные API schemas, доступность, лимиты и правила лицензирования перед live query.

- GitHub Actions: [workflow syntax, cron и минимальный интервал](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), [schedule event и задержки](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule), [GITHUB_TOKEN](https://docs.github.com/en/actions/concepts/security/github_token), [billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions), [repository settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository).
- Merkl: [Developer portal](https://app.merkl.fr/developers), [REST API](https://api.merkl.xyz/docs).
- DEX Screener: [API reference](https://docs.dexscreener.com/api/reference).
- DeFiLlama: [API docs, deprecated free yield routes](https://api-docs.defillama.com/), [yield methodology](https://github.com/DefiLlama/yield-server).
- Beefy: [Concentrated Liquidity Management](https://docs.beefy.finance/beefy-products/clm), [APY and vault FAQ](https://docs.beefy.finance/faq/general).

---

**Главное мерило успеха:** через 14 дней ответить «сколько мы могли бы заработать относительно хранения исходного ETH/USDC с учётом затрат, какой ценой по риску и насколько этому расчёту можно доверять». Если данных недостаточно, выводом должен стать перечень пробелов и наблюдений, а не выдуманная доходность. Бот остаётся полностью read-only.
