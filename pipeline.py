"""Join two CSV exports without guessing ambiguous identities."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit


def key(url):
    try:
        parts = urlsplit(url.strip())
        if parts.scheme not in ('http', 'https') or not parts.hostname or parts.username:
            return None
        if not parts.path.strip('/') and not parts.query:
            return None
        return parts.hostname, parts.port, parts.path.rstrip('/'), parts.query
    except ValueError:
        return None


def reconcile(clubs, profiles):
    index = defaultdict(set)
    for row in profiles:
        if row['profile_id'].strip() and key(row['url']):
            index[key(row['url'])].add(row['profile_id'].strip())
    clubs = list(clubs)
    counts = Counter(key(row['url']) for row in clubs)
    for row in clubs:
        k = key(row['url'])
        hits = index.get(k, set())
        if not k:
            status = 'invalid_url'
        elif counts[k] > 1:
            status = 'shared_url'
        elif len(hits) > 1:
            status = 'conflict'
        elif not hits:
            status = 'unmatched'
        else:
            status = 'matched'
        yield dict(club_id=row['club_id'], status=status,
                   profile_id=next(iter(hits)) if status == 'matched' else '')


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def main():
    source = Path(__file__).parent / 'sample'
    rows = list(reconcile(read(source / 'clubs.csv'), read(source / 'profiles.csv')))
    output = Path('output')
    output.mkdir(exist_ok=True)
    for name in ('results', 'review'):
        with (output / (name + '.csv')).open('w', encoding='utf-8', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=['club_id', 'status', 'profile_id'])
            writer.writeheader()
            for row in rows:
                if name == 'results' or row['status'] != 'matched':
                    writer.writerow(row)
    print(dict(Counter(row['status'] for row in rows)))


if __name__ == '__main__':
    main()
