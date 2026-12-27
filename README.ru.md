# Яндекс Книги / Bookmate API (неофициальный)

**Язык:** Русский | [English](./README.md)

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![OpenAPI valid](https://github.com/and-vin/yandex-books-bookmate-api/actions/workflows/validate.yml/badge.svg)](https://github.com/and-vin/yandex-books-bookmate-api/actions/workflows/validate.yml)
[![Smoke test](https://github.com/and-vin/yandex-books-bookmate-api/actions/workflows/smoke-test.yml/badge.svg)](https://github.com/and-vin/yandex-books-bookmate-api/actions/workflows/smoke-test.yml)
[![Docs](https://img.shields.io/badge/docs-interactive%20reference-blue)](https://and-vin.github.io/yandex-books-bookmate-api/)

Неофициальная, восстановленная из трафика карта REST- и GraphQL-API сервиса Яндекс Книги / Bookmate. У сервиса нет публичного API и официальной документации — этот репозиторий описывает факты, наблюдаемые в реальном трафике мобильного приложения и веб-ридера.

**[Открыть интерактивный справочник по API →](https://and-vin.github.io/yandex-books-bookmate-api/)** (рендер `openapi.yaml` через [Redoc](https://redocly.com/redoc))

## Что внутри

- **[`examples/web/`](./examples/web/)** — Переход от аудио к тексту и [обзор клиентов](./SOURCES.md) ([API.md §4.4](./API.md#44-позиция-чтения-и-переход-от-аудио-к-тексту), [GetUserLibrary](./API.md#45-публичная-библиотека)).
- **[`examples/mobile/`](./examples/mobile/)** — Запросы мобильного GraphQL и результаты проверки без токена ([API.md §4.3](./API.md#43-мобильные-операции)).
- **[`examples/search.json`](./examples/search.json)** — готовый анонимный GraphQL-поиск веб-клиента. Меняйте `variables`, сохраняя точный текст `query` из белого списка. Старый REST-поиск сейчас возвращает `200 {}`; добавление токена не восстанавливает проверенные запросы книг и авторов.
- **[`openapi.yaml`](./openapi.yaml)** — спецификация [OpenAPI 3.0](https://spec.openapis.org/oas/v3.0.3): REST-пути, форма запросов/ответов, схемы моделей. При каждом пуше проверяется валидатором [`openapi-spec-validator`](https://github.com/python-openapi/openapi-spec-validator) и [скриптом согласованности](./scripts/check_openapi_consistency.py). У каждого пути есть поле `x-verified-status` (`live` / `extrapolated` / `third-party` / `untested`) — видно, подтверждён ли факт живым запросом или это допущение из стороннего проекта.
- **[`API.md`](./API.md)** — всё, что не выражается в OpenAPI: хосты, авторизация (OAuth-токен и cookie-сессия), шлюзы GraphQL, особенности формы ответов, рейт-лимиты, форма ошибок, а также список эндпоинтов, которые были проверены и подтверждённо **не существуют**.
- **[`AGENTS.md`](./AGENTS.md)** — компактная инструкция для AI-агентов/LLM-клиентов: базовые URL, авторизация, самые полезные операции, неработающие эндпоинты, форма ошибок, готовые сценарии.
- **[`CHANGELOG.md`](./CHANGELOG.md)** — журнал изменений документации.
- **[`.github/workflows/smoke-test.yml`](./.github/workflows/smoke-test.yml)** — по расписанию и при изменении связанных файлов проверяет веб-поиск книг/авторов и независимо — REST-каталог/карточку. Требует реальные данные, а не один HTTP 200; при сбое на `main` создаёт issue.

## Публичные проверки в Kurlo

Генератор создаёт рабочее пространство с 44 анонимными проверками для 37 REST-операций и двух вариантов веб-поиска GraphQL. Понадобятся Python 3.10+ и Node.js 22. Для каждого запуска генератора указывайте новый каталог.

```sh
python -m pip install PyYAML
python scripts/build_kurlo.py ../books-kurlo
npx --yes @kurlo/cli@3.4.0 run ../books-kurlo --delay 400 --timeout 20000
```

Четыре запроса специально опускают `role` и ожидают HTTP 422. Проверки охватывают выбранные поля ответов. [GitHub Actions](./.github/workflows/kurlo.yml) запускает их еженедельно и вручную.

[Проверка с авторизацией](.github/workflows/bookmate-reads.yml) запускается только вручную. Секрет `BOOKMATE_TOKEN` задаётся в GitHub Actions этого репозитория. При отсутствии токена в сводке отмечается пропуск. Если сервер отклонил токен или вернул неожиданные данные, проверка завершается ошибкой.

## Попробовать публичный поиск

Из корня репозитория, без токена и cookie:

```bash
curl --fail-with-body --silent --show-error 'https://books.yandex.ru/node-api/p-graphql/' -H 'Content-Type: application/json' --data-binary '@examples/search.json'
```

В PowerShell используйте `curl.exe`. Результаты — в `data.search.page`; наличие GraphQL `errors` означает ошибку даже при HTTP 200. Для авторов задайте `variables.type: "AUTHOR"` и измените `variables.search`. Пагинация и переход с REST описаны в [`API.md`, §4.2](./API.md#42-публичный-веб-поиск).

## Зачем это нужно

У Яндекс Книг (российская сторона Bookmate, отдельный бэкенд с 24.02.2022) нет опубликованного API. Существующие сторонние клиенты расходятся друг с другом в именах полей, форме ответов и даже в том, работают ли некоторые эндпоинты вообще. Этот репозиторий там, где возможно, сверяет такие утверждения с живыми ответами сервера и фиксирует актуальное поведение — включая задокументированный список расхождений с другими open-source клиентами (см. `API.md`, §5).

## Для кого это

Для разработчиков, которые пишут инструменты вокруг своего аккаунта Яндекс Книг / Bookmate: экспорт и синхронизацию библиотеки, статистику чтения, резервное копирование, ботов или клиенты на любом языке. Справочник состоит из OpenAPI, Markdown и JSON-тела запроса; Python-скрипты проверяют согласованность и доступность операций.

## Границы и ограничения

- **Неофициальный и нестабильный API.** Это закрытый API без гарантий стабильности — пути, поля и вайтлист GraphQL-операций могут поменяться без предупреждения.
- **Эндпоинты расшифровки контента намеренно не документированы** (`content/v4`, `metadata/v4`, `playlists.json`, `metadata.json` для комиксов, пути файлов содержимого EPUB). Формальная схема с телом на расшифровку платного контента была бы готовым рецептом обхода защиты и нарушала бы пользовательское соглашение сервиса — см. `x-content-extraction-excluded` в `openapi.yaml`.
- Не каждый путь проверен вживую; непроверенные записи явно помечены (`x-verified-status: extrapolated` / `third-party` / `untested`) и, где применимо, указывают источник — сторонний клиент или аналогичную операцию (`x-source`).
- Использование этого API, особенно операций записи и пакетных запросов, — исключительно на свой риск и с учётом пользовательского соглашения сервиса.

## Похожие open-source клиенты

В `API.md` (§7) — список независимых клиентских реализаций, с которыми сверялась эта документация: и по российской стороне (`api.bookmate.ru` / `api.bookmate.yandex.net`), и по международному Bookmate (`bookmate.com`).

## Лицензия

См. [`LICENSE`](./LICENSE).
