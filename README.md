# DEX Paper Bot · Base

**Текущий сборщик v0.2** использует [отдельные команды, настройки и журнал](V02.md). Ниже сохранена инструкция для v1. Для 0.2 запустите `python -m dexbot v02 init`, затем с `PAPER_ONLY=true` выполните `python -m dexbot v02 run`. Ветка истории — `paper-data-v02`. Push запускает только тесты.

## Архивная инструкция v1

Экспериментальный наблюдатель на Python 3.11+. Внешних пакетов нет. Сеть используется только для GET к Merkl, DEX Screener и DeFiLlama Coins. Публикация через GitHub делает историю и параметры общедоступными.

## Локальный запуск в PowerShell

```powershell
python -m unittest -v
$env:PAPER_ONLY='true'
python -m dexbot init --config config.yaml
python -m dexbot run --config config.yaml
python -m dexbot validate
python -m dexbot replay --offline --output-dir local-replay
python -m dexbot compare-cadence --offline --intervals 30,60,120,1440 --output-dir cadence-report
python -m dexbot report --output-dir local-report
```

Команды принимают --data-dir, по умолчанию paper-data. Для локального цикла запустить python local_monitor.py один раз. Чтобы остановить, создать local-stop.txt в каталоге проекта. Процесс работает при включённом компьютере до конца эксперимента, максимум 15 дней. Автозапуска после перезагрузки нет. Не запускайте два процесса записи в один каталог.

## Публикация

Владелец проекта может запустить publish.cmd из Проводника Windows. Скрипт проверяет тесты и отправляет ветку main в https://github.com/aleksstrochenov-cmd/dex-monitor без принудительного обновления. Нужны Git, Python и вход в GitHub через Git Credential Manager. Первый push запускает DEX paper monitor. Actions создаёт независимую историю paper-data. Проверить Actions → DEX paper monitor и ветку paper-data после двух запусков по расписанию. Параметры фиксируются на первом init, формат config.yaml — JSON, совместимый с YAML 1.2.

Для проверки опубликованной истории на другой машине выполнить git fetch origin paper-data и git worktree add --detach local-remote FETCH_HEAD. Затем python -m dexbot replay --offline --data-dir local-remote. Локальная история не отправляется автоматически. После 14 дней отключить расписание в Actions. Время первого снимка с ценами и разрешёнными источниками определяет начало. При сбоях см. reports/summary.json и runs/*.json.gz. Время в снимках дано в секундах Unix UTC, метаданные запуска в ISO 8601. Повторный запуск в слоте использует уже сохранённые данные.

## Границы интерпретации

Сборщик проверяет chainId, action POOL, связь opportunityId и адрес пары в DEX Screener. Несопоставленные объекты остаются в unresolved. Эти проверки не доказывают безопасность контракта. У Merkl APR может обновляться раз в сутки. Старая ставка не проходит 90-минутный фильтр. Нулевое число сделок допустимо.

В поставляемой конфигурации реальные наблюдения работают в WATCH_ONLY. HODL и CASH_USDC пересчитываются по ценам. Для симуляции строгих входов реализован испытательный путь constant product WETH/USDC. Адаптер verified_emission принимает только отдельно проверенный фиксированный бюджет с равномерным распределением по полному TVL. Без совпадения параметров программы, суммы в минимальных единицах, точности и срока поля eligible и emission остаются пустыми.

Перед новой версией нужно сверить адреса токенов, decimals и factory по официальной документации и explorer Base, подтвердить pool/token0/token1, тип AMM, условия стейкинга, распределение, ликвидность награды и срок. В allowed_tokens указывают адреса в нижнем регистре. Пример структуры allowed_deployments приведён в Tests.allow в test_bot.py. Только после проверки конкретных правил можно добавить адаптер eligible TVL и эмиссии в единицах награды в секунду и запустить новый experiment. CLMM, vault, нативные выплаты, комиссии LP и точная экономика ротации пока не подтверждены. INCENTIVE_PROXY также ограничен проверенными входами. Модель не подходит для финансовых решений.

Основные данные — manifest.json и сжатые снимки. Отчёты пересоздаются из них. CSV, JSONL, latest.md и после окончания final.md расположены в reports. Полноценная оценка задержек требует нескольких дней данных. Одна точка не позволяет сравнить частоты. Спецификация в SPEC.md описывает целевой объём и критерии приёмки.
