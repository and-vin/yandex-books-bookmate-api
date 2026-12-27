"""Read-only mobile checks. Log only operation names and status categories."""
import datetime
import http.client
import json
import os
from pathlib import Path

checks = {
    'AchievementSections': 'user.loyalty.achievements',
    'Goal': 'user.loyalty.goals',
    'FinishedBooksForYear': 'user.library.books',
    'CalendarDays': 'user.loyalty.statistics.calendarDays',
    'GetContentsFromTimestamp': 'contentsFromTimestamp.page',
    'TextBook': 'textBook.book.uuid',
    'AudioBook': 'audioBook.book.uuid',
    'ComicBook': 'comicBook.book.uuid',
    'TextSerial': 'textSerial.book.uuid',
    'EndOfBook': 'endOfBook.showcase',
}

def check(name, path, token):
    body = json.loads(Path('examples/mobile', name+'.json').read_text())
    if body["operationName"] != name or not body["query"].startswith(f"query {name}("):
        return "INVALID_QUERY"
    variables = body['variables']
    now = datetime.datetime.now(datetime.timezone.utc)
    for k in ('requestTime','currentTime'):
        if k in variables:
            variables[k] = now.isoformat()
    conn = http.client.HTTPSConnection('api-gateway.bookmate.yandex.net', timeout=20)
    try:
        conn.request('POST','/graphql',json.dumps(body),{'Content-Type':'application/json','Auth-Token':token,'User-Agent':'okhttp/4.12.0'})
        response = conn.getresponse()
        if response.status != 200:
            return 'HTTP-'+str(response.status)
        result = json.load(response)
    finally:
        conn.close()
    if result.get('errors'):
        errors = str(result['errors']).lower()
        if any(s in errors for s in ('unauthorized','auth-token','unauthenticated')):
            return 'AUTH_ERROR'
        if 'whitelist' in errors:
            return 'WHITELIST_ERROR'
        return 'GRAPHQL_ERROR'
    value = result.get('data')
    for key in path.split('.'):
        if not isinstance(value,dict) or value.get(key) is None:
            return 'MISSING_DATA'
        value = value[key]
    if path.endswith('.uuid'):
        return 'OK' if value == variables['uuid'] else 'WRONG_UUID'
    if path.endswith(('.page','.calendarDays')):
        return 'OK' if isinstance(value,list) else 'WRONG_SHAPE'
    return 'OK' if isinstance(value,dict) and value else 'WRONG_SHAPE'


REST_READS = {
    "profile/library_cards?per_page=1": "library_cards",
    "profile/bookshelves/following": "bookshelves",
    "profile/audiobooks": "audiobooks",
    "profile/uploads": "uploads",
    "quotes/incremental_sync?changes_count=0": "quotes",
    "bookmarks/incremental_sync?changes_count=0": "bookmarks",
}


def check_rest(path, key, token):
    conn = http.client.HTTPSConnection("api.bookmate.yandex.net", timeout=20)
    try:
        conn.request("GET", "/api/v5/" + path, headers={
            "Auth-Token": token, "User-Agent": "okhttp/4.12.0", "Accept-Encoding": "identity",
        })
        response = conn.getresponse()
        if response.status != 200:
            return f"HTTP-{response.status}"
        result = json.load(response)
    finally:
        conn.close()
    if not isinstance(result, dict) or not isinstance(result.get(key), list):
        return "WRONG_SHAPE"
    return "OK"


if __name__ == '__main__':
    token = os.environ.get('YANDEX_BOOK_TOKEN','').strip()
    if not token:
        print('SKIPPED: authenticated reads require YANDEX_BOOK_TOKEN')
        raise SystemExit(0)
    failed = False
    for verify, operations in [(check_rest, REST_READS), (check, checks)]:
        for name, path in operations.items():
            try:
                status = verify(name, path, token)
            except (OSError, http.client.HTTPException, ValueError):
                status = "REQUEST_ERROR"
            print("CHECK", name, status, flush=True)
            failed |= status != "OK"
            if status in {"HTTP-401", "HTTP-403", "AUTH_ERROR"}:
                raise SystemExit(1)
    raise SystemExit(int(failed))
