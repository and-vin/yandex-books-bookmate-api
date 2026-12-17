# Поиск методов Яндекс Книг на GitHub

Срез от 2026-12-17. Проверены исходники и документация 60 открытых репозиториев, включая форки. Это число репозиториев, а не независимых подтверждений. База сравнения — [спецификация до обзора](https://github.com/and-vin/yandex-books-bookmate-api/blob/4e42b58fda1f6a367ff03cb6609c07959a361c37/openapi.yaml).

Поиск по названию, описанию, README и коду включал «Яндекс Книги», «Яндекс.Книги», Yandex Books, Bookmate, `api.bookmate.ru`, `api.bookmate.yandex.net`, `api-gateway.bookmate.yandex.net` и `books.yandex.ru/node-api`. Проверялись литералы и пути, собранные из частей, имена операций GraphQL и параметры. Дубли объединены по HTTP-методу и пути, GraphQL разделён по шлюзам. Запросы к международному Bookmate не переносились без подтверждения на российском API. Извлечение файлов и расшифровка содержимого исключены согласно границам проекта.

## Источники запросов

| Код на момент проверки | Что сопоставлялось |
|---|---|
| [ioannde/kindle-yaknigi-client](https://github.com/ioannde/kindle-yaknigi-client/blob/e4d5e68e692a9757c78df97797481233640c151d/koreader/yaknigi.koplugin/yaknigi/api.lua) | Синхронизация цитат и закладок, полки, карточки, загрузка, ProgressUpdated |
| [litvaerickson-spec/onyx-yandex-books](https://github.com/litvaerickson-spec/onyx-yandex-books/blob/e0170d5861fd7f88d7fe7ce148f946781102586d/app/src/main/java/com/onyx/yandexbooks/core/api/YandexBooksApiClient.java) | Полки по теме, личные файлы, позиция чтения, резервные запросы записи |
| [VenskijNick/yandex-books-desktop](https://github.com/VenskijNick/yandex-books-desktop/blob/a2b3e4b526f03d19cc7fd347b5024a80a6ff30e9/src/main/api/bookmate.ts) | Личные аудиокниги и audio_cards |
| [zhenya-yadlovskij/yandex-book-api-ts](https://github.com/zhenya-yadlovskij/yandex-book-api-ts/blob/de286a5f6be259e1b065e6e18ae6489944e57f2e/src/client/YandexBookClient.ts) | Экспорт цитат в CSV, Markdown и HTML |
| [mkrasikoff/epigraph](https://github.com/mkrasikoff/epigraph/blob/318282941e2ff0477c0e332b8810d140cb74d359/backend/src/main/resources/static/js/yandex-import.js) | Веб-библиотека и экспорт цитат через веб-ридер |
| [Rennats/YaBooks_downloader](https://github.com/Rennats/YaBooks_downloader/blob/5ac1f259ab51a9d536e96046902aaa9253547480/src/config.py) | Аудиокниги и комиксы автора |
| [shawnext/BooksVTakt](https://github.com/shawnext/BooksVTakt/blob/c79bf0ae075271eb06d96c89761421b9eebb90c8/extension/books.js) | Связь аудиокниги с текстом и преобразование времени в EPUB CFI |
| [w3rn1ght/omnireader-ios](https://github.com/w3rn1ght/omnireader-ios/blob/3389ff95bbfbcf3bfd1114eeb9e66bce642bd765/Sources/ORYandexAPI.m) | Веб-профиль и личная библиотека, ограничения анонимного доступа |
| [danpetrv/lacet](https://github.com/danpetrv/lacet/blob/a871fabf01dfb6cca593cf61efa869b80503ede4/lacet.koplugin/lacet/providers/yandex/positions.lua) | Чтение карточки библиотеки и позиция чтения |

Результаты запросов и ограничения указаны в [§3.6.2, §4.4 и §4.5 API.md](./API.md). В [OpenAPI](./openapi.yaml) статус `live` означает, что получен ответ сервера. Для результата проверяйте HTTP-код в `responses` и описание. Для GraphQL см. `x-graphql`. Статус `third-party` указывает на данные из кода клиента без проверки на аккаунте.

<details>
<summary>Все проверенные репозитории и версии</summary>

- [AlexDev505/AudioBookPlayer @ a8c34db4f](https://github.com/AlexDev505/AudioBookPlayer/tree/a8c34db4f40961ae9fe3b900df7a0046a4bb285b)
- [AlexOneTry/kindle-reading-suite @ 19cb780af](https://github.com/AlexOneTry/kindle-reading-suite/tree/19cb780af88b2f153e54c78dad4444f81725e1fe)
- [ArkHak/poklio @ fd7ed8ea2](https://github.com/ArkHak/poklio/tree/fd7ed8ea24b692feae285e20b4e239d2edd53131)
- [Egkaz/opencode-skill-yandex-books @ f3e6d41e3](https://github.com/Egkaz/opencode-skill-yandex-books/tree/f3e6d41e3d71168ef8b4e981629f3c38489b4bf3)
- [Gorbachevvv/yandex-books-desktop @ 83ad83faa](https://github.com/Gorbachevvv/yandex-books-desktop/tree/83ad83faaba991e13640dd87a68e9cc2cb12c95f)
- [MAX-TAC/YBook-Downloader @ 50c6257c8](https://github.com/MAX-TAC/YBook-Downloader/tree/50c6257c846dd35bfebf62e523fcc80b15584ae2)
- [NiceGenn/TopBooks @ 03805e68c](https://github.com/NiceGenn/TopBooks/tree/03805e68c852dc5e8db53f336a881ff894864c57)
- [NyxorLabs/BookFetch @ edffdddd2](https://github.com/NyxorLabs/BookFetch/tree/edffdddd25cea9ffbb1ddaf078b9f5bd4eb6afb5)
- [NyxorLabs/BookFetch-Android @ da2e0353f](https://github.com/NyxorLabs/BookFetch-Android/tree/da2e0353f8367cd2af39532e49f733f1dac1a082)
- [OnlyFart/Elib2Ebook @ a44899721](https://github.com/OnlyFart/Elib2Ebook/tree/a44899721574ff436ae700b49cab8e73b5e6551d)
- [PlagiatXXX/BookStrata @ 7cd67f414](https://github.com/PlagiatXXX/BookStrata/tree/7cd67f414fd1ced7fbf9fb4cdea27432b95803ca)
- [RTaar/yandex-book-api @ 00cd356ea](https://github.com/RTaar/yandex-book-api/tree/00cd356eae6e7ebe75b0539e60c404d418759828)
- [Rennats/YaBooks_downloader @ 5ac1f259a](https://github.com/Rennats/YaBooks_downloader/tree/5ac1f259ab51a9d536e96046902aaa9253547480)
- [She110n/yandex-books-macos @ 0250cef52](https://github.com/She110n/yandex-books-macos/tree/0250cef524e3b36c7a2ee8251bce983a5f9a6ebb)
- [Sirozha1337/bookmate_downloader @ 9319f2466](https://github.com/Sirozha1337/bookmate_downloader/tree/9319f246663535010c732387f5fae31a55281038)
- [Sirozha1337/bookmate_downloader_extension @ 9e722bc2d](https://github.com/Sirozha1337/bookmate_downloader_extension/tree/9e722bc2d8f85388434cd2011d2cdb4750f7075e)
- [SoulHunt3r/yandex-book-api @ 00cd356ea](https://github.com/SoulHunt3r/yandex-book-api/tree/00cd356eae6e7ebe75b0539e60c404d418759828)
- [TiViAx/yandex_books_downloader @ 4e5fa234a](https://github.com/TiViAx/yandex_books_downloader/tree/4e5fa234ac60b0ab112553f4b660e188eb350881)
- [Torear797/Book-Downloader @ 801e92c8b](https://github.com/Torear797/Book-Downloader/tree/801e92c8b24d2615c959b1cff04cfe733603819d)
- [Vaakom/yandex-book-api @ 1a77215aa](https://github.com/Vaakom/yandex-book-api/tree/1a77215aa7ed17ca43e34cadf8ad3d2e754ed298)
- [VenskijNick/yandex-books-desktop @ a2b3e4b52](https://github.com/VenskijNick/yandex-books-desktop/tree/a2b3e4b526f03d19cc7fd347b5024a80a6ff30e9)
- [Wadamir/tg_yabook @ 4191f245b](https://github.com/Wadamir/tg_yabook/tree/4191f245b942d9838ef0e3f3d4007c012f4c06e2)
- [aguilam/bookmate-2-readest @ 56c975a8a](https://github.com/aguilam/bookmate-2-readest/tree/56c975a8a8ea541a3881cb67ed0bdda40577ae8f)
- [alex123012/yandex_books_downloader @ 4e5fa234a](https://github.com/alex123012/yandex_books_downloader/tree/4e5fa234ac60b0ab112553f4b660e188eb350881)
- [alexey-tsarkov/yab @ 1e4ecde4b](https://github.com/alexey-tsarkov/yab/tree/1e4ecde4b7552841a8bc2434c687469a314eb950)
- [alunyaka/obsidian-yandex-books-plugin @ a558cc8ef](https://github.com/alunyaka/obsidian-yandex-books-plugin/tree/a558cc8ef3a275f49b67650b1816415136f56d2c)
- [asaldele1/bookmate_downloader_ru @ b771fef91](https://github.com/asaldele1/bookmate_downloader_ru/tree/b771fef91cd816751583c9a02e61b41fc8bc1fde)
- [bon2362/book-club @ 720643af1](https://github.com/bon2362/book-club/tree/720643af1bbd6da29de7c7d5ad71ba4eb5593446)
- [bookorbit/bookorbit-metadata-providers @ cbd0036fb](https://github.com/bookorbit/bookorbit-metadata-providers/tree/cbd0036fb50a16845956f456d27b87d615cbfe5b)
- [danpetrv/lacet @ a871fabf0](https://github.com/danpetrv/lacet/tree/a871fabf01dfb6cca593cf61efa869b80503ede4)
- [dvorobiev/yandex-books-downloader @ 23e20a241](https://github.com/dvorobiev/yandex-books-downloader/tree/23e20a24119175e3a6de95d3bdd457d535be940b)
- [f131k/yabooks_dl @ 4e5fa234a](https://github.com/f131k/yabooks_dl/tree/4e5fa234ac60b0ab112553f4b660e188eb350881)
- [gagoalaverdyan/MateLoader @ c4b921259](https://github.com/gagoalaverdyan/MateLoader/tree/c4b921259245ca4eac5fa3aff5ef6e8be6f56014)
- [gusenov/bookmate-sh @ d7cd33d7b](https://github.com/gusenov/bookmate-sh/tree/d7cd33d7be477cae47a64472e91a7679c8657d01)
- [halk0812/yandex_books_downloader @ a5704649f](https://github.com/halk0812/yandex_books_downloader/tree/a5704649f276935f2694d590df7a81b095e8afd3)
- [ilokitv/yandex_book_downloads @ a3394cf94](https://github.com/ilokitv/yandex_book_downloads/tree/a3394cf949a1111c2e6dd09a99a1ea80cb425e5b)
- [ilyakharlamov/bookmate_downloader @ c02f0f0e8](https://github.com/ilyakharlamov/bookmate_downloader/tree/c02f0f0e872192b97790ba2727f40d19f5c510b4)
- [ioannde/kindle-yaknigi-client @ e4d5e68e6](https://github.com/ioannde/kindle-yaknigi-client/tree/e4d5e68e692a9757c78df97797481233640c151d)
- [ipfw/obsidian-author-today-book-importer @ 07a08f4d4](https://github.com/ipfw/obsidian-author-today-book-importer/tree/07a08f4d489d1d12b5e99ffd8df7a1031bf54bd4)
- [izum-vinipuhov/Izum-StoryFlow @ 1ee9735e2](https://github.com/izum-vinipuhov/Izum-StoryFlow/tree/1ee9735e21c49bbdccfb3f0716ece0429dab3f72)
- [jhdvp/ybx-crosspoint-plugin @ dfddac37e](https://github.com/jhdvp/ybx-crosspoint-plugin/tree/dfddac37e549511b0602e745ec792f393fba68b4)
- [kettle017/RU_Bookmate_downloader @ f103eee60](https://github.com/kettle017/RU_Bookmate_downloader/tree/f103eee609710f0cb849563b7a28026da38bea28)
- [levk-m/yabk-dump @ cbd99f105](https://github.com/levk-m/yabk-dump/tree/cbd99f10525b54f4d32a6ea8d7cd40fe4ed14300)
- [litvaerickson-spec/onyx-yandex-books @ e0170d586](https://github.com/litvaerickson-spec/onyx-yandex-books/tree/e0170d5861fd7f88d7fe7ce148f946781102586d)
- [mishamyrt/yaebook @ c5bef3d36](https://github.com/mishamyrt/yaebook/tree/c5bef3d36c8b19551a51a62ecc7b8cea77da5ff4)
- [mypunksoft/yandex_books_parser @ a48565f1a](https://github.com/mypunksoft/yandex_books_parser/tree/a48565f1aade0879327f64829cb14f74456f9693)
- [ninja777888777-prog/BookShelf @ f353897c8](https://github.com/ninja777888777-prog/BookShelf/tree/f353897c826995887dfa69995d5e00fccde53080)
- [petrovetsalexander/e-ink-screensaver @ 6373c40dd](https://github.com/petrovetsalexander/e-ink-screensaver/tree/6373c40dd53c989da35499a82b55fd1627d1deea)
- [polinkin-lebo/ai-books @ 3c55e9361](https://github.com/polinkin-lebo/ai-books/tree/3c55e93619691a4194676c9b15ee54d5e55b88cc)
- [sayborok/yandex-books-unofficial-api @ 3eaf5d85d](https://github.com/sayborok/yandex-books-unofficial-api/tree/3eaf5d85dd1cb9204e72e4f002a6e98a6ea54690)
- [setterwars/ClickInk @ 492d1fb82](https://github.com/setterwars/ClickInk/tree/492d1fb8299fb0a33252480fa8d6148dc9c3e33e)
- [shawnext/BooksVTakt @ c79bf0ae0](https://github.com/shawnext/BooksVTakt/tree/c79bf0ae075271eb06d96c89761421b9eebb90c8)
- [underhax/audiobook-tools @ 57f5955ab](https://github.com/underhax/audiobook-tools/tree/57f5955abee39101697d973067a1e467b4ea39ae)
- [vonoelv/bookmate-test-project @ a98e551a7](https://github.com/vonoelv/bookmate-test-project/tree/a98e551a7849927b3dde39200f2e8115f4ef654c)
- [w3rn1ght/omnireader-ios @ 3389ff95b](https://github.com/w3rn1ght/omnireader-ios/tree/3389ff95bbfbcf3bfd1114eeb9e66bce642bd765)
- [xBedlam/pocketlib-charts @ 3bf231598](https://github.com/xBedlam/pocketlib-charts/tree/3bf23159819d5d66f26a86e96714712fb5ea6ec3)
- [ykmn/MyBooksMate @ 0ee3d6592](https://github.com/ykmn/MyBooksMate/tree/0ee3d659251d6a1798a99d4219679a69c69a891d)
- [zhenya-yadlovskij/obsidian-book-highlights-importer @ 7b8afaade](https://github.com/zhenya-yadlovskij/obsidian-book-highlights-importer/tree/7b8afaadeb6086d485ff2467c164fdf80d14ef80)
- [zhenya-yadlovskij/yandex-book-api-ts @ de286a5f6](https://github.com/zhenya-yadlovskij/yandex-book-api-ts/tree/de286a5f6be259e1b065e6e18ae6489944e57f2e)

- [mkrasikoff/epigraph @ 318282941](https://github.com/mkrasikoff/epigraph/blob/318282941e2ff0477c0e332b8810d140cb74d359/backend/src/main/resources/static/js/yandex-import.js)

</details>
