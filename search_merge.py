"""Offline adaptation of the directory search export. All records are fictional."""
from collections import defaultdict
from pipeline import reconcile, key


def merge(clubs, search, pages):
    candidates = defaultdict(dict)
    for result in search:
        term = ' '.join(result['searchQuery/term'].casefold().split())
        for column, url in result.items():
            if column.startswith('organicResults/') and column.endswith('/url') and url:
                identity = key(url)
                if identity and term:
                    candidates[term][identity] = url
    pending = []
    reasons = {}
    for club_id, name in clubs:
        urls = candidates[' '.join(name.casefold().split())]
        if len(urls) != 1:
            reasons[club_id] = 'ambiguous_search' if urls else 'no_candidate'
        url = next(iter(urls.values())) if len(urls) == 1 else ''
        pending.append({'club_id': club_id, 'url': url})
    profiles = [{'profile_id': p['profile_id'], 'url': p['pageUrl']} for p in pages]
    for row in reconcile(pending, profiles):
        row['status'] = reasons.get(row['club_id'], row['status'])
        yield row


if __name__ == '__main__':
    clubs = [('C1', 'Oak'), ('C2', 'Elm'), ('C3', 'Lake'), ('C4', 'Hill')]
    search = [
        {'searchQuery/term': ' OAK ', 'organicResults/0/url': 'https://club.example/oak/'},
        {'searchQuery/term': 'Elm', 'organicResults/0/url': 'https://club.example/elm',
         'organicResults/1/url': 'https://club.example/elm-2'},
        {'searchQuery/term': 'Lake', 'organicResults/0/url': 'https://club.example/lake'},
    ]
    pages = [{'profile_id': 'P1', 'pageUrl': 'https://club.example/oak'}]
    rows = list(merge(clubs, search, pages))
    assert [r['status'] for r in rows] == ['matched', 'ambiguous_search', 'unmatched', 'no_candidate']
    assert [r['profile_id'] for r in rows] == ['P1', '', '', '']
    for row in rows:
        print(row['club_id'], row['status'], row['profile_id'])
