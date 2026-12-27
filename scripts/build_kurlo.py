"""Generate an anonymous, read-only Kurlo workspace from public fixtures."""
import json
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
REST = "https://api.bookmate.ru/api/v5"
WEB = "https://books.yandex.ru/node-api/p-graphql/"
HEADERS = {"User-Agent": "okhttp/4.12.0", "Accept-Encoding": "identity"}


def cases():
    for kind, term in [("TEXTBOOK", "Дюна"), ("AUTHOR", "Толстой")]:
        body = json.loads((ROOT / "examples/search.json").read_text())
        body["variables"].update(search=term, type=kind)
        typename = "TextBook" if kind == "TEXTBOOK" else "Person"
        yield "search-" + kind.lower(), WEB, body, 200, (
            "(!r.errors || r.errors.length === 0) && Array.isArray(r.data.search.page) && "
            "r.data.search.page.length > 0 && "
            f"r.data.search.page.every(x => x.__typename === '{typename}')"
        )

    yield "catalog", REST + "/catalog", None, 200, "Array.isArray(r.topics) && r.topics.length > 0"
    for resource, uuid in [("books", "EyUhheJW"), ("audiobooks", "djRwoFRU"),
                           ("comicbooks", "UTf4FWAd")]:
        base = f"{REST}/{resource}/{uuid}"
        yield resource, base, None, 200, f"r.{resource[:-1]}.uuid === '{uuid}'"
        for sub in ["bookshelves", "emotion_ratings", "impressions",
                    "listeners" if resource == "audiobooks" else "readers"]:
            key = "users" if sub in ("listeners", "readers") else sub
            yield f"{resource}-{sub}", f"{base}/{sub}", None, 200, f"Array.isArray(r.{key})"

    for key in ["books", "audiobooks", "comicbooks", "series"]:
        uuid = "fLcldE95" if key == "comicbooks" else "NeG7YBo0"
        base = f"{REST}/authors/{uuid}/{key}"
        yield f"author-{key}", base + "?role=author&per_page=2", None, 200, (
            f"Array.isArray(r.{key}) && r.{key}.length <= 2"
        )
        yield f"missing-role-{key}", base, None, 422, (
            "r.error.code === 422 && r.error.message.includes('role')"
        )
    for path, condition in [
        ("authors/NeG7YBo0", "r.author.uuid === 'NeG7YBo0'"),
        ("series/p9Nk0TWB", "r.series.uuid === 'p9Nk0TWB'"),
        ("quotes/w2qoGQbg", "r.quote.uuid === 'w2qoGQbg'"),
        ("bookshelves/JUzuIVzn", "r.bookshelf.uuid === 'JUzuIVzn'"),
        ("books/EyUhheJW/topics/navigation", "Array.isArray(r.navigation.positions)"),
        ("popular_searches/ru?page=1", "Array.isArray(r.popular_searches.resources)"),
        ("topics/PNZcAxtW/bookshelves?page=2&per_page=2",
         "Array.isArray(r.bookshelves) && r.meta.page === 2 && "
         "r.meta.per_page === 2 && Number.isInteger(r.meta.total)"),
    ]:
        name = path.split("?")[0].replace("/", "-")
        yield name, REST + "/" + path, None, 200, condition

    for path, key in [
        ("bookshelves/JUzuIVzn/books", "books"),
        ("bookshelves/JUzuIVzn/posts?page=1&per_page=2", "posts"),
        ("authors/NeG7YBo0/books?role=author&page=2&per_page=2", "books"),
        ("books/YOW5hChd/episodes?page=1&per_page=2", "episodes"),
        ("series/p9Nk0TWB/parts?from=1&order=asc", "parts"),
        ("series/p9Nk0TWB/followers", "users"),
        ("authors/NeG7YBo0/grouped_works", "grouped_works"),
        ("comicbooks/UTf4FWAd/related_books", "books"),
        ("books/EyUhheJW/quotes", "quotes"),
        ("topics/hZixcUdp/books?per_page=2", "books"),
        ("topics/hZixcUdp/audiobooks?per_page=2", "audiobooks"),
    ]:
        name = path.split("?")[0].replace("/", "-")
        yield name, REST + "/" + path, None, 200, f"Array.isArray(r.{key})"


def save(path, **data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(dict(version=1, **data), sort_keys=False,
                                   allow_unicode=True, width=100), encoding="utf-8")


def build(dest):
    workspace = dest / "workspaces/books"
    collection = workspace / "collections/public"
    save(dest / "kurlo.yml", format="kurlo.workspace.yaml.v1", workspaceOrder=["books"])
    save(workspace / "workspace.yml", workspace=dict(id="books", name="Books"),
         collectionOrder=["public"])
    order = []
    for name, url, body, status, condition in cases():
        headers = {"Content-Type": "application/json"} if body else HEADERS
        request = dict(id=name, name=name, collectionId="public", requestType="http",
                       method="POST" if body else "GET", url=url,
                       headers=[dict(id=str(i), key=k, value=v)
                                for i, (k, v) in enumerate(headers.items(), 1)])
        if body:
            request.update(bodyType="json", rawBodyType="json",
                           bodyContent=json.dumps(body, ensure_ascii=False))
        request["testScriptJs"] = (
            f'pm.test("{name}", function () {{\n'
            f'  pm.response.to.have.status({status});\n'
            '  const r = pm.response.json();\n'
            f'  pm.expect({condition}).to.equal(true);\n'
            '});'
        )
        save(collection / "requests" / (name + ".yml"), request=request)
        order.append(name)
    save(collection / "collection.yml", collection=dict(id="public", workspaceId="books",
                                                        name="Public"), requestOrder=order)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    target = parser.parse_args().destination
    target.mkdir(parents=True, exist_ok=False)
    build(target)
