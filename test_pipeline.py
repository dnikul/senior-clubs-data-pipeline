import unittest
from pathlib import Path
from pipeline import key, read, reconcile


class PipelineTests(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(key('https://CLUB.example/a/#top'), key('http://club.example/a'))

    def test_identity(self):
        for suffix in ['b', '2', '?id=2']:
            self.assertNotEqual(key('https://club.example/a'), key('https://club.example/a'+suffix))

    def test_invalid(self):
        for url in ['', 'unknown', 'https://club.example/', 'https://club.example:bad/a']:
            self.assertIsNone(key(url))

    def test_sample(self):
        folder = Path(__file__).parent / 'sample'
        clubs = read(folder / 'clubs.csv')
        profiles = read(folder / 'profiles.csv')
        rows = list(reconcile(clubs, profiles))
        self.assertEqual(rows, list(reconcile(clubs, reversed(profiles))))
        self.assertEqual([r['status'] for r in rows], [
            'matched', 'unmatched', 'conflict', 'invalid_url',
            'shared_url', 'shared_url', 'matched'])
        self.assertEqual([r['profile_id'] for r in rows], ['P1','','','','','','P7'])
