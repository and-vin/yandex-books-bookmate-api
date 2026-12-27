# Bookmate / Яндекс Книги — неофициальная карта API

Официального API и документации у сервиса нет. Карта восстановлена из трафика мобильного и веб-клиентов.

REST-факты (пути, коды ответа, поля моделей) формализованы в [`openapi.yaml`](./openapi.yaml), проверенном `openapi-spec-validator` и скриптом `scripts/check_openapi_consistency.py`. Статус проверки каждого пути — поле `x-verified-status` (`live`/`extrapolated`/`third-party`/`untested`) там же, дата или источник — в `x-verified-date`/`x-source` рядом. Этот markdown-файл — только для того, что в OpenAPI не выражается: хосты, авторизация, GraphQL, подводные камни формы данных, список непокрытых операций. Таблицы в §3 — короткий указатель путей, детали полей смотри в YAML.

Эндпоинты извлечения и расшифровки контента книг (`content/v4`, `metadata/v4`, `playlists.json`, comicbook `metadata.json`) не формализованы в OpenAPI — см. `x-content-extraction-excluded` в самой спеке.

## Оглавление

- [1. Хосты](#1-хосты)
- [2. Авторизация](#2-авторизация)
- [3. REST-эндпоинты](#3-rest-эндпоинты)
  - [3.1 Профиль и служебное (нужен токен)](#31-профиль-и-служебное-нужен-токен)
  - [3.2 Пользователи (публичные данные, токен не обязателен)](#32-пользователи-публичные-данные-токен-не-обязателен)
  - [3.3 Книги, аудиокниги, комиксы, серии](#33-книги-аудиокниги-комиксы-серии)
    - [3.3.1 Поиск и авторы](#331-поиск-и-авторы)
  - [3.4 Личная библиотека](#34-личная-библиотека)
    - [3.4.1 Свои цитаты, рецензии, уведомления](#341-свои-цитаты-рецензии-уведомления)
  - [3.5 Полки](#35-полки)
  - [3.6 Достижения, рецензии, каталог](#36-достижения-рецензии-каталог)
    - [3.6.2 Аудиокниги, полки и синхронизация](#362-аудиокниги-полки-и-синхронизация)
  - [3.7 Поля моделей вне OpenAPI](#37-поля-моделей-вне-openapi)
- [4. GraphQL](#4-graphql)
  - [4.1 GraphQL-шлюз веб-фронта (books.yandex.ru) — подписка на автора](#41-graphql-шлюз-веб-фронта-booksyandexru--подписка-на-автора)
  - [4.2 Публичный веб-поиск](#42-публичный-веб-поиск)
  - [4.3 Мобильные операции](#43-мобильные-операции)
  - [4.4 Позиция чтения и переход от аудио к тексту](#44-позиция-чтения-и-переход-от-аудио-к-тексту)
  - [4.5 Публичная библиотека](#45-публичная-библиотека)
- [5. Подводные камни](#5-подводные-камни)
- [6. Не покрыто / не существует](#6-не-покрыто--не-существует)
- [7. Источники](#7-источники)

---

## 1. Хосты

| База | Что это |
|---|---|
| `https://api.bookmate.yandex.net/api/v5` | REST мобильного приложения Яндекс Книги (RU) |
| `https://api.bookmate.ru/api/v5` | Тот же бэкенд, что `api.bookmate.yandex.net/api/v5` |
| `https://api-gateway.bookmate.yandex.net/graphql` | GraphQL-шлюз мобильного клиента (поиск, подписки, статистика) |
| `https://reader.bookmate.com/p/api/v5` | Тот же REST, веб-ридер международного Bookmate |
| `https://bookmate.com/p/api/v5` | REST через основной домен (cookie-авторизация) |
| `https://books.yandex.ru` | Веб-фронт Яндекс Книг, ссылки `/books/{uuid}`; отвечает напрямую (без редиректа на `reader.bookmate.com`) на `/reader/p/api/v5/metadata_secret`, `/p/api/v5/books/{uuid}/metadata/v4`, `/p/a/4/d/{document_uuid}/contents/OEBPS/{href}` — с cookie `Session_id`, без OAuth-токена |
| `https://books.yandex.ru/graphql-proxy` | Веб-библиотека по псевдониму, §4.5 |
| `https://books.yandex.ru/node-api/bff-graphql-api/` | Позиция в тексте по времени аудио, §4.4 |
| `https://books.yandex.ru/node-api/p-graphql/` | GraphQL-прокси веб-фронта (Next.js BFF, same-origin), отдельный от мобильного шлюза, свой вайтлист операций |

`/api/v5/...`, `/p/api/v5/...`, `/p/a/4/...` — один бэкенд за разными префиксами в пределах одного сервиса.

**С 24.02.2022 международный Bookmate и Яндекс Книги — разные бэкенды.** Следствия:
- аккаунт, подписка, библиотека не переносятся между сторонами;
- авторизация разная: у Bookmate — `BMS`-cookie `bookmate.com`, у Яндекс Книг — OAuth-токен Яндекса или cookie `yandex.ru` (§2);
- §3.3 «Файлы содержимого EPUB» составлен по клиентам международного Bookmate и не проверен против `api.bookmate.ru` напрямую;
- эта карта API сфокусирована на `api.bookmate.ru`/`api.bookmate.yandex.net` (Яндекс Книги); факты по международному Bookmate (`bookmate.com`) собраны частично, по независимым клиентам — см. §7 «Источники».

CDN статики (без авторизации): `https://api.bookmate.ru/assets/books-covers/{...}` — обложки; `https://api.bookmate.ru/pipeline/authors/{...}` — аватары авторов.

`https://audio.bookmate.ru` — вероятный CDN аудиотреков, точный путь не подтверждён.

---

## 2. Авторизация

**Вариант A — OAuth-токен (мобильный путь):**

```
https://oauth.yandex.ru/authorize?response_type=token&client_id=4483e97bab6e486a9822973109a14d05
```

Токен (`y0_AgAAAA...`) — из фрагмента редиректа на `yx4483e97bab6e486a9822973109a14d05.oauth.yandex.ru`, идёт в заголовке:

```
Auth-Token: y0_AgAAAA...
```

**Вариант B — cookie-сессия (веб):** `Session_id`, `sessionid2`, `yandex_login`, `yandexuid` для `https://yandex.ru`, запросы с `credentials: include`. Логин: `https://passport.yandex.ru/auth?origin=bookmate&retpath=...`.

**Заголовки клиента:**

```
App-Language: ru
App-Locale: ru
App-Platform: android
Device-Os: Android
Bookmate-Version: 20200305
User-Agent: okhttp/4.12.0
Accept-Encoding: gzip
Content-Type: application/json
```

GraphQL добавляет: `Accept: multipart/mixed; deferSpec=20220824, application/json`.

Опциональные заголовки старого Android-клиента: `app-user-agent`, `mcc`, `mnc`, `imei`, `subscription-country`, `device-idfa`, `onyx-preinstall`.

---

## 3. REST-эндпоинты

`{BASE} = https://api.bookmate.yandex.net/api/v5`.

### 3.1 Профиль и служебное (нужен токен)

| Метод | Путь | Назначение |
|---|---|---|
| GET | `/profile` | Профиль текущего пользователя (ключ `user`) |
| GET | `/profile/counters` | Счётчики сообщений и уведомлений |
| GET | `/profile/notifications/status` | Статус уведомлений (`has_unread_notifications`) |
| GET | `/profile/access_levels` | Уровни доступа к контенту (подписка) |
| GET | `/profile/privacy_settings` | Настройки приватности |
| GET | `/profile/sync_state` | Состояние синхронизации |
| GET | `/context` | Контекст приложения |
| GET | `/metadata_secret` | Защищённые метаданные профиля (`secret`) |
| GET | `/a/4/user.json` | Полный JSON пользователя |
| GET | `/a/4/push_notification_settings/restrictions` | Ограничения push |
| GET | `/features?names[]=X&names[]=Y` | Флаги фич (имена — в OpenAPI, `getFeatures`) |

`/profile/reading_achievements` → `410 Gone` (отключено на сервере). `/profile/series/following` (без `{id}`) → `404`.

### 3.2 Пользователи (публичные данные, токен не обязателен)

`{id}` — числовой ID, UUID или псевдоним профиля. Поле ответа `login` — публичный псевдоним профиля Яндекс Книг, не логин Яндекс-аккаунта.

| Метод | Путь | Ответ |
|---|---|---|
| GET | `/users/{id}` | `user` |
| GET | `/users/{id}/books` | `books` |
| GET | `/users/{id}/audiobooks` | `audiobooks` |
| GET | `/users/{id}/comicbooks` | `comicbooks` |
| GET | `/users/{id}/bookshelves` | `bookshelves` |
| GET | `/users/{id}/followings` | `users` |
| GET | `/users/{id}/impressions` | `impressions` |
| GET | `/users/{id}/quotes?page=N&per_page=M` | `quotes` (только публичные), `per_page` работает минимум до 200 |
| GET | `/users/{id}/library_cards?page=N&per_page=M` | `500`, HTML вместо JSON — не работает. Не путать с `/profile/library_cards` (рабочий) |
| GET | `/users/{id}/reading_achievements` | `reading_achievements` |
| GET | `/users/{id}/series/following?page=N&per_page=M` | `series` |
| GET | `/profile/series/following?page=N&per_page=M` | `404`, см. OpenAPI `getMySeriesFollowing` |

### 3.3 Книги, аудиокниги, комиксы, серии

| Метод | Путь | Назначение |
|---|---|---|
| GET | `/books/{uuid}` | Карточка книги (ключ `book`) |
| GET | `/books/{uuid}/impressions` | Рецензии на книгу |
| GET | `/books/{uuid}/content/v4` | Контент книги — EPUB (редирект на файл) |
| GET | `/books/{uuid}/metadata/v4` | Зашифрованные метаданные EPUB (container.xml, opf, ncx, `document_uuid`) |
| GET | `/books/{uuid}/episodes` | Эпизоды сериала (тип `serial`); на обычной книге `{"episodes": []}` |
| GET | `/audiobooks/{uuid}` | Карточка аудиокниги |
| GET | `/audiobooks/{uuid}/playlists.json` | Плейлист треков (`tracks[].offline[bitrate].url`) |
| GET | `/comicbooks/{uuid}` | Карточка комикса |
| GET | `/comicbooks/{uuid}/metadata.json` | Метаданные комикса, `uris.zip` → CBR-архив |
| GET | `/comicbooks/{uuid}/impressions` | Рецензии на комикс |
| GET | `/series/{uuid}` | Карточка серии |
| GET | `/series/{uuid}/parts` | Части серии (`parts[].resource.uuid`) |

Поля ответа `/users/{id}/books` — схема `Book` в OpenAPI.

### 3.3.1 Поиск и авторы

Для поиска используйте веб-операцию `Search` (§4.2). Исторические REST-пути
`/<resource>/search` и `/search` сохранены в OpenAPI с `deprecated: true` и
описанием текущего ограничения. Добавление токена не восстанавливает поиск
книг и авторов; это не ошибка истёкшей сессии.

| Метод | Путь | Назначение |
|---|---|---|
| GET | `/authors/{uuid}` | Карточка автора |
| GET | `/authors/{uuid}/books?role=author` | Книги автора в роли `author`/`translator`/`narrator`/`illustrator`/`publisher` — `role` обязателен, без него `422` |

Проверено 2026-12-27. Для списков `books`, `audiobooks`, `comicbooks` и `series`
по пути `/authors/{uuid}/…` передавайте `role`. Без параметра все четыре метода
вернули HTTP 422 и одинаковое тело ошибки.

```json
{"error":{"code":422,"message":"role is missing, role must be one of: author, translator, narrator, illustrator, publisher"}}
```

С `role=author` все четыре метода вернули HTTP 200 и массив под ключом ресурса.
Например, запрос `/authors/NeG7YBo0/books?role=author&page=1&per_page=2`
вернул одну книгу, а на второй странице пришёл пустой массив `books`.
Обе страницы пришли без `meta`. Проверяйте длину массива перед следующим запросом.

Практика применения:

- выдача может содержать похожие названия; для точного совпадения сравнивайте нормализованные названия и имена авторов на своей стороне;
- для веб-поиска передавайте возвращённый курсор, а не REST-параметры `page`/`per_page`;
- `/users/{id}/books` и `/books/{uuid}` доступны без `Auth-Token` и cookie; для REST используйте `User-Agent: okhttp/4.12.0` и `Accept-Encoding: identity`.

**Файлы содержимого EPUB (веб-ридер):**
```
GET https://reader.bookmate.com/p/a/4/d/{document_uuid}/contents/OEBPS/{href}
GET https://books.yandex.ru/p/a/4/d/{document_uuid}/contents/OEBPS/{href}
```
Второй путь работает и на `books.yandex.ru`, не только на `reader.bookmate.com`, через cookie-сессию (`Session_id`), без Auth-Token. `{href}` — из `content.opf`, `document_uuid` — из ответа `metadata/v4` (тот же путь на `books.yandex.ru`: `GET https://books.yandex.ru/p/api/v5/books/{uuid}/metadata/v4`; секрет расшифровки — `GET https://books.yandex.ru/reader/p/api/v5/metadata_secret?lang=ru`).

Аудио: URL трека — `.m3u8`; замена расширения на `.m4a` даёт прямой файл.

### 3.4 Личная библиотека

| Метод | Путь | Тело / параметры |
|---|---|---|
| GET | `/profile/library_cards?page=N&per_page=M` | `per_page` задаёт размер страницы, `page=2` отдаёт следующие M карточек без пересечения с `page=1` — годится для полного листинга личной библиотеки. Не использовать для проверки «уже ли книга в библиотеке» — надёжнее ответ `POST /profile/library_cards` |
| GET | `/profile/books` | Книги профиля |
| POST | `/profile/library_cards` | `{"book_uuid": "..."}` → `200 {library_card}` — добавляет книгу из каталога в личную библиотеку. Если книга уже в библиотеке → `422 {"errors": "Эта книга уже есть в вашей библиотеке"}` (не `409`) — надёжный сигнал «уже отслеживается» |
| PUT | `/profile/library_cards/{uuid}` | `{"lc":{"uuid":"...","progress":100,"state":"finished","finished_at":<unix>}}` → `200 {library_card}` — помечает книгу прочитанной, значение реально сохраняется на сервере. `started_at`/`finished_at` через этот путь read-only: сервер отвечает `200`, но значения не переписываются — проставляются им самим при первой простановке `state` |
| DELETE | `/profile/library_cards/{uuid}` | 204 No Content |
| POST | `/profile/upload_books` | `multipart/form-data`: `public`, `files[]` (`.epub`/`.fb2`) → `204`, книга появляется в `GET /profile/library_cards` с `state="pending"`. См. `uploadBook` в OpenAPI — рейт-лимит, дедуп, требуемые заголовки |

Полный набор полей `library_card`: `accessed_at`, `changes_count`, `chapter_uuid`, `cfi`, `finished_at`, `fragment`, `progress`, `public`, `size_approx`, `started_at`, `state`, `sync_counter`, `title`, `uuid`, `last_read_excerpt`, `is_uploaded`, `document_uuid`, `is_in_child_library`, `book`. Подтверждённые значения `state`: `reading`, `pending` (только что загруженная через `upload_books` книга), `finished`. Схема `LibraryCard` — в OpenAPI.

### 3.4.1 Свои цитаты, рецензии, уведомления

| Метод | Путь | Ответ |
|---|---|---|
| GET | `/profile/quotes?page=N&per_page=M` | `{"quotes": [...]}` — свои цитаты. `include_private=true`/`visibility=all` не дают приватных цитат через REST |
| GET | `/profile/impressions?page=N&per_page=M` | `{"impressions": [...]}` — свои рецензии |
| GET | `/profile/notifications?page=N&per_page=M` | `{"notifications": [...]}` — лента (не только статус, как `/profile/notifications/status`) |

Схемы `Impression` и `Notification` — в OpenAPI.

### 3.5 Полки

| Метод | Путь | Примечание |
|---|---|---|
| GET | `/profile/bookshelves?page=1&per_page=20` | Мои полки |
| POST | `/bookshelves` | `multipart/form-data`: `bookshelf[title]`, `bookshelf[annotation]`, `bookshelf[cover]`, `bookshelf[state]=published` |
| GET | `/bookshelves/{uuid}` | Карточка полки |
| PUT | `/bookshelves/{uuid}` | Редактирование |
| DELETE | `/bookshelves/{uuid}` | Удаление |
| GET | `/bookshelves/{uuid}/books` | Книги на полке |
| GET | `/bookshelves/{uuid}/posts` | Посты полки (пагинация `page`, `per_page`) |
| POST | `/bookshelves/{uuid}/posts` | Добавить книгу на полку |
| DELETE | `/bookshelves/{uuid}/posts/{post_uuid}` | Убрать с полки |

### 3.6 Достижения, рецензии, каталог

| Метод | Путь | Назначение |
|---|---|---|
| GET | `/profile/reading_achievements` | `410 Gone` — отключено на сервере |
| GET | `/profile/reading_achievements/{year}` | Ответ за отдельный год не проверен. Статус 410 предполагается по аналогии с запросом без года. |
| GET | `/a/4/d/impressions/emotions` | Справочник эмоций для рецензий |
| GET | `/popular_searches/{lang}?page=1` | Популярные запросы (`ru`, `en`, …) |
| GET | `/catalog` | `{"topics": [...]}` — дерево тем/жанров, токен не обязателен |

`/catalog/topics`, `/topics/popular`, `/main`, `/main_screen`, `/widgets`, `/collections`, `/genres`, `/topics`, `/profile/followings`, `/profile/followers`, `/profile/subscriptions`, `/profile/devices`, `/profile/payments`, `/profile/subscription` → `404`.

### 3.6.1 Каталог, аудитория и цитаты

Все пути ниже проверены анонимным GET 2026-12-17. Для пользовательских путей подставляйте публичный `login` из профиля. При подстановке числового поля `id` вместо псевдонима наблюдался 404.

| Путь | Поле ответа и особенности |
|---|---|
| `/topics/{uuid}/books`, `/topics/{uuid}/audiobooks` | `books`, `audiobooks`. UUID темы берите из `/catalog`, например `hZixcUdp` |
| `/books/{uuid}/topics/navigation` | `navigation.positions` (в примере пустой массив) |
| `/authors/{uuid}/series?role=author` | `series` (в проверенных ответах пустой массив). Без роли — 422 |
| `/authors/{uuid}/grouped_works` | `grouped_works[].role` и `works` |
| `/books/{uuid}/quotes`, `/quotes/{uuid}` | `quotes` с фильтрами `top`, `user_login` и отдельная `quote` |
| `/users/{id}/quotes/grouped` | `quotes[].quote` и `all_quotes_count` |
| `/users/{id}/counters` | `counters` |
| `/users/{id}/followers`, `/series/{uuid}/followers` | `users` (у проверенных пользователей список пуст) |
| `/{resource}/{uuid}/bookshelves` | `bookshelves` |
| `/{resource}/{uuid}/emotion_ratings` | `emotion_ratings[].emotion` и `count` |
| `/books/{uuid}/readers`, `/comicbooks/{uuid}/readers`, `/audiobooks/{uuid}/listeners` | `users` |
| `/audiobooks/{uuid}/impressions` | `impressions` |
| `/comicbooks/{uuid}/related_books` | `books` |

Для `resource` проверены `books` (EyUhheJW), `audiobooks` (djRwoFRU) и `comicbooks` (UTf4FWAd). Примеры пагинации — `/books/YOW5hChd/episodes?page=1&per_page=2` и `/series/p9Nk0TWB/parts?from=1&order=asc`.

### 3.6.2 Аудиокниги, полки и синхронизация

Проверено 2026-12-17 по [исходникам клиентов](./SOURCES.md). Для публичных запросов использован `api.bookmate.ru/api/v5`, для личных — `api.bookmate.yandex.net/api/v5` с заголовком `Auth-Token`.

| GET без токена | Результат |
|---|---|
| `/authors/NeG7YBo0/audiobooks?role=author&per_page=2` | 200, две записи в `audiobooks` |
| `/authors/fLcldE95/comicbooks?role=author&per_page=2` | 200, две записи в `comicbooks` |
| `/topics/PNZcAxtW/bookshelves?page=2&per_page=2` | 200, две записи в `bookshelves` и объект `meta` |

**Пагинация полок темы.** 2026-12-27 на теме `PNZcAxtW` проверены пары
`(page, per_page)` со значениями `(1, 1)`, `(1, 3)`, `(2, 2)`, `(3, 2)` и `(4, 2)`.
В каждом ответе `meta.page` и `meta.per_page` повторяли параметры запроса,
а `meta.total` совпадал с длиной массива `bookshelves`. Например, на странице 2
при `per_page=2` значение `total` было равно 2, и страницы 3 и 4 тоже содержали
по две полки. Не вычисляйте число страниц по `meta.total`. Для обхода задайте
предел запросов и останавливайтесь при пустой странице или повторении UUID полок.

Оба пути автора без `role` вернули 422. Допустимые значения из ответа сервера — `author`, `translator`, `narrator`, `illustrator`, `publisher`.

| GET с токеном | Результат |
|---|---|
| `/profile/library_cards/{uuid}` | 200, объект `library_card`. Берите `uuid` из записи `library_cards[]` |
| `/profile/bookshelves/following` | 200, массив `bookshelves` и объект `meta`. Собственные полки запрашиваются отдельно |
| `/profile/audiobooks` | 200, массив `audiobooks` |
| `/profile/uploads` | 200, массив `uploads` |
| `/quotes/incremental_sync?changes_count=0` | 200, массив `quotes`. Записи могут содержать только `uuid`, `changes_count` и `state` |
| `/bookmarks/incremental_sync?changes_count=0` | 200, массив `bookmarks`, в том числе поля `book_uuid`, `item_uuid`, `cfi`, `progress` |
| `/books/EyUhheJW/state` | 404. Позицию можно запросить через `GetTextbookProgress` (§4.4) |
| `/profile/books/EyUhheJW/quotes_export?format=csv` | 500, также для `markdown` и `html`. В выборке не нашлось подходящей собственной цитаты, поэтому поведение на книге с личными цитатами не установлено |

Для синхронизации храните отдельный счётчик для каждого списка. Клиент Kindle начинает с нуля, применяет изменения по `uuid` с учётом `state` и передаёт максимальный `changes_count` в следующий запрос. Остановитесь, если счётчик не вырос. Вживую проверена первая страница обоих списков.

**Запись данных.** В OpenAPI добавлены формы цитат и закладок, подписки на полки, изменения карточек и прогресса, работа с загрузками. Эти запросы взяты из клиентов и отмечены `third-party`. Они не выполнялись. У некоторых клиентов это запасные пути на случай ошибки основного метода. Не полагайтесь на видимость цитаты по умолчанию и не повторяйте автоматически запросы записи при неоднозначном ответе.

### 3.7 Поля моделей вне OpenAPI

Сущности без отдельной схемы в OpenAPI:

- **`Audiobook(Book)`**: `document_uuid`, `can_be_listened`, `duration` (секунды), `listeners_count`, `narrators`.
- **`Comicbook(Audiobook)`**: `comic_card`, `pages_count`.
- **`Series`**: `uuid`, `title`/`name`, `description`, `books_count`, `followers_count`, `cover`, `authors`.

---

## 4. GraphQL

`POST https://api-gateway.bookmate.yandex.net/graphql`

Тело: `{"operationName": ..., "variables": {...}, "query": "..."}`.

Шлюз работает по вайтлисту персистентных запросов (хэш, не текст) — интроспекция и произвольный текст запроса отвечают `Whitelist: query not found`, даже для реконструированного текста существующей операции.

| Операция | Переменные | Что отдаёт |
|---|---|---|
| `Search` | `query: SearchParamsInput!` → `{cursor, noMisspell, query, types}` | `TextBook`, `AudioBook`, `ComicBook`, `TextSerial`, `Bookshelf`, `Person`, `Publisher`, `Series`, `Topic`, `User`; плюс `cursor`, `rankedFilter`, `misspell` |
| `ProfileSubscriptions` | `subscriptionParams: SubscriptionParamsInput!` → `{cursor, perPage, subscriptionFilterSource: ["SUBSCRIPTION_FILTER_SOURCE_PERSON"]}` | Подписки на авторов |
| `Statistics` | `requestTime: DateTime!` (ISO-8601) | `user.loyalty.statistics`: `daysPerMonth`, `streak`, `streakRecord`, `todayTime` |

Типы схемы: `Cover { url ratio backgroundColorHex }`, `Person { avatar name uuid worksCount roles }`, `Book { annotation name cover uuid authors ageRestriction editorAnnotation publisher translators topics subscriptionLevels tags }`, `Progress { finished inLibrary progress isPublic }`, `AudioBook { narrators listenersCount }`, `TextBook { readersCount }`, `TextSerial { episodes { total } }`, `Bookshelf { name uuid user posts { total } followersCount description }`, `Series { authors cover name uuid items { followersCount total } }`, `Topic { name slug totalBook uuid parent }`.

### 4.1 GraphQL-шлюз веб-фронта (books.yandex.ru) — подписка на автора

`POST https://books.yandex.ru/node-api/p-graphql/` — отдельный хост и вайтлист от мобильного шлюза выше.

**Мутация `SubscribeToPerson`** — подписка на автора:

```json
{
  "operationName": "SubscribeToPerson",
  "variables": {"uuid": "<author uuid>", "source": "SOURCE_PERSON"},
  "query": "mutation SubscribeToPerson($uuid: ID!, $source: Source!) {\n  subscribe(uuid: $uuid, source: $source) {\n    muted\n    __typename\n  }\n}"
}
```

→ `200 {"data": {"subscribe": {"muted": false, "__typename": "Subscription"}}}`.

Авторизация — заголовок `Auth-Token` (тот же токен, что и REST на `api.bookmate.ru`), не cookie веб-сессии. Без него — `200` с ошибкой в теле: `{"errors": [{"message": "Invalid Header value for Auth-Token or X-Ya-User-Ticket", "extensions": {"type": "INVALID_HEADER"}}]}`. Другие варианты заголовка (`Authorization: OAuth`/`Bearer`, `Cookie: Session_id=`) не работают — только точное имя `Auth-Token`.

Отписка и чтение списка подписок с этого хоста не проверялись — для чтения подписок используется `ProfileSubscriptions` на мобильном шлюзе (см. выше).

### 4.2 Публичный веб-поиск

Готовое тело операции `Search` — [`examples/search.json`](./examples/search.json).
Адрес, переменные и форма ответа описаны в OpenAPI, `searchWebGraphQL`.
Это отдельный контракт от мобильной операции с тем же именем в §4.

Из корня репозитория:

```bash
curl --fail-with-body --silent --show-error 'https://books.yandex.ru/node-api/p-graphql/' -H 'Content-Type: application/json' --data-binary '@examples/search.json'
```

В PowerShell используйте `curl.exe`. Токен и cookie для этого запроса не нужны.
Для поиска автора замените только `variables` в JSON:

```json
{"search": "Толстой", "cursor": "", "type": "AUTHOR"}
```

Не редактируйте `query`, не сокращайте поля и не переносите текст мобильной
операции в веб-шлюз: сервер принимает точный текст из белого списка.
Файл уже содержит нужные `__typename`; пробелы и переводы строк внутри
значения `query` тоже следует сохранить. Менять форматирование самого JSON
можно. Веб-клиент удаляет служебное поле `headers @responseHeaders` перед
отправкой; в готовом теле оно уже отсутствует.

При переносе REST-клиента недостаточно заменить URL: нужно читать
`data.search.page` вместо `objects`. У книг UUID и название находятся в
`book.initUuid` и `book.name`, у авторов — непосредственно в `uuid` и `name`.
Для следующей страницы передавайте `data.search.cursor` без изменений.
Ограничение `per_page` старого REST-контракта здесь не применяется.

Проверяйте содержимое ответа: `errors` означает ошибку даже при HTTP 200,
а `{}` не является пустой выдачей. Корректная пустая выдача содержит массив
`data.search.page: []`. Smoke-тест использует известные запросы и требует
непустой выдачи, чтобы заметить поломку поиска.

---

### 4.3 Мобильные операции

[Готовые JSON-запросы](./examples/mobile/) взяты из [stepan163s/yandex-book-api](https://github.com/stepan163s/yandex-book-api/tree/1a77215aa7ed17ca43e34cadf8ad3d2e754ed298/yandex_book) ([MIT](./examples/mobile/LICENSE)). Имя файла совпадает с `operationName`. Меняйте только `variables`, сохраняя точный текст `query`.

```bash
curl -sS https://api-gateway.bookmate.yandex.net/graphql -H 'Content-Type: application/json' --data-binary @examples/mobile/RootShowcases.json
```

| Операции | Назначение | Результат без токена 2026-12-17 |
|---|---|---|
| `PersonV2`, `Publisher`, `BookRelations` | Участник, издательство, связи и рекомендации книги | Данные без ошибок |
| `RootShowcases`, `Showcase`, `Section` | Витрины и разделы | Данные без ошибок |
| `TextBook`, `AudioBook`, `ComicBook`, `TextSerial` | Карточки и доступность | Частичные данные и ошибки авторизации |
| `EndOfBook` | Подборка после сериала | Витрина получена, личные показатели недоступны |
| `AchievementSections`, `Goal`, `FinishedBooksForYear`, `CalendarDays` | Награды, цель, прочитанное за год, календарь | Ошибка авторизации |
| `GetContentsFromTimestamp` | Изменения прогресса с `query.fromTs` | Ошибка авторизации |

**Проверка с OAuth-токеном 2026-12-17.** Для всех десяти операций из последних трёх строк таблицы заголовок `Auth-Token` позволил получить HTTP 200 без ошибок GraphQL. В запросах с `requestTime` или `currentTime` использовалось текущее время UTC.

| Операции | Что проверено в `data` |
|---|---|
| `AchievementSections`, `Goal` | Непустые объекты `user.loyalty.achievements` и `user.loyalty.goals` соответственно |
| `FinishedBooksForYear` | Объект `user.library.books` |
| `CalendarDays`, `GetContentsFromTimestamp` | Массивы `user.loyalty.statistics.calendarDays` и `contentsFromTimestamp.page`. Пустой массив допустим |
| `TextBook`, `AudioBook`, `ComicBook`, `TextSerial` | Поле `book.uuid` в карточке совпадает с запрошенным UUID |
| `EndOfBook` | Непустой объект `endOfBook.showcase` |

Проверяйте `errors` даже при HTTP 200. UUID разделов могут меняться. Для свежих данных возьмите `data.rootShowcases.children[].uuid`, передайте в `showcaseParamsInput.uuid`, затем выберите раздел из `data.showcase.items.page` и заполните `sectionParamsInput.uuid`.

### 4.4 Позиция чтения и переход от аудио к тексту

Проверено 2026-12-17. Для [GetTextbookProgress](./examples/mobile/GetTextbookProgress.json) используйте мобильный шлюз и `Auth-Token`. На книге `EyUhheJW` получен HTTP 200 без GraphQL-ошибок с полем `data.textBook.document.currentPosition`. Позиция может быть `null`. Без токена оба шлюза (мобильный и веб `p-graphql`) вернули ошибку авторизации внутри HTTP 200.

Два запроса [BooksVTakt](./examples/web/LICENSE) работают без токена и cookie. Примеры составляют пару для аудиокниги `djRwoFRU`.

```bash
curl -fsS https://books.yandex.ru/node-api/p-graphql/ -H 'Content-Type: application/json' -H 'Apollo-Require-Preflight: true' --data-binary @examples/web/AudioBookTextPair.json
curl -fsS https://books.yandex.ru/node-api/bff-graphql-api/ -H 'Content-Type: application/json' -H 'Apollo-Require-Preflight: true' --data-binary @examples/web/TextbookCfiByAudiobookPosition.json
```

1. Передайте UUID аудиокниги в `AudioBookTextPair`. Из `data.audioBook` возьмите `document.uuid` и `linkedTextbooks[0].document.uuid`. Если подходящего текста нет, второй запрос пропустите.
2. Передайте эти идентификаторы как `audiobookDocumentUuid` и `textbookDocumentUuid`. Для `seconds=60` получена непустая строка EPUB CFI в `data.textbookCfiByAudiobookPosition`. При смене книги обновите оба идентификатора. Для обоих ответов проверяйте `errors`.

**Ограничения.** Мобильный шлюз с токеном и без него, а также анонимный веб-шлюз `p-graphql` отклонили документ `GetTextbookDocUuid` из Onyx с ошибкой `Whitelist: query not found`. Веб-шлюз так же отклонил анонимный `MyBooksUserLibraryBooks` из OmniReader. Запрос `Viewer` к `bff-graphql-api` без сессии вернул `userProfile: null`. Эти результаты относятся к конкретным документам и условиям авторизации.

Мутация `ProgressUpdated` из Kindle передаёт массив `textbookProgresses` или `textSerialProgresses` с UUID книги и документа, диапазоном CFI, временем и идентификатором сеанса. Для сериала клиент добавляет `episodeUuid`. Мутация меняет позицию чтения на других устройствах, поэтому проверена только по исходному коду.

### 4.5 Публичная библиотека

[GetUserLibrary](./examples/web/GetUserLibrary.json) из [Epigraph](https://github.com/mkrasikoff/epigraph/blob/318282941e2ff0477c0e332b8810d140cb74d359/backend/src/main/resources/static/js/yandex-import.js) работает через `POST https://books.yandex.ru/graphql-proxy`. Проверено без cookie и токена 2026-12-17. Замените `REPLACE_WITH_PUBLIC_LOGIN` публичным псевдонимом профиля. Сохраните исходный текст `query` с пробелами и переносами. Сокращённый запрос вернул HTTP 200 с ошибкой белого списка.

```bash
curl -fsS https://books.yandex.ru/graphql-proxy -H 'Content-Type: application/json' --data-binary @examples/web/GetUserLibrary.json
```

При `state=ALL`, `contentFilter=TEXTBOOK`, `step=20` и пустом начальном `cursor` получены две страницы по 20 книг без пересечения `book.uuid`. Если нет `errors`, читайте `data.user.library.books.page`, подставляйте `data.user.library.books.cursor` в `variables.params.cursor`. Остановитесь при пустом списке, пустом или повторившемся курсоре.

В том же клиенте экспорт CSV идёт через `GET https://books.yandex.ru/reader/p/api/v5/profile/books/{uuid}/quotes_export?format=csv` с веб-сессией. Без неё получен 401. Экспорт с cookie не проверялся. Результат с OAuth на мобильном REST-хосте указан в §3.6.2.

## 5. Подводные камни

- **Шифрование метаданных.** `books/{uuid}/metadata/v4` возвращает поля-массивы байт, AES-CBC. Ключ (`secret`) — base64 из `client_params` HTML-страницы `https://reader.bookmate.com/{bookid}`; IV — первые 16 байт, паддинг PKCS-подобный.
- **Приватные цитаты недоступны через REST.** Нужна фронтовая GraphQL/BFF-операция.
- **429 Too Many Requests** при скачивании глав — нужен ретрай с backoff.
- **Коды ошибок:** 400 → BadRequest, 401/403 → Unauthorized, 404 → NotFound; сообщение в теле по ключам `message` / `error` / `errors[0].message`. Форма ответа `Error` — вложенная: `{"error": {"code", "message"}}`.
- **Именование полей смешанное:** camelCase в GraphQL, snake_case и kebab-case в REST.
- **Анонимный поиск не показывает состояние вашей библиотеки.** Веб-выдача возвращает `progress: null`; для своих статусов нужны авторизованные эндпоинты (`/profile/library_cards`, `/profile/books`, §3.4). Поля REST `in_library` / `in_wishlist` в публичных ответах также не заменяют чтение своей библиотеки.
- **Расхождения форм с независимыми клиентами** (`stepan163s/yandex-book-api`): `LibraryCard` — реальные поля `reading_progress`/`added_at`/`updated_at` отсутствуют; `impressions[]` — реальные поля `emotions`/`creator`, не `emotion`/`user`, без `updated_at`; `User` из поиска — уже, чем `/users/{id}` (без `uuid`, с `cards_count`/`following`); `Topic.icon` — base64 PNG, не URL; `Topic.background` — объект `{large}`, не строка; `SearchMeta` дополнен `relation`, `matches_user_lang`, `url`; `meta.total` в секции `series` из `/search` — голое число.
- Приватный API без гарантий стабильности: версии, пути, вайтлист могут измениться без предупреждения. Скачивание платного контента нарушает пользовательское соглашение.

---

## 6. Не покрыто / не существует

- Создание и удаление рецензий не проверены. Для записи цитат есть только сведения из клиентов (§3.6.2).
- Подписка/отписка на авторов через REST не существует (`/profile/subscriptions`, `/profile/followings`, `/profile/followers` → `404` на GET и на POST/PUT); GraphQL-мутация на мобильном шлюзе (`api-gateway.bookmate.yandex.net/graphql`) тоже не проходит вайтлист. Рабочий путь — `SubscribeToPerson` на BFF веб-фронта, §4.1.
- Подборки и рекомендации главной страницы (`/main`, `/main_screen`, `/widgets`, `/collections`, `/recommendations`) не найдены в REST. Витрины доступны через мобильный GraphQL (§4.3).
- Платёжные и подписочные ручки не существуют (`/profile/payments`, `/profile/subscription`); `/profile/access_levels` (§3.1) показывает только текущий уровень доступа.
- Websocket не задокументирован (заголовок `bookmate-websocket-version` встречается в трафике клиента, назначение не изучено).

Дальнейший сбор фактов — mitmproxy на Android-клиенте либо DevTools на `books.yandex.ru`, выгрузка в Swagger через `mitmproxy2swagger`. Угадывание путей по конвенциям именования работает для GET чтения собственных данных, не годится для мутирующих операций.

---

## 7. Источники

[Обзор репозиториев и ревизии проверенных клиентов](./SOURCES.md).

Публичный веб-клиент Яндекс Книг: [операция Search](https://yastatic.net/s3/bookmate/frontend_next/_next/static/chunks/1d_88wskjy59k.js)
и [преобразование запроса перед отправкой](https://yastatic.net/s3/bookmate/frontend_next/_next/static/chunks/42_cv4t06if2v.js).

Независимые клиенты, покрывающие российскую сторону (`api.bookmate.yandex.net`/`api.bookmate.ru`) и международный Bookmate (`bookmate.com`):

| Репозиторий | Чем полезен |
|---|---|
| `stepan163s/yandex-book-api` | Python-клиент REST v5 и GraphQL, источник запросов §4.3 |
| `zhenya-yadlovskij/yandex-book-api-ts` | TS-порт `stepan163s/yandex-book-api` |
| `kettle017/RU_Bookmate_downloader` | Контентные эндпоинты: EPUB, playlists, comics, series |
| `alunyaka/obsidian-yandex-books-plugin` | Цитаты, пагинация |
| `Sirozha1337/bookmate_downloader_extension` | Веб-ридер, аудиокниги, cookie-авторизация |
| `ilyakharlamov/bookmate_downloader` | Расшифровка `metadata/v4`, сборка EPUB |
| `gusenov/bookmate-sh` | PUT приватности карточек, cookie-запросы к `bookmate.com` |
| `vonoelv/bookmate-test-project` | API-тесты: полки, посты, library_cards, форматы тел запросов |
| `dvorobiev/yandex-books-downloader` | Хост CDN аудиотреков `audio.bookmate.ru` |
| `alex123012/yandex_books_downloader` | Контентные пути `metadata_secret`/`metadata/v4`/`contents/OEBPS/{href}` (§3.3) работают напрямую на `books.yandex.ru`, не только на `reader.bookmate.com` |
